"""Importacion territorial reproducible IGN y corroboracion espacial PostGIS (F4-03).

Cumple ADR-03, ADR-04, ADR-06, ADR-11 y reglas de F4-03:
- Requiere PostgreSQL + PostGIS reales (`connection.vendor == 'postgresql'`).
  NUNCA simula operaciones espaciales (`ST_Contains`, `ST_Covers`, `ST_IsValid`,
  `ST_Transform`) sobre SQLite.
- Reutiliza las 17 entidades aprobadas (`AdministrativeArea`, `Address`,
  `GeographicLocation`, `ValidationIssue`, `AuditEvent`).
- Importacion idempotente por `ubigeo_code` + `geometry_sha256`: no duplica
  poligonos ni sobrescribe datos sin emitir `AuditEvent`.
- Sin reparaciones silenciosas (`ST_MakeValid` desactivado por defecto; toda
  geometria invalida se rechaza explicitamente registrando `ST_IsValidReason`).
- Semantica explicita en corroboracion espacial:
  - `ST_Contains(poly, pt)` = interior estricto (`MATCH`).
  - `ST_Covers(poly, pt) AND NOT ST_Contains(poly, pt)` = borde exacto (`BOUNDARY_MATCH`).
  - Punto fuera del distrito declarado pero dentro de otro distrito IGN (`MISMATCH_OTHER_DISTRICT`).
  - Punto fuera de todos los poligonos IGN (`MISMATCH_OUTSIDE_ALL`).
  - UBIGEO declarado sin poligono IGN (`NO_COVERAGE`, conserva `DECLARADA_EN_PERU`).
- Nunca publica automaticamente, nunca modifica `Establishment.editorial_status`
  ni `is_publicly_visible`, nunca habilita `is_mappable=True` automaticamente,
  nunca altera `raw_norte_lat`/`raw_este_lon` y nunca usa centroides distritales.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Iterable

from django.db import connection, transaction
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.establishments.ign_shapefile import (
    UBIGEO_6_RE,
    IgnFeatureRecord,
    IgnZipAuditSummary,
    read_ign_shapefile_zip,
)
from apps.establishments.models import (
    PERU_LAT_MAX,
    PERU_LAT_MIN,
    PERU_LON_MAX,
    PERU_LON_MIN,
    Address,
    AdministrativeArea,
    GeographicLocation,
)
from apps.validation.models import ValidationIssue

IGN_DEFAULT_SOURCE_NAME = "IGN_PNDA_DISTRITOS_LIMITES"
IGN_DEFAULT_LICENSE = "ODC-By 1.0"
IGN_DEFAULT_SOURCE_URL = (
    "https://www.datosabiertos.gob.pe/dataset/limites-departamentales"
)
IGN_DATASET_ID = "6c5c52fd-047d-4ba7-9ac7-3865860118c2"
IGN_RESOURCE_ID = "a43e17c8-fa37-463d-aa7e-2ce2a272491b"
IGN_ATTRIBUTION_TEXT = (
    "Limites distritales referenciales (escala 1:100 000): Instituto Geografico Nacional (IGN) "
    "/ Plataforma Nacional de Datos Abiertos (PNDA), fuente interna INEI, bajo licencia "
    "Open Data Commons Attribution License (ODC-By 1.0)."
)


class TerritorialServiceError(ValueError):
    """Error base del modulo de integracion territorial y corroboracion espacial."""


class PostgisRequiredError(TerritorialServiceError):
    """Lanzado cuando se invocan operaciones espaciales fuera de PostgreSQL + PostGIS."""


class InvalidLicenseError(TerritorialServiceError):
    """Lanzado si se intenta importar un recurso sin licencia ODC-By 1.0 verificada."""


@dataclass(frozen=True)
class TerritorialImportFeatureOutcome:
    ubigeo: str
    status: str  # CREATED | UPDATED | UNCHANGED | REJECTED
    reason: str = ""
    srid_in: int | None = None
    srid_out: int | None = None
    geometry_is_valid: bool | None = None


@dataclass(frozen=True)
class TerritorialImportReport:
    source_name: str
    source_url: str
    license_name: str
    version_date: str
    artifact_sha256: str
    detected_srid: int
    total_features: int
    created_count: int
    updated_count: int
    unchanged_count: int
    rejected_count: int
    addresses_linked: int
    dry_run: bool
    outcomes: tuple[TerritorialImportFeatureOutcome, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SpatialCorroborationOutcome:
    location_id: int
    cod_ipress: str
    declared_ubigeo: str
    matched_ubigeo: str
    result: str
    method: str
    polygon_source: str
    polygon_version: str
    previous_confidence_state: str
    new_confidence_state: str
    issue_created: bool
    reason: str = ""


def ensure_real_postgis() -> str:
    """Confirma que la conexion activa es PostgreSQL con extension PostGIS operativa."""
    if connection.vendor != "postgresql":
        raise PostgisRequiredError(
            f"Operacion espacial requiere PostgreSQL + PostGIS reales "
            f"(conexion activa: {connection.vendor!r}). No se simula en SQLite."
        )
    with connection.cursor() as cur:
        cur.execute("SELECT PostGIS_Version();")
        row = cur.fetchone()
    if not row or not row[0]:
        raise PostgisRequiredError("Extension PostGIS no disponible en la base PostgreSQL activa.")
    return str(row[0])


class IgnTerritorialImportService:
    """Importador reproducible e idempotente de limites distritales IGN hacia PostGIS."""

    ALLOWED_LICENSES = frozenset({"ODC-BY 1.0", "ODC-BY", "OPEN DATA COMMONS ATTRIBUTION LICENSE (ODC-BY 1.0)"})

    def import_from_zip(
        self,
        zip_path: Path,
        *,
        source_name: str = IGN_DEFAULT_SOURCE_NAME,
        source_url: str = IGN_DEFAULT_SOURCE_URL,
        license_name: str = IGN_DEFAULT_LICENSE,
        version_date: date | None = None,
        actor_id: str = "system:ign-import",
        dry_run: bool = False,
        link_addresses: bool = True,
    ) -> TerritorialImportReport:
        summary, features = read_ign_shapefile_zip(zip_path)
        resolved_date = version_date or date.fromisoformat(summary.dbf_date)
        return self.import_features(
            features,
            source_srid=summary.detected_srid,
            artifact_sha256=summary.zip_sha256,
            source_name=source_name,
            source_url=source_url,
            license_name=license_name,
            version_date=resolved_date,
            actor_id=actor_id,
            dry_run=dry_run,
            link_addresses=link_addresses,
        )

    def import_features(
        self,
        features: Iterable[IgnFeatureRecord],
        *,
        source_srid: int,
        artifact_sha256: str,
        source_name: str = IGN_DEFAULT_SOURCE_NAME,
        source_url: str = IGN_DEFAULT_SOURCE_URL,
        license_name: str = IGN_DEFAULT_LICENSE,
        version_date: date,
        actor_id: str = "system:ign-import",
        dry_run: bool = False,
        link_addresses: bool = True,
    ) -> TerritorialImportReport:
        ensure_real_postgis()

        if (license_name or "").strip().upper() not in self.ALLOWED_LICENSES:
            raise InvalidLicenseError(
                f"Licencia no autorizada para importacion territorial: {license_name!r}. "
                "Solo se admite ODC-By 1.0 verificada."
            )
        if not artifact_sha256 or len(artifact_sha256.strip()) != 64:
            raise TerritorialServiceError("Se requiere artifact_sha256 SHA-256 de 64 caracteres hex.")
        if source_srid <= 0:
            raise TerritorialServiceError(f"SRID de origen invalido: {source_srid}.")

        feature_list = list(features)
        seen_ubigeos: set[str] = set()
        seen_geom_hashes: set[str] = set()

        created_count = 0
        updated_count = 0
        unchanged_count = 0
        rejected_count = 0
        addresses_linked = 0
        outcomes: list[TerritorialImportFeatureOutcome] = []

        with transaction.atomic():
            for feat in feature_list:
                # 1. Validaciones estructurales previas
                if not UBIGEO_6_RE.match(feat.ubigeo or ""):
                    rejected_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo or "",
                            status="REJECTED",
                            reason=f"UBIGEO invalido (debe tener exactamente 6 digitos): {feat.ubigeo!r}",
                            srid_in=source_srid,
                        )
                    )
                    continue

                if feat.ubigeo in seen_ubigeos:
                    rejected_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status="REJECTED",
                            reason="UBIGEO duplicado dentro del lote de importacion.",
                            srid_in=source_srid,
                        )
                    )
                    continue
                seen_ubigeos.add(feat.ubigeo)

                if not feat.wkt_multipolygon:
                    rejected_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status="REJECTED",
                            reason="Geometria nula o vacia.",
                            srid_in=source_srid,
                        )
                    )
                    continue

                if feat.geometry_sha256 and feat.geometry_sha256 in seen_geom_hashes:
                    rejected_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status="REJECTED",
                            reason="Geometria duplicada exacta detectada dentro del lote.",
                            srid_in=source_srid,
                        )
                    )
                    continue
                if feat.geometry_sha256:
                    seen_geom_hashes.add(feat.geometry_sha256)

                # 2. Validar geometria y transformacion CRS en PostGIS real (SIN ST_MakeValid silencioso)
                geom_eval = self._evaluate_geometry_in_postgis(
                    feat.wkt_multipolygon, source_srid=source_srid
                )
                if not geom_eval["valid"]:
                    rejected_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status="REJECTED",
                            reason=geom_eval["reason"],
                            srid_in=source_srid,
                            srid_out=geom_eval["srid"],
                            geometry_is_valid=False,
                        )
                    )
                    continue

                # 3. Verificar idempotencia frente al registro existente
                existing = AdministrativeArea.objects.filter(ubigeo_code=feat.ubigeo).first()
                geom_hash = feat.geometry_sha256 or geom_eval["wkb_sha256"]
                has_geom_in_db = False
                if existing is not None:
                    with connection.cursor() as cur:
                        cur.execute(
                            "SELECT geom_multipolygon IS NOT NULL FROM establishments_administrativearea WHERE id = %s",
                            [existing.pk],
                        )
                        has_geom_in_db = bool(cur.fetchone()[0])

                if (
                    existing is not None
                    and has_geom_in_db
                    and existing.geometry_sha256 == geom_hash
                    and existing.geometry_source == source_name
                    and existing.geometry_version_date == version_date
                    and existing.geometry_srid == 4326
                    and existing.geometry_is_valid is True
                ):
                    unchanged_count += 1
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status="UNCHANGED",
                            srid_in=source_srid,
                            srid_out=4326,
                            geometry_is_valid=True,
                        )
                    )
                    continue

                if dry_run:
                    if existing is None:
                        created_count += 1
                        st = "CREATED"
                    else:
                        updated_count += 1
                        st = "UPDATED"
                    outcomes.append(
                        TerritorialImportFeatureOutcome(
                            ubigeo=feat.ubigeo,
                            status=st,
                            srid_in=source_srid,
                            srid_out=4326,
                            geometry_is_valid=True,
                        )
                    )
                    continue

                # 4. Asegurar jerarquia DEP (2) -> PROV (4) -> DIST (6)
                dep_code = feat.ubigeo[:2]
                prov_code = feat.ubigeo[:4]
                dep_area, _ = AdministrativeArea.objects.get_or_create(
                    ubigeo_code=dep_code,
                    defaults={
                        "level": AdministrativeArea.Level.DEP,
                        "name": feat.departamento or f"DEPARTAMENTO {dep_code}",
                    },
                )
                prov_area, _ = AdministrativeArea.objects.get_or_create(
                    ubigeo_code=prov_code,
                    defaults={
                        "level": AdministrativeArea.Level.PROV,
                        "name": feat.provincia or f"PROVINCIA {prov_code}",
                        "parent": dep_area,
                    },
                )

                before_state = None
                if existing is None:
                    area = AdministrativeArea.objects.create(
                        ubigeo_code=feat.ubigeo,
                        level=AdministrativeArea.Level.DIST,
                        name=feat.distrito or f"DISTRITO {feat.ubigeo}",
                        parent=prov_area,
                        geometry_source=source_name,
                        geometry_version_date=version_date,
                        geometry_sha256=geom_hash,
                        geometry_license=license_name,
                        geometry_source_url=source_url,
                        geometry_srid=4326,
                        geometry_is_valid=True,
                    )
                    created_count += 1
                    status_label = "CREATED"
                else:
                    before_state = {
                        "name": existing.name,
                        "geometry_source": existing.geometry_source,
                        "geometry_version_date": (
                            existing.geometry_version_date.isoformat()
                            if existing.geometry_version_date
                            else None
                        ),
                        "geometry_sha256": existing.geometry_sha256,
                        "geometry_srid": existing.geometry_srid,
                    }
                    existing.name = feat.distrito or existing.name
                    existing.parent = prov_area
                    existing.geometry_source = source_name
                    existing.geometry_version_date = version_date
                    existing.geometry_sha256 = geom_hash
                    existing.geometry_license = license_name
                    existing.geometry_source_url = source_url
                    existing.geometry_srid = 4326
                    existing.geometry_is_valid = True
                    existing.save()
                    area = existing
                    updated_count += 1
                    status_label = "UPDATED"

                # 5. Persistir MultiPolygon transformado a EPSG:4326 en columna PostGIS
                self._persist_multipolygon(area.pk, feat.wkt_multipolygon, source_srid=source_srid)

                if before_state is not None:
                    AuditEvent.objects.create(
                        actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                        actor_id=actor_id,
                        entity_type="AdministrativeArea",
                        entity_id=area.ubigeo_code,
                        event_type="TERRITORIAL_POLYGON_UPDATED",
                        diff_before_json=before_state,
                        diff_after_json={
                            "name": area.name,
                            "geometry_source": source_name,
                            "geometry_version_date": version_date.isoformat(),
                            "geometry_sha256": geom_hash,
                            "geometry_srid": 4326,
                        },
                    )

                outcomes.append(
                    TerritorialImportFeatureOutcome(
                        ubigeo=feat.ubigeo,
                        status=status_label,
                        srid_in=source_srid,
                        srid_out=4326,
                        geometry_is_valid=True,
                    )
                )

            if not dry_run and link_addresses:
                valid_areas = {
                    a.ubigeo_code: a.pk
                    for a in AdministrativeArea.objects.filter(
                        level=AdministrativeArea.Level.DIST,
                        geometry_is_valid=True,
                    )
                }
                for addr in Address.objects.filter(administrative_area__isnull=True).exclude(
                    ubigeo_raw=""
                ):
                    code = addr.ubigeo_raw.strip().zfill(6) if addr.ubigeo_raw.strip().isdigit() else ""
                    if code in valid_areas:
                        addr.administrative_area_id = valid_areas[code]
                        addr.save(update_fields=["administrative_area"])
                        addresses_linked += 1

            if not dry_run:
                AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                    actor_id=actor_id,
                    entity_type="AdministrativeArea",
                    entity_id=f"BATCH:{source_name}:{version_date.isoformat()}",
                    event_type="TERRITORIAL_IMPORT",
                    diff_after_json={
                        "source_name": source_name,
                        "source_url": source_url,
                        "license_name": license_name,
                        "version_date": version_date.isoformat(),
                        "artifact_sha256": artifact_sha256,
                        "source_srid": source_srid,
                        "target_srid": 4326,
                        "created_count": created_count,
                        "updated_count": updated_count,
                        "unchanged_count": unchanged_count,
                        "rejected_count": rejected_count,
                        "addresses_linked": addresses_linked,
                    },
                )

        return TerritorialImportReport(
            source_name=source_name,
            source_url=source_url,
            license_name=license_name,
            version_date=version_date.isoformat(),
            artifact_sha256=artifact_sha256,
            detected_srid=source_srid,
            total_features=len(feature_list),
            created_count=created_count,
            updated_count=updated_count,
            unchanged_count=unchanged_count,
            rejected_count=rejected_count,
            addresses_linked=addresses_linked,
            dry_run=dry_run,
            outcomes=tuple(outcomes),
        )

    def _evaluate_geometry_in_postgis(self, wkt: str, *, source_srid: int) -> dict[str, object]:
        sql_pg17 = """
        WITH raw_g AS (
            SELECT ST_Multi(ST_GeomFromText(%s, %s)) AS g_src
        ),
        norm_g AS (
            SELECT
                CASE
                    WHEN %s = 4326 THEN g_src
                    ELSE ST_Multi(ST_Transform(g_src, 4326))
                END AS g
            FROM raw_g
        )
        SELECT
            ST_IsValid(g),
            ST_IsValidReason(g),
            ST_IsEmpty(g),
            ST_SRID(g),
            ST_XMin(g),
            ST_YMin(g),
            ST_XMax(g),
            ST_YMax(g),
            encode(sha256(ST_AsBinary(g)), 'hex')
        FROM norm_g;
        """
        try:
            with transaction.atomic():
                with connection.cursor() as cur:
                    cur.execute(sql_pg17, [wkt, source_srid, source_srid])
                    row = cur.fetchone()
        except Exception as exc:
            return {"valid": False, "reason": f"Error PostGIS al parsear/transformar geometria: {exc}", "srid": None, "wkb_sha256": ""}

        is_valid, reason, is_empty, srid, xmin, ymin, xmax, ymax, wkb_sha = row
        if is_empty:
            return {"valid": False, "reason": "Geometria vacia en PostGIS (ST_IsEmpty=TRUE).", "srid": srid, "wkb_sha256": ""}
        if not is_valid:
            return {"valid": False, "reason": f"Geometria invalida en PostGIS (sin reparacion silenciosa): {reason}", "srid": srid, "wkb_sha256": ""}
        if srid != 4326:
            return {"valid": False, "reason": f"SRID resultante invalido: {srid} (esperado 4326).", "srid": srid, "wkb_sha256": ""}
        if xmin < -82.0 or xmax > -68.0 or ymin < -19.0 or ymax > 0.5:
            return {
                "valid": False,
                "reason": f"Poligono fuera de envolvente territorial del Peru (bbox=[{xmin:.4f},{ymin:.4f},{xmax:.4f},{ymax:.4f}]).",
                "srid": srid,
                "wkb_sha256": "",
            }
        return {"valid": True, "reason": "OK", "srid": srid, "wkb_sha256": wkb_sha}

    def _persist_multipolygon(self, area_id: int, wkt: str, *, source_srid: int) -> None:
        sql = """
        UPDATE establishments_administrativearea
        SET geom_multipolygon = CASE
            WHEN %s = 4326 THEN ST_Multi(ST_GeomFromText(%s, 4326))
            ELSE ST_Multi(ST_Transform(ST_GeomFromText(%s, %s), 4326))
        END
        WHERE id = %s;
        """
        with connection.cursor() as cur:
            cur.execute(sql, [source_srid, wkt, wkt, source_srid, area_id])


class PostgisSpatialCorroborationService:
    """Corroboracion punto-en-poligono distrital usando PostgreSQL + PostGIS reales.

    Semantica explicita:
    - Evalua `ST_Contains` (interior estricto) y `ST_Covers` (interior + borde)
      sobre geometrias con `ST_SRID = 4326`.
    - `MATCH`: punto estrictamente dentro del distrito declarado (`ST_Contains=TRUE`).
    - `BOUNDARY_MATCH`: punto exactamente sobre el borde del distrito declarado
      (`ST_Contains=FALSE` y `ST_Covers=TRUE`).
    - `MISMATCH_OTHER_DISTRICT`: fuera del distrito declarado, pero cubierto por
      otro distrito IGN (`corroboration_matched_ubigeo` registrado + `ValidationIssue`).
    - `MISMATCH_OUTSIDE_ALL`: fuera del distrito declarado y fuera de todos los
      poligonos IGN cargados (`ValidationIssue`).
    - `NO_COVERAGE`: el UBIGEO declarado no tiene poligono IGN cargado (conserva
      `DECLARADA_EN_PERU` sin marcar `COINCIDENTE_CON_DISTRITO` ni `is_mappable=True`).
    """

    def corroborate_location(
        self,
        location: GeographicLocation,
        *,
        declared_ubigeo: str | None = None,
        actor_id: str = "system:spatial-corroboration",
        dry_run: bool = False,
    ) -> SpatialCorroborationOutcome:
        ensure_real_postgis()

        est = location.establishment
        resolved_ubigeo = self._resolve_declared_ubigeo(location, declared_ubigeo)

        # 1. Determinar coordenadas a evaluar (priorizar validated_*, sino raw_* sin mutar)
        lat, lon = self._select_coordinates_for_check(location)
        if lat is None or lon is None:
            return self._record_invalid_coords(
                location,
                declared_ubigeo=resolved_ubigeo,
                actor_id=actor_id,
                dry_run=dry_run,
                reason="Sin coordenadas elegibles dentro del bounding box de Peru.",
            )

        # No evaluar clusters multi-UBIGEO o >=3 no verificados manualmente como corroborables
        if (
            location.confidence_state != GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
            and (location.crosses_ubigeo or location.cluster_size >= 3)
        ):
            return self._record_invalid_coords(
                location,
                declared_ubigeo=resolved_ubigeo,
                actor_id=actor_id,
                dry_run=dry_run,
                reason="Registro en cluster sospechoso (>=3 o multi-UBIGEO); requiere revision manual.",
            )

        if not UBIGEO_6_RE.match(resolved_ubigeo):
            return self._record_no_coverage(
                location,
                declared_ubigeo=resolved_ubigeo,
                actor_id=actor_id,
                dry_run=dry_run,
                reason=f"UBIGEO declarado ausente o malformado: {resolved_ubigeo!r}.",
            )

        # 2. Comprobar existencia y validez/SRID del poligono del UBIGEO declarado en PostGIS
        declared_area = AdministrativeArea.objects.filter(
            ubigeo_code=resolved_ubigeo,
            level=AdministrativeArea.Level.DIST,
        ).first()

        if declared_area is None:
            return self._record_no_coverage(
                location,
                declared_ubigeo=resolved_ubigeo,
                actor_id=actor_id,
                dry_run=dry_run,
                reason=f"UBIGEO {resolved_ubigeo} no cuenta con entidad AdministrativeArea cargada.",
            )

        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT
                    geom_multipolygon IS NOT NULL,
                    CASE WHEN geom_multipolygon IS NOT NULL THEN ST_SRID(geom_multipolygon) ELSE NULL END,
                    CASE WHEN geom_multipolygon IS NOT NULL THEN ST_IsValid(geom_multipolygon) ELSE FALSE END,
                    CASE WHEN geom_multipolygon IS NOT NULL THEN
                        ST_Contains(geom_multipolygon, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
                    ELSE FALSE END,
                    CASE WHEN geom_multipolygon IS NOT NULL THEN
                        ST_Covers(geom_multipolygon, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
                    ELSE FALSE END
                FROM establishments_administrativearea
                WHERE id = %s;
                """,
                [float(lon), float(lat), float(lon), float(lat), declared_area.pk],
            )
            has_geom, poly_srid, poly_valid, is_contained, is_covered = cur.fetchone()

        if not has_geom or not poly_valid:
            return self._record_no_coverage(
                location,
                declared_ubigeo=resolved_ubigeo,
                actor_id=actor_id,
                dry_run=dry_run,
                reason=f"UBIGEO {resolved_ubigeo} no posee poligono valido cargado en PostGIS.",
            )

        if poly_srid != 4326:
            raise TerritorialServiceError(
                f"SRID invalido en AdministrativeArea {resolved_ubigeo}: {poly_srid} (esperado 4326)."
            )

        polygon_source = declared_area.geometry_source or IGN_DEFAULT_SOURCE_NAME
        polygon_version = (
            declared_area.geometry_version_date.isoformat()
            if declared_area.geometry_version_date
            else ""
        )

        # 3. Clasificar resultado exacto
        matched_ubigeo = ""
        method = "POSTGIS_ST_CONTAINS"
        if is_contained:
            result_code = GeographicLocation.CorroborationResult.MATCH
            matched_ubigeo = resolved_ubigeo
            method = "POSTGIS_ST_CONTAINS"
        elif is_covered:
            result_code = GeographicLocation.CorroborationResult.BOUNDARY_MATCH
            matched_ubigeo = resolved_ubigeo
            method = "POSTGIS_ST_COVERS"
        else:
            # Buscar si el punto cae en otro distrito IGN cargado (usando indice GiST)
            with connection.cursor() as cur:
                cur.execute(
                    """
                    SELECT ubigeo_code
                    FROM establishments_administrativearea
                    WHERE level = 'DIST'
                      AND geom_multipolygon IS NOT NULL
                      AND ST_SRID(geom_multipolygon) = 4326
                      AND ST_Covers(geom_multipolygon, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
                    ORDER BY ubigeo_code ASC
                    LIMIT 1;
                    """,
                    [float(lon), float(lat)],
                )
                other_row = cur.fetchone()
            if other_row:
                matched_ubigeo = str(other_row[0])
                result_code = GeographicLocation.CorroborationResult.MISMATCH_OTHER_DISTRICT
            else:
                result_code = GeographicLocation.CorroborationResult.MISMATCH_OUTSIDE_ALL
            method = "POSTGIS_ST_COVERS"

        prev_state = location.confidence_state
        new_state = prev_state
        issue_created = False
        reason = ""

        # Reglas de transicion de confianza (NUNCA publica ni sobrescribe VERIFICADA_MANUALMENTE)
        if result_code in {
            GeographicLocation.CorroborationResult.MATCH,
            GeographicLocation.CorroborationResult.BOUNDARY_MATCH,
        }:
            if prev_state == GeographicLocation.ConfidenceState.DECLARADA_EN_PERU:
                new_state = GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO
            reason = (
                "Coordenada dentro del distrito declarado (ST_Contains)."
                if result_code == GeographicLocation.CorroborationResult.MATCH
                else "Coordenada exactamente sobre el limite del distrito declarado (ST_Covers)."
            )
        else:
            reason = (
                f"Coordenada cae en distrito {matched_ubigeo}, distinto del UBIGEO declarado {resolved_ubigeo}."
                if matched_ubigeo
                else f"Coordenada fuera del distrito declarado {resolved_ubigeo} y fuera de todos los poligonos IGN."
            )
            if prev_state != GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE:
                new_state = GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL

        if not dry_run:
            now = timezone.now()
            with transaction.atomic():
                before_snapshot = {
                    "confidence_state": prev_state,
                    "is_mappable": location.is_mappable,
                    "corroboration_result": location.corroboration_result,
                    "corroboration_matched_ubigeo": location.corroboration_matched_ubigeo,
                }
                location.corroboration_source = polygon_source
                location.corroboration_polygon_version = polygon_version
                location.corroboration_declared_ubigeo = resolved_ubigeo
                location.corroboration_matched_ubigeo = matched_ubigeo
                location.corroboration_method = method
                location.corroboration_result = result_code
                location.corroboration_checked_at = now
                location.confidence_state = new_state

                # Si detecta discrepancia en ubicacion no verificada manualmente, asegurar is_mappable=False
                # Nota: si resulta MATCH/BOUNDARY_MATCH, NO activa is_mappable=True automaticamente
                # (la corroboracion espacial no equivale a aprobacion editorial ni publicacion).
                if new_state == GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL:
                    location.is_mappable = False

                location.save()

                if result_code in {
                    GeographicLocation.CorroborationResult.MISMATCH_OTHER_DISTRICT,
                    GeographicLocation.CorroborationResult.MISMATCH_OUTSIDE_ALL,
                }:
                    issue_code = (
                        "SPATIAL_DISTRICT_MISMATCH"
                        if result_code == GeographicLocation.CorroborationResult.MISMATCH_OTHER_DISTRICT
                        else "SPATIAL_OUTSIDE_ALL_DISTRICTS"
                    )
                    ValidationIssue.objects.create(
                        ingestion_run=location.evidence.ingestion_run,
                        entity_type="GeographicLocation",
                        entity_id=str(location.pk),
                        issue_code=issue_code,
                        severity=ValidationIssue.Severity.CRITICA,
                        description=(
                            f"Establecimiento {est.cod_ipress}: {reason} "
                            f"(fuente={polygon_source}, version={polygon_version}, metodo={method})."
                        ),
                    )
                    issue_created = True

                AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                    actor_id=actor_id,
                    entity_type="GeographicLocation",
                    entity_id=str(location.pk),
                    event_type="SPATIAL_CORROBORATION",
                    diff_before_json=before_snapshot,
                    diff_after_json={
                        "cod_ipress": est.cod_ipress,
                        "confidence_state": location.confidence_state,
                        "is_mappable": location.is_mappable,
                        "editorial_status": est.editorial_status,
                        "is_publicly_visible": est.is_publicly_visible,
                        "corroboration_source": polygon_source,
                        "corroboration_polygon_version": polygon_version,
                        "corroboration_declared_ubigeo": resolved_ubigeo,
                        "corroboration_matched_ubigeo": matched_ubigeo,
                        "corroboration_method": method,
                        "corroboration_result": result_code,
                        "corroboration_checked_at": now.isoformat(),
                    },
                )

        return SpatialCorroborationOutcome(
            location_id=location.pk,
            cod_ipress=est.cod_ipress,
            declared_ubigeo=resolved_ubigeo,
            matched_ubigeo=matched_ubigeo,
            result=result_code,
            method=method,
            polygon_source=polygon_source,
            polygon_version=polygon_version,
            previous_confidence_state=prev_state,
            new_confidence_state=new_state,
            issue_created=issue_created,
            reason=reason,
        )

    def _resolve_declared_ubigeo(
        self, location: GeographicLocation, explicit_ubigeo: str | None
    ) -> str:
        if explicit_ubigeo is not None:
            raw = explicit_ubigeo.strip()
            return raw.zfill(6) if raw.isdigit() and len(raw) <= 6 else raw
        addr = (
            location.establishment.addresses.filter(is_current=True)
            .select_related("administrative_area")
            .first()
        )
        if addr is None:
            return ""
        if addr.administrative_area and addr.administrative_area.level == AdministrativeArea.Level.DIST:
            return addr.administrative_area.ubigeo_code
        raw = (addr.ubigeo_raw or "").strip()
        return raw.zfill(6) if raw.isdigit() and len(raw) <= 6 else raw

    def _select_coordinates_for_check(
        self, location: GeographicLocation
    ) -> tuple[Decimal | None, Decimal | None]:
        if location.validated_lat is not None and location.validated_lon is not None:
            lat, lon = location.validated_lat, location.validated_lon
        elif location.raw_norte_lat is not None and location.raw_este_lon is not None:
            lat, lon = location.raw_norte_lat, location.raw_este_lon
        else:
            return None, None
        if lat == Decimal("0") and lon == Decimal("0"):
            return None, None
        if not (PERU_LAT_MIN <= lat <= PERU_LAT_MAX and PERU_LON_MIN <= lon <= PERU_LON_MAX):
            return None, None
        return lat, lon

    def _record_no_coverage(
        self,
        location: GeographicLocation,
        *,
        declared_ubigeo: str,
        actor_id: str,
        dry_run: bool,
        reason: str,
    ) -> SpatialCorroborationOutcome:
        if not dry_run:
            now = timezone.now()
            with transaction.atomic():
                before_snapshot = {
                    "confidence_state": location.confidence_state,
                    "corroboration_result": location.corroboration_result,
                }
                location.corroboration_declared_ubigeo = declared_ubigeo[:6]
                location.corroboration_matched_ubigeo = ""
                location.corroboration_method = "POSTGIS_ST_COVERS"
                location.corroboration_result = GeographicLocation.CorroborationResult.NO_COVERAGE
                location.corroboration_checked_at = now
                # Conserva DECLARADA_EN_PERU (nunca promueve a COINCIDENTE_CON_DISTRITO ni is_mappable=True)
                location.save()
                AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                    actor_id=actor_id,
                    entity_type="GeographicLocation",
                    entity_id=str(location.pk),
                    event_type="SPATIAL_CORROBORATION",
                    diff_before_json=before_snapshot,
                    diff_after_json={
                        "cod_ipress": location.establishment.cod_ipress,
                        "confidence_state": location.confidence_state,
                        "corroboration_declared_ubigeo": location.corroboration_declared_ubigeo,
                        "corroboration_result": location.corroboration_result,
                        "reason": reason,
                    },
                )
        return SpatialCorroborationOutcome(
            location_id=location.pk,
            cod_ipress=location.establishment.cod_ipress,
            declared_ubigeo=declared_ubigeo[:6],
            matched_ubigeo="",
            result=GeographicLocation.CorroborationResult.NO_COVERAGE,
            method="POSTGIS_ST_COVERS",
            polygon_source="",
            polygon_version="",
            previous_confidence_state=location.confidence_state,
            new_confidence_state=location.confidence_state,
            issue_created=False,
            reason=reason,
        )

    def _record_invalid_coords(
        self,
        location: GeographicLocation,
        *,
        declared_ubigeo: str,
        actor_id: str,
        dry_run: bool,
        reason: str,
    ) -> SpatialCorroborationOutcome:
        if not dry_run:
            now = timezone.now()
            with transaction.atomic():
                location.corroboration_declared_ubigeo = declared_ubigeo[:6]
                location.corroboration_matched_ubigeo = ""
                location.corroboration_result = GeographicLocation.CorroborationResult.INVALID_COORDS
                location.corroboration_checked_at = now
                location.save()
                AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                    actor_id=actor_id,
                    entity_type="GeographicLocation",
                    entity_id=str(location.pk),
                    event_type="SPATIAL_CORROBORATION",
                    diff_after_json={
                        "cod_ipress": location.establishment.cod_ipress,
                        "confidence_state": location.confidence_state,
                        "corroboration_result": location.corroboration_result,
                        "reason": reason,
                    },
                )
        return SpatialCorroborationOutcome(
            location_id=location.pk,
            cod_ipress=location.establishment.cod_ipress,
            declared_ubigeo=declared_ubigeo[:6],
            matched_ubigeo="",
            result=GeographicLocation.CorroborationResult.INVALID_COORDS,
            method="",
            polygon_source="",
            polygon_version="",
            previous_confidence_state=location.confidence_state,
            new_confidence_state=location.confidence_state,
            issue_created=False,
            reason=reason,
        )
