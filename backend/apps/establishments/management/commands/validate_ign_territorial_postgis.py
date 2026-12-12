"""Validacion exhaustiva en PostgreSQL + PostGIS reales de los 1,891 poligonos IGN (F4-03).

Reglas de gobernanza:
- Exige PostgreSQL + PostGIS reales (`ensure_real_postgis()`); nunca simula en SQLite.
- Verifica procedencia, licencia ODC-By 1.0, tamano exacto y SHA-256 antes de procesar.
- NO repara geometrias silenciosamente (`ST_MakeValid` prohibido).
- Evalua los 12 controles requeridos sobre el 100% de entidades y verifica
  explicitamente que el UBIGEO legado `160109` permanezca en `NO_COVERAGE`.
- No habilita catalogo publico ni publicacion ciudadana.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from apps.establishments.ign_shapefile import UBIGEO_6_RE, read_ign_shapefile_zip
from apps.establishments.models import AdministrativeArea
from apps.establishments.territorial import (
    IGN_DEFAULT_LICENSE,
    IGN_DEFAULT_SOURCE_NAME,
    IGN_DEFAULT_SOURCE_URL,
    IgnTerritorialImportService,
    ensure_real_postgis,
)
from apps.ingestion.connectors.http_client import PoliteHttpClient

IGN_PNDA_ZIP_URL = "https://www.datosabiertos.gob.pe/sites/default/files/DISTRITOS_LIMITES.zip"
IGN_EXPECTED_SHA256 = "6e305a08b5324f40095f9d77bcdcab3f313e890ca56dda1ff4813ad2564e1842"
IGN_EXPECTED_SIZE_BYTES = 18752137
IGN_EXPECTED_FEATURE_COUNT = 1891
LEGACY_NO_COVERAGE_UBIGEO = "160109"


def _compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class Command(BaseCommand):
    help = (
        "Ejecuta la validacion completa en PostgreSQL + PostGIS reales sobre los 1,891 "
        "poligonos de DISTRITOS_LIMITES.zip (ST_IsValid, ST_IsValidReason, duplicados, "
        "solapamientos areales 2D, bbox Peru, UBIGEO, importacion idempotente y 160109)."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--zip-path",
            default="",
            help="Ruta local al archivo DISTRITOS_LIMITES.zip (fuera de Git).",
        )
        parser.add_argument(
            "--download-pnda",
            action="store_true",
            help="Descarga DISTRITOS_LIMITES.zip en un directorio temporal via PoliteHttpClient.",
        )
        parser.add_argument(
            "--confirm-download",
            action="store_true",
            help="Confirmacion explicita requerida junto a --download-pnda.",
        )
        parser.add_argument(
            "--expected-sha256",
            default=IGN_EXPECTED_SHA256,
            help="SHA-256 esperado del archivo ZIP antes de procesar.",
        )
        parser.add_argument(
            "--expected-size",
            type=int,
            default=IGN_EXPECTED_SIZE_BYTES,
            help="Tamano exacto en bytes esperado del ZIP (0 para omitir comprobacion).",
        )
        parser.add_argument(
            "--license",
            dest="license_name",
            default=IGN_DEFAULT_LICENSE,
        )
        parser.add_argument(
            "--json-out",
            default="",
            help="Ruta opcional para guardar el informe JSON consolidado.",
        )
        parser.add_argument(
            "--per-entity-out",
            default="",
            help="Ruta opcional para guardar los resultados por entidad (JSONL, 1,891 lineas).",
        )
        parser.add_argument(
            "--export-anomalies-geojson",
            default="",
            help="Ruta opcional para exportar anomalias/solapamientos en GeoJSON para inspeccion QGIS.",
        )
        parser.add_argument(
            "--skip-import-check",
            action="store_true",
            help="Omite la prueba de importacion idempotente con IgnTerritorialImportService.",
        )

    def handle(self, *args, **options) -> None:
        if bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", True)):
            raise CommandError("Gobernanza violada: SANVIA_PUBLIC_CATALOG_ENABLED debe ser False.")

        expected_sha = (options["expected_sha256"] or "").strip().lower()
        expected_size = int(options["expected_size"] or 0)
        license_name = (options["license_name"] or "").strip()

        if license_name.upper() not in IgnTerritorialImportService.ALLOWED_LICENSES:
            raise CommandError(
                f"Licencia no autorizada: {license_name!r}. Solo se admite ODC-By 1.0 verificada."
            )

        with tempfile.TemporaryDirectory(prefix="sanvia_ign_postgis_") as tmp_dir:
            download_meta: dict[str, object] | None = None
            if options["download_pnda"]:
                if not options["confirm_download"]:
                    raise CommandError(
                        "Debe confirmar explicitamente con --confirm-download al usar --download-pnda."
                    )
                zip_path = Path(tmp_dir) / "DISTRITOS_LIMITES.zip"
                with PoliteHttpClient(
                    user_agent="SANVIA/0.1",
                    allowed_domains={"www.datosabiertos.gob.pe"},
                    require_https=True,
                    respect_robots_txt=True,
                    timeout_seconds=30.0,
                ) as client:
                    fetch = client.download_to_file(IGN_PNDA_ZIP_URL, zip_path)
                download_meta = {
                    "original_url": fetch.original_url,
                    "final_url": fetch.url,
                    "status_code": fetch.status_code,
                    "size_bytes": fetch.size_bytes,
                    "sha256": fetch.sha256,
                    "etag": fetch.etag,
                    "last_modified": fetch.last_modified,
                    "content_type": fetch.content_type,
                    "attempts": fetch.attempts,
                    "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
                }
            else:
                raw_zip = (options["zip_path"] or "").strip()
                if not raw_zip:
                    raise CommandError("Debe indicar --zip-path o --download-pnda --confirm-download.")
                zip_path = Path(raw_zip)
                if not zip_path.exists():
                    raise CommandError(f"Archivo ZIP no encontrado: {zip_path}")

            actual_size = zip_path.stat().st_size
            actual_sha = _compute_file_sha256(zip_path)
            if expected_size > 0 and actual_size != expected_size:
                raise CommandError(
                    f"Tamano del ZIP no coincide: esperado={expected_size}, real={actual_size}."
                )
            if expected_sha and actual_sha != expected_sha:
                raise CommandError(
                    f"SHA-256 del ZIP no coincide: esperado={expected_sha}, real={actual_sha}."
                )

            # Exigir PostgreSQL + PostGIS reales ANTES de cualquier operacion espacial
            postgis_version = ensure_real_postgis()

            summary, features = read_ign_shapefile_zip(zip_path)
            report = self._run_postgis_validation(
                zip_path=zip_path,
                actual_size=actual_size,
                actual_sha=actual_sha,
                license_name=license_name,
                postgis_version=postgis_version,
                download_meta=download_meta,
                summary=summary,
                features=features,
                skip_import_check=bool(options["skip_import_check"]),
                per_entity_out=(options["per_entity_out"] or "").strip(),
                anomalies_geojson_out=(options["export_anomalies_geojson"] or "").strip(),
            )

            json_out = (options["json_out"] or "").strip()
            if json_out:
                out_path = Path(json_out)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(
                    json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
                )

            self.stdout.write("=== IGN_1891_POSTGIS_SUMMARY_START ===")
            self.stdout.write(json.dumps(report, indent=2, ensure_ascii=False))
            self.stdout.write("=== IGN_1891_POSTGIS_SUMMARY_END ===")

    def _run_postgis_validation(
        self,
        *,
        zip_path: Path,
        actual_size: int,
        actual_sha: str,
        license_name: str,
        postgis_version: str,
        download_meta: dict[str, object] | None,
        summary,
        features,
        skip_import_check: bool,
        per_entity_out: str,
        anomalies_geojson_out: str,
    ) -> dict[str, object]:
        source_srid = int(summary.detected_srid)
        with connection.cursor() as cur:
            cur.execute("SELECT version();")
            pg_version = str(cur.fetchone()[0])

            cur.execute("DROP TABLE IF EXISTS ign_full_validation_raw;")
            cur.execute(
                """
                CREATE TEMP TABLE ign_full_validation_raw (
                    rec_idx INTEGER PRIMARY KEY,
                    ubigeo VARCHAR(16) NOT NULL,
                    coddep VARCHAR(8) NOT NULL,
                    departamento VARCHAR(120) NOT NULL,
                    codprov VARCHAR(8) NOT NULL,
                    provincia VARCHAR(120) NOT NULL,
                    coddist VARCHAR(8) NOT NULL,
                    distrito VARCHAR(120) NOT NULL,
                    fuente VARCHAR(80) NOT NULL,
                    geom geometry(MultiPolygon, 4326)
                );
                """
            )

            insert_sql = """
                INSERT INTO ign_full_validation_raw (
                    rec_idx, ubigeo, coddep, departamento, codprov, provincia,
                    coddist, distrito, fuente, geom
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    CASE
                        WHEN %s IS NULL OR %s = '' THEN NULL
                        WHEN %s = 4326 THEN ST_Multi(ST_GeomFromText(%s, 4326))
                        ELSE ST_Multi(ST_Transform(ST_GeomFromText(%s, %s), 4326))
                    END
                );
            """
            rows = [
                (
                    f.record_index,
                    f.ubigeo,
                    f.coddep,
                    f.departamento,
                    f.codprov,
                    f.provincia,
                    f.coddist,
                    f.distrito,
                    f.fuente_interna,
                    f.wkt_multipolygon,
                    f.wkt_multipolygon or "",
                    source_srid,
                    f.wkt_multipolygon,
                    f.wkt_multipolygon,
                    source_srid,
                )
                for f in features
            ]
            cur.executemany(insert_sql, rows)
            cur.execute(
                "CREATE INDEX idx_ign_raw_val_geom ON ign_full_validation_raw USING GIST (geom);"
            )
            cur.execute("ANALYZE ign_full_validation_raw;")

            # 1-6, 9, 10: Evaluacion completa por entidad sin ST_MakeValid
            cur.execute(
                """
                SELECT
                    rec_idx,
                    ubigeo,
                    coddep,
                    departamento,
                    codprov,
                    provincia,
                    coddist,
                    distrito,
                    geom IS NULL AS is_null,
                    CASE WHEN geom IS NOT NULL THEN ST_IsEmpty(geom) ELSE FALSE END AS is_empty,
                    CASE WHEN geom IS NOT NULL THEN ST_SRID(geom) ELSE NULL END AS srid,
                    CASE WHEN geom IS NOT NULL THEN ST_IsValid(geom) ELSE FALSE END AS is_valid,
                    CASE WHEN geom IS NOT NULL THEN ST_IsValidReason(geom) ELSE 'NULL_GEOMETRY' END AS valid_reason,
                    CASE
                        WHEN geom IS NOT NULL AND NOT ST_IsValid(geom) THEN
                            ST_AsText((ST_IsValidDetail(geom)).location)
                        ELSE NULL
                    END AS invalid_location_wkt,
                    CASE WHEN geom IS NOT NULL THEN ST_NumGeometries(geom) ELSE 0 END AS num_geoms,
                    CASE WHEN geom IS NOT NULL THEN ST_NPoints(geom) ELSE 0 END AS num_points,
                    CASE WHEN geom IS NOT NULL THEN ST_XMin(geom) ELSE NULL END AS xmin,
                    CASE WHEN geom IS NOT NULL THEN ST_YMin(geom) ELSE NULL END AS ymin,
                    CASE WHEN geom IS NOT NULL THEN ST_XMax(geom) ELSE NULL END AS xmax,
                    CASE WHEN geom IS NOT NULL THEN ST_YMax(geom) ELSE NULL END AS ymax,
                    CASE WHEN geom IS NOT NULL THEN encode(sha256(ST_AsBinary(geom)), 'hex') ELSE '' END AS wkb_sha256,
                    CASE WHEN geom IS NOT NULL THEN ROUND((ST_Area(geom::geography) / 1000000.0)::numeric, 4) ELSE NULL END AS area_km2
                FROM ign_full_validation_raw
                ORDER BY rec_idx ASC;
                """
            )
            entity_rows = cur.fetchall()

            per_entity_records: list[dict[str, object]] = []
            invalid_entities: list[dict[str, object]] = []
            out_of_bounds_entities: list[dict[str, object]] = []
            ubigeo_inconsistencies: list[dict[str, object]] = []
            null_count = 0
            empty_count = 0
            valid_count = 0
            srid_mismatch_count = 0
            leading_zero_count = 0
            total_points = 0
            wkb_hash_map: dict[str, list[str]] = {}
            ubigeos_seen: set[str] = set()
            dup_ubigeos: list[str] = []

            for r in entity_rows:
                (
                    rec_idx, ubigeo, coddep, dep, codprov, prov, coddist, dist,
                    is_null, is_empty, srid, is_valid, valid_reason, inv_loc_wkt,
                    num_geoms, num_points, xmin, ymin, xmax, ymax, wkb_sha, area_km2,
                ) = r
                total_points += int(num_points or 0)
                if ubigeo in ubigeos_seen:
                    dup_ubigeos.append(ubigeo)
                ubigeos_seen.add(ubigeo)
                if ubigeo.startswith("0"):
                    leading_zero_count += 1
                if not UBIGEO_6_RE.match(ubigeo) or f"{coddep}{codprov}{coddist}" != ubigeo:
                    ubigeo_inconsistencies.append(
                        {"rec_idx": rec_idx, "ubigeo": ubigeo, "parts": f"{coddep}+{codprov}+{coddist}"}
                    )
                if is_null:
                    null_count += 1
                if is_empty:
                    empty_count += 1
                if srid != 4326:
                    srid_mismatch_count += 1
                if wkb_sha:
                    wkb_hash_map.setdefault(wkb_sha, []).append(ubigeo)

                in_peru_bbox = (
                    xmin is not None
                    and -81.5 <= float(xmin) <= -68.5
                    and -81.5 <= float(xmax) <= -68.5
                    and -18.5 <= float(ymin) <= 0.1
                    and -18.5 <= float(ymax) <= 0.1
                )
                if not in_peru_bbox:
                    out_of_bounds_entities.append(
                        {"ubigeo": ubigeo, "distrito": dist, "bbox": [xmin, ymin, xmax, ymax]}
                    )

                rec_dict = {
                    "rec_idx": rec_idx,
                    "ubigeo": ubigeo,
                    "departamento": dep,
                    "provincia": prov,
                    "distrito": dist,
                    "srid": srid,
                    "is_null": bool(is_null),
                    "is_empty": bool(is_empty),
                    "is_valid": bool(is_valid),
                    "valid_reason": valid_reason,
                    "invalid_location_wkt": inv_loc_wkt,
                    "num_geoms": int(num_geoms),
                    "num_points": int(num_points),
                    "in_peru_bbox": in_peru_bbox,
                    "area_km2": float(area_km2) if area_km2 is not None else None,
                    "wkb_sha256": wkb_sha,
                }
                per_entity_records.append(rec_dict)
                if is_valid:
                    valid_count += 1
                else:
                    invalid_entities.append(rec_dict)

            duplicate_geometries = [
                {"wkb_sha256": h, "ubigeos": ubs}
                for h, ubs in wkb_hash_map.items()
                if len(ubs) > 1
            ]

            # 8. Superposiciones areales 2D sospechosas entre distritos distintos (solo sobre validas)
            # DE-9IM '2********' detecta exclusivamente interseccion interior-interior de dimension 2,
            # excluyendo fronteras compartidas 1D y vertices compartidos 0D.
            cur.execute(
                """
                SELECT
                    a.ubigeo AS ubigeo_a,
                    a.distrito AS distrito_a,
                    b.ubigeo AS ubigeo_b,
                    b.distrito AS distrito_b,
                    ROUND((ST_Area(ST_Intersection(a.geom, b.geom)::geography) / 1000000.0)::numeric, 6) AS overlap_km2
                FROM ign_full_validation_raw a
                JOIN ign_full_validation_raw b
                  ON a.ubigeo < b.ubigeo
                 AND a.geom && b.geom
                 AND ST_IsValid(a.geom)
                 AND ST_IsValid(b.geom)
                 AND ST_Relate(a.geom, b.geom, '2********')
                ORDER BY overlap_km2 DESC;
                """
            )
            overlap_rows = cur.fetchall()
            overlaps_all = [
                {
                    "ubigeo_a": r[0],
                    "distrito_a": r[1],
                    "ubigeo_b": r[2],
                    "distrito_b": r[3],
                    "overlap_km2": float(r[4]),
                }
                for r in overlap_rows
            ]
            overlaps_gt_100m2 = [o for o in overlaps_all if o["overlap_km2"] > 0.0001]

            # Exportar GeoJSON reproducible de anomalias para inspeccion visual QGIS
            if anomalies_geojson_out:
                anomaly_ubigeos = sorted(
                    {e["ubigeo"] for e in invalid_entities}
                    | {o["ubigeo_a"] for o in overlaps_gt_100m2}
                    | {o["ubigeo_b"] for o in overlaps_gt_100m2}
                )
                geojson_features = []
                if anomaly_ubigeos:
                    cur.execute(
                        """
                        SELECT
                            ubigeo, departamento, provincia, distrito,
                            ST_IsValid(geom), ST_IsValidReason(geom),
                            ST_AsGeoJSON(geom)
                        FROM ign_full_validation_raw
                        WHERE ubigeo = ANY(%s)
                        ORDER BY ubigeo ASC;
                        """,
                        [anomaly_ubigeos],
                    )
                    for row in cur.fetchall():
                        geojson_features.append(
                            {
                                "type": "Feature",
                                "properties": {
                                    "ubigeo": row[0],
                                    "departamento": row[1],
                                    "provincia": row[2],
                                    "distrito": row[3],
                                    "st_isvalid": bool(row[4]),
                                    "st_isvalidreason": row[5],
                                },
                                "geometry": json.loads(row[6]),
                            }
                        )
                gj_path = Path(anomalies_geojson_out)
                gj_path.parent.mkdir(parents=True, exist_ok=True)
                gj_path.write_text(
                    json.dumps(
                        {"type": "FeatureCollection", "features": geojson_features},
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )

        if per_entity_out:
            pe_path = Path(per_entity_out)
            pe_path.parent.mkdir(parents=True, exist_ok=True)
            with pe_path.open("w", encoding="utf-8") as fh:
                for rec in per_entity_records:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        # 11. Prueba de importacion real + idempotencia + integridad relacional DEP->PROV->DIST
        import_check: dict[str, object] = {"executed": False}
        if not skip_import_check:
            service = IgnTerritorialImportService()
            rep1 = service.import_from_zip(
                zip_path,
                source_name=IGN_DEFAULT_SOURCE_NAME,
                source_url=IGN_DEFAULT_SOURCE_URL,
                license_name=license_name,
                version_date=date(2025, 6, 24),
                actor_id="ci:validate-ign-1891-postgis",
                dry_run=False,
            )
            rep2 = service.import_from_zip(
                zip_path,
                source_name=IGN_DEFAULT_SOURCE_NAME,
                source_url=IGN_DEFAULT_SOURCE_URL,
                license_name=license_name,
                version_date=date(2025, 6, 24),
                actor_id="ci:validate-ign-1891-postgis",
                dry_run=False,
            )
            dep_count = AdministrativeArea.objects.filter(level=AdministrativeArea.Level.DEP).count()
            prov_count = AdministrativeArea.objects.filter(level=AdministrativeArea.Level.PROV).count()
            dist_count = AdministrativeArea.objects.filter(level=AdministrativeArea.Level.DIST).count()
            orphan_provs = AdministrativeArea.objects.filter(
                level=AdministrativeArea.Level.PROV, parent__isnull=True
            ).count()
            orphan_dists = AdministrativeArea.objects.filter(
                level=AdministrativeArea.Level.DIST, parent__isnull=True
            ).count()
            legacy_160109_in_db = AdministrativeArea.objects.filter(
                ubigeo_code=LEGACY_NO_COVERAGE_UBIGEO
            ).exists()
            import_check = {
                "executed": True,
                "first_run": {
                    "total_features": rep1.total_features,
                    "created_count": rep1.created_count,
                    "updated_count": rep1.updated_count,
                    "unchanged_count": rep1.unchanged_count,
                    "rejected_count": rep1.rejected_count,
                    "rejected_sample": [
                        asdict(o) for o in rep1.outcomes if o.status == "REJECTED"
                    ][:20],
                },
                "second_run_idempotency": {
                    "created_count": rep2.created_count,
                    "updated_count": rep2.updated_count,
                    "unchanged_count": rep2.unchanged_count,
                    "rejected_count": rep2.rejected_count,
                    "idempotent_ok": (
                        rep2.created_count == 0
                        and rep2.updated_count == 0
                        and rep2.unchanged_count == rep1.created_count
                    ),
                },
                "administrative_hierarchy": {
                    "dep_count": dep_count,
                    "prov_count": prov_count,
                    "dist_count": dist_count,
                    "orphan_provs": orphan_provs,
                    "orphan_dists": orphan_dists,
                    "legacy_160109_in_db": legacy_160109_in_db,
                },
            }

        return {
            "validator": "validate_ign_territorial_postgis",
            "validated_at_utc": datetime.now(timezone.utc).isoformat(),
            "environment": {
                "postgresql_version": pg_version,
                "postgis_version": postgis_version,
                "public_catalog_enabled": bool(
                    getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", True)
                ),
            },
            "provenance": {
                "source_name": IGN_DEFAULT_SOURCE_NAME,
                "source_url": IGN_DEFAULT_SOURCE_URL,
                "license": license_name,
                "zip_size_bytes": actual_size,
                "zip_sha256": actual_sha,
                "detected_srid": source_srid,
                "target_srid": 4326,
                "dbf_date": summary.dbf_date,
                "encoding": summary.encoding,
                "download": download_meta,
            },
            "counts": {
                "expected_entities": IGN_EXPECTED_FEATURE_COUNT,
                "loaded_in_postgis": len(entity_rows),
                "st_isvalid_true": valid_count,
                "st_isvalid_false": len(invalid_entities),
                "null_geometries": null_count,
                "empty_geometries": empty_count,
                "srid_mismatch": srid_mismatch_count,
                "out_of_peru_bbox": len(out_of_bounds_entities),
                "duplicate_geometries": len(duplicate_geometries),
                "duplicate_ubigeos": len(dup_ubigeos),
                "ubigeo_inconsistencies": len(ubigeo_inconsistencies),
                "leading_zero_ubigeos": leading_zero_count,
                "total_vertices": total_points,
                "overlap_2d_pairs_total": len(overlaps_all),
                "overlap_2d_pairs_gt_100m2": len(overlaps_gt_100m2),
                "legacy_160109_in_ign_dataset": LEGACY_NO_COVERAGE_UBIGEO in ubigeos_seen,
            },
            "silent_make_valid_used": False,
            "invalid_entities": invalid_entities,
            "out_of_bounds_entities": out_of_bounds_entities,
            "duplicate_geometries": duplicate_geometries,
            "ubigeo_inconsistencies": ubigeo_inconsistencies,
            "overlaps_2d_gt_100m2": overlaps_gt_100m2[:50],
            "overlaps_2d_all_count": len(overlaps_all),
            "import_and_idempotency_check": import_check,
        }
