# Backend Modular, Pipeline de Ingesta y Endurecimiento Geoespacial — SANVIA (Fases F3–F4)

> **Estado (`2026-12-12`):** Fase **F3 `COMPLETADA Y VERIFICADA`**; Fase **F4 `PARCIAL`**: **`F4-01` `COMPLETADA Y VERIFICADA`** ([F4-readiness-audit.md](../docs/audits/F4-readiness-audit.md)), **`F4-02` `COMPLETADA Y VERIFICADA`** ([PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) `294772a`, CI `48574327731`, [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md), respaldo documental en [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4), [F4-02-CIERRE-AUDIT.md](../docs/audits/F4-02-CIERRE-AUDIT.md)) y **`F4-03` `COMPLETADA Y VERIFICADA`** ([PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) `d6ffc96`, CI post-merge [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343), validación `1,891/1,891` [`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225), inspección visual QGIS `3.44.16-Solothurn` LTR, [F4-03-ign-territorial-audit.md](../docs/audits/F4-03-ign-territorial-audit.md): `69 passed, 2 skipped` + `8/8` `@pytest.mark.postgis` `PASSED`, `1,891/1,891` `ST_IsValid = TRUE` y `0` solapamientos 2D). **Catálogo público estrictamente deshabilitado (`SANVIA_PUBLIC_CATALOG_ENABLED = False`), `DECLARADA_EN_PERU` no mapeable, sin despliegues ni publicación ciudadana.**

---

## 1. Arquitectura modular (`backend/`)

```text
backend/
├── manage.py
├── requirements.lock                     # Versiones fijadas reproducibles (Windows Python 3.13)
├── config/
│   ├── settings/{base,local,test,production}.py
│   ├── urls.py                           # Solo /api/v1/health/ y /admin/ aislado
│   ├── asgi.py / wsgi.py
├── apps/
│   ├── sources/                          # Entidades 1-2: Source, SourceResource
│   ├── ingestion/                        # Entidades 3-4: IngestionRun, Evidence (+ factual_metadata_json; Admin solo lectura)
│   │   ├── connectors/                   # Desacoplados del ORM: SourceConnector, PoliteHttpClient, RenipressPndaConnector (SRC-01), GobPeMinsaConnector (SRC-04), SyntheticFixtureConnector
│   │   ├── management/commands/          # ingest_renipress_staging, ingest_gobpe_minsa_staging, promote_staging_records, check_source_freshness
│   │   ├── pipeline.py                   # StagingIngestionPipeline (idempotencia SHA-256/304, staging estricto y reprocesamiento factual SRC-04)
│   │   ├── promotion.py                  # StagingPromotionService (promocion controlada con Review, proteccion de curados y reversibilidad auditable)
│   │   └── freshness.py                  # SourceFreshnessChecker (comprobacion basica de frescura ADR-09 / DEC-14)
│   ├── establishments/                   # Entidades 5-10 + editorial.py (Capa 2->3) + Admin solo lectura + postgis_extensions.sql (sync geom_point)
│   ├── documents/                        # Entidades 11-14 (4 dimensiones de estado + Opción 1 SUSTITUIDO)
│   ├── validation/                       # Entidades 15-16: ValidationIssue, Review (Admin solo lectura) + schemas.py + geo_quality.py (F4-02)
│   └── audit/                            # Entidad 17: AuditEvent append-only (guardas de aplicación)
└── tests/
    ├── fixtures/                         # Fixtures 100% sintéticos (sin datos sanitarios ni personales)
    ├── unit/                             # Lógica no espacial y arranque DRF
    ├── models/                           # 17 entidades, relaciones y reglas de negocio
    ├── connectors/                       # HTTP simulado (httpx.MockTransport, robots.txt, 304, reintentos)
    ├── pipeline/                         # Ingesta offline, SHA-256, idempotencia y aislamiento staging
    ├── audit/                            # Inmutabilidad append-only de AuditEvent
    └── integration_postgis/              # Pruebas reales PostgreSQL+PostGIS (omitidas si no hay instancia)
```

---

## 2. Contrato `SourceConnector` (`ADR-09`)

Todo conector desacoplado implementa [backend/apps/ingestion/connectors/base.py](./apps/ingestion/connectors/base.py):

`fetch_metadata() → download_or_collect() → parse_to_staging() → validate() → emit_run_report()`

Reglas comunes implementadas en [http_client.py](./apps/ingestion/connectors/http_client.py):
- `User-Agent` identificable de SANVIA (`SANVIA_CONNECTOR_USER_AGENT`).
- Timeout acotado (`1–30 s`, por defecto `20 s`).
- Máximo `3` reintentos con *backoff* exponencial + *jitter* únicamente ante `429`, `5xx` y `TimeoutException` (nunca en `400`/`403`/`404`).
- Concurrencia máxima de `1` solicitud simultánea por dominio.
- Verificación de `robots.txt` y `Crawl-delay`, imponiendo mínimo `>= 5.0 s` en `gob.pe` / `*.gob.pe`.
- Cabeceras condicionales `If-None-Match` (`ETag`) e `If-Modified-Since` (`Last-Modified`) con soporte HTTP `304`, más verificación de integridad por `SHA-256`.
- **Aislamiento de staging:** `StagingIngestionPipeline` deja siempre `approval_status = 'PENDING'` y nunca crea ni publica registros ciudadanos.
- **Conector real `SRC-01` (RENIPRESS / PNDA):** [renipress.py](./apps/ingestion/connectors/renipress.py) y [connector-src01-renipress.md](../docs/architecture/connector-src01-renipress.md). Descarga streaming con `PoliteHttpClient.download_to_file()`, validación de dominio/HTTPS en redirecciones, verificación de licencia `ODC-By`, exclusión de `IMAGEN_1..3` y preservación de artefactos crudos bajo `backend/var/` (excluido de Git).

```powershell
# Ejecucion controlada de SRC-01 hacia staging (offline sobre CSV local)
$env:DJANGO_SETTINGS_MODULE = "config.settings.local"
.\.venv\Scripts\python.exe backend\manage.py ingest_renipress_staging --offline-csv <ruta_csv>

# Ejecucion controlada de SRC-01 en vivo contra PNDA (opt-in explicito, nunca en CI automatico)
.\.venv\Scripts\python.exe backend\manage.py ingest_renipress_staging --live --confirm-live

# Ejecucion controlada de SRC-04 Gob.pe/MINSA (solo metadatos y enlaces, sin PDFs ni sheet=)
.\.venv\Scripts\python.exe backend\manage.py ingest_gobpe_minsa_staging --offline-html <ruta_html>
.\.venv\Scripts\python.exe backend\manage.py ingest_gobpe_minsa_staging --live --confirm-live

# Promocion controlada staging -> Capa 2 (exige Review humana APROBAR; nunca publica)
.\.venv\Scripts\python.exe backend\manage.py promote_staging_records --evidence-ids 1,2 --review-id 1

# Comprobacion basica de frescura de fuentes (ADR-09 / DEC-14; >40 dias para SRC-01)
.\.venv\Scripts\python.exe backend\manage.py check_source_freshness
```

---

## 3. Desarrollo local y pruebas reproducibles en Windows

```powershell
# 1. Crear entorno virtual (Python >= 3.12; verificado en Python 3.13.3)
python -m venv .venv

# 2. Instalar dependencias fijadas (sin PostgreSQL/PostGIS/GDAL)
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock

# 3. Verificación del proyecto Django
$env:DJANGO_SETTINGS_MODULE = "config.settings.test"
.\.venv\Scripts\python.exe backend\manage.py check

# 4. Ejecutar suite automatizada completa
.\.venv\Scripts\python.exe -m pytest -v

# 5. Ejecutar por categoría
.\.venv\Scripts\python.exe -m pytest -m unit
.\.venv\Scripts\python.exe -m pytest -m models
.\.venv\Scripts\python.exe -m pytest -m connectors
.\.venv\Scripts\python.exe -m pytest -m idempotency
.\.venv\Scripts\python.exe -m pytest -m audit
```

### Validación real contra PostgreSQL + PostGIS *(COMPLETADA Y VERIFICADA en CI — no simulada en SQLite)*

El workflow [.github/workflows/backend-postgis-ci.yml](../.github/workflows/backend-postgis-ci.yml) ejecuta la validación real sobre un contenedor efímero fijado por digest (`postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`) con `SANVIA_REQUIRE_POSTGIS=1`:

- **Últimas ejecuciones verificadas en CI (`2026-12-08` a `2026-12-10 UTC`):**
  - `F3-06` en `main` (`f9d0e67afc29`): run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, `15/15` pasos `success`).
  - `pull_request` en [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1): runs [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) (`412f1a6`) y [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268) (`a227a47`), ambos `15/15` pasos `success`.
  - **Cierre post-merge F3 en `main` (`da8ad25e626965386e5521b2ee28da53bd2fe7b5`):** run [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003) (`job 148565569711`, `15/15` pasos `completed / success`; `47/47` pruebas no espaciales y `4/4` pruebas `@pytest.mark.postgis` en F3).
  - **`F4-02` en [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) y post-merge en `main` (`2026-12-10` — `COMPLETADA Y VERIFICADA`):** runs [`48568001696`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48568001696) (`pull_request`, SHA `88582b1`, `job 149227985178`, `47 s`) y [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) (`push` en `main`, SHA `294772a`, `job 149250619690`, `50 s`) — ambos **`15/15` pasos `completed / success`**, verificados línea a línea en [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md): `PostgreSQL 17.5`, `Python 3.13.18`, `manage.py check` (`0 issues`), `makemigrations --check --dry-run` (`No changes detected`), `27/27` migraciones `OK` (incl. `establishments.0003`), `postgis_extensions.sql` aplicado, Step 10 (`63 passed, 2 skipped, 5 deselected in 2.87s`, con `2` `@pytest.mark.live_source` opt-in omitidas) y Step 11 (**`5 passed, 65 deselected in 1.88s`**, las `5` pruebas `@pytest.mark.postgis` verificadas individualmente `PASSED`; ver [F4-02-CIERRE-AUDIT.md](../docs/audits/F4-02-CIERRE-AUDIT.md)). *(Advertencia no bloqueante vigente: deprecación de Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5`.)*
- En desarrollo local Windows sin instancia PostgreSQL + PostGIS dedicada, las `8` pruebas `@pytest.mark.postgis` (y las `2` opt-in `@pytest.mark.live_source`) se omiten explícitamente sin simularse en SQLite.

Para reproducir la validación contra una instancia dedicada de PostgreSQL + PostGIS:

```powershell
.\.venv\Scripts\python.exe -m pip install "psycopg[binary]==3.3.9"
$env:SANVIA_DB_ENGINE = "postgresql"
$env:SANVIA_POSTGIS_DATABASE_URL = "postgresql://usuario:clave@127.0.0.1:5432/sanvia_test"
$env:SANVIA_REQUIRE_POSTGIS = "1"
.\.venv\Scripts\python.exe backend\manage.py migrate
# Aplicar backend/apps/establishments/postgis_extensions.sql con psql
.\.venv\Scripts\python.exe -m pytest -m postgis -v
```

### Limitación documentada y endurecimiento de gobierno, edición y sincronización PostGIS (`F3-06` + `F4-02`)
Las guardas en [apps/audit/models.py](./apps/audit/models.py) bloquean `save()` sobre PK existente, `delete()`, `QuerySet.update()`, `QuerySet.delete()`, `update_or_create()`, `bulk_update()` y `bulk_create(..., update_conflicts=True)` a nivel ORM/aplicación; adicionalmente, `AuditEventAdmin`, `EvidenceAdmin`, `IngestionRunAdmin`, las `6` clases de [apps/establishments/admin.py](./apps/establishments/admin.py) y las `2` de [apps/validation/admin.py](./apps/validation/admin.py) heredan de `StrictlyReadOnlyGovernanceAdmin` (sin alta/edición/borrado, sin `save_related`, sin `inlines` ni acciones masivas, respetando permisos `view_*`). Toda curaduría geográfica o transición Capa 2 → Capa 3 debe pasar por [apps/establishments/editorial.py](./apps/establishments/editorial.py) (`EstablishmentEditorialService`), con `SANVIA_PUBLIC_CATALOG_ENABLED = False` y `DECLARADA_EN_PERU` estrictamente no mapeable (respaldado por `CheckConstraint`s de BD en la migración `0003`). En PostgreSQL + PostGIS, [postgis_extensions.sql](./apps/establishments/postgis_extensions.sql) añade el trigger único `trg_geo_location_sync_geom_point` (SRID `4326`, `ST_MakePoint(lon, lat)`, limpieza automática a `NULL` si `is_mappable=False`), los constraints espaciales `chk_geo_geom_point_*`, el índice parcial `idx_geo_location_mappable_current_gist`, el trigger `trg_audit_event_append_only` y la plantilla `REVOKE UPDATE, DELETE, TRUNCATE` reservada al aprovisionamiento DBA real en **F9**.

### API de consulta del directorio de establecimientos (`F4-04`)

Implementada en [apps/establishments/api_urls.py](./apps/establishments/api_urls.py), [api_views.py](./apps/establishments/api_views.py), [api_queries.py](./apps/establishments/api_queries.py), [api_serializers.py](./apps/establishments/api_serializers.py) y [api_exceptions.py](./apps/establishments/api_exceptions.py), conforme a [docs/architecture/ux-ui-and-api-contracts.md](../docs/architecture/ux-ui-and-api-contracts.md):

- **Endpoints (estrictamente de solo lectura `GET`/`HEAD`/`OPTIONS`; escritura `405`):**
  - `GET /api/v1/establishments` — búsqueda paginada (`page`, `page_size` `1..50`, defecto `20`), filtros (`q`, `department_code`, `province_code`, `ubigeo`, `sector`, `organization`, `category`, `mappable_only`, `confidence_state`), ordenamiento determinista (`relevance`, `name_asc`, `name_desc`, `updated_desc`) y búsqueda PostgreSQL con `sanvia_unaccent` + FTS `spanish` + `pg_trgm`.
  - `GET /api/v1/establishments/{cod_ipress}` — ficha detallada (`cod_ipress` exactamente `8` dígitos numéricos; `400`/`404`), ocultando coordenadas si `is_mappable=False` (con aviso explícito), omitiendo teléfonos marcador (`0`, `000000`, `S/N`, etc.) y devolviendo procedencia y descargo de Línea 113.
  - `GET /api/v1/establishments/locations` — `GeoJSON FeatureCollection` ligero en `EPSG:4326` con filtro espacial `bbox=min_lon,min_lat,max_lon,max_lat` validado dentro de Perú sobre `geom_point` en PostGIS (`&& ST_MakeEnvelope(..., 4326)` + `ST_Covers`), límite máximo `500`, exclusión estricta de `is_mappable=False` y contadores `mapped_count` / `unmapped_matching_count`.
- **Feature flag y publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` permanece desactivado por defecto en [config/settings/base.py](./config/settings/base.py). Mientras esté en `False`, los `3` endpoints devuelven `503 Service Unavailable` (`application/problem+json`, `Cache-Control: no-store`) ejecutando **`0` consultas SQL**.
- **Seguridad, lista blanca y RFC 7807:** queryset público único que exige `operational_status = ACTIVO`, `publication_status = PUBLICADO` e `is_publicly_visible = True`, con `select_related` + `Prefetch` (`4` consultas SQL constantes, cero N+1); serializadores explícitos de lista blanca sin `reviewer_user_id`, `Review`, `raw_payload_json` ni `ValidationIssue`; errores normalizados en formato RFC 7807 (`400`, `404`, `405`, `429` con `Retry-After`, `500` saneado sin stack traces, `503`).
- **Throttling (`60/min`) y limitación documentada:** `EstablishmentsPublicAnonThrottle` (`scope = "establishments_public"`, tasa `60/min`) usa el backend por defecto `LocMemCache` sin añadir Redis ni nuevas dependencias. En despliegues futuros con múltiples workers/procesos, los contadores `LocMemCache` son por proceso; para conteo distribuido exacto en producción (F8/F9) se deberá configurar un cache compartido o rate limiting en el edge/reverse proxy.
- **Validación CI real PostgreSQL `17.5` + PostGIS `3.5` ([PR `#7`](https://github.com/Blueisazul/salud-publica-platform/pull/7), run [`49115769057`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49115769057)):** `76 passed, 2 skipped` en suite general y **`9/9` pruebas `@pytest.mark.postgis` `PASSED`** (incluida `test_postgis_f4_04_establishments_api_bbox_fts_and_mappable_guards`). Sin nuevas dependencias ni migraciones.

### Biblioteca documental y gestión normativa (`F5`)

Reutiliza las `4` entidades documentales aprobadas (`Document`, `DocumentVersion`, `DocumentSource`, `NormativeRelationship`; `0` migraciones y `0` dependencias nuevas):

- **Gobernanza y Admin solo lectura:** [apps/documents/admin.py](./apps/documents/admin.py) endurece las `4` entidades con `StrictlyReadOnlyGovernanceAdmin`. Toda alta, nueva versión histórica no destructiva, clasificación, revisión humana de vigencia (`Review` + `AuditEvent`), relación normativa con evidencia y publicación/sustitución (`ADR-11` Opción 1) pasa por [apps/documents/editorial.py](./apps/documents/editorial.py) (`DocumentEditorialService`).
- **API de solo lectura (`GET /api/v1/documents`, `GET /api/v1/documents/{id}`):** lista blanca estricta ([api_serializers.py](./apps/documents/api_serializers.py)), búsqueda PostgreSQL FTS + `sanvia_unaccent` + `pg_trgm` ([api_queries.py](./apps/documents/api_queries.py)), throttling `60/min` (`documents_public`), `X-Robots-Tag: noindex` en documentos `SUSTITUIDO`, `404` en `NO_PUBLICADO`/`RETIRADO`/`ARCHIVADO` y `503` con `0` consultas SQL mientras `SANVIA_PUBLIC_CATALOG_ENABLED = False`.
