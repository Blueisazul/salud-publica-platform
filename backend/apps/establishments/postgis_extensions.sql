-- =============================================================================
-- SANVIA — Extensiones PostgreSQL + PostGIS + FTS/unaccent/pg_trgm + AuditEvent/Geo DB guards
-- Referencia: ADR-03, ADR-04, ADR-05, ADR-06 y ADR-11 (endurecido en F4-02).
-- Destino EXCLUSIVO: PostgreSQL + PostGIS reales (validado en CI PostgreSQL 17 + PostGIS 3.5).
-- NO ejecutar sobre SQLite.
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

CREATE INDEX IF NOT EXISTS idx_geo_location_mappable_current_gist
    ON establishments_geographiclocation USING GIST (geom_point)
    WHERE is_mappable = TRUE AND is_current = TRUE;

-- 3b. Sincronizacion transaccional unica de geom_point en PostGIS (ADR-03 / ADR-04 / F4-02)
-- Reglas estrictas:
-- - SRID 4326 (WGS84), orden ST_MakePoint(longitud, latitud) respetando NORTE=latitud / ESTE=longitud.
-- - Solo genera geometria cuando is_mappable=TRUE y confidence_state es VERIFICADA_MANUALMENTE
--   o COINCIDENTE_CON_DISTRITO (DECLARADA_EN_PERU y estados de error siempre dejan geom_point=NULL).
-- - Limpia geom_point automaticamente al degradar/ocultar o invalidar una ubicacion.
-- - Lanza excepcion transaccional si is_mappable=TRUE carece de coordenadas validas dentro de Peru.
CREATE OR REPLACE FUNCTION sanvia_sync_geographic_location_geom_point()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    eff_lat numeric(10, 7);
    eff_lon numeric(10, 7);
BEGIN
    IF NEW.is_mappable IS TRUE THEN
        IF NEW.confidence_state NOT IN ('VERIFICADA_MANUALMENTE', 'COINCIDENTE_CON_DISTRITO') THEN
            RAISE EXCEPTION
                'geom_point rechazado: estado % no es elegible para ser mapeable.',
                NEW.confidence_state;
        END IF;

        IF NEW.crosses_ubigeo IS TRUE THEN
            RAISE EXCEPTION
                'geom_point rechazado: ubicacion con crosses_ubigeo=TRUE no puede ser mapeable.';
        END IF;

        IF NEW.confidence_state = 'VERIFICADA_MANUALMENTE' THEN
            eff_lat := NEW.validated_lat;
            eff_lon := NEW.validated_lon;
        ELSE
            eff_lat := COALESCE(NEW.validated_lat, NEW.raw_norte_lat);
            eff_lon := COALESCE(NEW.validated_lon, NEW.raw_este_lon);
        END IF;

        IF eff_lat IS NULL OR eff_lon IS NULL THEN
            RAISE EXCEPTION
                'geom_point rechazado: is_mappable=TRUE requiere coordenadas elegibles no nulas.';
        END IF;

        IF eff_lat = 0 AND eff_lon = 0 THEN
            RAISE EXCEPTION
                'geom_point rechazado: coordenada nula (0, 0) invalida.';
        END IF;

        IF eff_lat < -18.5 OR eff_lat > 0.1 OR eff_lon < -81.5 OR eff_lon > -68.5 THEN
            RAISE EXCEPTION
                'geom_point rechazado: coordenada (lat=%, lon=%) fuera del bounding box de Peru.',
                eff_lat, eff_lon;
        END IF;

        -- PostGIS ST_MakePoint(X=longitud, Y=latitud) con SRID 4326
        NEW.geom_point := ST_SetSRID(
            ST_MakePoint(eff_lon::double precision, eff_lat::double precision),
            4326
        );
    ELSE
        NEW.geom_point := NULL;
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_geo_location_sync_geom_point ON establishments_geographiclocation;
CREATE TRIGGER trg_geo_location_sync_geom_point
    BEFORE INSERT OR UPDATE ON establishments_geographiclocation
    FOR EACH ROW
    EXECUTE FUNCTION sanvia_sync_geographic_location_geom_point();

-- Restricciones espaciales en PostgreSQL sobre geom_multipolygon y geom_point (idempotentes)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chk_admin_area_geom_srid_4326'
    ) THEN
        ALTER TABLE establishments_administrativearea
            ADD CONSTRAINT chk_admin_area_geom_srid_4326
            CHECK (
                geom_multipolygon IS NULL
                OR (
                    ST_SRID(geom_multipolygon) = 4326
                    AND ST_IsValid(geom_multipolygon)
                    AND NOT ST_IsEmpty(geom_multipolygon)
                )
            );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chk_geo_geom_point_srid_4326'
    ) THEN
        ALTER TABLE establishments_geographiclocation
            ADD CONSTRAINT chk_geo_geom_point_srid_4326
            CHECK (
                geom_point IS NULL
                OR (ST_SRID(geom_point) = 4326 AND ST_IsValid(geom_point))
            );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chk_geo_geom_point_mappable_coherence'
    ) THEN
        ALTER TABLE establishments_geographiclocation
            ADD CONSTRAINT chk_geo_geom_point_mappable_coherence
            CHECK (
                (is_mappable = FALSE AND geom_point IS NULL)
                OR (
                    is_mappable = TRUE
                    AND geom_point IS NOT NULL
                    AND confidence_state IN ('VERIFICADA_MANUALMENTE', 'COINCIDENTE_CON_DISTRITO')
                )
            );
    END IF;
END;
$$;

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
