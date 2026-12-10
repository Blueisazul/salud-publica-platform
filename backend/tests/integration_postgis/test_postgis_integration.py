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
                INSERT INTO establishments_administrativearea (ubigeo_code, level, name, geometry_source, geom_multipolygon)
                VALUES (
                    '150199',
                    'DIST',
                    'DISTRITO CI SINTETICO',
                    'SYNTHETIC_CI',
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
