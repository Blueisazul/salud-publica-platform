# Backend Modular y Pipeline de Ingesta — SANVIA (Fase F3)

> **Estado:** Fase **F3 `COMPLETADA Y VERIFICADA`** (`2026-12-09`, [F3-closure-audit-consolidated.md](../docs/audits/F3-closure-audit-consolidated.md)) — Base técnica (`9af0ea9`, `e97c90b`), conector real **`SRC-01` RENIPRESS / PNDA** (`24cca7a7a66f55b4d20674bf78ea38951f96603d`), conector controlado **`SRC-04` Gob.pe / MINSA** (`ac631b6945a7b316bb9da22a351c0fea4143ecbb`, modo estricto `METADATA_AND_LINK`; ver [connector-src04-gobpe-minsa.md](../docs/architecture/connector-src04-gobpe-minsa.md)), bloque **`F3-06`** (`f9d0e67afc29c0763fcf3f82f16602ca12af9f40`: promoción controlada staging → Capa 2, persistencia/reprocesamiento factual de `SRC-04`, Admin solo lectura y frescura `DEC-14`) y [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) (merge commit `da8ad25e626965386e5521b2ee28da53bd2fe7b5`) integrados en `origin/main` y validados contra **PostgreSQL `17` + PostGIS `3.5` + `FTS`/`unaccent`/`pg_trgm` reales en GitHub Actions CI** (runs `pull_request` [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442)/[`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268) y post-merge [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003) — `job 148565569711`, `15/15` pasos `completed / success`). **F4 permanece `NO INICIADA`**, sin despliegues y sin publicación ciudadana.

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
│   ├── establishments/                   # Entidades 5-10 + postgis_extensions.sql (solo PostgreSQL+PostGIS)
│   ├── documents/                        # Entidades 11-14 (4 dimensiones de estado + Opción 1 SUSTITUIDO)
│   ├── validation/                       # Entidades 15-16: ValidationIssue, Review + schemas.py (Pydantic)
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

- **Últimas ejecuciones verificadas en CI (`2026-12-08` / `2026-12-09 UTC`):**
  - `F3-06` en `main` (`f9d0e67afc29`): run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, `15/15` pasos `success`).
  - `pull_request` en [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1): runs [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) (`412f1a6`) y [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268) (`a227a47`), ambos `15/15` pasos `success`.
  - **Post-merge en `main` (`da8ad25e626965386e5521b2ee28da53bd2fe7b5`):** run [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003) (`job 148565569711`) — `manage.py check`, `makemigrations --check --dry-run`, `migrate --no-input` (incluyendo migraciones `0002`), `postgis_extensions.sql`, `47/47` pruebas no espaciales y `4/4` pruebas `@pytest.mark.postgis` aprobadas (`15/15` pasos `completed / success`, `0` fallidas). *(Nota de mantenimiento pendiente no bloqueante: GitHub Actions registra una advertencia sobre deprecación de Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5`.)*
- En desarrollo local Windows sin instancia PostgreSQL + PostGIS dedicada, las `4` pruebas `@pytest.mark.postgis` se omiten explícitamente sin simularse en SQLite.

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

### Limitación documentada y endurecimiento de `AuditEvent`, `Evidence` e `IngestionRun`
Las guardas en [apps/audit/models.py](./apps/audit/models.py) bloquean `save()` sobre PK existente, `delete()`, `QuerySet.update()`, `QuerySet.delete()`, `update_or_create()`, `bulk_update()` y `bulk_create(..., update_conflicts=True)` a nivel ORM/aplicación; adicionalmente, `AuditEventAdmin`, `EvidenceAdmin` e `IngestionRunAdmin` heredan de `StrictlyReadOnlyGovernanceAdmin` (sin permisos de alta/edición/borrado, sin acciones masivas y con todos los campos solo lectura, manteniendo la visualización y sin afectar al pipeline). **Estas guardas no sustituyen los privilegios de base de datos** frente a SQL directo o roles `SUPERUSER`; por ello [postgis_extensions.sql](./apps/establishments/postgis_extensions.sql) incluye el trigger PostgreSQL `trg_audit_event_append_only` (`BEFORE UPDATE OR DELETE`, validado en CI) y la plantilla de privilegios `REVOKE UPDATE, DELETE, TRUNCATE` sobre `audit_auditevent`, `ingestion_evidence` e `ingestion_ingestionrun` reservada al aprovisionamiento DBA real en **F9**.
