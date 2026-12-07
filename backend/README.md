# Backend Modular y Pipeline de Ingesta — SANVIA (Fase F3)

> **Estado:** Primer bloque técnico de **F3** auditado (`2026-12-07`, resultado global **`PARCIAL`**). Backend modular `Django + DRF`, `17` entidades aprobadas, contrato `SourceConnector` y pipeline de ingesta **offline** verificados en Windows (`23` pruebas no espaciales aprobadas en `SQLite`). **Validación real contra PostgreSQL + PostGIS + `FTS`/`unaccent`/`pg_trgm` `PENDIENTE`** (se detectó PostgreSQL `18.4` local sin `postgis.control` ni BD aislada autorizada). **Sin descargas reales, sin despliegues, sin publicación ciudadana y sin `commit`/`push`.**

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
│   ├── ingestion/                        # Entidades 3-4: IngestionRun, Evidence
│   │   ├── connectors/                   # Desacoplados del ORM: SourceConnector, PoliteHttpClient, SyntheticFixtureConnector
│   │   └── pipeline.py                   # StagingIngestionPipeline (idempotencia SHA-256 + staging estricto)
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

### Validación real contra PostgreSQL + PostGIS *(PENDIENTE — no simulada en SQLite)*

Cuando exista una instancia real de PostgreSQL + PostGIS (p. ej. Linux/CI o PostgreSQL local autorizado):

```powershell
.\.venv\Scripts\python.exe -m pip install "psycopg[binary]==3.3.9"
$env:SANVIA_DB_ENGINE = "postgresql"
$env:SANVIA_POSTGIS_DATABASE_URL = "postgresql://usuario:clave@127.0.0.1:5432/sanvia_test"
.\.venv\Scripts\python.exe backend\manage.py migrate
# Aplicar backend/apps/establishments/postgis_extensions.sql con psql
.\.venv\Scripts\python.exe -m pytest -m postgis -v
```

### Limitación documentada y endurecimiento de `AuditEvent` append-only
Las guardas en [apps/audit/models.py](./apps/audit/models.py) bloquean `save()` sobre PK existente, `delete()`, `QuerySet.update()`, `QuerySet.delete()`, `update_or_create()`, `bulk_update()` y `bulk_create(..., update_conflicts=True)` a nivel ORM/aplicación. **No sustituyen los privilegios de base de datos** frente a SQL directo o roles `SUPERUSER`; por ello [postgis_extensions.sql](./apps/establishments/postgis_extensions.sql) incluye el trigger PostgreSQL `trg_audit_event_append_only` (`BEFORE UPDATE OR DELETE`) y la plantilla de privilegios `REVOKE UPDATE, DELETE, TRUNCATE ON TABLE audit_auditevent FROM sanvia_app` para aplicar al aprovisionar PostgreSQL real.
