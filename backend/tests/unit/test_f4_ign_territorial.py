"""Pruebas unitarias y de gobernanza para la auditoria e integracion IGN (F4-03).

Utiliza exclusivamente Shapefiles ZIP 100% sinteticos creados en memoria/tmp_path
(nunca incluye DISTRITOS_LIMITES.zip en Git ni depende de red externa).
"""

from __future__ import annotations

import io
import json
import struct
import zipfile
from datetime import date
from pathlib import Path

import pytest
from django.core.management import call_command

from apps.establishments.ign_shapefile import (
    IgnShapefileError,
    UnsupportedCrsError,
    detect_srid_from_prj,
    read_ign_shapefile_zip,
)
from apps.establishments.models import AdministrativeArea, GeographicLocation
from apps.establishments.territorial import (
    IGN_ATTRIBUTION_TEXT,
    IGN_DEFAULT_LICENSE,
    IgnTerritorialImportService,
    PostgisRequiredError,
    PostgisSpatialCorroborationService,
)

WGS84_PRJ = (
    'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",'
    'SPHEROID["WGS_1984",6378137.0,298.257223563]],'
    'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]'
)
UTM18S_PRJ = (
    'PROJCS["WGS_1984_UTM_Zone_18S",GEOGCS["GCS_WGS_1984",'
    'DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137.0,298.257223563]],'
    'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],'
    'PROJECTION["Transverse_Mercator"],PARAMETER["Central_Meridian",-75.0]]'
)


def _build_synthetic_shapefile_zip(
    zip_path: Path,
    features: list[dict],
    *,
    prj_wkt: str = WGS84_PRJ,
    encoding: str = "UTF-8",
) -> Path:
    """Construye un Shapefile ZIP ESRI valido 100% sintetico usando solo stdlib."""
    # 1. Construir .shp y .shx
    shp_records: list[bytes] = []
    shx_entries: list[tuple[int, int]] = []
    all_xs: list[float] = []
    all_ys: list[float] = []
    word_offset = 50  # 100 bytes header = 50 16-bit words

    for rec_idx, feat in enumerate(features, start=1):
        rings = feat.get("rings")
        if rings is None:
            body = struct.pack("<I", 0)  # Null shape
        elif len(rings) == 0:
            body = struct.pack("<I4dII", 5, 0.0, 0.0, 0.0, 0.0, 0, 0)
        else:
            parts: list[int] = []
            pts: list[tuple[float, float]] = []
            for ring in rings:
                parts.append(len(pts))
                pts.extend(ring)
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            all_xs.extend(xs)
            all_ys.extend(ys)
            body = (
                struct.pack("<I4dII", 5, min(xs), min(ys), max(xs), max(ys), len(parts), len(pts))
                + struct.pack(f"<{len(parts)}I", *parts)
                + b"".join(struct.pack("<2d", x, y) for x, y in pts)
            )
        content_words = len(body) // 2
        shp_records.append(struct.pack(">II", rec_idx, content_words) + body)
        shx_entries.append((word_offset, content_words))
        word_offset += 4 + content_words

    bbox = (
        (min(all_xs), min(all_ys), max(all_xs), max(all_ys))
        if all_xs
        else (0.0, 0.0, 0.0, 0.0)
    )
    shp_total_words = word_offset
    shp_header = struct.pack(
        ">IIIIIII", 9994, 0, 0, 0, 0, 0, shp_total_words
    ) + struct.pack("<II8d", 1000, 5, bbox[0], bbox[1], bbox[2], bbox[3], 0.0, 0.0, 0.0, 0.0)
    shp_bytes = shp_header + b"".join(shp_records)

    shx_total_words = 50 + 4 * len(shx_entries)
    shx_header = struct.pack(
        ">IIIIIII", 9994, 0, 0, 0, 0, 0, shx_total_words
    ) + struct.pack("<II8d", 1000, 5, bbox[0], bbox[1], bbox[2], bbox[3], 0.0, 0.0, 0.0, 0.0)
    shx_bytes = shx_header + b"".join(struct.pack(">II", off, ln) for off, ln in shx_entries)

    # 2. Construir .dbf
    field_defs = [
        ("UBIGEO", "C", 6, 0),
        ("CODDEP", "C", 2, 0),
        ("DEPARTAMEN", "C", 30, 0),
        ("CODPROV", "C", 2, 0),
        ("PROVINCIA", "C", 30, 0),
        ("CODDIST", "C", 2, 0),
        ("DISTRITO", "C", 30, 0),
        ("FUENTE", "C", 16, 0),
    ]
    header_len = 32 + 32 * len(field_defs) + 1
    rec_len = 1 + sum(f[2] for f in field_defs)
    dbf_header = struct.pack("<BBBBIHH20x", 0x03, 124, 3, 14, len(features), header_len, rec_len)
    dbf_fields = b"".join(
        struct.pack("<11sc4xBB14x", name.encode("ascii").ljust(11, b"\x00"), ftype.encode("ascii"), flen, fdec)
        for name, ftype, flen, fdec in field_defs
    ) + b"\x0d"
    dbf_body = bytearray()
    for feat in features:
        dbf_body.append(0x20)
        for name, _ftype, flen, _fdec in field_defs:
            val = str(feat.get(name, "")).encode(encoding)[:flen].ljust(flen, b" ")
            dbf_body.extend(val)
    dbf_bytes = dbf_header + dbf_fields + bytes(dbf_body) + b"\x1a"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("DISTRITOS.shp", shp_bytes)
        zf.writestr("DISTRITOS.shx", shx_bytes)
        zf.writestr("DISTRITOS.dbf", dbf_bytes)
        zf.writestr("DISTRITOS.prj", prj_wkt)
        zf.writestr("DISTRITOS.CPG", encoding)
    return zip_path


@pytest.mark.unit
def test_detect_srid_from_prj_handles_wgs84_utm_and_rejects_unknown():
    assert detect_srid_from_prj(WGS84_PRJ) == 4326
    assert detect_srid_from_prj(UTM18S_PRJ) == 32718
    assert detect_srid_from_prj('PROJCS["Custom",AUTHORITY["EPSG","32717"]]') == 32717
    with pytest.raises(UnsupportedCrsError):
        detect_srid_from_prj("")
    with pytest.raises(UnsupportedCrsError):
        detect_srid_from_prj('LOCAL_CS["Unknown_Unprojected"]')


@pytest.mark.unit
def test_read_ign_shapefile_zip_preserves_leading_zeros_multipolygon_holes_and_flags_anomalies(
    tmp_path: Path,
):
    # Outer ring horario (ESRI spec: area < 0) + hueco antihorario (area > 0) + segunda isla horaria
    outer_a = [(-77.10, -12.10), (-77.10, -12.00), (-77.00, -12.00), (-77.00, -12.10), (-77.10, -12.10)]
    hole_a = [(-77.06, -12.06), (-77.04, -12.06), (-77.04, -12.04), (-77.06, -12.04), (-77.06, -12.06)]
    island_a = [(-77.20, -12.20), (-77.20, -12.15), (-77.15, -12.15), (-77.15, -12.20), (-77.20, -12.20)]

    outer_b = [(-76.90, -12.10), (-76.90, -12.00), (-76.80, -12.00), (-76.80, -12.10), (-76.90, -12.10)]

    zip_file = _build_synthetic_shapefile_zip(
        tmp_path / "synthetic_ign.zip",
        [
            {
                "UBIGEO": "010101",
                "CODDEP": "01",
                "DEPARTAMEN": "AMAZONAS",
                "CODPROV": "01",
                "PROVINCIA": "CHACHAPOYAS",
                "CODDIST": "01",
                "DISTRITO": "CHACHAPOYAS",
                "FUENTE": "INEI",
                "rings": [outer_a, hole_a, island_a],
            },
            {
                "UBIGEO": "150101",
                "CODDEP": "15",
                "DEPARTAMEN": "LIMA",
                "CODPROV": "01",
                "PROVINCIA": "LIMA",
                "CODDIST": "01",
                "DISTRITO": "LIMA",
                "FUENTE": "INEI",
                "rings": [outer_b],
            },
            # UBIGEO invalido (5 digitos)
            {
                "UBIGEO": "15011",
                "CODDEP": "15",
                "DEPARTAMEN": "LIMA",
                "CODPROV": "01",
                "PROVINCIA": "LIMA",
                "CODDIST": "1",
                "DISTRITO": "INVALIDO",
                "FUENTE": "INEI",
                "rings": [outer_b],
            },
            # Geometria nula
            {
                "UBIGEO": "030220",
                "CODDEP": "03",
                "DEPARTAMEN": "APURIMAC",
                "CODPROV": "02",
                "PROVINCIA": "ANDAHUAYLAS",
                "CODDIST": "20",
                "DISTRITO": "NULO",
                "FUENTE": "INEI",
                "rings": None,
            },
        ],
    )

    summary, features = read_ign_shapefile_zip(zip_file)
    assert summary.detected_srid == 4326
    assert len(summary.zip_sha256) == 64
    assert summary.total_dbf_records == 4
    assert summary.total_shp_records == 4
    assert summary.total_shx_records == 4
    assert summary.null_geometry_count == 1
    assert summary.invalid_ubigeo_count == 1
    assert summary.duplicate_geometry_count == 1
    assert summary.multi_outer_count == 1
    assert summary.hole_count == 1
    assert features[0].ubigeo == "010101"  # Cero inicial preservado como texto
    assert features[0].wkt_multipolygon is not None
    assert features[0].wkt_multipolygon.startswith("MULTIPOLYGON(")
    assert any("INVALID_UBIGEO" in i for i in features[2].structural_issues)
    assert "NULL_GEOMETRY" in features[3].structural_issues

    # Validar comando CLI --audit-only sin tocar BD
    out = io.StringIO()
    call_command("import_ign_territorial_limits", zip_path=str(zip_file), audit_only=True, stdout=out)
    parsed = json.loads(out.getvalue())
    assert parsed["detected_srid"] == 4326
    assert parsed["zip_sha256"] == summary.zip_sha256
    assert "ODC-By 1.0" in IGN_ATTRIBUTION_TEXT
    assert IGN_DEFAULT_LICENSE == "ODC-By 1.0"


@pytest.mark.unit
def test_read_ign_shapefile_zip_rejects_missing_prj(tmp_path: Path):
    bad_zip = tmp_path / "missing_prj.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("DISTRITOS.shp", b"")
        zf.writestr("DISTRITOS.shx", b"")
        zf.writestr("DISTRITOS.dbf", b"")
    with pytest.raises(IgnShapefileError, match=r"\.prj"):
        read_ign_shapefile_zip(bad_zip)


@pytest.mark.models
@pytest.mark.django_db
def test_territorial_services_refuse_sqlite_and_never_simulate_postgis():
    """ADR-03 / F4-03: operaciones espaciales deben fallar explicitamente en SQLite."""
    importer = IgnTerritorialImportService()
    with pytest.raises(PostgisRequiredError):
        importer.import_features(
            [],
            source_srid=4326,
            artifact_sha256="a" * 64,
            version_date=date(2025, 6, 24),
        )

    corroborator = PostgisSpatialCorroborationService()
    with pytest.raises(PostgisRequiredError):
        corroborator.corroborate_location(GeographicLocation())

    assert AdministrativeArea.objects.count() == 0


@pytest.mark.unit
def test_migration_0004_is_strictly_additive_and_depends_on_0003():
    """Verifica estructuralmente que la migracion 0004 es aditiva y reversible."""
    import importlib

    from django.db import migrations

    mod = importlib.import_module(
        "apps.establishments.migrations.0004_territorial_provenance_and_corroboration"
    )
    mig_cls = mod.Migration
    assert ("establishments", "0003_geographic_hardening_constraints_and_indexes") in mig_cls.dependencies
    assert ("ingestion", "0002_evidence_factual_metadata_json") in mig_cls.dependencies

    add_fields = [op for op in mig_cls.operations if isinstance(op, migrations.AddField)]
    add_indexes = [op for op in mig_cls.operations if isinstance(op, migrations.AddIndex)]
    assert len(add_fields) == 11
    assert len(add_indexes) == 2
    assert len(mig_cls.operations) == len(add_fields) + len(add_indexes)


@pytest.mark.models
@pytest.mark.django_db
def test_validate_ign_territorial_postgis_rejects_sha256_mismatch_and_sqlite(tmp_path: Path):
    """El validador de los 1,891 poligonos exige SHA-256 valido y PostGIS real (nunca SQLite)."""
    import hashlib

    from django.core.management.base import CommandError

    zip_file = _build_synthetic_shapefile_zip(
        tmp_path / "synthetic_val.zip",
        [
            {
                "ubigeo": "010101",
                "coddep": "01",
                "dep": "AMAZONAS",
                "codprov": "01",
                "prov": "CHACHAPOYAS",
                "coddist": "01",
                "dist": "CHACHAPOYAS",
                "rings": [
                    [
                        (-77.90, -6.30),
                        (-77.80, -6.30),
                        (-77.80, -6.20),
                        (-77.90, -6.20),
                        (-77.90, -6.30),
                    ]
                ],
            }
        ],
    )
    with pytest.raises(CommandError, match="SHA-256"):
        call_command(
            "validate_ign_territorial_postgis",
            zip_path=str(zip_file),
            expected_sha256="0" * 64,
            expected_size=0,
        )

    actual_sha = hashlib.sha256(zip_file.read_bytes()).hexdigest()
    with pytest.raises(PostgisRequiredError):
        call_command(
            "validate_ign_territorial_postgis",
            zip_path=str(zip_file),
            expected_sha256=actual_sha,
            expected_size=zip_file.stat().st_size,
        )
