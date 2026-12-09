# Informe de Implementación y Auditoría Técnica — `F3-06`

- **ID del bloque:** `F3-06` — Resolución de brechas de promoción, trazabilidad y gobernanza
- **Proyecto:** SANVIA (`Blueisazul/salud-publica-platform`)
- **Fase:** F3 — Adquisición y procesamiento de información
- **Fecha:** `2026-12-08`
- **Estado final del bloque `F3-06`:** **`COMPLETADO Y VERIFICADO`** *(implementación local aprobada con `47/47` pruebas offline, respaldada en `origin/main` mediante los commits `c9bbb345cd7c9bee93573505168a9225b3552fea` [`F3-05`] y `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` [`F3-06`], y validada en GitHub Actions PostgreSQL 17 + PostGIS 3.5 run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) — job `147552707951` `completed / success`)*
- **Estado global de F3:** corte histórico `F3-06` (`2026-12-08`): `PARCIAL` → **actualizado el `2026-12-09` tras cierre post-merge a `COMPLETADA Y VERIFICADA`** *(ver Sección 18 y [F3-closure-audit-consolidated.md](./F3-closure-audit-consolidated.md); F4 permanece `NO INICIADA`)*
- **Referencias cruzadas:** [F3-05-closure-audit.md](./F3-05-closure-audit.md), [ADR-06](../decisions/ADR-06-data-model-and-traceability.md), [ADR-09](../decisions/ADR-09-data-acquisition-and-update-strategy.md), [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md), [data-model.md](../architecture/data-model.md), [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [SECURITY.md](../../SECURITY.md), [backend/README.md](../../backend/README.md).

---

## 1. Resumen ejecutivo

El bloque `F3-06` resuelve las cinco brechas técnicas identificadas en la auditoría `F3-05` conservando intactos `ADR-01`–`ADR-11`, el modelo aprobado de **17 entidades exactas**, la licencia `Apache-2.0`, las restricciones legales de `SRC-01` (`ODC-By`) y `SRC-04` (`METADATA_AND_LINK` / `Art. 9.b D.L. N.° 822`) y cero dependencias nuevas:

1. **Promoción controlada staging → Capa 2 (`[DESARROLLO_PROPIO_JUSTIFICADO]`):** implementado `StagingPromotionService` ([promotion.py](../../backend/apps/ingestion/promotion.py)) y el comando [promote_staging_records.py](../../backend/apps/ingestion/management/commands/promote_staging_records.py) con exigencia estricta de `Review` humana (`APROBAR` + `reviewer_user`), transaccionalidad atómica, idempotencia, política explícita de conciliación de 4 ramas protectora de campos curados, reversibilidad auditable sin borrado destructivo y prohibición absoluta de publicación automática.
2. **Persistencia y reprocesamiento factual de `SRC-04` (`[REFACTOR_FIX]` + `[DESARROLLO_PROPIO_JUSTIFICADO]`):** añadida columna aditiva `Evidence.factual_metadata_json` con validación de lista blanca estricta (sin HTML, sin PDFs, sin extractos editoriales, `raw_payload_json=None` intacto) y soporte `FACTUAL_METADATA` en `StagingIngestionPipeline.reprocess_from_evidence()`.
3. **Endurecimiento de Django Admin (`[REFACTOR_FIX]`):** `EvidenceAdmin`, `IngestionRunAdmin` y `AuditEventAdmin` unificados bajo `StrictlyReadOnlyGovernanceAdmin` (sin alta/edición/borrado, sin acciones masivas ni `delete_selected`, defensa en profundidad en `save_model`/`delete_model`/`delete_queryset`, preservando consulta HTTP `200` y operaciones del pipeline).
4. **Comprobación básica de frescura `DEC-14` (`[DESARROLLO_PROPIO_JUSTIFICADO]`):** implementado `SourceFreshnessChecker` ([freshness.py](../../backend/apps/ingestion/freshness.py)) y [check_source_freshness.py](../../backend/apps/ingestion/management/commands/check_source_freshness.py) aplicando el umbral aprobado de `>40 días` sin nuevo `SHA-256` para `SRC-01` y diferenciando `FRESH`, `UNCHANGED_WITHIN_THRESHOLD`, `STALE`, `NEVER_FETCHED` y `LAST_RUN_FAILED` sin falsos positivos.
5. **Reconciliación documental (`[REFACTOR_FIX]`):** eliminadas contradicciones obsoletas en [ARCHITECTURE.md](../../ARCHITECTURE.md), [SECURITY.md](../../SECURITY.md), [backend/README.md](../../backend/README.md), [connector-src01-renipress.md](../architecture/connector-src01-renipress.md), [connector-src04-gobpe-minsa.md](../architecture/connector-src04-gobpe-minsa.md), [ROADMAP.md](../../ROADMAP.md) y [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md).

---

## 2. Estado inicial comprobado

Antes de modificar archivo alguno, se verificó la línea base real frente a `F3-05`:

- **Rama y commits:** `main`, `HEAD == origin/main == 2d83544d0878e6df5f6b586164619cfd31e21a1e` (descendiente de `ac631b6945a7b316bb9da22a351c0fea4143ecbb` [`SRC-04`], `24cca7a7a66f55b4d20674bf78ea38951f96603d` [`SRC-01`] y `9af0ea9` [base F3]).
- **Documentos pendientes de respaldo de `F3-05`:** presentes y conservados sin alteración destructiva (`docs/audits/F3-05-closure-audit.md`, `ROADMAP.md`, `PROJECT_CONTEXT.md`).
- **CI PostgreSQL 17 + PostGIS 3.5 verificada vía API de solo lectura:**
  - Run `47971401629` (`2d83544d0878`) — `completed / success` (`2026-12-08T02:30:41Z`).
  - Run `47970900646` (`ac631b6945a7`) — `completed / success` (`2026-12-08T02:27:02Z`).
  - Run `47934767254` (`24cca7a7a66f`) — `completed / success` (`2026-12-07T22:30:25Z`).
- **Gobernanza GitHub verificada en modo solo lectura:** `main` continúa **`protected: false`**; `security_and_analysis` omitido por la API pública (**`NO VERIFICADO`**).

---

## 3. Hallazgos confirmados y descartados

| Hallazgo / Premisa de partida | Resultado de verificación | Acción aplicada en `F3-06` |
| :--- | :--- | :--- |
| Ausencia de promoción controlada staging → Capa 2 | **Confirmado** (`0` escrituras hacia `Establishment`/`Document`) | Implementado `StagingPromotionService` + `promote_staging_records` |
| `StagingRecord` como modelo de BD vs. dataclass en memoria | **Aclarado (discrepancia menor terminológica):** en `ADR-06` las 17 entidades exactas persisten staging en `Evidence` + `IngestionRun`; `StagingRecord` es dataclass in-memory en `base.py` | Conservado el modelo exacto de **17 entidades** (`test_exact_17_approved_domain_entities_registered` sigue `17/17`) añadiendo `Evidence.factual_metadata_json` |
| `SRC-04` devolvía `0` filas en `reprocess_from_evidence()` por `raw_payload_json=None` | **Confirmado** | Implementada persistencia factual allowlisted en `Evidence.factual_metadata_json` + modo `FACTUAL_METADATA` |
| `EvidenceAdmin` e `IngestionRunAdmin` permitían editar/borrar en Admin | **Confirmado** | Endurecidos bajo `StrictlyReadOnlyGovernanceAdmin` junto a `AuditEventAdmin` |
| `EstablishmentType.classification` (`128` chars) menor que valor real RENIPRESS (`257` chars en `00028363`) | **Confirmado** | Ampliación no destructiva (`512` chars en `classification`, `255` en `facility_type`) + control explícito anti-truncamiento en promoción |
| Ausencia de chequeo de frescura `DEC-14` (`>40 días` RENIPRESS) | **Confirmado** | Implementado `SourceFreshnessChecker` + `check_source_freshness` |
| Contradicciones documentales en `ARCHITECTURE.md` y `SECURITY.md` | **Confirmado** (`6df20a7`, `"sin validación real PostgreSQL/PostGIS"`, `"si se aprueba ADR-02"`) | Reconciliados todos los documentos con hechos verificados |

---

## 4. Decisiones técnicas adoptadas (OSS-first)

- **Cero dependencias nuevas:** todas las brechas se resolvieron con el stack aprobado (`Django 6.1.4`, `DRF 3.18.3`, `Pydantic 2.14.4`, `BeautifulSoup4 4.15.0`, `HTTPX 0.29.0`, `pytest 9.2.0`). No se añadieron Scrapy, Playwright, Celery, APScheduler ni OCR.
- **Preservación estricta de las 17 entidades de `ADR-06`:** en lugar de crear una entidad no aprobada para staging factual, se extendió `Evidence` con la columna nullable `factual_metadata_json` (`ingestion/migrations/0002_evidence_factual_metadata_json.py`), manteniendo intacto `raw_payload_json=None` para fuentes `METADATA_AND_LINK`.
- **Resolución no destructiva de `EstablishmentType.classification`:** la migración `establishments/migrations/0002_alter_establishmenttype_classification_and_more.py` amplía `classification` (`128 → 512`) y `facility_type` (`128 → 255`), operación estrictamente aditiva y sin pérdida de datos en PostgreSQL/SQLite, alineada con `RenipressEstablishmentRow`. Además, `StagingPromotionService` valida longitudes máximas de todos los campos destino y detiene con `HALTED_CONFLICT` cualquier valor que exceda capacidad antes que truncar silenciosamente.
- **Clasificación OSS-first:**
  - `[REFACTOR_FIX]`: `apps/ingestion/models.py`, `apps/ingestion/pipeline.py`, `apps/ingestion/connectors/gob_pe_minsa.py`, `apps/ingestion/connectors/synthetic.py`, `apps/establishments/models.py`, `apps/audit/admin.py`, `apps/ingestion/admin.py`, `apps/establishments/postgis_extensions.sql`, documentación técnica.
  - `[DESARROLLO_PROPIO_JUSTIFICADO]`: `apps/ingestion/promotion.py`, `apps/ingestion/management/commands/promote_staging_records.py`, `apps/ingestion/freshness.py`, `apps/ingestion/management/commands/check_source_freshness.py` (reglas de negocio específicas de conciliación sanitaria, protección de curaduría y `DEC-14`).

---

## 5. Archivos creados y modificados

### Archivos nuevos (`F3-06`)
- [backend/apps/ingestion/promotion.py](../../backend/apps/ingestion/promotion.py)
- [backend/apps/ingestion/freshness.py](../../backend/apps/ingestion/freshness.py)
- [backend/apps/ingestion/management/commands/promote_staging_records.py](../../backend/apps/ingestion/management/commands/promote_staging_records.py)
- [backend/apps/ingestion/management/commands/check_source_freshness.py](../../backend/apps/ingestion/management/commands/check_source_freshness.py)
- [backend/apps/establishments/migrations/0002_alter_establishmenttype_classification_and_more.py](../../backend/apps/establishments/migrations/0002_alter_establishmenttype_classification_and_more.py)
- [backend/apps/ingestion/migrations/0002_evidence_factual_metadata_json.py](../../backend/apps/ingestion/migrations/0002_evidence_factual_metadata_json.py)
- [backend/tests/pipeline/test_promotion_service.py](../../backend/tests/pipeline/test_promotion_service.py)
- [backend/tests/pipeline/test_src04_factual_reprocessing.py](../../backend/tests/pipeline/test_src04_factual_reprocessing.py)
- [backend/tests/audit/test_admin_read_only_hardening.py](../../backend/tests/audit/test_admin_read_only_hardening.py)
- [backend/tests/pipeline/test_freshness_dec14.py](../../backend/tests/pipeline/test_freshness_dec14.py)
- [docs/audits/F3-06-implementation-audit.md](./F3-06-implementation-audit.md)

### Archivos modificados (`F3-06`)
- [backend/apps/establishments/models.py](../../backend/apps/establishments/models.py)
- [backend/apps/establishments/postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql)
- [backend/apps/ingestion/models.py](../../backend/apps/ingestion/models.py)
- [backend/apps/ingestion/pipeline.py](../../backend/apps/ingestion/pipeline.py)
- [backend/apps/ingestion/connectors/gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py)
- [backend/apps/ingestion/connectors/synthetic.py](../../backend/apps/ingestion/connectors/synthetic.py)
- [backend/apps/audit/admin.py](../../backend/apps/audit/admin.py)
- [backend/apps/ingestion/admin.py](../../backend/apps/ingestion/admin.py)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [SECURITY.md](../../SECURITY.md)
- [backend/README.md](../../backend/README.md)
- [docs/architecture/connector-src01-renipress.md](../architecture/connector-src01-renipress.md)
- [docs/architecture/connector-src04-gobpe-minsa.md](../architecture/connector-src04-gobpe-minsa.md)
- [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md) *(ya contenía actualización pendiente de `F3-05`, extendida con `F3-06`)*
- [ROADMAP.md](../../ROADMAP.md) *(ya contenía actualización pendiente de `F3-05`, extendida con `F3-06`)*

### Conservado sin respaldo previo (`F3-05`)
- [docs/audits/F3-05-closure-audit.md](./F3-05-closure-audit.md) *(intacto)*

---

## 6. Modelo de promoción y conciliación

`StagingPromotionService.promote_evidences(evidence_ids=..., review=..., requested_by=...)`:

1. **Identificación explícita:** exige `evidence_ids` no vacíos y verifica existencia de cada `Evidence`.
2. **Compuerta de autorización humana (`Review`):** exige `Review` persistida con `action=APROBAR`, `reviewer_user != None`, `rationale` no vacío, correspondencia exacta con el `Evidence` o su `IngestionRun`, y ausencia de una `Review(action=RECHAZAR)` posterior.
3. **Elegibilidad técnica:** rechaza registros de fuentes inactivas/`NO_VERIFICADA`, ejecuciones `RUNNING`/`FAILED`/`NO_CHANGES` o `validation_status` no aprobado, registros con `ValidationIssue` bloqueante abierta, y documentos con tipo ambiguo (`OTRO`).
4. **Política de conciliación de 4 ramas (ejecutada bajo `transaction.atomic()`):**
   - **Dato nuevo idéntico:** devuelve `UNCHANGED` sin escribir ni duplicar registros (idempotencia verificada).
   - **Dato nuevo distinto y campo no curado:** actualiza campos no curados conservando historial (`Address.is_current=False` en dirección anterior + nueva fila `Address`; nuevas filas `GeographicLocation` y `DocumentVersion` sin borrar anteriores).
   - **Dato nuevo distinto y campo curado:** preserva los valores curados y abre `ValidationIssue(CURATED_FIELD_CONFLICT)` + `AuditEvent(PROMOTION_CONFLICT_RECORDED)`.
   - **Conflicto no resoluble automáticamente** (p. ej. `cod_ipress` perteneciente a otra `Source`, colisión de identidad `official_url` vs. `norm_number`, o exceso de longitud de columna): detiene la promoción del registro afectado (`HALTED_CONFLICT`), conserva intacta la `Evidence` y registra `ValidationIssue(PROMOTION_CONFLICT_UNRESOLVABLE)` + `AuditEvent(PROMOTION_HALTED_CONFLICT)`.
5. **Reversibilidad auditable (`revert_promotion`):** exige `Review` humana con `action in {RETIRAR, RECHAZAR}` y `reviewer_user`; restaura el estado previo desde `AuditEvent.diff_before_json` (en actualizaciones) o marca `RETIRADO`/`is_publicly_visible=False` (en promociones iniciales), sin borrar `Evidence`, `Address`, `GeographicLocation`, `DocumentVersion` ni `AuditEvent`.
6. **Límites estrictos de publicación:** todo registro promovido queda `is_publicly_visible=False`, `editorial_status in {VALIDADO_TECNICAMENTE, EN_REVISION_MANUAL}`, `is_mappable=False`, `processing_status=PROCESADO`, `review_status=PENDIENTE_REVISION`, `validity_status=NO_VERIFICADA`, `publication_status=NO_PUBLICADO`. No existe ruta automática desde ingesta hasta publicación ni endpoints ciudadanos de catálogo.

---

## 7. Tratamiento de campos curados

Se protegen explícitamente frente a sobrescritura silenciosa:
- En `GeographicLocation`: `validated_lat`, `validated_lon`, `confidence_state=VERIFICADA_MANUALMENTE`, `precision_level`, `is_mappable` y `last_verified_at`. Ante nuevas coordenadas crudas, se crea una fila histórica con los nuevos `raw_norte_lat`/`raw_este_lon` copiando intactos los valores `validated_*` y abriendo `CURATED_FIELD_CONFLICT`.
- En `Establishment`: cuando `last_verified_at` está presente, `editorial_status` es curado (`PUBLICADO`/`RETIRADO`/`SUSTITUIDO`), `is_publicly_visible=True` o existe una `Review` curatorial, se preservan `name`, `operational_status`, `editorial_status` y `is_publicly_visible`.
- En `Document`: cuando `validity_status != NO_VERIFICADA`, `review_status != PENDIENTE_REVISION`, `publication_status != NO_PUBLICADO` o `last_reviewed_at != None`, se preservan todos los atributos curados (`validity_status`, `review_status`, `publication_status`, `title`, `published_at`).
- `describe_data_provenance(entity)` permite inspeccionar explícitamente qué campos provienen de staging importado y cuáles reflejan curaduría humana, enlazando `source_code`, `evidence_id`, `ingestion_run_id` y `review_ids`.

---

## 8. Trazabilidad y eventos de auditoría

Cada transición relevante emite un `AuditEvent` append-only vinculado a `ingestion_run` y `review`:
- `STAGING_PROMOTED` (alta inicial en Capa 2 con bloque `provenance` completo: `source_code`, `source_resource_id`, `ingestion_run_id`, `evidence_id`, `payload_sha256`, `requested_by`, `authorized_by_review_id`, `authorized_by_user_id`, `data_origin`).
- `STAGING_PROMOTION_UPDATED` (actualización no curada con `diff_before_json` y `diff_after_json`).
- `PROMOTION_CONFLICT_RECORDED` (campos curados preservados + `conflict_issue_id`).
- `PROMOTION_HALTED_CONFLICT` (conflicto no resoluble detenido).
- `PROMOTION_REJECTED` (registro inelegible o ambiguo rechazado).
- `PROMOTION_REVERTED` (reversión no destructiva con `reverted_audit_event_id` y `evidences_deleted: 0`).
- `INGESTION_REPROCESSED` (ahora incluye `reprocess_mode: RAW_PAYLOAD | FACTUAL_METADATA`, `evidences_mutated: 0`, `original_hashes_preserved: True`).
- `SOURCE_FRESHNESS_CHECKED` (resultado estructurado de frescura `DEC-14`).

---

## 9. Tratamiento de `SRC-04`

- `Evidence.raw_payload_json` permanece **`None`** en todo el ciclo (ingesta, reprocesamiento y promoción), reforzado por `Evidence.clean()`.
- `Evidence.factual_metadata_json` almacena únicamente la lista blanca `RESTRICTED_FACTUAL_METADATA_ALLOWED_KEYS` (`schema_version="src04-factual-v1"`, identificadores, título, tipo documental, institución, URL oficial, enlace PDF con `pdf_downloaded=False`, fechas factuales sin inventar valores ausentes, política `METADATA_AND_LINK`, base legal `ART_9B_DL822`, `validity_status=NO_VERIFICADA`, `publication_status=NO_PUBLICADO`, estado y advertencias de validación).
- Se prohíben explícitamente HTML crudo, firmas `%PDF-`, contenido binario y extractos editoriales (`summary_excerpt`/`summary_excerpt_raw`).
- `reprocess_from_evidence()` reconstruye los metadatos mediante `GobPeMinsaConnector.reconstruct_rows_from_factual_metadata()` sin red, sin HTML y sin PDFs, manteniendo intactos los `payload_sha256` originales y registrando errores si una evidencia carece de metadatos factuales o contiene datos inválidos, sin crear fichas ficticias.

---

## 10. Seguridad de Django Admin

`StrictlyReadOnlyGovernanceAdmin` ([backend/apps/audit/admin.py](../../backend/apps/audit/admin.py)) aplicado a `AuditEventAdmin`, `EvidenceAdmin` e `IngestionRunAdmin`:
- `has_add_permission` = `False`, `has_change_permission` = `False`, `has_delete_permission` = `False` (incluso para `superuser`, verificado por HTTP `403`).
- `actions = None` y `get_actions()` retorna `{}` (elimina `delete_selected` y cualquier acción masiva de escritura).
- `get_readonly_fields()` expone todos los campos del modelo en solo lectura; `has_view_permission` conserva acceso de consulta (`HTTP 200` en listados y vistas de detalle).
- `save_model`, `delete_model` y `delete_queryset` lanzan `PermissionDenied` como defensa en profundidad.
- **Límite real documentado:** estas protecciones actúan en la capa Django Admin / ORM y **no** sustituyen privilegios de rol PostgreSQL (`REVOKE UPDATE, DELETE, TRUNCATE`) frente a SQL directo o roles `SUPERUSER`. La plantilla SQL en [postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql) queda extendida para `audit_auditevent`, `ingestion_evidence` e `ingestion_ingestionrun` para aplicación por el DBA en aprovisionamiento real (el trigger `trg_audit_event_append_only` sobre `audit_auditevent` sí está activo y probado en CI).

---

## 11. Frescura y `DEC-14`

`SourceFreshnessChecker` ([backend/apps/ingestion/freshness.py](../../backend/apps/ingestion/freshness.py)) y `manage.py check_source_freshness`:
- Aplica por defecto el umbral aprobado en `ADR-09` (`DEC-14`) de **`>40 días`** sin nuevo `SHA-256` válido para `SRC-01` (RENIPRESS) y umbral configurable (`14` días por defecto) para otras fuentes.
- Evalúa contra la última ejecución con cambio efectivo de contenido (`COMPLETED`/`PARTIAL_ERROR` con `resource_hash_sha256` no vacío), evitando confundir consultas `NO_CHANGES` con nuevo contenido real.
- Diferencia sin falsos positivos: `FRESH`, `UNCHANGED_WITHIN_THRESHOLD`, `STALE` (`is_stale_alert=True`), `NEVER_FETCHED` (`is_stale_alert=False`) y `LAST_RUN_FAILED` (`is_stale_alert=False`, `is_failure_alert=True`).
- Registra cada comprobación en `AuditEvent(event_type="SOURCE_FRESHNESS_CHECKED")` y emite salida JSON verificable (con `--fail-on-alert` opcional para Cron / Task Scheduler / GitHub Actions).

---

## 12. Pruebas ejecutadas y resultados

Ejecutadas localmente en Windows (`Python 3.13.3`, `Django 6.1.4`, `pytest 9.2.0`):

- `python backend/manage.py check` → `System check identified no issues (0 silenced)` (`exit 0`).
- `python backend/manage.py makemigrations --check --dry-run` → `No changes detected` (`exit 0`).
- Suite completa `pytest -v` → **`47 passed, 0 failed, 6 skipped, 0 warnings`** (`1.26s`):
  - `unit`: `4 passed`
  - `models`: `7 passed` (incluye `17/17` entidades exactas y guardas de `Evidence.factual_metadata_json`)
  - `connectors and not live_source`: `13 passed`
  - `idempotency`: `17 passed` (incluye `6` pruebas de promoción controlada, `2` de reprocesamiento factual `SRC-04`, `2` de frescura `DEC-14` y pruebas previas de `SRC-01`/`SRC-04`/offline)
  - `audit`: `6 passed` (incluye `4` pruebas de endurecimiento solo lectura de Admin + `2` de inmutabilidad `AuditEvent`)
- **Pruebas omitidas (`6`):**
  - `4` pruebas `@pytest.mark.postgis` (no se simulan en SQLite; requieren ejecución CI PostgreSQL 17 + PostGIS 3.5).
  - `2` pruebas `@pytest.mark.live_source` (opt-in explícito con red real; desactivadas por defecto).

---

## 13. Evidencias de CI y SHA validado

- **Commits respaldados en `origin/main` (`2026-12-08`, sin force-push):**
  - Commit 1 (`F3-05`, `1` archivo): `c9bbb345cd7c9bee93573505168a9225b3552fea` — `docs(f3): add F3-05 closure audit report`.
  - Commit 2 (`F3-06`, `26` archivos): `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` — `feat(f3): add controlled promotion, SRC-04 factual reprocessing, admin hardening, and DEC-14 freshness`.
- **Validación CI PostgreSQL 17 + PostGIS 3.5 para `F3-06` (`COMPLETADA Y VERIFICADA`):**
  - **Workflow:** [.github/workflows/backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml) (`postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`).
  - **Run ID:** [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) | **Job ID:** `147552707951` (`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`).
  - **SHA validado:** `f9d0e67afc29c0763fcf3f82f16602ca12af9f40`.
  - **Resultado final:** **`completed / success`** (`2026-12-08T14:58:09Z` → `14:58:47Z`, `15/15` pasos en `success`: salud PostgreSQL, `manage.py check`, `makemigrations --check --dry-run`, `migrate --no-input` con ambas migraciones `0002`, `postgis_extensions.sql`, suite no espacial `pytest -m "not postgis"` [`47` aprobadas] y suite real PostgreSQL/PostGIS `pytest -m postgis` [`4/4` aprobadas]).

---

## 14. Riesgos residuales

1. **Protección de base de datos pendiente de aprovisionamiento real:** los privilegios `REVOKE UPDATE, DELETE, TRUNCATE` para `sanvia_app` en `postgis_extensions.sql` siguen en plantilla hasta aprovisionar PostgreSQL de staging/producción (F9).
2. **`PoliteHttpClient._on_request_validate` ante redirecciones cross-host entre múltiples hosts permitidos:** riesgo menor heredado de `F3-05` (no afecta a `SRC-01` ni `SRC-04` porque ambos permiten un único host).
3. **Diferidos a F4 (fuera de alcance F3):** polígono distrital IGN (`DISTRITOS_LIMITES.zip`), endpoints públicos `/api/v1/*` y validación poligonal espacial de establecimientos.
4. **Gates manuales de GitHub pendientes del propietario:** rama `main` confirmada `protected: false`; *Secret Scanning* y *Push Protection* en estado `NO VERIFICABLE` por API pública.

---

## 15. Controles GitHub pendientes del propietario

Gate independiente de código, verificado nuevamente en modo solo lectura el `2026-12-08`:

| Control GitHub | Estado verificado | Instrucciones concretas para el propietario |
| :--- | :--- | :--- |
| Protección de rama `main` | **`PENDIENTE`** (`protected: false` verificado vía API) | `Settings → Branches → Add branch protection rule` (`main`): exigir status check `backend-postgis-ci` ([backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml)), bloquear *force-push* y eliminación de rama. |
| *Secret Scanning* | **`NO VERIFICADO`** *(no expuesto por API pública)* | `Settings → Code security and analysis → Secret scanning → Enable`. |
| *Push Protection* | **`NO VERIFICADO`** *(no expuesto por API pública)* | `Settings → Code security and analysis → Push protection → Enable`. |

---

## 16. Matriz de criterios de aceptación de `F3-06`

| # | Criterio de aceptación (`F3-06`) | Estado oficial | Evidencia verificable |
| :---: | :--- | :--- | :--- |
| 1 | Servicio de promoción controlada implementado y probado | **`COMPLETADO Y VERIFICADO`** *(local)* | `StagingPromotionService` + `promote_staging_records`, `6` tests en `test_promotion_service.py` |
| 2 | Revisión humana requerida antes de promover | **`COMPLETADO Y VERIFICADO`** *(local)* | Rechazo sin `Review`, sin `reviewer_user`, con `action!=APROBAR` o tras `RECHAZAR` |
| 3 | Protección efectiva de campos curados | **`COMPLETADO Y VERIFICADO`** *(local)* | Preservación probada de `validated_*`, `VERIFICADA_MANUALMENTE`, `Establishment.name` curado y `Document.validity_status`/`publication_status` |
| 4 | Idempotencia y transacciones verificadas | **`COMPLETADO Y VERIFICADO`** *(local)* | Reejecución `UNCHANGED` sin duplicados + rollback atómico probado ante excepción |
| 5 | Eventos de auditoría para promoción y revisión | **`COMPLETADO Y VERIFICADO`** *(local)* | `STAGING_PROMOTED`, `STAGING_PROMOTION_UPDATED`, `PROMOTION_CONFLICT_RECORDED`, `PROMOTION_HALTED_CONFLICT`, `PROMOTION_REJECTED`, `PROMOTION_REVERTED` |
| 6 | Ninguna publicación automática | **`COMPLETADO Y VERIFICADO`** *(local)* | `is_publicly_visible=False`, `publication_status=NO_PUBLICADO`, `validity_status=NO_VERIFICADA`, catálogo público = `0` |
| 7 | Metadatos factuales de `SRC-04` persistidos conforme a su política | **`COMPLETADO Y VERIFICADO`** *(local)* | `Evidence.factual_metadata_json` allowlisted, `raw_payload_json=None`, sin HTML/PDF/extractos |
| 8 | Reprocesamiento `SRC-04` probado desde evidencia conservada | **`COMPLETADO Y VERIFICADO`** *(local)* | `reprocess_from_evidence()` en modo `FACTUAL_METADATA` idempotente, hashes intactos, errores manejados sin fichas ficticias |
| 9 | Admin de evidencias y ejecuciones en solo lectura | **`COMPLETADO Y VERIFICADO`** *(local)* | `StrictlyReadOnlyGovernanceAdmin` en `EvidenceAdmin`, `IngestionRunAdmin` y `AuditEventAdmin` (`403` add/delete, `200` view, `get_actions()=={}`) |
| 10 | Comprobación de frescura conforme a `DEC-14` probada | **`COMPLETADO Y VERIFICADO`** *(local)* | `SourceFreshnessChecker` + `check_source_freshness` (`>40d` `SRC-01`, 5 estados diferenciados sin falsos positivos) |
| 11 | Documentación técnica reconciliada con el código | **`COMPLETADO Y VERIFICADO`** | `ARCHITECTURE.md`, `SECURITY.md`, `backend/README.md`, `connector-src01/04`, `ROADMAP.md`, `PROJECT_CONTEXT.md` |
| 12 | Suite offline aprobada | **`COMPLETADO Y VERIFICADO`** | `47 passed, 0 failed, 6 skipped, 0 warnings` + `manage.py check` + `makemigrations --check` |
| 13 | CI PostgreSQL 17 + PostGIS 3.5 aprobada para los cambios | **`COMPLETADO Y VERIFICADO`** | GitHub Actions run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, SHA `f9d0e67afc29c0763fcf3f82f16602ca12af9f40`, `completed / success`) |
| 14 | Riesgos y gates del propietario identificados sin presentarlos como completados | **`COMPLETADO Y VERIFICADO`** | Secciones 14 y 15 (CI pendiente + GitHub `main` `protected: false` y *Secret Scanning*/*Push Protection* `NO VERIFICADO`) |

---

## 17. Recomendación para la auditoría de cierre F3

1. **Respaldo y CI (`F3-06-RESPALDO-CI`):** **`COMPLETADA Y VERIFICADA`** (`c9bbb345cd7c9bee93573505168a9225b3552fea` + `f9d0e67afc29c0763fcf3f82f16602ca12af9f40`, CI PostgreSQL 17 + PostGIS 3.5 run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) en `success`; cero discrepancias de inventario).
2. **Acción manual pendiente del propietario en GitHub UI:** activar protección de rama `main`, exigir status check `backend-postgis-ci`, bloquear *force-push*/eliminación y verificar/activar *Secret Scanning* y *Push Protection*.
3. **Auditoría breve e independiente de cierre de F3:** siguiente bloque recomendado para verificar integralmente el cumplimiento de los criterios globales de F3 (incluyendo los controles manuales del propietario y el respaldo de las actualizaciones documentales de continuidad de Fase G) antes de solicitar autorización de inicio de **F4**.

---

## 18. Nota de continuidad post-merge (`2026-12-09`)

*(Las Secciones 1–17 se conservan íntegras como registro histórico del bloque `F3-06` del `2026-12-08`.)*

Los pasos de las Secciones 15 y 17 concluyeron satisfactoriamente el `2026-12-09` según [F3-closure-audit-consolidated.md](./F3-closure-audit-consolidated.md):
- [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) fusionado en `origin/main` (`da8ad25e626965386e5521b2ee28da53bd2fe7b5`), con CI `pull_request` ([`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442), [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268)) y CI post-merge ([`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003)) en `15/15` pasos `success`.
- Ruleset `Protect main` (`29032373`, con check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` y `Require branches to be up to date` ON) y `Dependency Graph` **verificados vía API**; *Dependabot alerts*, *Dependabot security updates*, *Secret scanning*, *Secret scanning alerts* y *Push protection* **confirmados ON por el propietario en GitHub UI**.
- **Estado global resultante:** **`F3: COMPLETADA Y VERIFICADA`** · **`F4: NO INICIADA`**, conservando expresamente los pendientes de mantenimiento CI (advertencia Node.js 20 en Actions), provisión SQL `REVOKE` DBA en **F9**, límites territoriales IGN en **F4**, ausencia de producto público y exclusión de OCR masivo y piloto antirrábico.
