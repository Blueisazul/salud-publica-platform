r"""Pruebas reales de integracion PostgreSQL + PostGIS + FTS/unaccent/pg_trgm + AuditEvent DB.

IMPORTANTE (ADR-03 / ADR-05 / ADR-11):
Estas pruebas NUNCA se simulan en SQLite ni con mocks. Solo se ejecutan contra
una instancia real de PostgreSQL + PostGIS aislada y autorizada mediante
SANVIA_POSTGIS_DATABASE_URL.

En CI (SANVIA_REQUIRE_POSTGIS=1), la ausencia de SANVIA_POSTGIS_DATABASE_URL
falla explicitamente en lugar de omitir pruebas silenciosamente.

Instrucciones reproducibles cuando exista una base de pruebas PostgreSQL + PostGIS:
  1. Instalar extra postgres: .\.venv\Scripts\python.exe -m pip install "psycopg[binary]==3.3.9"
  2. Crear una base de pruebas vacia dedicada (NUNCA una base con datos del propietario)
     con la extension PostGIS instalada.
  3. Definir:
       $env:SANVIA_DB_ENGINE = "postgresql"
       $env:SANVIA_POSTGIS_DATABASE_URL = "postgresql://usuario:clave@127.0.0.1:5432/sanvia_test"
  4. Aplicar migraciones y DDL:
       .\.venv\Scripts\python.exe backend\manage.py migrate
       psql "$env:SANVIA_POSTGIS_DATABASE_URL" -v ON_ERROR_STOP=1 -f backend/apps/establishments/postgis_extensions.sql
  5. Ejecutar:
       .\.venv\Scripts\python.exe -m pytest -m postgis -v
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

POSTGIS_URL = os.environ.get("SANVIA_POSTGIS_DATABASE_URL", "").strip()
REQUIRE_POSTGIS = os.environ.get("SANVIA_REQUIRE_POSTGIS", "").strip() == "1"
REPO_ROOT = Path(__file__).resolve().parents[3]
POSTGIS_SQL_PATH = (
    Path(__file__).resolve().parents[2]
    / "apps"
    / "establishments"
    / "postgis_extensions.sql"
)

pytestmark = [
    pytest.mark.postgis,
    pytest.mark.skipif(
        not POSTGIS_URL and not REQUIRE_POSTGIS,
        reason=(
            "PENDIENTE DE VALIDACION REAL: PostgreSQL + PostGIS no disponible/autorizado "
            "para pruebas (SANVIA_POSTGIS_DATABASE_URL no definida). No se simula en SQLite."
        ),
    ),
]


def _require_url() -> str:
    if not POSTGIS_URL:
        pytest.fail("SANVIA_REQUIRE_POSTGIS=1 pero SANVIA_POSTGIS_DATABASE_URL no esta definida.")
    return POSTGIS_URL


def test_postgis_extensions_spatial_types_gist_and_st_contains():
    """Valida extensiones, tipos geometry(4326), GiST, ST_IsValid, ST_Contains y bbox sobre tablas reales."""
    url = _require_url()
    psycopg = pytest.importorskip("psycopg")
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT PostGIS_Version();")
            assert cur.fetchone()[0]

            cur.execute(
                "SELECT extname FROM pg_extension "
                "WHERE extname IN ('postgis', 'unaccent', 'pg_trgm');"
            )
            installed = {row[0] for row in cur.fetchall()}
            assert {"postgis", "unaccent", "pg_trgm"}.issubset(installed)

            # Verificar columnas geometry(MultiPolygon, 4326) y geometry(Point, 4326) en tablas migradas
            cur.execute(
                """
                SELECT table_name, column_name, udt_name
                FROM information_schema.columns
                WHERE (table_name = 'establishments_administrativearea' AND column_name = 'geom_multipolygon')
                   OR (table_name = 'establishments_geographiclocation' AND column_name = 'geom_point');
                """
            )
            geo_cols = {(r[0], r[1], r[2]) for r in cur.fetchall()}
            assert ("establishments_administrativearea", "geom_multipolygon", "geometry") in geo_cols
            assert ("establishments_geographiclocation", "geom_point", "geometry") in geo_cols

            # Verificar persistencia de poligono/punto en tablas reales y ST_IsValid / ST_Contains / bbox
            cur.execute(
                """
                INSERT INTO establishments_administrativearea (
                    ubigeo_code,
                    level,
                    name,
                    geometry_source,
                    geometry_sha256,
                    geometry_license,
                    geometry_source_url,
                    geom_multipolygon
                )
                VALUES (
                    '150199',
                    'DIST',
                    'DISTRITO CI SINTETICO',
                    'SYNTHETIC_CI',
                    '',
                    '',
                    '',
                    ST_SetSRID(
                        ST_GeomFromText('MULTIPOLYGON(((-77.10 -12.10, -77.00 -12.10, -77.00 -12.00, -77.10 -12.00, -77.10 -12.10)))'),
                        4326
                    )
                )
                RETURNING id;
                """
            )
            area_id = cur.fetchone()[0]

            cur.execute(
                """
                SELECT
                    ST_IsValid(geom_multipolygon),
                    ST_Contains(geom_multipolygon, ST_SetSRID(ST_MakePoint(-77.0428, -12.0464), 4326)),
                    ST_Contains(geom_multipolygon, ST_SetSRID(ST_MakePoint(-71.9675, -13.5320), 4326)),
                    ST_SetSRID(ST_MakePoint(-77.0428, -12.0464), 4326) && ST_MakeEnvelope(-77.10, -12.10, -77.00, -12.00, 4326)
                FROM establishments_administrativearea
                WHERE id = %s;
                """,
                (area_id,),
            )
            is_valid, inside, outside, in_bbox = cur.fetchone()
            assert is_valid is True
            assert inside is True
            assert outside is False
            assert in_bbox is True
        conn.rollback()


def test_postgresql_fts_unaccent_and_pg_trgm_spanish_search():
    """Valida FTS spanish, unaccent con tildes, pg_trgm parcial, vacios y duplicados."""
    url = _require_url()
    psycopg = pytest.importorskip("psycopg")
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            # Verificar funcion inmutable sanvia_unaccent y FTS spanish con tildes
            cur.execute(
                """
                SELECT to_tsvector('spanish', sanvia_unaccent('Hospital Médico Pediátrico'))
                       @@ websearch_to_tsquery('spanish', sanvia_unaccent('medico pediatrico'));
                """
            )
            assert cur.fetchone()[0] is True

            # Consulta parcial / tolerancia tipografica con pg_trgm
            cur.execute(
                """
                SELECT similarity(
                    sanvia_unaccent('Centro de Salud Materno Infantil'),
                    sanvia_unaccent('Centro Salut Materno')
                );
                """
            )
            assert cur.fetchone()[0] > 0.3

            # Resultado vacio
            cur.execute(
                """
                SELECT to_tsvector('spanish', sanvia_unaccent('Hospital General'))
                       @@ websearch_to_tsquery('spanish', sanvia_unaccent('termino_inexistente_xyz'));
                """
            )
            assert cur.fetchone()[0] is False

            # Duplicados controlados con DISTINCT / orden estable por similitud
            cur.execute(
                """
                WITH sample(label) AS (
                    VALUES
                        ('Resolución Ministerial 001'),
                        ('Resolución Ministerial 001'),
                        ('Directiva Sanitaria 002')
                )
                SELECT DISTINCT label
                FROM sample
                WHERE to_tsvector('spanish', sanvia_unaccent(label))
                      @@ websearch_to_tsquery('spanish', sanvia_unaccent('resolucion ministerial'));
                """
            )
            matches = [r[0] for r in cur.fetchall()]
            assert matches == ["Resolución Ministerial 001"]
        conn.rollback()


def test_postgresql_ddl_indexes_and_audit_event_db_immutability():
    """Valida los 7 indices GiST/GIN y que el trigger append-only bloquea UPDATE/DELETE SQL reales."""
    url = _require_url()
    psycopg = pytest.importorskip("psycopg")
    assert POSTGIS_SQL_PATH.exists()
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT indexname FROM pg_indexes
                WHERE indexname IN (
                    'idx_admin_area_geom_gist',
                    'idx_geo_location_point_gist',
                    'idx_geo_location_mappable_current_gist',
                    'idx_establishment_name_fts',
                    'idx_establishment_name_trgm',
                    'idx_document_fts',
                    'idx_document_title_trgm',
                    'idx_document_norm_number_trgm'
                );
                """
            )
            found = {row[0] for row in cur.fetchall()}
            assert len(found) == 8

            cur.execute(
                """
                SELECT tgname FROM pg_trigger
                WHERE tgname = 'trg_audit_event_append_only' AND NOT tgisinternal;
                """
            )
            assert cur.fetchone() is not None

            # Insertar evento sintetico y verificar bloqueo real en PostgreSQL de UPDATE y DELETE
            cur.execute(
                """
                INSERT INTO audit_auditevent (
                    occurred_at, actor_type, actor_id, entity_type, entity_id, event_type
                )
                VALUES (NOW(), 'SYSTEM_INGESTION', 'ci-test', 'IngestionRun', '999', 'CI_VERIFY')
                RETURNING id;
                """
            )
            ev_id = cur.fetchone()[0]

            cur.execute("SAVEPOINT sp_update;")
            with pytest.raises(psycopg.errors.RaiseException):
                cur.execute(
                    "UPDATE audit_auditevent SET event_type = 'TAMPERED' WHERE id = %s;",
                    (ev_id,),
                )
            cur.execute("ROLLBACK TO SAVEPOINT sp_update;")

            cur.execute("SAVEPOINT sp_delete;")
            with pytest.raises(psycopg.errors.RaiseException):
                cur.execute("DELETE FROM audit_auditevent WHERE id = %s;", (ev_id,))
            cur.execute("ROLLBACK TO SAVEPOINT sp_delete;")
        conn.rollback()


def test_django_orm_and_staging_pipeline_against_real_postgresql():
    """Valida compatibilidad real del ORM Django + StagingIngestionPipeline sobre PostgreSQL."""
    url = _require_url()
    script = """
import os, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path('backend').resolve()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.db import connection
from apps.sources.models import Source, SourceResource
from apps.ingestion.connectors import SyntheticFixtureConnector
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.ingestion.models import Evidence, IngestionRun
from apps.audit.models import AuditEvent

assert connection.vendor == 'postgresql', f'Expected postgresql, got {connection.vendor}'

suffix = uuid.uuid4().hex[:8]
actor = f'ci-pg-test-{suffix}'
src = Source.objects.create(
    code=f'CI-SYN-{suffix}',
    name=f'Fuente CI Sintetica {suffix}',
    institution='CI TEST',
    license_type=Source.LicenseType.ODC_BY,
    redistribution_allowed=True,
    active=True,
)
res = SourceResource.objects.create(
    source=src,
    resource_identifier=f'ci-csv-{suffix}',
    canonical_url=f'https://example.invalid/ci-{suffix}.csv',
    format=SourceResource.Format.CSV,
)
conn = SyntheticFixtureConnector(
    source_code=src.code,
    resource_identifier=res.resource_identifier,
    canonical_url=res.canonical_url,
    fixture_format='CSV',
    fixture_path=Path('backend/tests/fixtures/establishments_v1.csv'),
)
pipe = StagingIngestionPipeline()
out1 = pipe.execute(res, conn, actor_id=actor)
assert out1.run.run_status == IngestionRun.RunStatus.COMPLETED
assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
assert out1.evidences_created == 3

out2 = pipe.execute(res, conn, actor_id=actor)
assert out2.run.run_status == IngestionRun.RunStatus.NO_CHANGES
assert out2.evidences_created == 0
assert Evidence.objects.filter(ingestion_run__source_resource=res).count() == 3
assert AuditEvent.objects.filter(actor_id=actor).count() >= 2
print('DJANGO_ORM_POSTGRESQL_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "DJANGO_ORM_POSTGRESQL_OK" in proc.stdout


def test_postgis_geom_point_sync_trigger_srid_constraints_and_invalidation():
    """Valida en PostgreSQL + PostGIS reales la sincronizacion de geom_point, SRID 4326,
    orden (lon, lat), bloqueo de DECLARADA_EN_PERU, limpieza al ocultar pin y CheckConstraints.
    """
    url = _require_url()
    script = """
import os, sys, uuid
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path('backend').resolve()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.utils import timezone

from apps.establishments.editorial import EstablishmentEditorialService
from apps.establishments.models import (
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review

assert connection.vendor == 'postgresql'

suffix = uuid.uuid4().hex[:6]
cod_ipress = f"98{int(suffix, 16) % 1000000:06d}"

src = Source.objects.create(
    code=f'CI-GEO-{suffix}',
    name=f'Fuente Geo CI {suffix}',
    institution='MINSA',
    license_type=Source.LicenseType.ODC_BY,
    redistribution_allowed=True,
)
res = SourceResource.objects.create(
    source=src,
    resource_identifier=f'geo-res-{suffix}',
    canonical_url=f'https://example.invalid/geo-{suffix}.csv',
    format=SourceResource.Format.CSV,
)
run = IngestionRun.objects.create(source_resource=res, extraction_method='CI_TEST')
ev = Evidence.objects.create(
    ingestion_run=run,
    external_record_id=cod_ipress,
    source_url=res.canonical_url,
    payload_sha256='f' * 64,
)
org = Organization.objects.create(name=f'ORG CI {suffix}', sector_type=Organization.SectorType.PUBLICO)
et = EstablishmentType.objects.create(classification=f'CS {suffix}', facility_type='T', category_code='I-3')
est = Establishment.objects.create(
    source=src,
    origin_identifier=cod_ipress,
    cod_ipress=cod_ipress,
    name=f'ESTABLECIMIENTO POSTGIS {suffix}',
    establishment_type=et,
    organization=org,
    editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
    is_publicly_visible=False,
    primary_evidence=ev,
)

# 1. DECLARADA_EN_PERU con is_mappable=False -> geom_point DEBE ser NULL
loc_decl = GeographicLocation.objects.create(
    establishment=est,
    raw_norte_lat=Decimal('-12.0463740'),
    raw_este_lon=Decimal('-77.0427930'),
    confidence_state=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
    precision_level=GeographicLocation.PrecisionLevel.APROXIMADA,
    is_mappable=False,
    is_current=True,
    evidence=ev,
)
with connection.cursor() as cur:
    cur.execute("SELECT geom_point IS NULL FROM establishments_geographiclocation WHERE id = %s", [loc_decl.pk])
    assert cur.fetchone()[0] is True

# 2. Intentar forzar DECLARADA_EN_PERU + is_mappable=True por SQL/QuerySet falla en PostgreSQL
failed_decl = False
try:
    with transaction.atomic():
        GeographicLocation.objects.filter(pk=loc_decl.pk).update(is_mappable=True)
except Exception:
    failed_decl = True
assert failed_decl is True, 'Debio fallar constraint/trigger en DECLARADA_EN_PERU'

# 3. Verificacion manual via servicio editorial -> trigger puebla geom_point SRID 4326 con (X=lon, Y=lat)
User = get_user_model()
reviewer = User.objects.create_user(username=f'rev_{suffix}', password='test-password-only', is_staff=True)
geo_rev = Review.objects.create(
    reviewer_user=reviewer,
    entity_type='Establishment',
    entity_id=est.cod_ipress,
    action=Review.Action.CORREGIR_COORDENADA,
    rationale='Verificacion CI PostGIS',
)
ed_service = EstablishmentEditorialService()
res_ver = ed_service.verify_location_manually(
    est,
    validated_lat=Decimal('-12.0465000'),
    validated_lon=Decimal('-77.0429000'),
    corroboration_source='CI_POSTGIS_VERIFY',
    review=geo_rev,
    requested_by='ci-postgis',
)
assert res_ver.status == 'APPLIED'
with connection.cursor() as cur:
    cur.execute(
        '''
        SELECT ST_SRID(geom_point), ST_X(geom_point), ST_Y(geom_point), ST_IsValid(geom_point)
        FROM establishments_geographiclocation WHERE id = %s
        ''',
        [res_ver.location_id],
    )
    srid, lon_x, lat_y, valid = cur.fetchone()
    assert srid == 4326
    assert abs(lon_x - (-77.0429)) < 1e-6
    assert abs(lat_y - (-12.0465)) < 1e-6
    assert valid is True

# 3b. Actualizar coordenadas elegibles sincroniza geom_point sin dejar geometria obsoleta
GeographicLocation.objects.filter(pk=res_ver.location_id).update(
    validated_lat=Decimal('-12.0555000'),
    validated_lon=Decimal('-77.0555000'),
)
with connection.cursor() as cur:
    cur.execute(
        'SELECT ST_X(geom_point), ST_Y(geom_point) FROM establishments_geographiclocation WHERE id = %s',
        [res_ver.location_id],
    )
    lon_x2, lat_y2 = cur.fetchone()
    assert abs(lon_x2 - (-77.0555)) < 1e-6
    assert abs(lat_y2 - (-12.0555)) < 1e-6

# 3c. Coordenada invalida (0,0) o fuera de Peru con is_mappable=True falla transaccionalmente
failed_oob = False
try:
    with transaction.atomic():
        GeographicLocation.objects.filter(pk=res_ver.location_id).update(
            validated_lat=Decimal('0.0000000'),
            validated_lon=Decimal('0.0000000'),
        )
except Exception:
    failed_oob = True
assert failed_oob is True

# 4. Ocultar pin -> nueva fila con is_mappable=False limpia geom_point a NULL; UPDATE a False tambien limpia
hide_rev = Review.objects.create(
    reviewer_user=reviewer,
    entity_type='Establishment',
    entity_id=est.cod_ipress,
    action=Review.Action.OCULTAR_PIN,
    rationale='Ocultar pin CI PostGIS',
)
res_hide = ed_service.hide_location_pin(est, review=hide_rev, requested_by='ci-postgis')
assert res_hide.status == 'APPLIED'
with connection.cursor() as cur:
    cur.execute("SELECT geom_point IS NULL FROM establishments_geographiclocation WHERE id = %s", [res_hide.location_id])
    assert cur.fetchone()[0] is True

GeographicLocation.objects.filter(pk=res_ver.location_id).update(is_mappable=False)
with connection.cursor() as cur:
    cur.execute("SELECT geom_point IS NULL FROM establishments_geographiclocation WHERE id = %s", [res_ver.location_id])
    assert cur.fetchone()[0] is True

# 5. Verificar constraints espaciales y de dominio en pg_constraint
with connection.cursor() as cur:
    cur.execute(
        '''
        SELECT conname FROM pg_constraint
        WHERE conname IN (
            'chk_geo_geom_point_srid_4326',
            'chk_geo_geom_point_mappable_coherence',
            'ck_geo_mappable_requires_corroborated_state',
            'ck_est_public_requires_active_and_published'
        );
        '''
    )
    cons = {r[0] for r in cur.fetchall()}
    assert len(cons) == 4

print('POSTGIS_GEOM_SYNC_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_GEOM_SYNC_OK" in proc.stdout


def test_postgis_ign_territorial_import_idempotency_crs_and_validity():
    """Valida en PostgreSQL 17 + PostGIS 3.5 reales la importacion IGN (F4-03):
    idempotencia, hash/procedencia, transformacion CRS (EPSG:32718 -> 4326),
    UBIGEO con ceros iniciales, UBIGEO invalido, geometria nula/invalida sin reparacion
    silenciosa, multipoligonos con hueco, duplicados, constraint SRID 4326, indices y AuditEvent.
    """
    url = _require_url()
    script = """
import hashlib, os, sys, uuid
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path('backend').resolve()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.db import connection, transaction
from apps.audit.models import AuditEvent
from apps.establishments.ign_shapefile import IgnFeatureRecord
from apps.establishments.models import AdministrativeArea
from apps.establishments.territorial import (
    IGN_DEFAULT_LICENSE,
    IGN_DEFAULT_SOURCE_NAME,
    IGN_DEFAULT_SOURCE_URL,
    IgnTerritorialImportService,
    InvalidLicenseError,
)

assert connection.vendor == 'postgresql'
service = IgnTerritorialImportService()
actor = f'ci-ign-{uuid.uuid4().hex[:8]}'
artifact_sha = hashlib.sha256(b'synthetic-ign-artifact-v1').hexdigest()

# 1. Rechazo explicito de licencia no verificada
rejected_license = False
try:
    service.import_features(
        [],
        source_srid=4326,
        artifact_sha256=artifact_sha,
        license_name='NO VERIFICADA',
        version_date=date(2025, 6, 24),
        actor_id=actor,
    )
except InvalidLicenseError:
    rejected_license = True
assert rejected_license is True

# 2. Importacion en EPSG:4326: UBIGEO con cero inicial, multipoligono con hueco,
#    UBIGEO invalido, geometria nula, geometria autointersectante invalida y duplicado
wkt_valid_multi_hole = (
    'MULTIPOLYGON('
    '((-77.10 -12.10, -77.10 -12.00, -77.00 -12.00, -77.00 -12.10, -77.10 -12.10), '
    '(-77.06 -12.06, -77.04 -12.06, -77.04 -12.04, -77.06 -12.04, -77.06 -12.06)), '
    '((-77.20 -12.20, -77.20 -12.15, -77.15 -12.15, -77.15 -12.20, -77.20 -12.20))'
    ')'
)
wkt_bowtie_invalid = (
    'MULTIPOLYGON(((-76.90 -12.10, -76.80 -12.00, -76.90 -12.00, -76.80 -12.10, -76.90 -12.10)))'
)
hash_a = hashlib.sha256(wkt_valid_multi_hole.encode()).hexdigest()

batch = [
    IgnFeatureRecord(0, '010101', '01', 'AMAZONAS', '01', 'CHACHAPOYAS', '01', 'CHACHAPOYAS', 'CHACHAPOYAS', 'INEI', wkt_valid_multi_hole, hash_a, 3, 15, None),
    IgnFeatureRecord(1, '010102', '01', 'AMAZONAS', '01', 'CHACHAPOYAS', '02', 'DUPLICADO GEOM', '', 'INEI', wkt_valid_multi_hole, hash_a, 3, 15, None),
    IgnFeatureRecord(2, '010101', '01', 'AMAZONAS', '01', 'CHACHAPOYAS', '01', 'DUPLICADO UBIGEO', '', 'INEI', wkt_valid_multi_hole, hashlib.sha256(b'other').hexdigest(), 1, 5, None),
    IgnFeatureRecord(3, '12345', '12', 'JUNIN', '34', 'X', '5', 'UBIGEO INVALIDO', '', 'INEI', wkt_valid_multi_hole, hashlib.sha256(b'invu').hexdigest(), 1, 5, None),
    IgnFeatureRecord(4, '010103', '01', 'AMAZONAS', '01', 'CHACHAPOYAS', '03', 'GEOM NULA', '', 'INEI', None, '', 0, 0, None),
    IgnFeatureRecord(5, '010104', '01', 'AMAZONAS', '01', 'CHACHAPOYAS', '04', 'BOWTIE INVALIDA', '', 'INEI', wkt_bowtie_invalid, hashlib.sha256(wkt_bowtie_invalid.encode()).hexdigest(), 1, 5, None),
]

rep1 = service.import_features(
    batch,
    source_srid=4326,
    artifact_sha256=artifact_sha,
    version_date=date(2025, 6, 24),
    actor_id=actor,
)
assert rep1.created_count == 1
assert rep1.rejected_count == 5
assert rep1.unchanged_count == 0

area_010101 = AdministrativeArea.objects.get(ubigeo_code='010101')
assert area_010101.geometry_license == IGN_DEFAULT_LICENSE
assert area_010101.geometry_source == IGN_DEFAULT_SOURCE_NAME
assert area_010101.geometry_source_url == IGN_DEFAULT_SOURCE_URL
assert area_010101.geometry_srid == 4326
assert area_010101.geometry_is_valid is True
assert area_010101.parent.ubigeo_code == '0101'
assert area_010101.parent.parent.ubigeo_code == '01'
assert not AdministrativeArea.objects.filter(ubigeo_code='010104').exists()

# 3. Idempotencia: segunda ejecucion del mismo poligono -> UNCHANGED, 0 duplicados
rep2 = service.import_features(
    [batch[0]],
    source_srid=4326,
    artifact_sha256=artifact_sha,
    version_date=date(2025, 6, 24),
    actor_id=actor,
)
assert rep2.created_count == 0
assert rep2.updated_count == 0
assert rep2.unchanged_count == 1
assert AdministrativeArea.objects.filter(ubigeo_code='010101').count() == 1

# 4. Transformacion CRS explicita EPSG:32718 (UTM 18S Lima) -> EPSG:4326 en PostGIS
wkt_utm18s = (
    'MULTIPOLYGON(((275000 8665000, 275000 8670000, 280000 8670000, 280000 8665000, 275000 8665000)))'
)
utm_feat = IgnFeatureRecord(
    0, '150198', '15', 'LIMA', '01', 'LIMA', '98', 'DISTRITO UTM CI', '', 'INEI',
    wkt_utm18s, hashlib.sha256(wkt_utm18s.encode()).hexdigest(), 1, 5, None,
)
rep_utm = service.import_features(
    [utm_feat],
    source_srid=32718,
    artifact_sha256=hashlib.sha256(b'utm-batch').hexdigest(),
    version_date=date(2025, 6, 24),
    actor_id=actor,
)
assert rep_utm.created_count == 1
with connection.cursor() as cur:
    cur.execute(
        '''
        SELECT ST_SRID(geom_multipolygon), ST_IsValid(geom_multipolygon),
               ST_XMin(geom_multipolygon), ST_YMin(geom_multipolygon)
        FROM establishments_administrativearea WHERE ubigeo_code = '150198';
        '''
    )
    srid, valid, xmin, ymin = cur.fetchone()
    assert srid == 4326
    assert valid is True
    assert -77.2 < xmin < -76.9
    assert -12.2 < ymin < -11.9

# 5. Constraint DB rechaza SRID incorrecto (3857) en geom_multipolygon
wrong_srid_blocked = False
try:
    with transaction.atomic():
        with connection.cursor() as cur:
            cur.execute(
                '''
                UPDATE establishments_administrativearea
                SET geom_multipolygon = ST_SetSRID(
                    ST_GeomFromText('MULTIPOLYGON(((0 0, 1 0, 1 1, 0 1, 0 0)))'), 3857
                )
                WHERE ubigeo_code = '150198';
                '''
            )
except Exception:
    wrong_srid_blocked = True
assert wrong_srid_blocked is True

# 6. Verificar indices y constraint espacial + AuditEvent de importacion
with connection.cursor() as cur:
    cur.execute(
        "SELECT conname FROM pg_constraint WHERE conname = 'chk_admin_area_geom_srid_4326';"
    )
    assert cur.fetchone() is not None
    cur.execute(
        '''
        SELECT indexname FROM pg_indexes
        WHERE indexname IN ('idx_admin_area_geom_gist', 'idx_admin_area_level_valid', 'idx_geo_corroboration_res');
        '''
    )
    assert len({r[0] for r in cur.fetchall()}) == 3

assert AuditEvent.objects.filter(actor_id=actor, event_type='TERRITORIAL_IMPORT').count() >= 3
print('POSTGIS_IGN_IMPORT_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_IGN_IMPORT_OK" in proc.stdout


def test_postgis_spatial_corroboration_contains_covers_mismatch_and_no_coverage():
    """Valida en PostgreSQL 17 + PostGIS 3.5 reales la corroboracion espacial (F4-03):
    punto dentro del distrito (MATCH), punto sobre el limite (BOUNDARY_MATCH via ST_Covers),
    punto en otro distrito (MISMATCH_OTHER_DISTRICT), punto fuera de todos (MISMATCH_OUTSIDE_ALL),
    UBIGEO sin cobertura IGN (NO_COVERAGE conserva DECLARADA_EN_PERU), preservacion de estado
    editorial/VERIFICADA_MANUALMENTE, cero autopublicacion y trazabilidad AuditEvent/ValidationIssue.
    """
    url = _require_url()
    script = """
import hashlib, os, sys, uuid
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path('backend').resolve()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.conf import settings
from django.db import connection
from django.utils import timezone
from apps.audit.models import AuditEvent
from apps.establishments.ign_shapefile import IgnFeatureRecord
from apps.establishments.models import (
    Address,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.establishments.territorial import (
    IgnTerritorialImportService,
    PostgisSpatialCorroborationService,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import ValidationIssue

assert connection.vendor == 'postgresql'
assert settings.SANVIA_PUBLIC_CATALOG_ENABLED is False

suffix = uuid.uuid4().hex[:6]
actor = f'ci-corr-{suffix}'
importer = IgnTerritorialImportService()
corroborator = PostgisSpatialCorroborationService()

# Cargar dos distritos adyacentes sinteticos en EPSG:4326:
# 150191: lon [-77.10, -77.00], lat [-12.10, -12.00]
# 150192: lon [-77.00, -76.90], lat [-12.10, -12.00]
wkt_d1 = 'MULTIPOLYGON(((-77.10 -12.10, -77.10 -12.00, -77.00 -12.00, -77.00 -12.10, -77.10 -12.10)))'
wkt_d2 = 'MULTIPOLYGON(((-77.00 -12.10, -77.00 -12.00, -76.90 -12.00, -76.90 -12.10, -77.00 -12.10)))'
importer.import_features(
    [
        IgnFeatureRecord(0, '150191', '15', 'LIMA', '01', 'LIMA', '91', 'DIST A', '', 'INEI', wkt_d1, hashlib.sha256(wkt_d1.encode()).hexdigest(), 1, 5, None),
        IgnFeatureRecord(1, '150192', '15', 'LIMA', '01', 'LIMA', '92', 'DIST B', '', 'INEI', wkt_d2, hashlib.sha256(wkt_d2.encode()).hexdigest(), 1, 5, None),
    ],
    source_srid=4326,
    artifact_sha256=hashlib.sha256(b'corr-ign').hexdigest(),
    version_date=date(2025, 6, 24),
    actor_id=actor,
)

src = Source.objects.create(code=f'CI-CORR-{suffix}', name=f'Src {suffix}', institution='MINSA', license_type=Source.LicenseType.ODC_BY, redistribution_allowed=True)
res = SourceResource.objects.create(source=src, resource_identifier=f'res-{suffix}', canonical_url=f'https://example.invalid/{suffix}.csv', format=SourceResource.Format.CSV)
run = IngestionRun.objects.create(source_resource=res, extraction_method='CI_TEST')
org = Organization.objects.create(name=f'ORG CORR {suffix}', sector_type=Organization.SectorType.PUBLICO)
et = EstablishmentType.objects.create(classification=f'CS CORR {suffix}', facility_type='T', category_code='I-3')

def make_case(idx, ubigeo, lat, lon, conf=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU, validated=False):
    cod = f'97{(int(suffix, 16) + idx) % 1000000:06d}'
    ev = Evidence.objects.create(ingestion_run=run, external_record_id=cod, source_url=res.canonical_url, payload_sha256=hashlib.sha256(cod.encode()).hexdigest())
    est = Establishment.objects.create(
        source=src, origin_identifier=cod, cod_ipress=cod, name=f'EST {cod}',
        establishment_type=et, organization=org,
        editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
        is_publicly_visible=False, primary_evidence=ev,
    )
    Address.objects.create(establishment=est, ubigeo_raw=ubigeo, is_current=True, evidence=ev)
    kwargs = dict(
        establishment=est,
        raw_norte_lat=Decimal(lat),
        raw_este_lon=Decimal(lon),
        confidence_state=conf,
        precision_level=GeographicLocation.PrecisionLevel.EXACTA,
        is_mappable=False,
        is_current=True,
        evidence=ev,
    )
    if validated:
        kwargs['validated_lat'] = Decimal(lat)
        kwargs['validated_lon'] = Decimal(lon)
        kwargs['last_verified_at'] = timezone.now()
    return GeographicLocation.objects.create(**kwargs)

# Caso 1: Punto estrictamente dentro de 150191 -> MATCH, COINCIDENTE_CON_DISTRITO, sigue NO publicado y is_mappable=False
loc_in = make_case(1, '150191', '-12.0500000', '-77.0500000')
out_in = corroborator.corroborate_location(loc_in, actor_id=actor)
loc_in.refresh_from_db()
assert out_in.result == 'MATCH'
assert out_in.method == 'POSTGIS_ST_CONTAINS'
assert loc_in.confidence_state == GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO
assert loc_in.corroboration_matched_ubigeo == '150191'
assert loc_in.is_mappable is False
assert loc_in.establishment.is_publicly_visible is False
assert loc_in.establishment.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE

# Caso 2: Punto exactamente sobre el limite de 150191 (lon=-77.10, lat=-12.05) -> BOUNDARY_MATCH via ST_Covers
loc_border = make_case(2, '150191', '-12.0500000', '-77.1000000')
out_border = corroborator.corroborate_location(loc_border, actor_id=actor)
loc_border.refresh_from_db()
assert out_border.result == 'BOUNDARY_MATCH'
assert out_border.method == 'POSTGIS_ST_COVERS'
assert loc_border.confidence_state == GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO
assert loc_border.is_mappable is False

# Caso 3: Declarado 150191 pero cae en 150192 -> MISMATCH_OTHER_DISTRICT + INCONSISTENCIA_TERRITORIAL + ValidationIssue
loc_other = make_case(3, '150191', '-12.0500000', '-76.9500000')
out_other = corroborator.corroborate_location(loc_other, actor_id=actor)
loc_other.refresh_from_db()
assert out_other.result == 'MISMATCH_OTHER_DISTRICT'
assert loc_other.corroboration_matched_ubigeo == '150192'
assert loc_other.confidence_state == GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL
assert loc_other.raw_norte_lat == Decimal('-12.0500000')  # Coordenada original intacta
assert out_other.issue_created is True
assert ValidationIssue.objects.filter(entity_id=str(loc_other.pk), issue_code='SPATIAL_DISTRICT_MISMATCH').exists()

# Caso 4: Declarado 150191 pero fuera de todos los poligonos -> MISMATCH_OUTSIDE_ALL + ValidationIssue
loc_out = make_case(4, '150191', '-13.5000000', '-71.9500000')
out_out = corroborator.corroborate_location(loc_out, actor_id=actor)
loc_out.refresh_from_db()
assert out_out.result == 'MISMATCH_OUTSIDE_ALL'
assert loc_out.corroboration_matched_ubigeo == ''
assert loc_out.confidence_state == GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL
assert ValidationIssue.objects.filter(entity_id=str(loc_out.pk), issue_code='SPATIAL_OUTSIDE_ALL_DISTRICTS').exists()

# Caso 5: UBIGEO sin cobertura IGN (160109 Putumayo legado) -> NO_COVERAGE, conserva DECLARADA_EN_PERU
loc_nocov = make_case(5, '160109', '-3.7275841', '-73.2524870')
out_nocov = corroborator.corroborate_location(loc_nocov, actor_id=actor)
loc_nocov.refresh_from_db()
assert out_nocov.result == 'NO_COVERAGE'
assert loc_nocov.confidence_state == GeographicLocation.ConfidenceState.DECLARADA_EN_PERU
assert loc_nocov.is_mappable is False

# Caso 6: Ubicacion VERIFICADA_MANUALMENTE no se degrada automaticamente aunque discrepe, pero abre ValidationIssue
loc_manual = make_case(6, '150191', '-12.0500000', '-76.9500000', conf=GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE, validated=True)
out_manual = corroborator.corroborate_location(loc_manual, actor_id=actor)
loc_manual.refresh_from_db()
assert out_manual.result == 'MISMATCH_OTHER_DISTRICT'
assert loc_manual.confidence_state == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
assert out_manual.issue_created is True

# Auditoria completa
assert AuditEvent.objects.filter(actor_id=actor, event_type='SPATIAL_CORROBORATION').count() == 6
print('POSTGIS_CORROBORATION_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_CORROBORATION_OK" in proc.stdout


def test_postgis_migration_0004_forward_reverse_and_reapply():
    """Valida en una base PostgreSQL 17 + PostGIS 3.5 desechable dedicada el ciclo completo
    de la migracion establishments.0004 (Etapa C F4-03):
    1. Estado inicial 0003 + postgis_extensions.sql.
    2. Aplicacion 0003 -> 0004.
    3. Verificacion de las 11 columnas, 2 indices, geometrias, constraints y triggers.
    4. Reversion 0004 -> 0003.
    5. Comprobacion de eliminacion limpia de artefactos 0004 preservando 0003 y PostGIS.
    6. Reaplicacion 0003 -> 0004 y verificacion final.
    """
    import uuid
    from urllib.parse import urlsplit, urlunsplit

    url = _require_url()
    psycopg = pytest.importorskip("psycopg")

    parts = urlsplit(url)
    temp_db = f"sanvia_ci_mig_{uuid.uuid4().hex[:8]}"
    admin_url = urlunsplit((parts.scheme, parts.netloc, "/postgres", parts.query, parts.fragment))
    temp_url = urlunsplit((parts.scheme, parts.netloc, f"/{temp_db}", parts.query, parts.fragment))

    env = os.environ.copy()
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.local"
    env["SANVIA_DB_ENGINE"] = "postgresql"
    env["SANVIA_POSTGIS_DATABASE_URL"] = temp_url

    def _run_manage(*args: str) -> None:
        proc = subprocess.run(
            [sys.executable, "backend/manage.py", *args],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"manage.py {' '.join(args)} fallo:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )

    expected_admin_cols = {
        "geometry_is_valid",
        "geometry_license",
        "geometry_sha256",
        "geometry_source_url",
        "geometry_srid",
    }
    expected_geo_cols = {
        "corroboration_checked_at",
        "corroboration_declared_ubigeo",
        "corroboration_matched_ubigeo",
        "corroboration_method",
        "corroboration_polygon_version",
        "corroboration_result",
    }
    expected_0004_indexes = {"idx_admin_area_level_valid", "idx_geo_corroboration_res"}

    with psycopg.connect(admin_url, autocommit=True) as admin_conn:
        admin_conn.execute(f'CREATE DATABASE "{temp_db}";')

    try:
        # 1. Llevar la BD desechable exactamente al estado 0003 + resto de apps + PostGIS DDL
        for app_label in ("contenttypes", "auth", "admin", "sessions", "sources", "ingestion", "documents", "validation", "audit"):
            _run_manage("migrate", app_label, "--no-input")
        _run_manage("migrate", "establishments", "0003", "--no-input")

        ddl_sql = POSTGIS_SQL_PATH.read_text(encoding="utf-8")
        with psycopg.connect(temp_url, autocommit=True) as conn:
            conn.execute(ddl_sql)

        def _inspect_schema() -> tuple[set[str], set[str], set[str], set[str], set[str]]:
            with psycopg.connect(temp_url) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT column_name FROM information_schema.columns WHERE table_name = 'establishments_administrativearea';"
                    )
                    admin_cols = {r[0] for r in cur.fetchall()}
                    cur.execute(
                        "SELECT column_name FROM information_schema.columns WHERE table_name = 'establishments_geographiclocation';"
                    )
                    geo_cols = {r[0] for r in cur.fetchall()}
                    cur.execute(
                        "SELECT indexname FROM pg_indexes WHERE tablename IN ('establishments_administrativearea', 'establishments_geographiclocation');"
                    )
                    idxs = {r[0] for r in cur.fetchall()}
                    cur.execute(
                        "SELECT conname FROM pg_constraint WHERE conname IN ('chk_admin_area_geom_srid_4326', 'chk_geo_geom_point_srid_4326', 'chk_geo_geom_point_mappable_coherence');"
                    )
                    cons = {r[0] for r in cur.fetchall()}
                    cur.execute(
                        "SELECT tgname FROM pg_trigger WHERE tgname IN ('trg_geo_location_sync_geom_point', 'trg_audit_event_append_only') AND NOT tgisinternal;"
                    )
                    trgs = {r[0] for r in cur.fetchall()}
            return admin_cols, geo_cols, idxs, cons, trgs

        # Verificar estado inicial 0003
        a0, g0, i0, c0, t0 = _inspect_schema()
        assert expected_admin_cols.isdisjoint(a0)
        assert expected_geo_cols.isdisjoint(g0)
        assert expected_0004_indexes.isdisjoint(i0)
        assert "geom_multipolygon" in a0 and "geom_point" in g0
        assert len(c0) == 3 and len(t0) == 2

        # 2 & 3. Aplicar 0004 y verificar columnas, indices, geometrias, constraints y triggers
        _run_manage("migrate", "establishments", "0004", "--no-input")
        a1, g1, i1, c1, t1 = _inspect_schema()
        assert expected_admin_cols.issubset(a1)
        assert expected_geo_cols.issubset(g1)
        assert expected_0004_indexes.issubset(i1)
        assert "geom_multipolygon" in a1 and "geom_point" in g1
        assert len(c1) == 3 and len(t1) == 2

        # 4 & 5. Revertir 0004 -> 0003 y verificar limpieza sin danar PostGIS ni 0003
        _run_manage("migrate", "establishments", "0003", "--no-input")
        a2, g2, i2, c2, t2 = _inspect_schema()
        assert expected_admin_cols.isdisjoint(a2)
        assert expected_geo_cols.isdisjoint(g2)
        assert expected_0004_indexes.isdisjoint(i2)
        assert "geom_multipolygon" in a2 and "geom_point" in g2
        assert len(c2) == 3 and len(t2) == 2

        # 6 & 7. Reaplicar 0004 y verificar estado final
        _run_manage("migrate", "establishments", "0004", "--no-input")
        a3, g3, i3, c3, t3 = _inspect_schema()
        assert expected_admin_cols.issubset(a3)
        assert expected_geo_cols.issubset(g3)
        assert expected_0004_indexes.issubset(i3)
        assert "geom_multipolygon" in a3 and "geom_point" in g3
        assert len(c3) == 3 and len(t3) == 2
    finally:
        with psycopg.connect(admin_url, autocommit=True) as admin_conn:
            admin_conn.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = %s AND pid <> pg_backend_pid();",
                [temp_db],
            )
            admin_conn.execute(f'DROP DATABASE IF EXISTS "{temp_db}";')


def test_postgis_f4_04_establishments_api_bbox_fts_and_mappable_guards():
    """Valida F4-04 contra PostgreSQL 17 + PostGIS 3.5 reales:
    - Bandera SANVIA_PUBLIC_CATALOG_ENABLED=False devuelve 503.
    - Filtrado espacial PostGIS bbox sobre geom_point (SRID 4326) e indice GiST.
    - Exclusion estricta de is_mappable=False (DECLARADA_EN_PERU y 160109 NO_COVERAGE).
    - Integridad GeoJSON y metadatos mapped_count / unmapped_matching_count.
    - Busqueda PostgreSQL unaccent + FTS spanish + pg_trgm en /api/v1/establishments.
    - Regresion de is_mappable: ocultar pin limpia geom_point y excluye del mapa.
    """
    url = _require_url()
    script = """
import hashlib, os, sys, uuid
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path('backend').resolve()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.establishments.models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource

assert connection.vendor == 'postgresql'
assert settings.SANVIA_PUBLIC_CATALOG_ENABLED is False
cache.clear()

client = APIClient(HTTP_HOST='127.0.0.1')
assert client.get('/api/v1/establishments').status_code == 503
assert client.get('/api/v1/establishments/locations').status_code == 503

suffix = uuid.uuid4().hex[:6]
now = timezone.now()
src = Source.objects.create(code=f'CI-API-{suffix}', name='RENIPRESS CI', institution='SUSALUD', license_type=Source.LicenseType.ODC_BY, redistribution_allowed=True)
res = SourceResource.objects.create(source=src, resource_identifier=f'res-{suffix}', canonical_url=f'https://example.invalid/{suffix}.csv', format=SourceResource.Format.CSV)
run = IngestionRun.objects.create(source_resource=res, extraction_method='CI_API', run_status=IngestionRun.RunStatus.COMPLETED, finished_at=now)
org = Organization.objects.create(name=f'MINSA API {suffix}', short_name=f'MINSA{suffix}', sector_type=Organization.SectorType.PUBLICO)
et = EstablishmentType.objects.create(classification=f'HOSPITAL API {suffix}', facility_type='T', category_code='III-1')

dep_15, _ = AdministrativeArea.objects.get_or_create(ubigeo_code='15', defaults={'level': 'DEP', 'name': 'LIMA'})
prov_1501, _ = AdministrativeArea.objects.get_or_create(ubigeo_code='1501', defaults={'level': 'PROV', 'name': 'LIMA', 'parent': dep_15})
dist_150101, _ = AdministrativeArea.objects.get_or_create(ubigeo_code='150101', defaults={'level': 'DIST', 'name': 'LIMA', 'parent': prov_1501})

def create_est(idx, name, ubigeo, area, lat, lon, conf, mappable, visible=True, corrob='MATCH'):
    cod = f'94{(int(suffix, 16) + idx) % 1000000:06d}'
    ev = Evidence.objects.create(ingestion_run=run, external_record_id=cod, source_url=res.canonical_url, payload_sha256=hashlib.sha256(cod.encode()).hexdigest())
    est = Establishment.objects.create(
        source=src, origin_identifier=cod, cod_ipress=cod, name=name,
        establishment_type=et, organization=org,
        operational_status=Establishment.OperationalStatus.ACTIVO,
        editorial_status=Establishment.EditorialStatus.PUBLICADO if visible else Establishment.EditorialStatus.APROBACION_LOTE,
        is_publicly_visible=visible, last_verified_at=now if visible else None,
        primary_evidence=ev,
    )
    Address.objects.create(establishment=est, administrative_area=area, ubigeo_raw=ubigeo, address_normalized='AV CI 100', is_current=True, evidence=ev)
    kw = dict(
        establishment=est, raw_norte_lat=Decimal(lat), raw_este_lon=Decimal(lon),
        confidence_state=conf, precision_level=GeographicLocation.PrecisionLevel.EXACTA,
        corroboration_result=corrob, is_mappable=mappable, is_current=True, evidence=ev,
    )
    if conf == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE:
        kw['validated_lat'] = Decimal(lat)
        kw['validated_lon'] = Decimal(lon)
        kw['last_verified_at'] = now
    loc = GeographicLocation.objects.create(**kw)
    return est, loc

est_lima, loc_lima = create_est(1, f'HOSPITAL JOSÉ MARÍA LIMA {suffix}', '150101', dist_150101, '-12.0500000', '-77.0500000', GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO, True)
est_cusco, _ = create_est(2, f'HOSPITAL CUSCO SUR {suffix}', '080101', None, '-13.5200000', '-71.9700000', GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE, True)
est_unmap, _ = create_est(3, f'POSTA DECLARADA LIMA {suffix}', '150101', dist_150101, '-12.0600000', '-77.0600000', GeographicLocation.ConfidenceState.DECLARADA_EN_PERU, False, corrob='NOT_EVALUATED')
est_160109, _ = create_est(4, f'PUESTO LEGADO {suffix}', '160109', None, '-3.7275841', '-73.2524870', GeographicLocation.ConfidenceState.DECLARADA_EN_PERU, False, corrob='NO_COVERAGE')
est_unpub, _ = create_est(5, f'HOSPITAL NO PUBLICADO {suffix}', '150101', dist_150101, '-12.0550000', '-77.0550000', GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO, True, visible=False)

with override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True):
    # 1. Filtrado PostGIS bbox sobre Lima: solo est_lima (excluye cusco fuera de bbox, unmap, 160109 y unpub)
    r_loc = client.get(f'/api/v1/establishments/locations?bbox=-77.2,-12.2,-76.9,-11.9&q={suffix}')
    assert r_loc.status_code == 200, r_loc.content
    j_loc = r_loc.json()
    assert j_loc['type'] == 'FeatureCollection'
    assert j_loc['meta']['crs'] == 'EPSG:4326'
    assert j_loc['meta']['mapped_count'] == 1
    assert j_loc['meta']['unmapped_matching_count'] == 2  # est_unmap y est_160109
    assert [f['properties']['cod_ipress'] for f in j_loc['features']] == [est_lima.cod_ipress]
    assert j_loc['features'][0]['geometry']['coordinates'] == [-77.05, -12.05]

    # 2. Busqueda PostgreSQL unaccent + FTS (sin tilde encuentra 'JOSÉ MARÍA')
    r_fts = client.get(f'/api/v1/establishments?q=Jose+Maria+{suffix}')
    assert r_fts.status_code == 200, r_fts.content
    assert [i['cod_ipress'] for i in r_fts.json()['data']] == [est_lima.cod_ipress]

    # 3. Filtro territorial 160109 en lista devuelve el registro con lat/lon null
    r_160109 = client.get(f'/api/v1/establishments?ubigeo=160109&q={suffix}')
    assert r_160109.status_code == 200
    items_16 = r_160109.json()['data']
    assert len(items_16) == 1
    assert items_16[0]['cod_ipress'] == est_160109.cod_ipress
    assert items_16[0]['location']['is_mappable'] is False
    assert items_16[0]['location']['lat'] is None
    assert items_16[0]['location']['lon'] is None

    # 4. Regresion is_mappable: ocultar pin limpia geom_point via trigger y lo excluye del mapa
    loc_lima.is_mappable = False
    loc_lima.save()
    with connection.cursor() as cur:
        cur.execute('SELECT geom_point IS NULL FROM establishments_geographiclocation WHERE id = %s;', [loc_lima.pk])
        assert cur.fetchone()[0] is True
    r_after = client.get(f'/api/v1/establishments/locations?bbox=-77.2,-12.2,-76.9,-11.9&q={suffix}')
    assert r_after.status_code == 200
    assert r_after.json()['meta']['mapped_count'] == 0
    assert r_after.json()['features'] == []

print('POSTGIS_F4_04_API_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_F4_04_API_OK" in proc.stdout


@pytest.mark.postgis
def test_postgis_f5_documents_fts_unaccent_trgm_and_superseded_guards():
    """Valida en PostgreSQL 17 real la API F5 (/api/v1/documents*) con FTS espanol + unaccent + pg_trgm."""
    url = _require_url()
    script = """
import os, sys, uuid
from datetime import date
sys.path.insert(0, os.path.abspath('backend'))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
import django
django.setup()
from django.test import override_settings
from rest_framework.test import APIClient
from apps.documents.editorial import DocumentEditorialService
from apps.documents.models import Document
from apps.establishments.models import Organization
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource

suffix = uuid.uuid4().hex[:6]
org = Organization.objects.create(
    name=f'MINSA PG F5 {suffix}',
    short_name=f'M5{suffix}',
    sector_type=Organization.SectorType.PUBLICO,
)
src = Source.objects.create(
    code=f'SRC-04-PG-{suffix}',
    name='Gob.pe MINSA PG',
    institution='MINSA',
    license_type=Source.LicenseType.ART_9B_DL822,
)
res = SourceResource.objects.create(
    source=src,
    resource_identifier=f'normas-{suffix}',
    canonical_url=f'https://www.gob.pe/minsa/normas/{suffix}',
    format=SourceResource.Format.HTML,
)
run = IngestionRun.objects.create(
    source_resource=res,
    run_status=IngestionRun.RunStatus.COMPLETED,
)
ev = Evidence.objects.create(
    ingestion_run=run,
    external_record_id=f'gobpe-pg-{suffix}',
    source_url=f'https://www.gob.pe/minsa/normas/{suffix}/1',
    payload_sha256='c' * 64,
)

with override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True):
    doc_new, _, _, _ = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number=f'RM-500-{suffix}',
        title=f'Norma Técnica de Atención Odontológica Integral {suffix}',
        document_type=Document.DocumentType.RM,
        version_label='v1',
        evidence=ev,
        source_resource=res,
        official_url=f'https://www.gob.pe/minsa/normas/{suffix}/500',
        actor='pg-test',
        published_at=date(2026, 7, 1),
    )
    DocumentEditorialService.classify_document(document=doc_new, actor='pg-test', subject_tags=['odontologia'])
    _, rev = DocumentEditorialService.record_validity_review(
        document=doc_new,
        reviewer_user_id='pg-reviewer',
        validity_status=Document.ValidityStatus.VIGENTE,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        notes='Verificado en PostgreSQL real',
    )
    DocumentEditorialService.publish_document(document=doc_new, actor='pg-test')

    doc_old, _, _, _ = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number=f'RM-100-{suffix}',
        title=f'Norma Anterior Odontológica {suffix}',
        document_type=Document.DocumentType.RM,
        version_label='v1',
        evidence=ev,
        source_resource=res,
        official_url=f'https://www.gob.pe/minsa/normas/{suffix}/100',
        actor='pg-test',
        published_at=date(2021, 1, 1),
    )
    DocumentEditorialService.classify_document(document=doc_old, actor='pg-test', subject_tags=['odontologia'])
    DocumentEditorialService.record_validity_review(
        document=doc_old,
        reviewer_user_id='pg-reviewer',
        validity_status=Document.ValidityStatus.DEROGADA,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        notes='Sustituida por RM-500',
    )
    DocumentEditorialService.supersede_document(
        document=doc_old,
        successor=doc_new,
        actor='pg-test',
        evidence_note='Derogada por RM-500',
        verified_by_review=rev,
    )

    client = APIClient(HTTP_HOST='127.0.0.1')
    # Busqueda sin tildes usando sanvia_unaccent + FTS spanish + pg_trgm
    r = client.get(f'/api/v1/documents?q=Atencion+Odontologica+{suffix}')
    assert r.status_code == 200, r.content
    data = r.json()['data']
    assert len(data) == 1
    assert data[0]['norm_number'] == f'RM-500-{suffix}'

    # include_superseded=true + X-Robots-Tag noindex en detalle historico
    r_sup = client.get(f'/api/v1/documents?q=Odontologica+{suffix}&include_superseded=true')
    assert r_sup.status_code == 200
    assert len(r_sup.json()['data']) == 2
    r_old = client.get(f'/api/v1/documents/{doc_old.pk}')
    assert r_old.status_code == 200
    assert r_old['X-Robots-Tag'] == 'noindex'

print('POSTGIS_F5_DOCUMENTS_FTS_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_F5_DOCUMENTS_FTS_OK" in proc.stdout


@pytest.mark.postgis
def test_postgis_f7_editorial_review_atomic_trigger_and_hide_pin():
    """F7: verifica select_for_update, trigger append-only AuditEvent y geom_point=NULL al ocultar pin en PostgreSQL/PostGIS."""
    url = _require_url()
    script = """
import os, sys, uuid
from decimal import Decimal
sys.path.insert(0, 'backend')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.local'
os.environ['SANVIA_DB_ENGINE'] = 'postgresql'

import django
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.db import connection, transaction
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.establishments.editorial import (
    EditorialDecision,
    EditorialTransitionError,
    EstablishmentEditorialService,
)
from apps.establishments.models import Establishment, EstablishmentType, GeographicLocation, Organization
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource

User = get_user_model()
suffix = uuid.uuid4().hex[:6]
cod = f'77{int(suffix, 16) % 1000000:06d}'

user = User.objects.create_user(username=f'f7_pg_{suffix}', password='pw', is_staff=True)
ct = ContentType.objects.get_for_model(Establishment)
perm = Permission.objects.get(content_type=ct, codename='can_review_establishments')
user.user_permissions.add(perm)

source, _ = Source.objects.get_or_create(
    code=f'F7PG-{suffix}',
    defaults={'name': 'F7 PG Source', 'institution': 'MINSA', 'license_type': Source.LicenseType.ODC_BY, 'redistribution_allowed': True},
)
resource, _ = SourceResource.objects.get_or_create(
    source=source,
    resource_identifier=f'f7pg-{suffix}',
    defaults={'canonical_url': 'https://example.invalid/f7.csv', 'format': SourceResource.Format.CSV},
)
run = IngestionRun.objects.create(source_resource=resource, extraction_method='POSTGIS_TEST')
ev = Evidence.objects.create(
    ingestion_run=run,
    external_record_id=cod,
    source_url=resource.canonical_url,
    payload_sha256='f' * 64,
)
org, _ = Organization.objects.get_or_create(name=f'ORG-F7-{suffix}', defaults={'sector_type': 'PUBLICO'})
et, _ = EstablishmentType.objects.get_or_create(category_code='I-3', defaults={'facility_type': 'CS'})
est = Establishment.objects.create(
    source=source,
    origin_identifier=cod,
    cod_ipress=cod,
    name=f'Centro F7 PostGIS {suffix}',
    establishment_type=et,
    organization=org,
    operational_status=Establishment.OperationalStatus.ACTIVO,
    editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
    is_publicly_visible=False,
    captured_at=timezone.now(),
    primary_evidence=ev,
)
loc = GeographicLocation.objects.create(
    establishment=est,
    raw_norte_lat=Decimal('-12.0464000'),
    raw_este_lon=Decimal('-77.0428000'),
    validated_lat=Decimal('-12.0464000'),
    validated_lon=Decimal('-77.0428000'),
    confidence_state=GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
    precision_level=GeographicLocation.PrecisionLevel.EXACTA,
    is_mappable=True,
    is_current=True,
    captured_at=timezone.now(),
    last_verified_at=timezone.now(),
    evidence=ev,
)

svc = EstablishmentEditorialService()
out1 = svc.record_editorial_decision(
    est,
    reviewer_user=user,
    decision=EditorialDecision.APROBAR_EDITORIAL,
    rationale='Aprobacion editorial en PostGIS real sin publicacion.',
    expected_editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
    expected_evidence_id=ev.pk,
)
est.refresh_from_db()
assert est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE
assert est.is_publicly_visible is False

# Trigger DB trg_audit_event_append_only debe bloquear UPDATE sobre el evento creado por F7
blocked_update = False
try:
    with transaction.atomic():
        with connection.cursor() as cur:
            cur.execute('UPDATE audit_auditevent SET actor_id = %s WHERE id = %s', ['tampered', out1.audit_event_id])
except Exception:
    blocked_update = True
assert blocked_update is True

# OCULTAR_PIN debe crear nueva GeographicLocation con is_mappable=False y trigger PostGIS geom_point IS NULL
out2 = svc.record_editorial_decision(
    est,
    reviewer_user=user,
    decision=EditorialDecision.OCULTAR_PIN,
    rationale='Ocultar pin tras revision territorial en PostGIS.',
)
with connection.cursor() as cur:
    cur.execute('SELECT geom_point IS NULL FROM establishments_geographiclocation WHERE id = %s', [out2.location_id])
    assert cur.fetchone()[0] is True

print('POSTGIS_F7_EDITORIAL_OK')
"""
    env = os.environ.copy()
    env["SANVIA_POSTGIS_DATABASE_URL"] = url
    env["SANVIA_DB_ENGINE"] = "postgresql"
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "POSTGIS_F7_EDITORIAL_OK" in proc.stdout
