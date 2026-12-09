# Informe Consolidado — Reauditoría Técnica, DevSecOps y Cierre de Fase F3

- **Proyecto:** SANVIA ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform))
- **Fase auditada:** F3 — Adquisición y procesamiento de información
- **Fecha de ejecución:** `2026-12-08` *(actualizado el `2026-12-09` con PR `#1` y validación CI en `pull_request`)*
- **Commit base en `origin/main`:** `f9d0e67afc29c0763fcf3f82f16602ca12af9f40`
- **Rama de trabajo dedicada y PR:** `chore/f3-ci-pr-and-closure-audit` → [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) (`open`, base `main`)
- **CI verificado en `pull_request`:** Run [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) (`job 148372930068`, check exacto `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`, SHA `412f1a65f8c35f42ab3f22e2a8a8cd1123ef3653`, **`15/15` pasos `completed / success`**)
- **Estado de F3:** **`PARCIAL`** *(alcance técnico de código, pruebas locales, CI en `push` a `main` y CI en `pull_request`: **`COMPLETADA Y VERIFICADA`**; cierre formal bloqueado únicamente por: (1) añadir el status check obligatorio al Ruleset `29032373` en GitHub UI, (2) verificación autenticada de *Secret Scanning*/*Alerts*/*Push Protection*/*Dependabot alerts* por el propietario y (3) fusión del PR `#1` por el propietario)*
- **Estado de F4:** **`NO INICIADA`**
- **Referencias cruzadas:** [F3-05-closure-audit.md](./F3-05-closure-audit.md), [F3-06-implementation-audit.md](./F3-06-implementation-audit.md), [ROADMAP.md](../../ROADMAP.md), [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [SECURITY.md](../../SECURITY.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml).

---

## 1. Entregable A — Reconocimiento del estado inicial (`2026-12-08`)

Verificado antes de realizar cualquier modificación:
- **Git local y remoto:** rama inicial `main`, `HEAD == origin/main == f9d0e67afc29c0763fcf3f82f16602ca12af9f40` (descendiente de `c9bbb34` [`F3-05`], `2d83544`, `ac631b6` [`SRC-04`], `24cca7a` [`SRC-01`], `9af0ea9` [base F3]). Sin ramas remotas adicionales (`main` única rama remota); `0` Pull Requests abiertos.
- **Diferencias local vs. remoto detectadas:** `9` archivos documentales modificados localmente sin respaldo en `origin/main` (`ARCHITECTURE.md`, `CHANGELOG.md`, `PROJECT_CONTEXT.md`, `README.md`, `ROADMAP.md`, `SECURITY.md`, `backend/README.md`, `docs/audits/F3-05-closure-audit.md`, `docs/audits/F3-06-implementation-audit.md`), staging vacío (`CACHED_COUNT=0`).
- **Contradicción detectada en informes previos vs. estado vivo de GitHub:**
  - Los informes anteriores a las `16:13 UTC` del `2026-12-08` registraban `main` con `protected: false`. La inspección fresca vía API confirmó que el propietario **ya activó la protección de `main`** mediante el Ruleset `29032373` (`"Protect main"`, `enforcement: active`, `deletion` + `non_fast_forward` + `pull_request`, actualizado `2026-12-08T16:15:36Z`), además de confirmarse **Dependency Graph activo** (`workflow 445767144`, run `48104418944`).
- **Bloqueo técnico de CI detectado:** [.github/workflows/backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml) carecía de disparador `pull_request` y aplicaba un filtro `paths:` sobre `push`. Con `pull_request` obligatorio en el Ruleset `29032373`, configurar el check CI como obligatorio sin corregir el workflow provocaría un **deadlock en todos los Pull Requests** (especialmente PRs documentales).
- **Bloqueo de permisos detectado:** `gh auth status` devuelve sesión no autenticada (`exit 1`); la API pública devuelve `HTTP 401` / `security_and_analysis: null` para endpoints de seguridad avanzada (`Secret Scanning`, `Secret scanning alerts`, `Push Protection`, `Dependabot alerts/updates`, `bypass_actors`) e impide abrir PRs o editar el Ruleset desde CLI sin autenticación del propietario.

---

## 2. Entregable B — Reauditoría técnica de F3 (B.1–B.7)

| Dominio | Criterio auditado | Estado oficial | Evidencia en código, pruebas y CI |
| :--- | :--- | :--- | :--- |
| **B.1 Arquitectura y modelos** | `Django 6.1.4 + DRF 3.18.3`, `17` entidades exactas (`ADR-06`), migraciones `0001`/`0002` aditivas, `postgis_extensions.sql` (`PG 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`) | **`COMPLETADA Y VERIFICADA`** | [base.py](../../backend/config/settings/base.py), [production.py](../../backend/config/settings/production.py), [establishments/models.py](../../backend/apps/establishments/models.py), [documents/models.py](../../backend/apps/documents/models.py), [ingestion/models.py](../../backend/apps/ingestion/models.py), `test_domain_entities.py` (`17/17`), CI run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) |
| **B.2 Conector `SRC-01` (RENIPRESS)** | Localización DCAT XML (`ODC-By`), validación `RenipressEstablishmentRow`, exclusión de `6` cols. `IMAGEN_1..3`, `NORTE=Lat`/`ESTE=Lon`, idempotencia `304`/`SHA-256`, staging estricto, cero autopublicación | **`COMPLETADA Y VERIFICADA`** | [renipress.py](../../backend/apps/ingestion/connectors/renipress.py), [schemas.py](../../backend/apps/validation/schemas.py), [ingest_renipress_staging.py](../../backend/apps/ingestion/management/commands/ingest_renipress_staging.py), [test_renipress_connector.py](../../backend/tests/connectors/test_renipress_connector.py) (`5` offline aprobadas) |
| **B.3 Conector `SRC-04` (Gob.pe/MINSA)** | Modo estricto `METADATA_AND_LINK`, `raw_payload_json=None`, lista blanca de `23` claves factuales / `16` prohibidas en `Evidence.factual_metadata_json`, sin HTML/PDF/extractos/`?sheet=`, reprocesamiento `FACTUAL_METADATA`, sin inferencia de vigencia | **`COMPLETADA Y VERIFICADA`** | [gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py), [ingestion/models.py](../../backend/apps/ingestion/models.py), [pipeline.py](../../backend/apps/ingestion/pipeline.py), [test_gobpe_minsa_connector.py](../../backend/tests/connectors/test_gobpe_minsa_connector.py), [test_src04_factual_reprocessing.py](../../backend/tests/pipeline/test_src04_factual_reprocessing.py) |
| **B.4 Promoción de staging** | `Review` humana obligatoria (`APROBAR` + `reviewer_user` + `rationale`, respeto de `RECHAZAR`), atomicidad, idempotencia, reversión no destructiva (`revert_promotion`), protección de campos curados (`validated_*`, `validity_status`, `publication_status`), `AuditEvent`, cero autopublicación (`is_publicly_visible=False`, `NO_PUBLICADO`) | **`COMPLETADA Y VERIFICADA`** | [promotion.py](../../backend/apps/ingestion/promotion.py), [promote_staging_records.py](../../backend/apps/ingestion/management/commands/promote_staging_records.py), [test_promotion_service.py](../../backend/tests/pipeline/test_promotion_service.py) (`6` pruebas aprobadas), verificación AST `AUTO_PUBLICATION_ASSIGNMENTS=[]` |
| **B.5 Administración y auditoría** | `EvidenceAdmin`, `IngestionRunAdmin` y `AuditEventAdmin` en solo lectura estricto (`StrictlyReadOnlyGovernanceAdmin`, `actions={}`, `HTTP 403` add/delete, `HTTP 200` view); `AuditEvent` append-only ORM + trigger PostgreSQL `trg_audit_event_append_only` | **`COMPLETADA Y VERIFICADA`** *(app + trigger CI)* / **`PENDIENTE`** *(rol DBA `REVOKE` en provisión F9)* | [audit/admin.py](../../backend/apps/audit/admin.py), [ingestion/admin.py](../../backend/apps/ingestion/admin.py), [postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql), [test_admin_read_only_hardening.py](../../backend/tests/audit/test_admin_read_only_hardening.py), [test_audit_event_append_only.py](../../backend/tests/audit/test_audit_event_append_only.py) |
| **B.6 Frescura de fuentes (`DEC-14`)** | Umbral `>40 días` sin nuevo `SHA-256` para `SRC-01`, diferenciación `FRESH` / `UNCHANGED_WITHIN_THRESHOLD` / `STALE` / `NEVER_FETCHED` / `LAST_RUN_FAILED`, registro auditable `SOURCE_FRESHNESS_CHECKED` | **`COMPLETADA Y VERIFICADA`** | [freshness.py](../../backend/apps/ingestion/freshness.py), [check_source_freshness.py](../../backend/apps/ingestion/management/commands/check_source_freshness.py), [test_freshness_dec14.py](../../backend/tests/pipeline/test_freshness_dec14.py) (`2` pruebas aprobadas) |
| **B.7 Seguridad y privacidad** | `0` secretos/rutas locales en `141` archivos rastreados, `.env.example` limpio, DRF `IsAdminUser` por defecto, solo `admin/` y `api/v1/health/` (`public_catalog_enabled: False`), `PoliteHttpClient` con allowlist HTTPS + redirecciones + `robots.txt`, `pip check` `0` errores, `25/25` `requirements.lock`, `0` tablas PII ciudadana, `LICENSE` `Apache-2.0` intacto | **`COMPLETADA Y VERIFICADA`** *(código y repositorio)* | [urls.py](../../backend/config/urls.py), [http_client.py](../../backend/apps/ingestion/connectors/http_client.py), [.env.example](../../.env.example), [LICENSE](../../LICENSE) |

---

## 3. Etapa C — Validación local y base de datos

Entorno local: Windows, Python `3.13.3` (`.venv`), `Django 6.1.4`, `pytest 9.2.0`, `DJANGO_SETTINGS_MODULE=config.settings.test`.

| Comando ejecutado | Resultado | Detalle |
| :--- | :---: | :--- |
| `.\.venv\Scripts\python.exe backend\manage.py check` | `exit 0` | `System check identified no issues (0 silenced)` |
| `.\.venv\Scripts\python.exe backend\manage.py makemigrations --check --dry-run` | `exit 0` | `No changes detected` |
| `.\.venv\Scripts\python.exe -m pytest -v` | `exit 0` | **`53` recolectadas: `47 passed, 0 failed, 6 skipped, 0 warnings`** (`3.05s`) |
| `pytest -m unit` / `models` / `connectors and not live_source` / `idempotency` / `audit` | `exit 0` | `4` / `7` / `13` / `17` / `6` aprobadas (`47/47`) |
| `.\.venv\Scripts\python.exe -m pip check` | `exit 0` | `No broken requirements found.` (`25/25` coincide con `requirements.lock`) |
| `manage.py <cmd> --help` (`4` comandos CLI) | `exit 0` | `ingest_renipress_staging`, `ingest_gobpe_minsa_staging`, `promote_staging_records`, `check_source_freshness` |

- **Pruebas saltadas en local (`6`, sin ocultación ni simulación en SQLite):**
  - `4` pruebas `@pytest.mark.postgis` ([test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py)): omitidas en Windows local porque `SANVIA_POSTGIS_DATABASE_URL` no está definida; ejecutadas y aprobadas contra **PostgreSQL 17 + PostGIS 3.5 reales en GitHub Actions** (run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279), `15/15` pasos `success`, `SANVIA_REQUIRE_POSTGIS=1`).
  - `2` pruebas `@pytest.mark.live_source` (`test_live_renipress_controlled_staging_acquisition`, `test_live_gobpe_minsa_controlled_metadata_staging`): opt-in explícito para consultas reales con red externa, desactivadas por defecto.

---

## 4. Etapa D — Corrección del workflow de CI

Se actualizó [.github/workflows/backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml) en la rama dedicada `chore/f3-ci-pr-and-closure-audit`:
- Añadido disparador `pull_request: branches: [main]` **sin filtro `paths:`** y eliminado el filtro `paths:` en `push: branches: [main]`, evitando que los PRs documentales queden bloqueados cuando el check sea obligatorio.
- Concurrencia ajustada a `group: sanvia-backend-postgis-ci-${{ github.event_name }}-${{ github.head_ref || github.ref }}` con `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`.
- Preservados intactos: `permissions: contents: read`, `ubuntu-24.04`, imagen `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`, `Python 3.13`, `requirements.lock`, `psycopg[binary]==3.3.9`, `SANVIA_REQUIRE_POSTGIS: "1"` y el nombre exacto del check **`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`**.
- **Estado de validación CI en PR:** **`COMPLETADA Y VERIFICADA`** — [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) disparó automáticamente el evento `pull_request` hacia `main` en el run [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) (`job 148372930068`, SHA `412f1a65f8c35f42ab3f22e2a8a8cd1123ef3653`, `2026-12-09T14:25:53Z` → `14:26:41Z`, **`15/15` pasos `completed / success`**), publicando el check exacto **`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`** (`app_slug: github-actions`, `app_id: 15368`). Con ello queda demostrada la viabilidad sin deadlock para activar este check como obligatorio en el Ruleset `29032373`.

---

## 5. Entregable E — Matriz de controles de seguridad en GitHub

| Control | Estado observado | Evidencia | Configuración realizada | Estado posterior | Limitaciones | Acciones pendientes del propietario |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ruleset `Protect main` (`29032373`)** | **Activo** (`refs/heads/main`) | `GET /rulesets/29032373` (`HTTP 200`, `enforcement: active`) | Ninguna (conservado intacto) | **Activo (verificado)** | `bypass_actors` oculto sin auth | Revisar `Bypass list` y confirmar ausencia de reglas clásicas conflictivas en `Settings → Branches` |
| **Pull Request obligatorio** | **Activo** (`0` aprobaciones requeridas) | `GET /rules/branches/main` (`type: pull_request`) | Ninguna | **Activo (verificado)** | Adecuado para mantenedor único | Conservar en `0` aprobaciones |
| **Force push bloqueado** | **Activo** | `GET /rules/branches/main` (`type: non_fast_forward`) | Ninguna | **Activo (verificado)** | Ninguna | Ninguna |
| **Eliminación de `main` bloqueada** | **Activo** | `GET /rules/branches/main` (`type: deletion`) | Ninguna | **Activo (verificado)** | Ninguna | Ninguna |
| **Status check obligatorio CI** | **No configurado** | `GET /rules/branches/main` sin `required_status_checks` | Workflow corregido y validado en PR `#1` (`48323714442` `success`) | **Listo para activar (bloqueado por permisos `gh`)** | `gh auth status` sin sesión (`HTTP 401`) | En Ruleset `29032373`, activar *Require status checks to pass* y añadir exactamente **`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`** (`GitHub Actions`) |
| **Secret Scanning (detección)** | **No verificable** | `security_and_analysis: null` sin auth | Ninguna | **Bloqueado por permisos** | `gh` no autenticado | Confirmar **Enabled** en `Settings → Advanced Security → Secret Protection` |
| **Secret Scanning alerts** | **No verificable** | `GET /secret-scanning/alerts` (`HTTP 401`) | Ninguna | **Bloqueado por permisos** | `gh` no autenticado | Confirmar **Enabled** en `Settings → Advanced Security → Secret Protection` |
| **Push Protection** | **No verificable** *(informado activo por propietario)* | `security_and_analysis: null` sin auth | Ninguna (no desactivado) | **Bloqueado por permisos** | `gh` no autenticado | Confirmar **Enabled** junto a alertas |
| **Detección asistida por IA / Copilot Autofix** | **No activar** | Política de coste US\$0 | Ninguna | **Excluida por política** | N/A | Mantener deshabilitada |
| **Dependency Graph** | **Activo** | `GET /actions/workflows` (`445767144`) + run `48104418944` `success` | Ninguna | **Activo (verificado)** | Ninguna | Ninguna |
| **Dependabot alerts / security updates** | **No verificable** | `GET /vulnerability-alerts` (`HTTP 401`) | Ninguna | **Bloqueado por permisos** | `gh` no autenticado; sin `.github/dependabot.yml` | Verificar **Dependabot alerts** en `Settings → Advanced Security` |

---

## 6. Veredicto consolidado y pasos exactos para cerrar F3

### Veredicto actual (`2026-12-09`): **`F3 PARCIAL`** *(código, pruebas y CI en `push` y `pull_request`: **`COMPLETADA Y VERIFICADA`**; F4 permanece `NO INICIADA`)*

**Condiciones exactas que restan (todas en interfaz de GitHub del propietario) para declarar `F3 COMPLETADA Y VERIFICADA` y habilitar la solicitud de inicio de F4:**
1. **Activar el status check obligatorio en Ruleset `Protect main` (`29032373`):** marcar *Require status checks to pass* y añadir exactamente **`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`** (`GitHub Actions`), manteniendo `0` aprobaciones requeridas, bloqueo de *force push*, bloqueo de eliminación y PR obligatorio. *(PR `#1` run [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) demostró que el check se ejecuta y aprueba en `pull_request` sin deadlock.)*
2. **Confirmar controles gratuitos de seguridad en `Settings → Advanced Security / Code security`:** verificar **Enabled** en *Secret scanning*, *Secret scanning alerts*, *Push protection* y *Dependabot alerts* (sin activar *AI Scan* ni *Copilot Autofix*).
3. **Revisar y fusionar [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1)** (decisión exclusiva del propietario) para integrar el workflow corregido y toda la documentación reconciliada en `origin/main`.
