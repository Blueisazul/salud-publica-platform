"""Lector puro en biblioteca estandar de Shapefiles ZIP del IGN (F4-03).

Principios arquitectonicos (ADR-03 / ADR-04 / OSS-first):
- Cero dependencias externas adicionales (usa zipfile, struct, hashlib, re).
- Nunca extrae archivos brutos dentro del repositorio Git.
- Nunca sustituye el CRS silenciosamente: interpreta el texto real del `.prj`
  y rechaza sistemas no reconocidos con `UnsupportedCrsError`.
- Nunca convierte `UBIGEO` a entero (conserva ceros a la izquierda de 6 digitos).
- Convierte poligonos ESRI (shape_type 5 / 15 / 25) a WKT `MULTIPOLYGON(...)`
  anidando anillos interiores (huecos) dentro de su anillo exterior contenedor
  sin reparar geometrias invalidas silenciosamente.
"""

from __future__ import annotations

import hashlib
import re
import struct
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

UBIGEO_6_RE = re.compile(r"^\d{6}$")

SHAPE_TYPE_NULL = 0
SHAPE_TYPE_POLYGON = 5
SHAPE_TYPE_POLYGON_Z = 15
SHAPE_TYPE_POLYGON_M = 25
SUPPORTED_POLYGON_TYPES = frozenset(
    {SHAPE_TYPE_POLYGON, SHAPE_TYPE_POLYGON_Z, SHAPE_TYPE_POLYGON_M}
)


class IgnShapefileError(ValueError):
    """Error base al leer o validar un ZIP Shapefile territorial."""


class UnsupportedCrsError(IgnShapefileError):
    """Lanzado cuando el archivo `.prj` no puede mapearse a un SRID EPSG conocido."""


@dataclass(frozen=True)
class IgnFeatureRecord:
    record_index: int
    ubigeo: str
    coddep: str
    departamento: str
    codprov: str
    provincia: str
    coddist: str
    distrito: str
    capital: str
    fuente_interna: str
    wkt_multipolygon: str | None
    geometry_sha256: str
    num_parts: int
    num_points: int
    bbox: tuple[float, float, float, float] | None
    structural_issues: tuple[str, ...] = ()


@dataclass(frozen=True)
class IgnZipAuditSummary:
    zip_path: str
    zip_sha256: str
    zip_size_bytes: int
    files_in_zip: tuple[str, ...]
    encoding: str
    prj_wkt: str
    detected_srid: int
    dbf_date: str
    dbf_fields: tuple[tuple[str, str, int, int], ...]
    total_dbf_records: int
    total_shx_records: int
    total_shp_records: int
    valid_features_count: int
    null_geometry_count: int
    empty_geometry_count: int
    invalid_ubigeo_count: int
    duplicate_ubigeo_count: int
    duplicate_geometry_count: int
    unclosed_ring_count: int
    degenerate_ring_count: int
    multi_outer_count: int
    hole_count: int
    bbox: tuple[float, float, float, float]
    issues: tuple[str, ...] = field(default_factory=tuple)


def compute_file_sha256(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def detect_srid_from_prj(prj_wkt: str) -> int:
    """Identifica el codigo EPSG explicito desde el texto `.prj` sin adivinacion."""
    cleaned = (prj_wkt or "").strip()
    if not cleaned:
        raise UnsupportedCrsError("El archivo .prj esta vacio; no se puede determinar el CRS.")

    upper = cleaned.upper()
    # 1. WGS84 geografico (EPSG:4326)
    if (
        upper.startswith("GEOGCS[")
        and "WGS_1984" in upper
        and "6378137" in upper
        and "DEGREE" in upper
        and "PROJCS[" not in upper
    ):
        return 4326

    # 2. WGS84 UTM zonas de Peru (17S=32717, 18S=32718, 19S=32719)
    if upper.startswith("PROJCS[") and "WGS_1984" in upper:
        if "UTM_ZONE_17S" in upper or 'PARAMETER["CENTRAL_MERIDIAN",-81' in upper:
            return 32717
        if "UTM_ZONE_18S" in upper or 'PARAMETER["CENTRAL_MERIDIAN",-75' in upper:
            return 32718
        if "UTM_ZONE_19S" in upper or 'PARAMETER["CENTRAL_MERIDIAN",-69' in upper:
            return 32719

    # 3. Codigo AUTHORITY["EPSG","XXXX"] explicito
    m = re.search(r'AUTHORITY\["EPSG"\s*,\s*"(\d+)"\]\s*\]\s*$', upper)
    if m:
        return int(m.group(1))

    raise UnsupportedCrsError(f"CRS no soportado o no reconocido en .prj: {cleaned[:160]}")


def _ring_signed_area(pts: list[tuple[float, float]]) -> float:
    area = 0.0
    for idx in range(len(pts) - 1):
        x1, y1 = pts[idx]
        x2, y2 = pts[idx + 1]
        area += x1 * y2 - x2 * y1
    return area / 2.0


def _point_in_ring(x: float, y: float, ring: list[tuple[float, float]]) -> bool:
    """Ray-casting auxiliar exclusivamente para asociar huecos a su anillo exterior."""
    inside = False
    n = len(ring)
    if n < 4:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-30) + xi
        ):
            inside = not inside
        j = i
    return inside


def _format_ring_wkt(ring: list[tuple[float, float]]) -> str:
    return "(" + ", ".join(f"{x:.8f} {y:.8f}" for x, y in ring) + ")"


def _rings_to_multipolygon_wkt(
    rings: list[list[tuple[float, float]]],
) -> tuple[str | None, int, int, list[str]]:
    """Convierte anillos ESRI Shapefile a WKT MULTIPOLYGON conservando huecos y errores."""
    issues: list[str] = []
    outers: list[list[tuple[float, float]]] = []
    holes: list[list[tuple[float, float]]] = []

    for idx, ring in enumerate(rings):
        if len(ring) < 4:
            issues.append(f"DEGENERATE_RING_LT4:part={idx}")
            continue
        if ring[0] != ring[-1]:
            issues.append(f"UNCLOSED_RING:part={idx}")
            continue
        area = _ring_signed_area(ring)
        if abs(area) < 1e-14:
            issues.append(f"ZERO_AREA_RING:part={idx}")
            continue
        # En la especificacion ESRI Shapefile, anillos exteriores son horarios (area < 0)
        # y huecos son antihorarios (area > 0). Si todos son antihorarios (anillos sueltos
        # mal orientados), se preservan como exteriores para que PostGIS ST_IsValid evalue.
        if area < 0:
            outers.append(ring)
        else:
            holes.append(ring)

    if not outers and holes:
        outers = holes
        holes = []

    if not outers:
        return None, 0, 0, issues

    polygons: list[list[list[tuple[float, float]]]] = [[outer] for outer in outers]
    for hole in holes:
        hx, hy = hole[0]
        assigned = False
        for poly in polygons:
            if _point_in_ring(hx, hy, poly[0]):
                poly.append(hole)
                assigned = True
                break
        if not assigned:
            # Conservar como poligono adicional en lugar de descartar silenciosamente
            polygons.append([hole])
            issues.append("ORPHAN_HOLE_RING")

    poly_strs = [
        "(" + ", ".join(_format_ring_wkt(r) for r in poly_rings) + ")"
        for poly_rings in polygons
    ]
    return f"MULTIPOLYGON({', '.join(poly_strs)})", len(outers), len(holes), issues


def _parse_dbf_bytes(
    dbf_bytes: bytes, encoding: str
) -> tuple[str, list[tuple[str, str, int, int]], list[dict[str, str]]]:
    if len(dbf_bytes) < 32:
        raise IgnShapefileError("Archivo .dbf truncado o invalido (<32 bytes).")
    ver, yy, mm, dd, num_records, header_len, rec_len = struct.unpack(
        "<BBBBIHH", dbf_bytes[:12]
    )
    dbf_date = f"{1900 + yy:04d}-{mm:02d}-{dd:02d}"
    fields: list[tuple[str, str, int, int]] = []
    pos = 32
    while pos + 32 <= header_len and dbf_bytes[pos] != 0x0D:
        fname = dbf_bytes[pos : pos + 11].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        ftype = chr(dbf_bytes[pos + 11])
        flen = dbf_bytes[pos + 16]
        fdec = dbf_bytes[pos + 17]
        fields.append((fname, ftype, flen, fdec))
        pos += 32

    enc_map = {
        "UTF-8": "utf-8",
        "UTF8": "utf-8",
        "ISO-8859-1": "latin-1",
        "1252": "cp1252",
        "ANSI": "cp1252",
    }
    py_enc = enc_map.get(encoding.upper(), encoding or "utf-8")

    records: list[dict[str, str]] = []
    offset = header_len
    for _ in range(num_records):
        rec_raw = dbf_bytes[offset : offset + rec_len]
        offset += rec_len
        if len(rec_raw) < rec_len:
            raise IgnShapefileError("Archivo .dbf truncado en cuerpo de registros.")
        if rec_raw[:1] == b"*":
            continue
        p = 1
        row: dict[str, str] = {}
        for fname, _ftype, flen, _fdec in fields:
            raw_val = rec_raw[p : p + flen]
            p += flen
            try:
                val = raw_val.decode(py_enc).strip()
            except UnicodeDecodeError:
                val = raw_val.decode("latin-1").strip()
            row[fname] = val
        records.append(row)
    return dbf_date, fields, records


def read_ign_shapefile_zip(
    zip_path: Path,
) -> tuple[IgnZipAuditSummary, list[IgnFeatureRecord]]:
    """Lee y audita un archivo ZIP Shapefile del IGN sin extraerlo al repositorio."""
    zip_path = Path(zip_path)
    if not zip_path.exists():
        raise FileNotFoundError(f"Archivo territorial no encontrado: {zip_path}")

    zip_sha256, zip_size_bytes = compute_file_sha256(zip_path)
    issues: list[str] = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = tuple(info.filename for info in zf.infolist() if not info.is_dir())
        by_ext: dict[str, list[str]] = {}
        for fn in names:
            by_ext.setdefault(Path(fn).suffix.lower(), []).append(fn)

        for req_ext in (".shp", ".shx", ".dbf", ".prj"):
            if req_ext not in by_ext:
                raise IgnShapefileError(f"Falta archivo obligatorio '{req_ext}' en {zip_path.name}.")

        encoding = "UTF-8"
        if ".cpg" in by_ext:
            raw_cpg = zf.read(by_ext[".cpg"][0]).decode("ascii", errors="replace").strip()
            if raw_cpg:
                encoding = raw_cpg

        prj_wkt = zf.read(by_ext[".prj"][0]).decode("utf-8", errors="replace").strip()
        detected_srid = detect_srid_from_prj(prj_wkt)

        dbf_date, dbf_fields, dbf_rows = _parse_dbf_bytes(zf.read(by_ext[".dbf"][0]), encoding)
        shx_bytes = zf.read(by_ext[".shx"][0])
        shx_count = max(0, (len(shx_bytes) - 100) // 8)
        shp_bytes = zf.read(by_ext[".shp"][0])

    if len(shp_bytes) < 100:
        raise IgnShapefileError("Archivo .shp truncado (<100 bytes).")
    file_code = struct.unpack(">I", shp_bytes[:4])[0]
    if file_code != 9994:
        raise IgnShapefileError(f"Cabecera .shp invalida: file_code={file_code} (esperado 9994).")
    _ver, header_shape_type = struct.unpack("<II", shp_bytes[28:36])
    xmin, ymin, xmax, ymax = struct.unpack("<4d", shp_bytes[36:68])
    if header_shape_type not in SUPPORTED_POLYGON_TYPES:
        raise IgnShapefileError(
            f"Tipo geometrico no soportado en .shp: {header_shape_type} (solo Polygon 5/15/25)."
        )

    # Parsear registros geometricos secuenciales
    shp_parsed: list[dict[str, Any]] = []
    pos = 100
    null_geom_count = 0
    empty_geom_count = 0
    unclosed_ring_count = 0
    degenerate_ring_count = 0
    multi_outer_count = 0
    hole_count = 0

    while pos < len(shp_bytes):
        if pos + 8 > len(shp_bytes):
            raise IgnShapefileError("Registro .shp truncado al leer cabecera.")
        _rec_num, content_words = struct.unpack(">II", shp_bytes[pos : pos + 8])
        pos += 8
        content_len = content_words * 2
        body = shp_bytes[pos : pos + content_len]
        pos += content_len
        if len(body) < 4:
            raise IgnShapefileError("Cuerpo de registro .shp truncado.")
        rec_type = struct.unpack("<I", body[:4])[0]
        if rec_type == SHAPE_TYPE_NULL:
            null_geom_count += 1
            shp_parsed.append(
                {
                    "wkt": None,
                    "sha256": "",
                    "num_parts": 0,
                    "num_points": 0,
                    "bbox": None,
                    "issues": ["NULL_GEOMETRY"],
                }
            )
            continue
        if rec_type not in SUPPORTED_POLYGON_TYPES:
            raise IgnShapefileError(f"Tipo de registro geometrico no soportado: {rec_type}.")
        rxmin, rymin, rxmax, rymax, n_parts, n_pts = struct.unpack("<4dII", body[4:44])
        if n_parts == 0 or n_pts == 0:
            empty_geom_count += 1
            shp_parsed.append(
                {
                    "wkt": None,
                    "sha256": "",
                    "num_parts": n_parts,
                    "num_points": n_pts,
                    "bbox": None,
                    "issues": ["EMPTY_GEOMETRY"],
                }
            )
            continue
        parts = list(struct.unpack(f"<{n_parts}I", body[44 : 44 + 4 * n_parts]))
        pts_start = 44 + 4 * n_parts
        pts_raw = body[pts_start : pts_start + 16 * n_pts]
        geom_hash = hashlib.sha256(pts_raw).hexdigest()
        coords = list(struct.iter_unpack("<2d", pts_raw))
        rings: list[list[tuple[float, float]]] = []
        for idx, start_i in enumerate(parts):
            end_i = parts[idx + 1] if idx + 1 < n_parts else n_pts
            rings.append(coords[start_i:end_i])

        wkt, outers_n, holes_n, ring_issues = _rings_to_multipolygon_wkt(rings)
        if outers_n > 1:
            multi_outer_count += 1
        hole_count += holes_n
        for ri in ring_issues:
            if ri.startswith("UNCLOSED_RING"):
                unclosed_ring_count += 1
            elif ri.startswith("DEGENERATE_RING"):
                degenerate_ring_count += 1

        shp_parsed.append(
            {
                "wkt": wkt,
                "sha256": geom_hash,
                "num_parts": n_parts,
                "num_points": n_pts,
                "bbox": (rxmin, rymin, rxmax, rymax),
                "issues": ring_issues,
            }
        )

    if len(shp_parsed) != len(dbf_rows) or len(shp_parsed) != shx_count:
        raise IgnShapefileError(
            f"Desajuste de conteo de registros: shp={len(shp_parsed)}, "
            f"shx={shx_count}, dbf={len(dbf_rows)}."
        )

    # Identificar nombres de columnas tolerando variantes documentadas sin perder trazabilidad
    def _pick(row: dict[str, str], *keys: str) -> str:
        upper_map = {k.upper(): v for k, v in row.items()}
        for k in keys:
            if k.upper() in upper_map:
                return upper_map[k.upper()]
        return ""

    ubigeo_counts = Counter(_pick(r, "UBIGEO", "IDDIST") for r in dbf_rows)
    geom_hash_counts = Counter(g["sha256"] for g in shp_parsed if g["sha256"])

    features: list[IgnFeatureRecord] = []
    invalid_ubigeo_count = 0
    valid_features_count = 0

    for idx, (row, geom) in enumerate(zip(dbf_rows, shp_parsed)):
        raw_ubigeo = _pick(row, "UBIGEO", "IDDIST")
        rec_issues = list(geom["issues"])
        if not UBIGEO_6_RE.match(raw_ubigeo):
            invalid_ubigeo_count += 1
            rec_issues.append(f"INVALID_UBIGEO:{raw_ubigeo or '<EMPTY>'}")
        elif ubigeo_counts[raw_ubigeo] > 1:
            rec_issues.append(f"DUPLICATE_UBIGEO:{raw_ubigeo}")
        if geom["sha256"] and geom_hash_counts[geom["sha256"]] > 1:
            rec_issues.append("DUPLICATE_GEOMETRY")

        coddep = _pick(row, "CODDEP") or (raw_ubigeo[:2] if len(raw_ubigeo) >= 2 else "")
        codprov = _pick(row, "CODPROV") or (raw_ubigeo[2:4] if len(raw_ubigeo) >= 4 else "")
        coddist = _pick(row, "CODDIST") or (raw_ubigeo[4:6] if len(raw_ubigeo) == 6 else "")
        if UBIGEO_6_RE.match(raw_ubigeo) and f"{coddep}{codprov}{coddist}" != raw_ubigeo:
            rec_issues.append("UBIGEO_COMPONENT_MISMATCH")

        if not rec_issues and geom["wkt"] is not None:
            valid_features_count += 1

        features.append(
            IgnFeatureRecord(
                record_index=idx,
                ubigeo=raw_ubigeo,
                coddep=coddep,
                departamento=_pick(row, "DEPARTAMEN", "DEPARTAMENTO", "NOMBDEP"),
                codprov=codprov,
                provincia=_pick(row, "PROVINCIA", "NOMBPROV"),
                coddist=coddist,
                distrito=_pick(row, "DISTRITO", "NOMBDIST"),
                capital=_pick(row, "CAPITAL"),
                fuente_interna=_pick(row, "FUENTE"),
                wkt_multipolygon=geom["wkt"],
                geometry_sha256=geom["sha256"],
                num_parts=geom["num_parts"],
                num_points=geom["num_points"],
                bbox=geom["bbox"],
                structural_issues=tuple(rec_issues),
            )
        )

    dup_ubigeo_count = sum(1 for k, c in ubigeo_counts.items() if k and c > 1)
    dup_geom_count = sum(1 for c in geom_hash_counts.values() if c > 1)
    if dup_ubigeo_count:
        issues.append(f"DUPLICATE_UBIGEO_COUNT:{dup_ubigeo_count}")
    if dup_geom_count:
        issues.append(f"DUPLICATE_GEOMETRY_COUNT:{dup_geom_count}")

    summary = IgnZipAuditSummary(
        zip_path=str(zip_path),
        zip_sha256=zip_sha256,
        zip_size_bytes=zip_size_bytes,
        files_in_zip=names,
        encoding=encoding,
        prj_wkt=prj_wkt,
        detected_srid=detected_srid,
        dbf_date=dbf_date,
        dbf_fields=tuple(dbf_fields),
        total_dbf_records=len(dbf_rows),
        total_shx_records=shx_count,
        total_shp_records=len(shp_parsed),
        valid_features_count=valid_features_count,
        null_geometry_count=null_geom_count,
        empty_geometry_count=empty_geom_count,
        invalid_ubigeo_count=invalid_ubigeo_count,
        duplicate_ubigeo_count=dup_ubigeo_count,
        duplicate_geometry_count=dup_geom_count,
        unclosed_ring_count=unclosed_ring_count,
        degenerate_ring_count=degenerate_ring_count,
        multi_outer_count=multi_outer_count,
        hole_count=hole_count,
        bbox=(xmin, ymin, xmax, ymax),
        issues=tuple(issues),
    )
    return summary, features
