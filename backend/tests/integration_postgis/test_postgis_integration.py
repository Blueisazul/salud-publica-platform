r"""Pruebas reales de integracion PostgreSQL + PostGIS + FTS/unaccent/pg_trgm + AuditEvent DB.

IMPORTANTE (ADR-03 / ADR-05 / ADR-11):
Estas pruebas NUNCA se simulan en SQLite ni con mocks. Solo se ejecutan contra
una instancia real de PostgreSQL + PostGIS aislada y autorizada mediante
SANVIA_POSTGIS_DATABASE_URL.

Instrucciones reproducibles cuando exista una base de pruebas PostgreSQL + PostGIS:
  1. Instalar extra postgres: .\.venv\Scripts\python.exe -m pip install "psycopg[binary]==3.3.9"
  2. Crear una base de pruebas vacia dedicada (NUNCA una base con datos del propietario)
     con la extension PostGIS instalada.
  3. Definir:
       $env:SANVIA_DB_ENGINE = "postgresql"
       $env:SANVIA_POSTGIS_DATABASE_URL = "postgresql://usuario:clave@127.0.0.1:5432/sanvia_test"
  4. Aplicar migraciones y DDL:
       .\.venv\Scripts\python.exe backend\manage.py migrate
       psql "$env:SANVIA_POSTGIS_DATABASE_URL" -f backend/apps/establishments/postgis_extensions.sql
  5. Ejecutar:
       .\.venv\Scripts\python.exe -m pytest -m postgis -v
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

POSTGIS_URL = os.environ.get("SANVIA_POSTGIS_DATABASE_URL", "").strip()
POSTGIS_SQL_PATH = (
    Path(__file__).resolve().parents[2]
    / "apps"
    / "establishments"
    / "postgis_extensions.sql"
)

pytestmark = [
    pytest.mark.postgis,
    pytest.mark.skipif(
        not POSTGIS_URL,
        reason=(
            "PENDIENTE DE VALIDACION REAL: PostgreSQL + PostGIS no disponible/autorizado "
            "para pruebas (SANVIA_POSTGIS_DATABASE_URL no definida). No se simula en SQLite."
        ),
    ),
]


def test_postgis_extensions_spatial_types_gist_and_st_contains():
    """Valida extensiones, tipos geometry(4326), GiST, ST_IsValid, ST_Contains y bbox."""
    psycopg = pytest.importorskip("psycopg")
    with psycopg.connect(POSTGIS_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT PostGIS_Version();")
            assert cur.fetchone()[0]

            cur.execute(
                "SELECT extname FROM pg_extension "
                "WHERE extname IN ('postgis', 'unaccent', 'pg_trgm');"
            )
            installed = {row[0] for row in cur.fetchall()}
            assert {"postgis", "unaccent", "pg_trgm"}.issubset(installed)

            # Verificar ST_IsValid, ST_Contains y bbox en EPSG:4326 con poligono sintetico
            cur.execute(
                """
                WITH poly AS (
                    SELECT ST_SetSRID(
                        ST_GeomFromText('MULTIPOLYGON(((-77.10 -12.10, -77.00 -12.10, -77.00 -12.00, -77.10 -12.00, -77.10 -12.10)))'),
                        4326
                    ) AS geom
                ),
                pt_inside AS (
                    SELECT ST_SetSRID(ST_MakePoint(-77.0428, -12.0464), 4326) AS geom
                ),
                pt_outside AS (
                    SELECT ST_SetSRID(ST_MakePoint(-71.9675, -13.5320), 4326) AS geom
                )
                SELECT
                    ST_IsValid(poly.geom),
                    ST_Contains(poly.geom, pt_inside.geom),
                    ST_Contains(poly.geom, pt_outside.geom),
                    pt_inside.geom && ST_MakeEnvelope(-77.10, -12.10, -77.00, -12.00, 4326)
                FROM poly, pt_inside, pt_outside;
                """
            )
            is_valid, inside, outside, in_bbox = cur.fetchone()
            assert is_valid is True
            assert inside is True
            assert outside is False
            assert in_bbox is True


def test_postgresql_fts_unaccent_and_pg_trgm_spanish_search():
    """Valida FTS spanish, unaccent con tildes, pg_trgm parcial y resultados vacios."""
    psycopg = pytest.importorskip("psycopg")
    with psycopg.connect(POSTGIS_URL) as conn:
        with conn.cursor() as cur:
            # FTS + unaccent con tildes y caracteres espanoles
            cur.execute(
                """
                SELECT to_tsvector('spanish', public.unaccent('Hospital Médico Pediátrico'))
                       @@ websearch_to_tsquery('spanish', public.unaccent('medico pediatrico'));
                """
            )
            assert cur.fetchone()[0] is True

            # Consulta parcial / tolerancia tipografica con pg_trgm
            cur.execute(
                """
                SELECT similarity(
                    public.unaccent('Centro de Salud Materno Infantil'),
                    public.unaccent('Centro Salut Materno')
                );
                """
            )
            assert cur.fetchone()[0] > 0.3

            # Caso de resultado vacio
            cur.execute(
                """
                SELECT to_tsvector('spanish', public.unaccent('Hospital General'))
                       @@ websearch_to_tsquery('spanish', public.unaccent('termino_inexistente_xyz'));
                """
            )
            assert cur.fetchone()[0] is False


def test_postgresql_ddl_indexes_and_audit_trigger_enforced():
    """Valida que los indices GiST/GIN y el trigger append-only existen en BD real."""
    psycopg = pytest.importorskip("psycopg")
    assert POSTGIS_SQL_PATH.exists()
    with psycopg.connect(POSTGIS_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT indexname FROM pg_indexes
                WHERE indexname IN (
                    'idx_admin_area_geom_gist',
                    'idx_geo_location_point_gist',
                    'idx_establishment_name_fts',
                    'idx_establishment_name_trgm',
                    'idx_document_fts',
                    'idx_document_title_trgm',
                    'idx_document_norm_number_trgm'
                );
                """
            )
            found = {row[0] for row in cur.fetchall()}
            assert len(found) == 7

            cur.execute(
                """
                SELECT tgname FROM pg_trigger
                WHERE tgname = 'trg_audit_event_append_only' AND NOT tgisinternal;
                """
            )
            assert cur.fetchone() is not None
