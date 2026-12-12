# Auditoría de Cierre Post-Merge — `F4-02-CIERRE`

- **Proyecto:** SANVIA ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform))
- **Fase:** F4 — Directorio sanitario y georreferenciación
- **Bloque auditado:** `F4-02` / Expediente de cierre `F4-02-CIERRE`
- **Fecha de corte documental:** `2026-12-10`
- **Tipo de ejecución:** `[AUDITORÍA] + [TESTING_VALIDACIÓN] + [DOCUMENTACIÓN_GOBERNANZA]` *(sin cambios de lógica de negocio, sin nuevas dependencias, sin habilitar catálogo público, sin publicación automática, sin iniciar `F4-03` y sin fusión automática)*
- **Commit de `origin/main` auditado:** `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` (`Merge pull request #3 from Blueisazul/feat/f4-02-geospatial-hardening`)
- **Commit de implementación integrado:** `88582b1be414809417d20e22f89ec50932e00b55`
- **Ejecución CI post-merge auditada:** Run [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) / Job [`149250619690`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731/job/149250619690)
- **Evidencia primaria de logs crudos:** [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) *(log íntegro del Job `149250619690`, `779` líneas, `69,637` bytes, verificado directamente)*
- **Estado formal de `F4-02` y `F4-02-CIERRE`:** **`COMPLETADA Y VERIFICADA`** *(promovido desde el corte intermedio `PARCIAL` una vez auditado línea a línea el log íntegro `LOGS-F4`)*
- **Estado de fase F4:** **`PARCIAL`** *(este cierre corresponde únicamente a `F4-02`; `F4-03` no iniciada)*

---

## 1. Resumen ejecutivo y trazabilidad del cierre

### 1.1 Cronología verificada de auditoría (`2026-12-10`)

1. **Corte inicial (`PARCIAL`):** Se confirmaron vía Git y API pública de GitHub la integración de [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) en `origin/main` (`294772a3ef8cd4afb240fc1e4b1d6f588ed3528c`), los runs CI [`48568001696`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48568001696) (`pull_request`) y [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) (`push` en `main`) con `15/15` pasos `completed / success`, y las pruebas locales (`63 passed, 0 failed, 7 skipped`). Sin embargo, `F4-02-CIERRE` se mantuvo prudentemente en **`PARCIAL`** porque los endpoints no autenticados `/actions/jobs/149250619690/logs` y `/actions/runs/48574327731/logs` devolvían `HTTP 403 Forbidden` (`gh auth status` sin sesión).
2. **Incorporación de evidencia primaria [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) (`COMPLETADA Y VERIFICADA`):** El propietario entregó el log íntegro del Job `149250619690` (`779` líneas). La inspección directa línea por línea confirmó:
   - Checkout exacto del merge commit `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` (`L234`–`L248`).
   - Entorno real **`PostgreSQL 17.5 (Debian 17.5-1.pgdg110+1)`** (`L418`), contenedor fijado **`postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`** y **`Python 3.13.18`** (`L560`, `L658`).
   - `manage.py check`: `System check identified no issues (0 silenced).` (`L439`) y `makemigrations --check --dry-run`: `No changes detected` (`L440`).
   - Aplicación limpia de las **`27` migraciones** (`9` de aplicaciones SANVIA + `18` estándar de Django), incluida **`establishments.0003_geographic_hardening_constraints_and_indexes... OK`** (`L488`).
   - Ejecución limpia de [postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql) (`L517`–`L540`: `3` `CREATE EXTENSION`, `2` `ALTER TABLE`, `8` `CREATE INDEX`, `3` `CREATE FUNCTION`, `2` `CREATE TRIGGER` y bloque `DO` de constraints espaciales).
   - **Suite general no espacial (Step 10, `pytest -m "not postgis" -v`):** **`63 passed, 2 skipped, 5 deselected in 2.87s`** (`L638`, `0 failed`, `0 warnings`).
   - **Suite real PostgreSQL/PostGIS (Step 11, `pytest -m postgis -v`):** **`5 passed, 65 deselected in 1.88s`** (`L667`–`L673`, `0 failed`, `0 skipped`, `0 warnings`), con las **5 pruebas identificadas individualmente como `PASSED`**.
   - **Evidencia directa en logs del motor PostgreSQL (`L735`–`L744`):** los cuatro `ERROR:` registrados por PostgreSQL corresponden a intentos negativos controlados dentro de las pruebas `#3` y `#5` (`audit_auditevent es append-only` para `UPDATE`/`DELETE`; `geom_point rechazado` para `DECLARADA_EN_PERU` y `(0, 0)`), demostrando la ejecución efectiva de los triggers en la base de datos.

Con todos los criterios técnicos y documentales verificados, **`F4-02` y `F4-02-CIERRE` quedan formalmente en estado `COMPLETADA Y VERIFICADA`**, manteniéndose **F4 en estado `PARCIAL`** y las compuertas vigentes intactas.

---

## 2. Verificación de Git, `main` y PR #3

Inspección directa (`git fetch origin`, `git rev-parse`, `git show`, `git diff`, API REST de GitHub y `LOGS-F4` `L234`–`L248`):

| Concepto | Valor verificado | Fuente |
| :--- | :--- | :--- |
| Repositorio | `Blueisazul/salud-publica-platform` | `git remote -v` + API GitHub |
| PR integrado | [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) — `F4-02: geospatial hardening and audited editorial workflow` (`closed`, `merged: true`, `2026-12-10T14:58:13Z`) | API `/pulls/3` |
| `origin/main` | `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` (`Merge: 6df66b1 88582b1`) | `git fetch origin` + `git show` + `LOGS-F4` L248 |
| Commit de implementación (`head_sha` PR `#3`) | `88582b1be414809417d20e22f89ec50932e00b55` | API `/pulls/3` + `git rev-parse HEAD` |
| Base previa (`base_sha` PR `#3`) | `6df66b1f08dfb0fd42a411fb04e7df8e1a023b92` | API `/pulls/3` + `git rev-parse main` |
| Alcance del merge | `4` commits (`b6e8117`, `89da76b`, `d039294`, `88582b1`), `23` archivos (`+3,129 / -60`) | `git show --stat 294772a` |
| Equivalencia de código local vs. `origin/main` | `git diff --stat HEAD origin/main -- backend/ .github/` vacío (`0` diferencias de código/workflow) | `git diff` |
| Estado local de ramas | Rama activa: `feat/f4-02-geospatial-hardening` (`88582b1`); rama local `main` aún en `6df66b1` (no alterada sin autorización) | `git rev-parse` |

---

## 3. Evidencia de CI: entorno PostgreSQL 17.5 / PostGIS 3.5, pasos y migraciones

### 3.1 Identificación de las ejecuciones CI

| Ejecución | Evento | SHA | Job ID | Runner / Contenedor | Duración | Conclusión | Evidencia |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Run [`48568001696`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48568001696) | `pull_request` (PR `#3`) | `88582b1be414809417d20e22f89ec50932e00b55` | `149227985178` | `ubuntu-24.04` + `postgis/postgis:17-3.5@sha256:01a6a70e...` | `47 s` (`14:27:29Z`–`14:28:16Z`) | `completed / success` (`15/15` pasos) | API GitHub |
| Run [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) | `push` (`main`) | `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` | [`149250619690`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731/job/149250619690) | `ubuntu-24.04` + `PostgreSQL 17.5` / `PostGIS 3.5` + `Python 3.13.18` | `50 s` (`14:58:16Z`–`14:59:06Z`) | `completed / success` (`15/15` pasos) | API GitHub + [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) |

### 3.2 Desglose verificado del Job `149250619690` (API + `LOGS-F4`)

| Paso # | Nombre del paso | Estado API | Evidencia literal verificada en `LOGS-F4` |
| :-: | :--- | :--- | :--- |
| 1–2 | `Set up job` / `Initialize containers` | `completed / success` | Contenedor `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6` en estado `healthy`; carga de extensiones PostGIS en `template_postgis` y `sanvia_ci_test` (`L749`–`L758`). |
| 3–4 | `Checkout repository` / `Setup Python 3.13` | `completed / success` | Checkout `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` (`L234`–`L248`); `Python 3.13.18` (`/opt/hostedtoolcache/Python/3.13.18/x64/bin/python`). *Advertencia no bloqueante Node.js 20 (`L779`).* |
| 5 | `Install locked backend dependencies and PostgreSQL driver` | `completed / success` | Dependencias fijadas en `backend/requirements.lock` + `psycopg[binary]==3.3.9` instaladas sin errores. |
| 6 | `Verify PostgreSQL service health` | `completed / success` | `L418`: `PostgreSQL 17.5 (Debian 17.5-1.pgdg110+1) on x86_64-pc-linux-gnu, compiled by gcc (Debian 10.2.1-6) 10.2.1 20210110, 64-bit`. |
| 7 | `Run Django system check and migration consistency check` | `completed / success` | `L439`: `System check identified no issues (0 silenced).` · `L440`: `No changes detected`. |
| 8 | `Apply Django migrations cleanly to ephemeral PostgreSQL database` | `completed / success` | `L463`–`L489`: **`27/27` migraciones aplicadas `OK`**, incluyendo `sources.0001_initial`, `ingestion.0001_initial`, `validation.0001_initial`, `audit.0001_initial`, `establishments.0001_initial`, `documents.0001_initial`, `ingestion.0002_evidence_factual_metadata_json`, `establishments.0002_alter_establishmenttype_classification_and_more` y **`establishments.0003_geographic_hardening_constraints_and_indexes... OK`** (`L488`). |
| 9 | `Apply PostGIS, FTS/unaccent/pg_trgm, and AuditEvent DB DDL` | `completed / success` | `L517`–`L540`: `CREATE EXTENSION` (x3), `ALTER TABLE` (x2), `CREATE INDEX` (x8), `CREATE FUNCTION` (x3), `CREATE TRIGGER` (x2: `trg_geo_location_sync_geom_point` y `trg_audit_event_append_only`) y bloque `DO` (`chk_geo_geom_point_srid_4326`, `chk_geo_geom_point_mappable_coherence`). Solo avisos esperados `NOTICE ... does not exist, skipping` por idempotencia de `DROP TRIGGER IF EXISTS` / `CREATE EXTENSION IF NOT EXISTS`. |
| 10 | `Run non-spatial unit, model, connector, idempotency, and audit suite` | `completed / success` | `L560`–`L638`: **`63 passed, 2 skipped, 5 deselected in 2.87s`** (`0 failed`, `0 warnings`). |
| 11 | `Run real PostgreSQL/PostGIS, FTS, and DB append-only integration suite` | `completed / success` | `L658`–`L673`: **`5 passed, 65 deselected in 1.88s`** (`0 failed`, `0 skipped`, `0 warnings`). |
| 20–23 | Post-steps y detención de contenedores | `completed / success` | Logs de PostgreSQL confirman las `4` excepciones controladas esperadas en las pruebas `#3` y `#5` (`L735`–`L744`); aviso menor de Node 24 (`[DEP0040] punycode`, `L675`) y warning Node.js 20 (`L779`). |

---

## 4. Tabla de pruebas con resultado individual (CI `LOGS-F4` vs. local)

### 4.1 Las cinco pruebas reales `@pytest.mark.postgis` ([test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py))

Verificadas **individualmente** en [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) (`L665`–`L673`, `collected 70 items / 65 deselected / 5 selected`, **`5 passed, 65 deselected in 1.88s`**):

| # | Prueba (`backend/tests/integration_postgis/test_postgis_integration.py`) | Alcance verificado en PostgreSQL 17.5 + PostGIS 3.5 | Resultado local Windows (SQLite) | Resultado CI Step 11 (`LOGS-F4`) | Línea `LOGS-F4` |
| :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | `test_postgis_extensions_spatial_types_gist_and_st_contains` | `PostGIS_Version()`, extensiones `postgis`/`unaccent`/`pg_trgm`, columnas `geometry`, `ST_IsValid`, `ST_Contains` y `&&` bbox | `SKIPPED` *(sin PG/PostGIS local; no simulada)* | **`PASSED [ 20%]`** | `L667` |
| 2 | `test_postgresql_fts_unaccent_and_pg_trgm_spanish_search` | `sanvia_unaccent`, `FTS spanish` con tildes, `similarity` (`pg_trgm`), vacíos y duplicados | `SKIPPED` *(sin PG/PostGIS local; no simulada)* | **`PASSED [ 40%]`** | `L668` |
| 3 | `test_postgresql_ddl_indexes_and_audit_event_db_immutability` | `8` índices GiST/GIN (incl. `idx_geo_location_mappable_current_gist`), trigger `trg_audit_event_append_only` bloqueando `UPDATE`/`DELETE` SQL *(confirmado en `L735`–`L740`)* | `SKIPPED` *(sin PG/PostGIS local; no simulada)* | **`PASSED [ 60%]`** | `L669` |
| 4 | `test_django_orm_and_staging_pipeline_against_real_postgresql` | ORM Django (`connection.vendor == 'postgresql'`) + `StagingIngestionPipeline` + idempotencia `NO_CHANGES` + `AuditEvent` | `SKIPPED` *(sin PG/PostGIS local; no simulada)* | **`PASSED [ 80%]`** | `L670` |
| 5 | `test_postgis_geom_point_sync_trigger_srid_constraints_and_invalidation` | Trigger `trg_geo_location_sync_geom_point` (`SRID 4326`, `ST_X=lon`, `ST_Y=lat`), bloqueo `DECLARADA_EN_PERU` (`L741`), actualización coords., rechazo `(0,0)` (`L744`), limpieza `NULL` al ocultar pin y `4` `pg_constraint` | `SKIPPED` *(sin PG/PostGIS local; no simulada)* | **`PASSED [100%]`** | `L671` |

#### Nota de auditoría sobre errores SQL controlados en logs de PostgreSQL (`L735`–`L744`)

Durante la ejecución de Step 11, el contenedor PostgreSQL registró cuatro líneas `ERROR:` que **no son fallos de CI**, sino evidencia directa del funcionamiento efectivo de los triggers de seguridad dentro de pruebas negativas que terminaron `PASSED`:

- `14:59:00.494 UTC` (`L735`–`L737`): `ERROR: audit_auditevent es append-only: operacion UPDATE prohibida.` → capturada por `pytest.raises(psycopg.errors.RaiseException)` en prueba `#3` (`PASSED` a las `14:59:00.496Z`).
- `14:59:00.495 UTC` (`L738`–`L740`): `ERROR: audit_auditevent es append-only: operacion DELETE prohibida.` → capturada por `pytest.raises(psycopg.errors.RaiseException)` en prueba `#3` (`PASSED` a las `14:59:00.496Z`).
- `14:59:01.471 UTC` (`L741`): `ERROR: geom_point rechazado: estado DECLARADA_EN_PERU no es elegible para ser mapeable.` → capturada por `failed_decl = True` en prueba `#5` (`PASSED` a las `14:59:02.012Z`).
- `14:59:01.931 UTC` (`L744`): `ERROR: geom_point rechazado: coordenada nula (0, 0) invalida.` → capturada por `failed_oob = True` en prueba `#5` (`PASSED` a las `14:59:02.012Z`).

### 4.2 Pruebas generales no espaciales (Step 10, `pytest -m "not postgis" -v`)

Verificadas en [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) (`L560`–`L638`: **`63 passed, 2 skipped, 5 deselected in 2.87s`**) y reproducidas en local Windows (`63 passed, 7 skipped in 6.06s`, `0 failed`, `0 warnings`):

| Suite / Archivo | Recolectadas (`-m "not postgis"`) | Aprobadas (`PASSED`) | Omitidas (`SKIPPED`) | Fallidas | Cobertura principal |
| :--- | :-: | :-: | :-: | :-: | :--- |
| `backend/tests/audit/test_admin_read_only_hardening.py` | 4 | 4 | 0 | 0 | Solo lectura en `EvidenceAdmin`, `IngestionRunAdmin`, `AuditEventAdmin` |
| `backend/tests/audit/test_audit_event_append_only.py` | 2 | 2 | 0 | 0 | Inmutabilidad append-only ORM y Admin de `AuditEvent` |
| `backend/tests/audit/test_f4_admin_bypass_hardening.py` | 9 | 9 | 0 | 0 | Cierre de bypass Admin en `6` modelos de `establishments` + `ValidationIssue`/`Review`, mínimo privilegio |
| `backend/tests/connectors/test_gobpe_minsa_connector.py` | 5 | 4 | 1 (`live_source`) | 0 | `SRC-04` `METADATA_AND_LINK`, `robots.txt`, `?sheet=`, `304`, errores |
| `backend/tests/connectors/test_http_client_and_connector.py` | 6 | 6 | 0 | 0 | `PoliteHttpClient`, reintentos, concurrencia, `robots.txt`, BS4 |
| `backend/tests/connectors/test_renipress_connector.py` | 6 | 5 | 1 (`live_source`) | 0 | `SRC-01` DCAT/ODC-By, CSV, `IMAGEN_1..3`, coordenadas, clústeres, `304` |
| `backend/tests/models/test_domain_entities.py` | 6 | 6 | 0 | 0 | `17` entidades aprobadas, no autopublicación, bloqueo `DECLARADA_EN_PERU` |
| `backend/tests/pipeline/test_f4_editorial_service.py` | 4 | 4 | 0 | 0 | `EstablishmentEditorialService` Capa 2→3, `PublicationDisabledError`, reversión, `CheckConstraint` |
| `backend/tests/pipeline/test_freshness_dec14.py` | 2 | 2 | 0 | 0 | Frescura `DEC-14` y comando `check_source_freshness` |
| `backend/tests/pipeline/test_offline_pipeline.py` | 5 | 5 | 0 | 0 | Ingesta offline, SHA-256, idempotencia, aislamiento staging |
| `backend/tests/pipeline/test_promotion_service.py` | 6 | 6 | 0 | 0 | Promoción controlada Capa 1→2 con `Review`, protección de curados |
| `backend/tests/pipeline/test_src04_factual_reprocessing.py` | 3 | 3 | 0 | 0 | Reprocesamiento `factual_metadata_json` sin HTML ni PDFs |
| `backend/tests/unit/test_f4_geo_quality_engine.py` | 3 | 3 | 0 | 0 | Precisión `<=2` dec., swap lat/lon, distancia `>500 km`, direcciones, corte lote `>5%` |
| `backend/tests/unit/test_schemas_and_health.py` | 4 | 4 | 0 | 0 | Arranque DRF `/api/v1/health/`, SHA-256 y esquemas Pydantic |
| **Total no espacial (`-m "not postgis"`)** | **65** | **63** | **2** | **0** | **Regresión completa F3 + pruebas no espaciales F4-02** |

---

## 5. Distinción estricta entre pruebas aprobadas, omitidas y excluidas

| Categoría | Total en universo (`70` pruebas) | En CI Step 10 (`-m "not postgis"`) | En CI Step 11 (`-m postgis`) | En local Windows (sin PostGIS) | Interpretación |
| :--- | :-: | :-: | :-: | :-: | :--- |
| **Aprobadas (`PASSED`)** | **68** (`63` generales + `5` PostGIS) | `63 passed` (`L638`) | `5 passed` (`L673`) | `63 passed` | Ejecutadas y aprobadas realmente en el entorno correspondiente (`0 failed`). |
| **Omitidas (`SKIPPED`)** | **2** (`@pytest.mark.live_source`) | `2 skipped` (`L584`, `L586`, `L636`–`L637`) | `0 skipped` | `7 skipped` (`2` `live_source` + `5` `postgis`) | **NO ejecutadas y NO contadas como aprobadas.** Las `2` pruebas `live_source` (`test_live_gobpe_minsa_controlled_metadata_staging` y `test_live_renipress_controlled_staging_acquisition`) requieren opt-in explícito (`SANVIA_RUN_LIVE_*=1`) fuera de CI para evitar tráfico externo no autorizado. Las `5` pruebas PostGIS solo se omiten en Windows local y **se ejecutaron y aprobaron en CI**. |
| **Excluidas por filtro (`DESELECTED`)** | Partición de ejecución | `5 deselected` (grupo PostGIS) | `65 deselected` (grupo no PostGIS) | `0 deselected` | Separación deliberada de comandos `pytest` en el workflow CI; entre Step 10 y Step 11 se cubre el `100%` del catálogo (`65 + 5 = 70`). |

---

## 6. Advertencias no bloqueantes en GitHub Actions

Verificadas en `/check-runs/149250619690/annotations` y en [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md):

1. **`Node.js 20` deprecado (`L779`, nivel `warning`):**
   > `Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-python@v5. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/`
2. **Aviso de limpieza Node.js 24 (`L675`):** `(node:3053) [DEP0040] DeprecationWarning: The punycode module is deprecated` durante el *post job cleanup*.

**Decisión de alcance:** Ninguna de estas advertencias constituye un fallo de CI ni bloquea el cierre de `F4-02`. No se modificaron versiones en [.github/workflows/backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml) dentro de este bloque; se recomienda planificar su actualización (`actions/checkout@v5`/`@v6`, `actions/setup-python@v6`/`@v7`) en un PR de mantenimiento separado.

---

## 7. Verificación de restricciones de seguridad y alcance

Confirmado directamente sobre el árbol de código integrado en `294772a`:

- **Catálogo público deshabilitado:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` en [backend/config/settings/base.py](../../backend/config/settings/base.py#L157); [backend/config/urls.py](../../backend/config/urls.py#L27-L34) expone únicamente `/admin/` y `/api/v1/health/`; `0` endpoints públicos de establecimientos.
- **Publicación automática deshabilitada:** `EstablishmentEditorialService.publish_establishment()` en [backend/apps/establishments/editorial.py](../../backend/apps/establishments/editorial.py#L661-L665) bloquea publicación con `PublicationDisabledError`; `authorize_for_publication()` fija `is_publicly_visible = False`.
- **Política `DECLARADA_EN_PERU`:** no mapeable en modelo, `CheckConstraint` (`0003`) y trigger PostGIS (`trg_geo_location_sync_geom_point`, verificado en vivo en `LOGS-F4` `L741`).
- **Compuerta IGN respetada:** `0` archivos `DISTRITOS_LIMITES*`; `F4-03` no iniciada.
- **Sin cambios de código, dependencias, migraciones, ADRs ni licencias:** `0` archivos de código modificados en `F4-02-CIERRE`.

---

## 8. Reconciliación documental y respaldo Git (`2026-12-10`)

Se conciliaron los **`8` documentos Markdown** del alcance para incorporar [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) y reflejar `F4-02` = **`COMPLETADA Y VERIFICADA`**, `F4` = **`PARCIAL`** y `F4-03` = **`PENDIENTE / BLOQUEADO POR COMPUERTA IGN`**:

- [ROADMAP.md](../../ROADMAP.md)
- [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [README.md](../../README.md)
- [CHANGELOG.md](../../CHANGELOG.md)
- [backend/README.md](../../backend/README.md)
- [docs/audits/F4-readiness-audit.md](./F4-readiness-audit.md) *(Sección 19 actualizada conservando la Sección 18 histórica)*
- [docs/audits/F4-02-CIERRE-AUDIT.md](./F4-02-CIERRE-AUDIT.md) *(este informe)*

El respaldo documental fue publicado en la rama dedicada `origin/docs/f4-02-closure-evidence` mediante el commit `b6a72808d7d0fd54c034245972f41414b270b3de` (partiendo de `origin/main` `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c`) y sometido a revisión en el [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) (CI [`48913746727`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48913746727) `success`, sin fusión automática; la continuación `F4-03` se encuentra en el [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) sobre la rama `feat/f4-03-ign-territorial-integration`; ver [F4-03-ign-territorial-audit.md](./F4-03-ign-territorial-audit.md)).

---

## 9. Riesgos y pendientes que permanecen vigentes

1. **Revisión y fusión del PR documental (`Operativo`):** Los `8` archivos Markdown respaldados en `docs/f4-02-closure-evidence` permanecen pendientes de revisión, CI del PR y aprobación humana antes de fusionarse en `main`.
2. **Mantenimiento de acciones Node.js 24 (`P2`):** Actualizar `actions/checkout@v4` y `actions/setup-python@v5` en un PR de mantenimiento independiente (advertencia no bloqueante Node.js 20 y aviso `DEP0040 punycode`).
3. **Pruebas `live_source` no ejecutadas en CI (`Diseño`):** Las `2` pruebas optativas de red real (`SRC-01`, `SRC-04`) se mantienen `SKIPPED` por diseño en CI automático.
4. **Compuertas permanentes de F4 y F9:**
   - Compuerta de autorización expresa, licencia vigente (`ODC-By 1.0`), procedencia y auditoría de `9` criterios para `DISTRITOS_LIMITES.zip` del IGN antes de `ST_Contains` en `F4-03` (`PENDIENTE / BLOQUEADO POR COMPUERTA IGN`).
   - Diseño e implementación segura de API de lectura pública `/api/v1/establishments*` (throttling, lista blanca, `bbox`, autorización) manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False` hasta aprobación expresa.
   - Provisión SQL `REVOKE UPDATE, DELETE, TRUNCATE` del rol DBA reservada a F9.

---

## 10. Veredicto formal y recomendación de siguiente bloque

- **Estado formal de `F4-02`:** **`COMPLETADA Y VERIFICADA`**.
- **Estado de `F4-02-CIERRE`:** respaldo documental preparado en `docs/f4-02-closure-evidence` para revisión vía Pull Request hacia `main` *(sin fusión automática)*.
- **Estado formal de la fase F4:** **`PARCIAL`** *(no cerrada; solo `F4-01` y `F4-02` completados)*.
- **Siguiente bloque recomendado (`F4-03` — `PENDIENTE / BLOQUEADO POR COMPUERTA IGN`):** únicamente después de revisar y fusionar el PR documental de `F4-02-CIERRE`, iniciar la evaluación formal de la compuerta de datos territoriales IGN (`DISTRITOS_LIMITES.zip`: autorización expresa, licencia `ODC-By 1.0`, procedencia y `9` criterios de auditoría), **sin presuponer autorización de integración ni iniciar implementación anticipadamente**.
