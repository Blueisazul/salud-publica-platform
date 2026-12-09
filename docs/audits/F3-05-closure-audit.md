# Auditoría Integral de Cierre de F3 y Preparación de Transición F3 → F4 (`F3-05`)

- **Proyecto:** SANVIA
- **Repositorio:** [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) (`main`)
- **Fase auditada:** F3 — Motor de adquisición y procesamiento de información
- **Bloque:** `F3-05`
- **Fecha de auditoría:** `2026-12-08`
- **Línea base verificada (`HEAD` == `origin/main`):** `2d83544d0878e6df5f6b586164619cfd31e21a1e`
- **Clasificación:** Auditoría técnica, funcional, de trazabilidad y de gobernanza (cero desarrollo nuevo, cero cambios de código/modelos/dependencias, cero `commit`/`push`).
- **Veredicto global de cierre de F3 (corte histórico `F3-05` del `2026-12-08`):** **`F3 PARCIAL — BLOQUEOS RESOLUBLES IDENTIFICADOS`** *(ver Sección 19 para el cierre post-merge del `2026-12-09` en [F3-closure-audit-consolidated.md](./F3-closure-audit-consolidated.md): **`F3 COMPLETADA Y VERIFICADA`**)*

---

## 1. Resumen ejecutivo

La auditoría integral independiente del estado real del repositorio (`129` archivos rastreados, `67` archivos Python en `backend/`) confirma que SANVIA cuenta hoy con un **motor de adquisición hacia capa de staging sólido, probado y validado en CI con PostgreSQL `17` + PostGIS `3.5`** (`32` pruebas offline + `4` pruebas reales PostGIS/`FTS`/auditoría DB aprobadas en los runs [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254), [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646) y [`47971401629`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47971401629)), cubriendo las dos fuentes prioritarias del MVP (`SRC-01` RENIPRESS / PNDA y `SRC-04` Gob.pe / MINSA en modo `METADATA_AND_LINK`).

Sin embargo, **F3 NO cumple todavía todos los criterios globales para cerrarse ni habilitar la solicitud de inicio de F4**. La auditoría identificó **5 brechas concretas y resolubles**:
1. **Ausencia de mecanismo de promoción controlada staging → capas normalizadas (`PENDIENTE`):** `StagingIngestionPipeline` detiene su escritura en `IngestionRun` / `Evidence` / `ValidationIssue` / `AuditEvent`. Los `normalized_data` se calculan en memoria durante `validate()`, pero **ningún servicio ni comando promueve registros validados** a `Establishment`/`Address`/`GeographicLocation` ni a `Document`/`DocumentVersion`/`DocumentSource`, ni existe aún la protección de merge/diff frente a sobrescritura de campos verificados manualmente (`validated_*`, `validity_status`, `Review`).
2. **Persistencia y reprocesamiento incompletos en `SRC-04` (`PARCIAL`):** al operar con `redistribution_allowed=False` (`Evidence.raw_payload_json=None`), el sistema conserva solo el `external_record_id`, `source_url` y `payload_sha256` en `Evidence`, pero **no persiste en BD los metadatos factuales normalizados** (`title`, `pdf_url`, `published_at`, `document_type`), y `StagingIngestionPipeline.reprocess_from_evidence()` devuelve `0` filas para ejecuciones de `SRC-04`.
3. **Endurecimiento incompleto de administración e inmutabilidad en `Evidence`/`IngestionRun` (`PARCIAL`):** `AuditEventAdmin` es estrictamente solo lectura, pero `EvidenceAdmin` e `IngestionRunAdmin` todavía permiten edición/borrado en Django Admin; además, el rol restringido `REVOKE UPDATE, DELETE, TRUNCATE ON TABLE audit_auditevent` solo existe como plantilla SQL comentada (sin entorno de BD aprovisionado).
4. **Controles de seguridad manuales de GitHub pendientes y no verificados (`PARCIAL`):** la API pública confirmó `protected: false` en `main`; *Secret Scanning* y *Push Protection* permanecen **`NO VERIFICADO`** sin sesión administrativa.
5. **Desfase documental puntual en dos documentos raíz (`PARCIAL`):** [ARCHITECTURE.md](../../ARCHITECTURE.md) y [SECURITY.md](../../SECURITY.md) aún describen un estado previo a `F3-02`/`F3-03`/`F3-04` ("validación PostGIS pendiente", "0 descargas reales", "si se aprueba ADR-02").

### Diferenciación obligatoria de capacidades por etapa del ciclo de vida

| Etapa del ciclo de vida | `SRC-01` (RENIPRESS / PNDA) | `SRC-04` (Gob.pe / MINSA Normas) | Evidencia real verificada |
| :--- | :--- | :--- | :--- |
| **1. Fuente identificada** | Sí | Sí | [source-inventory.md](../research/source-inventory.md) |
| **2. Condiciones de uso evaluadas** | Sí (`ODC-By 1.0`, fotos `IMAGEN_1..3` excluidas) | Sí (prudente: `Art. 9.b/d D.L. 822`, `robots.txt` sin `?sheet=`, sin PDFs) | [legal-research.md](../research/legal-research.md), [connector-src01-renipress.md](../architecture/connector-src01-renipress.md), [connector-src04-gobpe-minsa.md](../architecture/connector-src04-gobpe-minsa.md) |
| **3. Conector implementado** | Sí (`RenipressPndaConnector`) | Sí (`GobPeMinsaConnector`) | [renipress.py](../../backend/apps/ingestion/connectors/renipress.py), [gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py) |
| **4. Conector probado (offline + CI)** | Sí (`5` offline + CI `47934767254` / `47971401629`) | Sí (`4` offline + CI `47970900646` / `47971401629`) | [test_renipress_connector.py](../../backend/tests/connectors/test_renipress_connector.py), [test_gobpe_minsa_connector.py](../../backend/tests/connectors/test_gobpe_minsa_connector.py) |
| **5. Datos capturados (staging local controlado)** | Sí (ejecución controlada `2026-12-07`, `36,388` filas, fuera de Git en `backend/var/`) | Sí (ejecución controlada `2026-12-08 UTC`, `29` normas pág. 1, sidecar fuera de Git) | Informes `F3-03` y `F3-04` (no representan captura continua ni estado en tiempo real) |
| **6. Datos procesados (parseo estructural)** | Sí (`csv` estándar `;`, `utf-8-sig`) | Sí (`BeautifulSoup4` tarjetas listado pág. 1) | `parse_to_staging()` en ambos conectores |
| **7. Datos normalizados** | **Solo en memoria** (`StagingRecord.normalized_data` no se persiste en tablas normalizadas) | **Solo en memoria** (`normalized_data` no se persiste; `raw_payload_json=None`) | [pipeline.py](../../backend/apps/ingestion/pipeline.py) |
| **8. Datos validados técnicamente** | Sí (`RenipressEstablishmentRow` + clústeres + `ValidationIssue`) | Sí (`GobPeMinsaNormRow` + `ValidationIssue`) | [schemas.py](../../backend/apps/validation/schemas.py) |
| **9. Datos preparados para revisión humana** | **Parcial** (`IngestionRun.approval_status=PENDING` y `ValidationIssue`, sin flujo de promoción a `Establishment`/`Review`) | **Parcial** (`IngestionRun.approval_status=PENDING`, sin persistencia de ficha `Document`/`DocumentVersion` revisable) | [pipeline.py](../../backend/apps/ingestion/pipeline.py), [validation/models.py](../../backend/apps/validation/models.py) |
| **10. Datos aprobados por humano** | **No** (`0` `Review`, `0` lotes aprobados) | **No** (`0` `Review`, `0` documentos aprobados) | Inspección AST (`0` escrituras en `Review`/`Establishment`/`Document`) |
| **11. Datos publicados al ciudadano** | **No** (`public_catalog_enabled: False`, `0` endpoints ciudadanos) | **No** (`public_catalog_enabled: False`, `0` endpoints ciudadanos) | [urls.py](../../backend/config/urls.py) |

---

## 2. Estado real de F3

- **Capas implementadas y verificadas:** Esqueleto backend `Django 6.1.4 + DRF 3.18.3`, `17` entidades con migraciones `0001_initial`, DDL PostgreSQL/PostGIS/`FTS`/`unaccent`/`pg_trgm`/trigger `AuditEvent` validado en CI, contrato `SourceConnector`, `PoliteHttpClient`, `StagingIngestionPipeline` (capa cruda/staging) y conectores reales `SRC-01` y `SRC-04`.
- **Capas todavía ausentes o parciales dentro de F3:** Promoción controlada staging → modelos normalizados con protección de datos curados y `Review`; persistencia/reprocesamiento de metadatos factuales en fuentes `METADATA_AND_LINK` (`SRC-04`); automatización de monitoreo de frescura/alertas (`DEC-14` en `ADR-09`); endurecimiento de solo lectura en `EvidenceAdmin`/`IngestionRunAdmin`; y controles manuales de seguridad en GitHub.
- **Estado real de F3:** **`PARCIAL`**.

---

## 3. Estado Git y commits verificados

Verificado directamente en el repositorio local y remoto (`git fetch origin`, `2026-12-08`):
- **Rama activa:** `main` (`main...origin/main`, árbol limpio antes de redactar este informe).
- **`HEAD` == `origin/main`:** `2d83544d0878e6df5f6b586164619cfd31e21a1e`.
- **Cadena verificada de F3 en `main`:**
  - `6df20a7` — Formalización F2→F3.
  - `9af0ea9` — Base backend F3 (`76` archivos).
  - `acd850b` / `ace09ad` — Workflow CI PostgreSQL 17 + PostGIS 3.5 (`postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`).
  - `e97c90b` — Evidencia documental `F3-02`.
  - `24cca7a7a66f55b4d20674bf78ea38951f96603d` — `F3-03`: Conector `SRC-01` RENIPRESS / PNDA.
  - `ac631b6945a7b316bb9da22a351c0fea4143ecbb` — `F3-04`: Conector `SRC-04` Gob.pe / MINSA (`METADATA_AND_LINK`).
  - `2d83544d0878e6df5f6b586164619cfd31e21a1e` — Evidencia documental `F3-04-RESPALDO-CI`.
- **Resultados CI verificados vía API de GitHub Actions:**
  - `47934767254` (`24cca7a`): `completed` / **`success`** (`2026-12-07T22:30:25Z`).
  - `47970900646` (`ac631b6`): `completed` / **`success`** (`2026-12-08T02:27:02Z`).
  - `47971401629` (`2d83544`): `completed` / **`success`** (`2026-12-08T02:30:41Z`).
- **Contradicciones documentales detectadas (Fase A):**
  - [ARCHITECTURE.md](../../ARCHITECTURE.md) (líneas 3, 12–13, 50) todavía referencia `main @ 6df20a7`, declara *"SIN VALIDACIÓN REAL POSTGRESQL/POSTGIS"*, *"0 descargas reales"* y *"si se aprueba ADR-02"*.
  - [SECURITY.md](../../SECURITY.md) (línea 13) todavía declara *"sin descargas reales, sin validación real PostgreSQL/PostGIS"*.
  - `ADR-01` a `ADR-11` (`11/11`) existen y permanecen coherentes con la implementación.

---

## 4. Auditoría de arquitectura y evaluación OSS-first

### Conformidad con ADRs aprobados (`ADR-01`–`ADR-11`)
- `ADR-01` (`Apache-2.0`): [LICENSE](../../LICENSE) intacta (`SHA-256: CFC7749B96F63BD31C3C42B5C471BF756814053E847C10F3EB003417BC523D30`), detectada por GitHub API (`license: Apache-2.0`).
- `ADR-02` (`Django + DRF`): monolito modular en `6` apps (`sources`, `ingestion`, `establishments`, `documents`, `validation`, `audit`); únicamente `GET /api/v1/health/` y `/admin/` registrados (`public_catalog_enabled: False`).
- `ADR-03` / `ADR-05` (`PostgreSQL + PostGIS + FTS/unaccent/pg_trgm`): DDL y `4` pruebas reales verificadas en CI sobre `postgis/postgis:17-3.5`.
- `ADR-06` / `ADR-11` (`17` entidades + 4 dimensiones + `AuditEvent` append-only): las `17` entidades existen con validaciones ORM y trigger DB verificado en CI; falta la capa de aplicación que promueva staging hacia entidades normalizadas.
- `ADR-09` (`DEC-05` / `DEC-14`): conectores Python independientes implementados (`DEC-05`), pero la orquestación programada y alertas de frescura (`>40 días` sin nuevo hash en RENIPRESS, `DEC-14`) aún no están implementadas ni automatizadas.

### Evaluación OSS-first (Fase I)

| Herramienta aprobada | Estado real en `backend/` | Veredicto OSS-first |
| :--- | :--- | :--- |
| `Django==6.1.4` + `djangorestframework==3.18.3` | En uso real (`6` apps, migraciones, admin, `HealthCheckView`) | Adecuada, sin solapamiento |
| `PostgreSQL 17` + `PostGIS 3.5` (`psycopg[binary]==3.3.9` en CI) | Validado en CI (`postgis`, `unaccent`, `pg_trgm`, `GiST`/`GIN`, trigger) | Adecuada |
| `httpx==0.29.0` | En uso real (`PoliteHttpClient`, streaming, `MockTransport`) | Adecuada |
| `beautifulsoup4==4.15.0` | En uso acotado (licencia HTML PNDA en `SRC-01` y tarjetas HTML en `SRC-04`) | Adecuada, sin `Scrapy` ni `Playwright` |
| `pydantic==2.14.4` | En uso real (`RenipressEstablishmentRow`, `GobPeMinsaNormRow`, esquemas sintéticos) | Adecuada |
| `pandas==3.1.2` | Declarado solo en extra opcional `[tabular]` de `pyproject.toml`; **no instalado ni importado** | Correcto: `csv` estándar procesó `36,388` filas sin necesidad de `pandas` |
| `pytest==9.2.0` + `pytest-django==4.14.0` | En uso real (`38` pruebas recolectadas) | Adecuada |
| `GitHub Actions` | En uso real (`.github/workflows/backend-postgis-ci.yml`) | Adecuada |
| Biblioteca estándar Python (`csv`, `xml.etree.ElementTree`, `hashlib`, `urllib.robotparser`) | En uso real | Evitó dependencias redundantes |

No se detectaron librerías duplicadas ni dependencias no autorizadas (`25/25` paquetes de `.venv` coinciden con [backend/requirements.lock](../../backend/requirements.lock)).

---

## 5. Auditoría de conectores y `PoliteHttpClient`

### `PoliteHttpClient` ([http_client.py](../../backend/apps/ingestion/connectors/http_client.py))
- **Controles verificados:** concurrencia máxima `1` por dominio (`threading.Lock`), timeout acotado `[1, 30] s`, reintentos acotados `[0, 3]` con backoff exponencial + jitter únicamente en `429`/`5xx`/timeout/stream error, `robots.txt` + `Crawl-delay` (`>= 5.0 s` obligatorio en `gob.pe`), compilación de comodines `*` en `Disallow` (`/*?sheet=`, `/*&sheet=`), validación de dominio y `HTTPS` en cada solicitud y redirección mediante `event_hooks={"request": [self._on_request_validate]}`, `ETag`/`Last-Modified`/`304`, y descarga streaming `download_to_file()` con control de truncamiento (`Content-Length` / `IncompleteDownloadError`) y limpieza de `.part`.
- **Hallazgo menor (borde multi-dominio):** en `_on_request_validate`, si un conector futuro permitiera `>= 2` dominios distintos en `allowed_domains` y el dominio A redirigiera al dominio B antes de haber cacheado `B/robots.txt`, `_robots_cache.get(domain)` sería `None` en ese salto. **No afecta a `SRC-01` ni `SRC-04`** porque ambos restringen `allowed_domains` a exactamente `1` único host (`www.datosabiertos.gob.pe` y `www.gob.pe`), pero conviene reforzarlo si en el futuro se agregan conectores multi-host.

### Evaluación comparativa de conectores reales

| Capacidad | Común al motor (`SourceConnector` / `PoliteHttpClient` / `StagingIngestionPipeline`) | Específica de `SRC-01` ([renipress.py](../../backend/apps/ingestion/connectors/renipress.py)) | Específica de `SRC-04` ([gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py)) |
| :--- | :--- | :--- | :--- |
| Contrato e idempotencia | Ciclo de 5 métodos, `NO_CHANGES`, `AuditEvent`, `approval_status=PENDING` | Descubrimiento DCAT XML (`1e0be7ce-...`), CSV `;` `utf-8-sig`, streaming a archivo inmutable + `.evidence.json` | Listado HTML página 1 sin `sheet=`, `SHA-256` canónico inmune a `csrf-token` de Rails, sidecar `.provenance.json` sin HTML/PDF |
| Gobernanza legal | Bloqueo de fuentes inactivas o `NO_VERIFICADA` (`UnverifiedSourceError`) | Verificación HTML `ODC-By`, `redistribution_allowed=True`, exclusión de `IMAGEN_1..3` | Modo estricto `METADATA_AND_LINK`, `Art. 9.b D.L. 822`, `redistribution_allowed=False`, `raw_payload_json=None`, bloqueo `cdn.www.gob.pe` |
| Validación de dominio | `Pydantic` + `ValidationIssue` | `RenipressEstablishmentRow`, `NORTE=Lat`/`ESTE=Lon` sin inversión, clústeres multi-UBIGEO (`INCONSISTENCIA_TERRITORIAL`), `0` auto-verificación | `GobPeMinsaNormRow`, `validity_status=NO_VERIFICADA`, `publication_status=NO_PUBLICADO`, deduplicación de destacados y rechazo de duplicados conflictivos |
| Evidencia documentada en vivo | — | Corte `RENIPRESS_30-11-2026.csv` (`2026-12-07`): `36,388` leídos, `36,368` válidos, `20` sin `NOMBRE` rechazados, `HTTP 304` + `SHA-256` *(foto histórica puntual, no refleja cambios posteriores en PNDA)* | Página 1 `normas-legales` (`2026-12-08 UTC`): `29` normas (`7` RM, `22` RD), `0` `raw_payload_json`, `0` PDFs, `NO_CHANGES` en 2a corrida *(foto puntual)* |

---

## 6. Auditoría del pipeline (`StagingIngestionPipeline`)

Inspeccionado en [backend/apps/ingestion/pipeline.py](../../backend/apps/ingestion/pipeline.py):
- **Fortalezas verificadas:** transacción atómica (`@transaction.atomic`), bloqueo temprano de fuentes inactivas o `NO_VERIFICADA` (`UnverifiedSourceError`), manejo auditable de fallos tanto en `fetch_metadata()` como en `download_or_collect()`, comprobación de idempotencia por `HTTP 304` y `SHA-256`, deduplicación de `external_record_id` dentro del lote (`DUPLICATE_EXTERNAL_RECORD_ID`), respeto estricto de `allow_raw = source.redistribution_allowed`, inserción eficiente por lotes (`bulk_create(..., batch_size=2000)`) y registro obligatorio de `AuditEvent`.
- **Deficiencias identificadas (no corregidas en este bloque):**
  1. **`normalized_data` descartado tras `execute()`:** `StagingRecord.normalized_data` se usa para calcular el hash en `SRC-04`, pero `StagingIngestionPipeline.execute()` no lo persiste en ninguna tabla de staging normalizado ni en tablas de dominio.
  2. **`reprocess_from_evidence()` inoperable para `SRC-04` (`redistribution_allowed=False`):** línea 313 filtra `if ev.raw_payload_json is not None`, lo que produce `0` registros reprocesados en fuentes `METADATA_AND_LINK`/`LINK_ONLY` (donde `raw_payload_json` es legítimamente `None`).
  3. **Sin verificación de `Evidence.clean()` bajo `bulk_create`:** `pipeline.py` aplica manualmente `raw_payload_json=rec.raw_payload if allow_raw else None`, lo cual cumple hoy la regla, pero `bulk_create` omite `Model.full_clean()`; cualquier refactorización futura debe preservar explícitamente esa guarda.

---

## 7. Auditoría de staging, normalización y promoción (Fase D)

**Pregunta central de la Fase D:** *¿Existe actualmente un mecanismo probado, controlado y auditable para promover datos desde staging a las capas normalizadas, preservando los datos verificados y su historial?*

**Respuesta basada en evidencia directa: NO (`PENDIENTE`).**

Inspección AST de los `67` archivos Python en `backend/`:
- Existen `0` referencias de escritura en código de producción hacia `Establishment.objects`, `Address.objects`, `GeographicLocation.objects`, `Organization.objects`, `EstablishmentType.objects`, `AdministrativeArea.objects`, `Document.objects`, `DocumentVersion.objects`, `DocumentSource.objects`, `NormativeRelationship.objects` o `Review.objects`.
- No existe servicio ni comando de promoción staging → dominio normalizado, ni pruebas de conciliación/merge que demuestren que una nueva carga mensual no sobrescribe campos validados manualmente (`validated_lat`, `validated_lon`, `validity_status`, `Review`).
- Hallazgo conocido diferido a F4: `EstablishmentType.classification` tiene `max_length=128` frente a `257` caracteres observados en la IPRESS activa `00028363` de RENIPRESS (impactará la promoción real cuando se implemente).

---

## 8. Trazabilidad y auditoría (Fase C — respuestas verificadas)

| # | Pregunta de trazabilidad (Fase C) | Respuesta | Evidencia concreta y distinción técnica |
| :-: | :--- | :---: | :--- |
| 1 | ¿Se puede identificar de qué fuente procede cada registro? | **Sí** | En capa staging: `Evidence -> IngestionRun -> SourceResource -> Source` ([ingestion/models.py](../../backend/apps/ingestion/models.py), [sources/models.py](../../backend/apps/sources/models.py)). |
| 2 | ¿Se puede identificar cuándo fue capturado? | **Sí** | `IngestionRun.started_at`/`finished_at`, `Evidence.captured_at` y `captured_at_utc` en sidecars `.evidence.json`/`.provenance.json`. |
| 3 | ¿Se puede reconstruir qué versión de la fuente se utilizó? | **Sí** | `IngestionRun.resource_hash_sha256`, `http_etag`, `http_last_modified`, `source_published_at` y `report_json` (`distribution_resource_id`, `distribution_title`). |
| 4 | ¿Se puede detectar si el contenido cambió? | **Sí** | Comparación `IngestionRun.resource_hash_sha256` (archivo o hash canónico en `SRC-04`) + comparación por registro vía `_latest_payload_hashes()` (`Evidence.payload_sha256` -> `records_changed`). |
| 5 | ¿Se puede identificar qué validaciones se ejecutaron? | **Parcial** | Se registran `validation_status`, `errors_count`, `warnings_count`, `ValidationIssue` por código/severidad y `report_json`, pero no una versión explícita del esquema/reglas aplicada en cada corrida. |
| 6 | ¿Se conservan los errores? | **Sí** | Cada error fatal o por registro genera `ValidationIssue` persistente vinculada al `IngestionRun`, más `report_json["fatal_error"]` y `AuditEvent(INGESTION_FAILED)`. |
| 7 | ¿Se puede reprocesar una adquisición? | **Parcial** | **Sí en `SRC-01`** (`reprocess_from_evidence()` verificado en `test_offline_pipeline.py` sobre `raw_payload_json` `ODC-By` y archivo crudo en `backend/var/`); **No en `SRC-04`** (al ser `raw_payload_json=None`, `reprocess_from_evidence()` devuelve `0` filas). |
| 8 | ¿Se preservan los estados anteriores? | **Parcial** | Se preservan corridas `IngestionRun` y `Evidence` históricas sin sobrescribirse; **no** existe aún historial lógico de cambios en entidades normalizadas (`Establishment`/`Document`) porque todavía no existe promoción ni escritura en dichas tablas. |
| 9 | ¿Se puede evitar que un dato nuevo sobrescriba información verificada sin historial? | **Pendiente** | La regla existe en diseño ([publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md)) y validadores de modelo, pero **no existe código ni prueba de promoción/merge** que la haga cumplir al actualizar desde un nuevo lote. |
| 10 | ¿Se puede auditar quién o qué proceso cambió el estado de un registro? | **Parcial** | **Sí para corridas de ingesta** (`AuditEvent` append-only con `actor_type`, `actor_id`, `event_type`, `diff_after_json`, guardas ORM + trigger PostgreSQL `trg_audit_event_append_only` validado en CI); **pendiente** para transiciones humanas de revisión/promoción y protección solo lectura en `EvidenceAdmin`/`IngestionRunAdmin`. |

**Distinción explícita:** hoy existe **evidencia técnica conservada** (`IngestionRun` + `Evidence` + hashes + sidecars) y **auditoría append-only de operaciones de ingesta** (`AuditEvent`), pero el **historial lógico de versiones de negocio** y la **reproducibilidad efectiva en `SRC-04`** siguen parciales/pendientes hasta contar con persistencia de metadatos factuales normalizados y servicio de promoción controlada.

---

## 9. Matriz de criterios globales de aceptación de F3 (Fase H)

| Criterio | Estado oficial | Evidencia concreta y brecha verificada |
| :--- | :--- | :--- |
| **Fuentes gobernadas** | **`COMPLETADA Y VERIFICADA`** | `Source`/`SourceResource` ([sources/models.py](../../backend/apps/sources/models.py)), `UnverifiedSourceError` ([pipeline.py](../../backend/apps/ingestion/pipeline.py)), [source-inventory.md](../research/source-inventory.md), [test_offline_pipeline.py](../../backend/tests/pipeline/test_offline_pipeline.py). |
| **Conectores desacoplados** | **`COMPLETADA Y VERIFICADA`** | `SourceConnector` ([base.py](../../backend/apps/ingestion/connectors/base.py)), `RenipressPndaConnector` ([renipress.py](../../backend/apps/ingestion/connectors/renipress.py)), `GobPeMinsaConnector` ([gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py)), `13` pruebas de conectores aprobadas. |
| **Adquisición reproducible** | **`COMPLETADA Y VERIFICADA`** | Comandos `ingest_renipress_staging` e `ingest_gobpe_minsa_staging`, `IngestionRun` + informes JSON + sidecars fuera de Git (`24cca7a`, `ac631b6`). |
| **Integridad** | **`COMPLETADA Y VERIFICADA`** | `SHA-256` en streaming y por registro, `IncompleteDownloadError` por `Content-Length` ([http_client.py](../../backend/apps/ingestion/connectors/http_client.py)), validación UTF-8/BOM y estructura HTML/CSV. |
| **Idempotencia** | **`COMPLETADA Y VERIFICADA`** | `HTTP 304` + `SHA-256` de archivo (`SRC-01`) y `SHA-256` canónico inmune a `csrf-token` (`SRC-04`) → `NO_CHANGES` sin duplicar `Evidence` (`7` pruebas `idempotency` aprobadas). |
| **Normalización** | **`PARCIAL`** | Reglas no destructivas verificadas en [schemas.py](../../backend/apps/validation/schemas.py) (`RenipressEstablishmentRow`, `GobPeMinsaNormRow`), pero `normalized_data` **no se persiste** aún en tablas de staging normalizado ni de dominio. |
| **Validación** | **`COMPLETADA Y VERIFICADA`** | Pydantic v2 + validaciones de modelo Django (`17` entidades) + `ValidationIssue` persistente para errores/advertencias sin descarte silencioso (`test_domain_entities.py`, `test_renipress_connector.py`, `test_gobpe_minsa_connector.py`). |
| **Trazabilidad** | **`PARCIAL`** | Completa en capa cruda/staging (`Source`→`IngestionRun`→`Evidence`→`AuditEvent`) y reprocesable en `SRC-01`; incompleta en `SRC-04` (`reprocess_from_evidence()` devuelve `0` filas al ser `raw_payload_json=None`) y sin enlace aún a tablas normalizadas pobladas. |
| **Detección de cambios** | **`COMPLETADA Y VERIFICADA`** | `resource_hash_sha256`, `ETag`/`Last-Modified`, `_latest_payload_hashes()` -> `records_changed`, `NO_CHANGES` probado en `v1`→`v2` en ambos conectores. |
| **Staging** | **`COMPLETADA Y VERIFICADA`** | Aislamiento estricto: `approval_status=PENDING`, `0` escrituras en `Establishment`/`Document`, `public_catalog_enabled=False`, `backend/var/` excluido en `.gitignore`. |
| **Promoción** | **`PENDIENTE`** | No existe servicio, comando ni flujo probado para promover registros validados desde staging a las entidades normalizadas con `Review` humano y preservación de campos curados. |
| **Auditoría** | **`PARCIAL`** | `AuditEvent` append-only verificado en ORM (`test_audit_event_append_only.py`), `AuditEventAdmin` solo lectura y trigger PostgreSQL `trg_audit_event_append_only` verificado en CI (`47971401629`); pendiente endurecer `EvidenceAdmin`/`IngestionRunAdmin` a solo lectura, emitir eventos de revisión/promoción y aplicar `REVOKE` de rol al aprovisionar BD. |
| **Seguridad** | **`PARCIAL`** | Controles de código/repo verificados (`0` secretos en `129` archivos, `LICENSE` intacta, `robots.txt` + allowlists + `HTTPS`, `backend/var/` y XML excluidos); controles manuales de GitHub pendientes (`main` `protected: false` confirmado; *Secret Scanning* y *Push Protection* `NO VERIFICADO`). |
| **Pruebas** | **`COMPLETADA Y VERIFICADA`** | `32/32` pruebas offline locales aprobadas + CI PostgreSQL 17/PostGIS 3.5 verde sobre `24cca7a` (`47934767254`), `ac631b6` (`47970900646`) y `2d83544` (`47971401629`) con `4/4` pruebas reales PostGIS/FTS/trigger aprobadas. |

---

## 10. Pruebas y resultados (Fase F)

Clasificación estricta por estado de ejecución en esta auditoría (`2026-12-08`):
- **Ejecutadas y aprobadas localmente (`.venv`, `SQLite` solo para lógica no espacial):**
  - `manage.py check`: `0` issues (`CHECK_EXIT=0`).
  - `manage.py makemigrations --check --dry-run`: `No changes detected` (`MIGRATIONS_EXIT=0`).
  - `pytest -m unit`: `4 passed`.
  - `pytest -m models`: `6 passed`.
  - `pytest -m "connectors and not live_source"`: `13 passed`.
  - `pytest -m idempotency`: `7 passed`.
  - `pytest -m audit`: `2 passed`.
  - `pytest -v` (suite completa): **`32 passed, 0 failed, 6 skipped in 2.34s`**.
  - `git diff --check`: `0` errores; escaneo de secretos en `129` archivos rastreados: `0` hallazgos; contraste `.venv` vs. `backend/requirements.lock`: `25/25` paquetes idénticos (nota: `requirements.lock` inicia con BOM UTF-8).
- **Ejecutadas y fallidas:** `0`.
- **Omitidas localmente (`6`):**
  - `4` `@pytest.mark.postgis` en [test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py) (no simuladas en SQLite).
  - `2` `@pytest.mark.live_source` (`SRC-01` y `SRC-04`, opt-in explícito; no ejecutadas en esta auditoría).
- **Verificadas en CI real (GitHub Actions PostgreSQL 17 + PostGIS 3.5 sobre el `HEAD` actual `2d83544` y commits previos):**
  - Run [`47971401629`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47971401629) (`2d83544`), [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646) (`ac631b6`) y [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254) (`24cca7a`): **`completed` / `success`** (`32` offline + `4/4` reales PostGIS/FTS/trigger/ORM PostgreSQL).
- **Documentadas previamente, no re-ejecutadas en vivo en esta auditoría:** ejecuciones controladas en vivo de `SRC-01` (`2026-12-07`, `36,388` filas) y `SRC-04` (`2026-12-08 UTC`, `29` normas).
- **Pruebas no disponibles aún:** pruebas de servicio de promoción staging → capas normalizadas, pruebas de no sobrescritura de campos curados (`validated_*`/`validity_status`) y pruebas de alertas de frescura (`DEC-14`).

---

## 11. Seguridad y controles de GitHub (Fase G)

| Control | Estado verificado (`2026-12-08`) | Evidencia |
| :--- | :--- | :--- |
| **Protección de rama `main`** | **DESACTIVADO (`protected: false`)** | API pública GitHub `GET /repos/Blueisazul/salud-publica-platform/branches/main` (`HTTP 200`, `protected: false`). |
| **Secret Scanning** | **`NO VERIFICADO`** | API pública omite `security_and_analysis` (`None`) sin token administrativo; no se afirma activo ni desactivado. |
| **Push Protection** | **`NO VERIFICADO`** | Igual que *Secret Scanning*: requiere sesión autenticada del propietario en GitHub. |
| **Exclusiones y secretos locales** | **VERIFICADO** | `0` hallazgos en `129` archivos rastreados; `XML_TRACKED=False`; `VAR_TRACKED=False`; `LICENSE` intacta. |

### Instrucciones concretas para el propietario en GitHub
1. **Activar protección de rama `main`:** Ir a `GitHub → Blueisazul/salud-publica-platform → Settings → Branches` (o `Rules → Rulesets`) → crear regla sobre `main` exigiendo: impedir *force-push*, impedir eliminación de rama y requerir status check exitoso de `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`.
2. **Activar *Secret Scanning* y *Push Protection*:** Ir a `Settings → Code security` (o `Security & analysis`) → habilitar **Secret scanning** y **Push protection** (disponibles gratis en repositorios públicos), y opcionalmente habilitar **Dependabot alerts** y **Private vulnerability reporting**.

---

## 12. Gobernanza de fuentes y licencias

- **`SRC-01` (RENIPRESS / PNDA):** `ODC-By 1.0` verificada en vivo el `2026-12-07`; atribución a SUSALUD/RENIPRESS obligatoria; fotografías `IMAGEN_1..3` excluidas del parseo y nunca descargadas; `renipress-dcat-metadata.xml` excluido de Git.
- **`SRC-04` (Gob.pe / MINSA Normas Legales):** sin licencia abierta declarada por el portal; operado bajo modo estricto `METADATA_AND_LINK` (`redistribution_allowed=False`, `raw_payload_json=None`, sin PDFs ni HTML crudo, sin `?sheet=`/`&sheet=`, retardo `>= 5 s`). El encuadre bajo `Art. 9 inc. b y d del D.L. N.° 822` se conserva como evaluación técnico-documental prudente, **no** como dictamen legal definitivo.
- **Fuentes excluidas intactas:** `REUNIS`, `GEOMINSA`, `GEOIDEP`, `DIGEMID`, `/informes-publicaciones`, `/colecciones` y `DISTRITOS_LIMITES.zip` (IGN diferido a F4).

---

## 13. Riesgos

1. **Promoción sin implementar:** iniciar F4 (Directorio sanitario y georreferenciación) sin un servicio controlado y probado de promoción staging → dominio arriesga acoplar consultas ciudadanas a datos sin revisión humana o perder historial al actualizar cortes mensuales.
2. **Pérdida de metadatos normalizados de `SRC-04`:** mientras `normalized_data` no se persista en una capa staging/normalizada segura (`Document` `NO_PUBLICADO` o tabla de staging factual sin HTML crudo), `SRC-04` registra hashes en `Evidence` pero no deja fichas revisables ni reprocesables en BD.
3. **Rama `main` sin protección (`protected: false`):** riesgo de sobrescritura accidental en repositorio público.
4. **Edición/borrado accidental en Django Admin:** `EvidenceAdmin` e `IngestionRunAdmin` no restringen `has_change_permission`/`has_delete_permission`.
5. **Longitud real de `CLASIFICACION` (`257` chars vs. `128`) y ausencia de monitoreo de frescura (`DEC-14`):** afectarán la promoción real de `SRC-01` y la detección de cortes atrasados (`>40 días`).
6. **Contradicción documental menor:** `ARCHITECTURE.md` y `SECURITY.md` desactualizados frente a `ROADMAP.md`/`README.md`.

---

## 14. Bloqueos

### Bloqueos resolubles para cerrar F3
1. **Bloqueo técnico B1 (P0):** Falta implementar y probar el mecanismo controlado y auditable de **promoción staging → capas normalizadas** (`Establishment`/`Address`/`GeographicLocation` y `Document`/`DocumentVersion`/`DocumentSource`) con flujo de `Review`, preservación de campos verificados manualmente y `AuditEvent`.
2. **Bloqueo técnico B2 (P0):** Falta resolver la persistencia de metadatos factuales normalizados (sin HTML ni PDF) y el **reprocesamiento efectivo** para fuentes `METADATA_AND_LINK` (`SRC-04`).
3. **Bloqueo de gobernanza B3 (P1):** Protección de rama `main` confirmada desactivada (`protected: false`) y *Secret Scanning* / *Push Protection* sin verificar.
4. **Bloqueo de endurecimiento/coherencia B4 (P1):** Hacer `EvidenceAdmin`/`IngestionRunAdmin` solo lectura y reconciliar `ARCHITECTURE.md` y `SECURITY.md`.

### Compuertas diferidas que NO bloquean el cierre de F3 (propias de F4+)
- Descarga e inspección de `DISTRITOS_LIMITES.zip` del IGN (validación punto-en-polígono diferida a F4).
- Ampliación de `EstablishmentType.classification` (evaluar junto con la promoción controlada o al abrir F4).
- `DEC-06` (OCR masivo) y orientación rabia/mordeduras (pospuestas fuera del MVP inicial).

---

## 15. Trabajo pendiente antes de cerrar F3

1. Diseñar e implementar un servicio/comando controlado y probado de **promoción staging → capas normalizadas** (`CAPTURADO_STAGING` / `ENCONTRADO`, `is_publicly_visible=False`, `publication_status=NO_PUBLICADO`) con protección anti-sobrescritura de campos verificados manualmente, soporte para `Review` humano y eventos `AuditEvent`.
2. Persistir los metadatos factuales normalizados de `SRC-04` (manteniendo `raw_payload_json=None`, cero HTML crudo y cero PDFs) y corregir `reprocess_from_evidence()` para fuentes `METADATA_AND_LINK`.
3. Añadir comprobación de frescura/alertas básicas (`DEC-14` de `ADR-09`) y restringir `EvidenceAdmin`/`IngestionRunAdmin` a solo lectura.
4. Reconciliar [ARCHITECTURE.md](../../ARCHITECTURE.md) y [SECURITY.md](../../SECURITY.md).
5. Activación manual por el propietario de los controles de seguridad en GitHub (`main` protegida, *Secret Scanning*, *Push Protection*).

---

## 16. Veredicto de cierre

### **`F3 PARCIAL — BLOQUEOS RESOLUBLES IDENTIFICADOS`**

La fase F3 **no puede declararse completada todavía**. El motor de adquisición hacia capa cruda/staging (`SourceConnector`, `PoliteHttpClient`, `StagingIngestionPipeline`, `SRC-01`, `SRC-04`, CI PostgreSQL 17 + PostGIS 3.5) está sólidamente construido y validado, pero faltan los bloqueos resolubles B1–B4 (en especial el puente controlado staging → capas normalizadas con protección de datos verificados y la reproducibilidad/persistencia de metadatos factuales de `SRC-04`).

---

## 17. Recomendación sobre transición a F4

**NO solicitar ni iniciar F4 todavía.** Se recomienda ejecutar el bloque correctivo acotado **`F3-06` — Promoción controlada staging → capas normalizadas, trazabilidad de revisión y cierre técnico de F3**, mientras el propietario activa los controles manuales en GitHub. Una vez respaldado y validado `F3-06` en CI PostgreSQL 17/PostGIS 3.5, repetir una verificación breve de cierre de F3 para emitir `F3 COMPLETADA — PREPARADA PARA SOLICITAR INICIO DE F4`.

---

## 18. Addendum — Auditoría Independiente de Cierre de F3 (post-`F3-06-RESPALDO-CI`, `2026-12-08`)

- **Identificador de referencia:** Re-auditoría independiente de cierre de F3 *(conserva `F3-05-closure-audit.md` como registro canónico de cierre sin inventar identificadores de roadmap nuevos)*.
- **Fecha de verificación:** `2026-12-08`
- **Rama y commit auditados:** `main` @ `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` (`HEAD == origin/main`, descendiente directo de `c9bbb345cd7c9bee93573505168a9225b3552fea` [`F3-05`]).
- **Evidencia CI verificada:** GitHub Actions run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`, **`15/15` pasos en `success`**, `0` fallidos).

### 18.1 Resolución verificada de bloqueos B1–B4 de `F3-05`

| Bloqueo `F3-05` | Estado tras auditoría independiente (`2026-12-08`) | Evidencia verificada en código, pruebas y CI |
| :--- | :--- | :--- |
| **B1 (P0) — Promoción controlada staging → Capa 2 + protección de curados** | **`COMPLETADA Y VERIFICADA`** | [promotion.py](../../backend/apps/ingestion/promotion.py) + [promote_staging_records.py](../../backend/apps/ingestion/management/commands/promote_staging_records.py): `Review` humana obligatoria (`APROBAR` + `reviewer_user`), transacciones atómicas, conciliación de 4 ramas, reversibilidad auditable, cero autopublicación (`AUTO_PUBLICATION_ASSIGNMENTS=[]`, `REGISTERED_TOP_URLS=['admin/', 'api/v1/health/']`), `Classification` ampliada a `512` sin truncamiento; `6` pruebas aprobadas en local y CI `48087729279`. |
| **B2 (P0) — Persistencia factual y reprocesamiento `SRC-04`** | **`COMPLETADA Y VERIFICADA`** | `Evidence.factual_metadata_json` (`ingestion/0002`, lista blanca de `23` claves permitidas y `16` prohibidas, `raw_payload_json=None` intacto, `METADATA_AND_LINK`, sin HTML ni PDFs) + `reprocess_from_evidence()` en modo `FACTUAL_METADATA`; probado en local y CI `48087729279`. |
| **B4 (P1) — Endurecimiento Admin, frescura `DEC-14` y coherencia documental** | **`COMPLETADA Y VERIFICADA`** *(código y CI)* / **`PENDIENTE`** *(respaldo remoto de docs reconciliados)* | `StrictlyReadOnlyGovernanceAdmin` en `AuditEventAdmin`, `EvidenceAdmin` e `IngestionRunAdmin` (`add=False`, `chg=False`, `del=False`, `actions={}`); `SourceFreshnessChecker` (`DEC-14`, `40` días `SRC-01`) probado en local y CI `48087729279`; desfase residual en `ARCHITECTURE.md`, `SECURITY.md`, `backend/README.md` y `README.md` corregido localmente el `2026-12-08` (pendiente de respaldo Git autorizado). |
| **B3 (P1) — Controles administrativos de GitHub del propietario** | **`PENDIENTE`** *(bloqueo externo del propietario)* | Verificado vía GitHub API el `2026-12-08`: rama `main` continúa **`protected: false`**; *Secret Scanning* y *Push Protection* permanecen **`NO VERIFICABLE`** (`security_and_analysis: None`). |

### 18.2 Matriz de verificación independiente de cierre de F3

| # | Criterio de cierre de F3 | Estado (`2026-12-08`) | Evidencia |
| :---: | :--- | :--- | :--- |
| 1 | Commits de código F3 respaldados en `origin/main` | **`COMPLETADA Y VERIFICADA`** | `9af0ea9` → `24cca7a` → `ac631b6` → `c9bbb34` → `f9d0e67` (`HEAD == origin/main`) |
| 2 | CI PostgreSQL 17 + PostGIS 3.5 verificado | **`COMPLETADA Y VERIFICADA`** | Run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, `15/15` pasos `success`) |
| 3 | Migraciones aditivas y `17` entidades exactas (`ADR-06`) | **`COMPLETADA Y VERIFICADA`** | `DOMAIN_ENTITIES_COUNT=17`, `makemigrations --check` exit `0`, `migrate` CI `success` |
| 4 | Pruebas locales y de integración requeridas aprobadas | **`COMPLETADA Y VERIFICADA`** | Local: `47 passed, 0 failed, 6 skipped, 0 warnings`; CI: `47` no espaciales + `4/4` PostGIS |
| 5 | Conectores `SRC-01` y `SRC-04` respetan sus contratos | **`COMPLETADA Y VERIFICADA`** | `SRC-01` (`ODC-By`, `6` cols. imagen excluidas); `SRC-04` (`METADATA_AND_LINK`, sin `sheet=`/PDF/HTML) |
| 6 | Trazabilidad extremo a extremo e idempotencia demostradas | **`COMPLETADA Y VERIFICADA`** | `Source → SourceResource → IngestionRun → Evidence → Layer 2 + Review + AuditEvent` |
| 7 | Promoción exige revisión humana y protege datos curados | **`COMPLETADA Y VERIFICADA`** | `StagingPromotionService` + `promote_staging_records.py` + `6` tests dedicados |
| 8 | Ausencia total de publicación automática | **`COMPLETADA Y VERIFICADA`** | `0` asignaciones de autopublicación en `apps/ingestion/`; solo `admin/` y `api/v1/health/` |
| 9 | Higiene de repositorio, dependencias y licencia `Apache-2.0` | **`COMPLETADA Y VERIFICADA`** | `141` archivos rastreados, `0` secretos/rutas, `25/25` `requirements.lock`, `LICENSE` intacto |
| 10 | Documentación sincronizada con el repositorio remoto | **`IMPLEMENTADA, PENDIENTE DE VALIDACIÓN`** *(local lista; falta respaldo en `origin/main`)* | `9` documentos reconciliados localmente sin contradicciones; pendientes de commit/push autorizado |
| 11 | Controles de seguridad de GitHub verificados | **`PENDIENTE`** *(bloqueo externo del propietario)* | `main` `protected: false` confirmado; *Secret Scanning* y *Push Protection* `NO VERIFICABLE` |
| 12 | Veredicto independiente de cierre de F3 | **`F3 PARCIAL`** | Cero bloqueos técnicos de código; cierre formal bloqueado únicamente por B3 (GitHub) y respaldo documental |

### 18.3 Veredicto final independiente (`2026-12-08`)

#### **`F3 PARCIAL` *(código y CI: `COMPLETADA Y VERIFICADA`; cierre formal pendiente de controles GitHub del propietario y respaldo documental)* — F4 permanece `NO INICIADA`**

Todos los requisitos técnicos de ingeniería de F3 (adquisición, trazabilidad, promoción controlada con revisión humana, protección de curados, `SRC-04` factual, Admin solo lectura, frescura `DEC-14`, pruebas locales y CI PostgreSQL 17 + PostGIS 3.5) están **completados y verificados sin bloqueos de código**. No obstante, F3 **no se declara `F3 CERRADA` todavía** porque persisten dos cierres administrativos/documentales verificados: (1) la rama pública `main` sigue con `protected: false` y sin verificación de *Secret Scanning*/*Push Protection*, y (2) la documentación reconciliada de cierre todavía no está respaldada en `origin/main`. Una vez que el propietario autorice el respaldo documental y active/confirme los controles de seguridad de GitHub, F3 podrá declararse formalmente **`F3 CERRADA`** y solicitarse el inicio de **F4**.

---

## 19. Nota de cierre post-merge (`2026-12-09`)

*(Las Secciones 1–18 se preservan íntegramente como registro histórico del corte `2026-12-08`.)*

Los dos pendientes administrativos/documentales registrados en la Sección 18.3 quedaron resueltos el `2026-12-09` según consta en [F3-closure-audit-consolidated.md](./F3-closure-audit-consolidated.md):
- **Integración y CI:** [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) fusionado en `origin/main` mediante el merge commit [`da8ad25e626965386e5521b2ee28da53bd2fe7b5`](https://github.com/Blueisazul/salud-publica-platform/commit/da8ad25e626965386e5521b2ee28da53bd2fe7b5); CI `pull_request` ([`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442), [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268)) y CI post-merge ([`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003)) completados con `15/15` pasos `success`.
- **Controles de seguridad de GitHub:** Ruleset `Protect main` (`29032373`, con check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` y `Require branches to be up to date` ON) y `Dependency Graph` **verificados directamente vía API**; *Dependabot alerts*, *Dependabot security updates*, *Secret scanning*, *Secret scanning alerts* y *Push protection* **confirmados ON por el propietario en GitHub UI**.
- **Estado consolidado:** **`F3: COMPLETADA Y VERIFICADA`** · **`F4: NO INICIADA`** *(conservando como pendientes externos al cierre de F3: advertencia Node.js 20 en Actions, provisión SQL `REVOKE` DBA en F9, límites territoriales IGN en F4, ausencia de producto público y exclusión de OCR masivo/piloto antirrábico)*.
