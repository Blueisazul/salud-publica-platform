-- =============================================================================
-- SANVIA — Extensiones PostgreSQL + PostGIS + FTS/unaccent/pg_trgm + AuditEvent DB guard
-- Referencia: ADR-03, ADR-04, ADR-05, ADR-06 y ADR-11.
-- Destino EXCLUSIVO: PostgreSQL + PostGIS reales.
-- NO ejecutar sobre SQLite. Estado actual: PENDIENTE DE VALIDACION REAL contra
-- una instancia PostgreSQL + PostGIS autorizada y aislada.
-- =============================================================================

-- 1. Extensiones oficiales (ADR-03 / ADR-05)
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- 2. Columnas espaciales canonicas (EPSG:4326 / WGS84) definidas en data-model.md
ALTER TABLE establishments_administrativearea
    ADD COLUMN IF NOT EXISTS geom_multipolygon geometry(MultiPolygon, 4326);

ALTER TABLE establishments_geographiclocation
    ADD COLUMN IF NOT EXISTS geom_point geometry(Point, 4326);

-- 3. Indices espaciales GiST (ADR-03 / ADR-04)
CREATE INDEX IF NOT EXISTS idx_admin_area_geom_gist
    ON establishments_administrativearea USING GIST (geom_multipolygon);

CREATE INDEX IF NOT EXISTS idx_geo_location_point_gist
    ON establishments_geographiclocation USING GIST (geom_point);

-- 4. Funcion inmutable auxiliar para FTS + unaccent en espanol (ADR-05)
CREATE OR REPLACE FUNCTION sanvia_unaccent(text)
RETURNS text
LANGUAGE sql
IMMUTABLE PARALLEL SAFE STRICT
AS $$
    SELECT public.unaccent('public.unaccent', $1);
$$;

-- 5. Indices Full Text Search (spanish + unaccent) e indices trigrama pg_trgm (ADR-05)
CREATE INDEX IF NOT EXISTS idx_establishment_name_fts
    ON establishments_establishment
    USING GIN (to_tsvector('spanish', sanvia_unaccent(coalesce(name, ''))));

CREATE INDEX IF NOT EXISTS idx_establishment_name_trgm
    ON establishments_establishment
    USING GIN (sanvia_unaccent(coalesce(name, '')) gin_trgm_ops);

CREATE INDEX IF NOT EXISTS idx_document_fts
    ON documents_document
    USING GIN (
        to_tsvector(
            'spanish',
            sanvia_unaccent(coalesce(title, '') || ' ' || coalesce(norm_number, ''))
        )
    );

CREATE INDEX IF NOT EXISTS idx_document_title_trgm
    ON documents_document
    USING GIN (sanvia_unaccent(coalesce(title, '')) gin_trgm_ops);

CREATE INDEX IF NOT EXISTS idx_document_norm_number_trgm
    ON documents_document
    USING GIN (sanvia_unaccent(coalesce(norm_number, '')) gin_trgm_ops);

-- 6. Endurecimiento append-only en base de datos para AuditEvent (ADR-06 / ADR-11)
-- Complementa las guardas ORM de apps/audit/models.py frente a SQL directo del rol app.
CREATE OR REPLACE FUNCTION sanvia_block_audit_event_mutation()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'audit_auditevent es append-only: operacion % prohibida.', TG_OP;
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_event_append_only ON audit_auditevent;
CREATE TRIGGER trg_audit_event_append_only
    BEFORE UPDATE OR DELETE ON audit_auditevent
    FOR EACH ROW
    EXECUTE FUNCTION sanvia_block_audit_event_mutation();

-- Plantilla de privilegios de rol de aplicacion (ejecutar por el DBA/propietario al aprovisionar):
--   REVOKE UPDATE, DELETE, TRUNCATE ON TABLE audit_auditevent FROM sanvia_app;
--   GRANT SELECT, INSERT ON TABLE audit_auditevent TO sanvia_app;
--   REVOKE UPDATE, DELETE, TRUNCATE ON TABLE ingestion_evidence FROM sanvia_app;
--   GRANT SELECT, INSERT ON TABLE ingestion_evidence TO sanvia_app;
--   REVOKE DELETE, TRUNCATE ON TABLE ingestion_ingestionrun FROM sanvia_app;
--   GRANT SELECT, INSERT, UPDATE ON TABLE ingestion_ingestionrun TO sanvia_app;
