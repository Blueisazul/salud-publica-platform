# Conector `SRC-01` — RENIPRESS / SUSALUD (PNDA) y Trazabilidad en Staging (`F3-03`)

- **Identificador de bloque:** `F3-03` (validación y respaldo en `F3-03-VALIDACIÓN`)
- **Fecha de verificación e implementación:** `2026-12-07`
- **Estado del conector:** **`COMPLETADA Y VERIFICADA` (`RESPALDADO Y VALIDADO EN CI`)** *(implementado y verificado localmente en `F3-03` con adquisición controlada real de `RENIPRESS_30-11-2026.csv` e idempotencia `HTTP 304`/`SHA-256`; posteriormente respaldado en `origin/main` mediante el commit `24cca7a7a66f55b4d20674bf78ea38951f96603d` y validado en GitHub Actions PostgreSQL 17 + PostGIS 3.5 run [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254) el `2026-12-07`)*
- **Referencias cruzadas:** [ADR-04](../decisions/ADR-04-geospatial-and-territorial-limits.md), [ADR-06](../decisions/ADR-06-data-model-and-traceability.md), [ADR-09](../decisions/ADR-09-data-acquisition-and-update-strategy.md), [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md), [data-model.md](./data-model.md), [publication-and-retention-policy.md](./publication-and-retention-policy.md), [source-inventory.md](../research/source-inventory.md), [backend/README.md](../../backend/README.md).

---

## 1. Fuente oficial y condiciones verificadas (`2026-12-07`)

- **Fuente:** `SRC-01` — *Registro Nacional de Entidades Prestadoras de Servicios de Salud - RENIPRESS* (SUSALUD, ficha activa en la Plataforma Nacional de Datos Abiertos — PNDA).
- **Dataset ID verificado:** `1e0be7ce-922c-4a84-a434-619d7d9987f9` (el conector rechaza cualquier otro ID, incluida la ficha legada `2021`).
- **URLs verificadas:**
  - Ficha HTML (licencia): `https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress` (`HTTP 200`).
  - Metadato DCAT XML: `https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml` (`HTTP 200`, `11,638` bytes, `9` distribuciones).
  - Recurso CSV vigente: `https://www.datosabiertos.gob.pe/sites/default/files/RENIPRESS_30-11-2026.csv` (`HTTP 200`, `20,025,579` bytes, `ETag: "6b0d9411-13190eb"`, `Last-Modified: Mon, 30 Nov 2026 15:19:45 GMT`).
  - Política de rastreo: `https://www.datosabiertos.gob.pe/robots.txt` (`HTTP 200`, `User-agent: *`, `Crawl-delay: 10`; rutas `/dataset/...` y `/sites/default/files/...` permitidas).
- **Licencia verificada en vivo (`2026-12-07`):** **`Open Data Commons Attribution License` (`ODC-By`)** (`http://opendefinition.org/licenses/odc-by/`).
- **Exclusiones estrictas preservadas:**
  - Las `6` columnas de fotografías (`IMAGEN_1`, `FE_ACT_IMAGEN_1`, `IMAGEN_2`, `FE_ACT_IMAGEN_2`, `IMAGEN_3`, `FE_ACT_IMAGEN_3`) se excluyen en el parseo y nunca se descargan ni almacenan.
  - `docs/research/source-samples/renipress-dcat-metadata.xml` permanece excluido de Git en `.gitignore`.
  - No se descarga `DISTRITOS_LIMITES.zip` del IGN (validación poligonal diferida a F4).
- **Hallazgo operativo de `User-Agent`:** El WAF de PNDA (`CloudWAF`) responde `HTTP 418` a cadenas con paréntesis/URL (`+https://...`) o `Python-urllib`; el token de producto RFC 9110 honesto `SANVIA/0.1` recibe `HTTP 200` sin desafíos ni suplantación de navegador.

---

## 2. Arquitectura del adaptador y flujo contractual

Implementado en [backend/apps/ingestion/connectors/renipress.py](../../backend/apps/ingestion/connectors/renipress.py) (`RenipressPndaConnector`) reutilizando el contrato `SourceConnector`, `PoliteHttpClient`, `StagingIngestionPipeline` y `RenipressEstablishmentRow` ([schemas.py](../../backend/apps/validation/schemas.py)):

1. **`fetch_metadata()`:** Verifica la licencia `ODC-By` en la ficha HTML (vía `BeautifulSoup4`), consulta el DCAT XML, valida el `dct:identifier` oficial, selecciona el corte CSV más reciente y valida que `downloadURL` use `HTTPS` en `www.datosabiertos.gob.pe`.
2. **`download_or_collect()`:** Reutiliza `PoliteHttpClient.download_to_file()` con streaming por bloques (`64 KiB`), verificación de dominio en cada solicitud/redirección (`event_hooks`), `robots.txt` + `Crawl-delay: 10`, `If-None-Match` (`ETag`), `If-Modified-Since` (`Last-Modified`), soporte `HTTP 304`, cálculo incremental `SHA-256` y control de descarga incompleta (`Content-Length`).
3. **`parse_to_staging()`:** Procesa el CSV con `csv.DictReader` de la biblioteca estándar (sin `pandas`), validando codificación `utf-8-sig` (UTF-8 BOM), separador `;`, columnas obligatorias, exclusión de `IMAGEN_1..3` y detección explícita de filas malformadas (`MALFORMED_CSV_ROW`).
4. **`validate()`:** Valida con `RenipressEstablishmentRow` (Pydantic v2), aplica normalización no destructiva (conservando crudo + normalizado), preserva la convención empírica `NORTE = Latitud` / `ESTE = Longitud` sin intercambio silencioso ni auto-verificación (`geo_verified = False`, `ign_polygon_validated = False`, `is_mappable = False`), detecta duplicados `COD_IPRESS` y clústeres espaciales multi-UBIGEO (`INCONSISTENCIA_TERRITORIAL`).
5. **`emit_run_report()`:** Genera un informe JSON reproducible con `approval_status = "PENDING"` y métricas completas de adquisición, validación y calidad.

---

## 3. Trazabilidad y conservación separada de evidencias

- **Artefactos crudos fuera de Git:** El CSV original se conserva intacto en `backend/var/staging_artifacts/SRC-01/<sha256[:16]>_<archivo>.csv` (excluido por `.gitignore` mediante `backend/var/`), sin sobrescribir archivos previos, acompañado de un archivo `.evidence.json` con los 14 metadatos de adquisición (`source_code`, `original_url`, `final_url`, `captured_at_utc`, `source_published_at`, `resource_identifier`, `http_etag`, `http_last_modified`, `size_bytes`, `sha256`, `content_type`, `http_status`, `extraction_method`, `errors`).
- **Trazabilidad en BD staging:** `StagingIngestionPipeline` registra `IngestionRun`, `Evidence` (por `COD_IPRESS` con `payload_sha256` y `raw_payload_json` sin imágenes bajo `ODC-By`), `ValidationIssue` y `AuditEvent` append-only, manteniendo `approval_status = PENDING` y `0` escrituras en `Establishment` / `Document`.

---

## 4. Evidencia reproducible del corte real `RENIPRESS_30-11-2026.csv` (`2026-12-07`)

- **SHA-256 verificado:** `0ebc091815f7926f8cc3439d5cd8375a7dd5733ccbe9a0cb74f916288eb9d8be` (`20,025,579` bytes).
- **Registros procesados:** `36,388` leídos → `36,368` válidos en staging (`27,084` `ACTIVO`, `4,457` `CIERRE_TEMPORAL`, `3,710` `BAJA_DEFINITIVA`, `1,117` `BAJA_PROVISIONAL`), `20` inválidos (`SCHEMA_VALIDATION_ERROR` por `NOMBRE` vacío en la fuente oficial), `0` duplicados `COD_IPRESS`, `0` filas malformadas.
- **Incidencias de calidad detectadas (`13,825` advertencias):** `13,172` `SIN_COORDENADAS`, `260` `INSTITUTION_SECTOR_UNMAPPED` (`OTRO`), `171` clústeres `>=3` en mismo UBIGEO, `126` clústeres multi-UBIGEO (`1,189` registros marcados `INCONSISTENCIA_TERRITORIAL`), `89` `MISSING_ESTABLISHMENT_TYPE`, `5` `FUERA_DE_PERU`, `2` `COORDENADA_INVALIDA` (`(0,0)`).
- **Idempotencia comprobada:** Segunda ejecución en vivo respondió `HTTP 304 Not Modified` (`run_status = NO_CHANGES`, `0` evidencias nuevas); segunda ejecución offline sobre el mismo CSV detectó idéntico `SHA-256` (`run_status = NO_CHANGES`, `0` evidencias nuevas).
- **Resolución de longitud de clasificación (`F3-06`):** El establecimiento activo `00028363` tiene `CLASIFICACION` de `257` caracteres (superaba el `max_length=128` inicial de `EstablishmentType.classification`). En `F3-06` se amplió de forma no destructiva (`establishments/migrations/0002_alter_establishmenttype_classification_and_more.py`) `EstablishmentType.classification` a `512` caracteres y `facility_type` a `255` (alineados con `RenipressEstablishmentRow`), eliminando el riesgo de truncamiento silencioso al promover registros `SRC-01` hacia Capa 2; además `StagingPromotionService` verifica longitudes máximas explícitamente antes de persistir.
- **Frescura (`DEC-14`):** `SourceFreshnessChecker` (`manage.py check_source_freshness`) aplica por defecto el umbral aprobado de `>40 días` sin nuevo `SHA-256` para `SRC-01`, diferenciando `FRESH`, `UNCHANGED_WITHIN_THRESHOLD`, `STALE`, `NEVER_FETCHED` y `LAST_RUN_FAILED`.
