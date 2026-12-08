# Conector `SRC-04` — Gob.pe / MINSA Normas Legales (Metadatos y Enlaces, `F3-04`)

- **Identificador de bloque:** `F3-04` (respaldo y validación CI en `F3-04-RESPALDO-CI`)
- **Fecha de investigación e implementación:** `2026-12-07` / `2026-12-08 UTC`
- **Estado del conector:** **`COMPLETADO Y VALIDADO`** *(respaldado en `origin/main` mediante el commit `ac631b6945a7b316bb9da22a351c0fea4143ecbb` y validado en GitHub Actions PostgreSQL 17 + PostGIS 3.5 run [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646) — job `147156428114` `success`; `32` pruebas offline + `4` pruebas reales PostGIS + verificación controlada en vivo de página 1 e idempotencia)*
- **Referencias cruzadas:** [ADR-06](../decisions/ADR-06-data-model-and-traceability.md), [ADR-09](../decisions/ADR-09-data-acquisition-and-update-strategy.md), [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md), [data-model.md](./data-model.md), [publication-and-retention-policy.md](./publication-and-retention-policy.md), [legal-research.md](../research/legal-research.md), [source-inventory.md](../research/source-inventory.md), [backend/README.md](../../backend/README.md).

---

## 1. Evaluación de recursos candidatos y matriz de permisos (`2026-12-07`)

Se distinguen expresamente los 6 niveles de autorización (`página pública`, `metadatos visibles`, `documento descargable`, `reutilizable`, `procesamiento automatizado` y `publicación ciudadana`):

| Recurso candidato (`SRC-04`) | Página pública | Metadatos visibles | Doc. descargable | Reutilizable | Proc. automatizado | Publicación ciudadana | Decisión `F3-04` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`/institucion/minsa/normas-legales` (página 1, sin `sheet=`)** | Sí (`HTTP 200`) | Sí (título, URL canónica, enlace PDF, `<time datetime>`, extracto) | No aplica al HTML | Metadatos factuales + citas normativas (`Art. 9 inc. b y d D.L. N.° 822`) | **Sí en modo estricto `METADATA_AND_LINK`** (página 1, `>= 5 s`, respetando `robots.txt`) | **No automática** (`approval_status=PENDING`, `validity_status=NO_VERIFICADA`) | **ACEPTADO (`METADATA_AND_LINK`)** |
| **Paginación `?sheet=N` / `&sheet=N`** | Sí | Sí | No | — | **PROHIBIDO por `robots.txt`** (`Disallow: /*?sheet=`, `Disallow: /*&sheet=`) | No | **DESCARTADO CON JUSTIFICACIÓN** (bloqueado por `GobPeMinsaConnector` y `PoliteHttpClient`) |
| **Descarga/almacenamiento masivo de PDFs (`cdn.www.gob.pe/.../*.pdf`)** | Sí (`HTTP 200`) | URL visible | Sí (manual) | Ambiguo sin licencia abierta del portal (`REQUIERE ASESORÍA LEGAL`, `DEC-06` pospuesta) | **No autorizado en F3-04** (solo se registra la URL oficial) | No | **DESCARTADO PARA DESCARGA EN F3-04** |
| **`/institucion/minsa/informes-publicaciones`** | Sí (`HTTP 200`) | Sí | Sí (PDF) | **Ambiguo (`D.L. N.° 822`)**: incluye guías, manuales e informes con expresión editorial protegible | Diferido hasta validación jurídica formal | No | **DESCARTADO / DIFERIDO CON JUSTIFICACIÓN** |
| **`/institucion/minsa/colecciones`** | Sí (`HTTP 200`) | Sí | Mixto | Mezcla normas con publicaciones editoriales | Redundante frente a `normas-legales` | No | **DESCARTADO CON JUSTIFICACIÓN** |
| **Feed `/normas-legales.rss` / API pública** | No (`HTTP 400`) | No | No | No | No disponible | No | **DESCARTADO CON JUSTIFICACIÓN** |

### Condiciones verificadas en vivo (`2026-12-07`)
- **`https://www.gob.pe/robots.txt`:** `HTTP 200` (`User-agent: *`, `Disallow: /admin/`, `Disallow: /*?sheet=`, `Disallow: /*&sheet=`; `GPTBot` `Crawl-delay: 5`).
- **Términos / Privacidad:** El pie de página enlaza a `https://www.gob.pe/institucion/pcm/informes-publicaciones/698037-politica-de-privacidad-de-gob-pe`; no existe licencia abierta expresa del portal (lo que refuerza el modo conservador `METADATA_AND_LINK` bajo `Art. 9.b` y `9.d` del `D.L. N.° 822`).
- **Alcance de la evaluación jurídica:** Esta evaluación constituye un criterio técnico-documental limitado y prudente alineado con [legal-research.md](../research/legal-research.md), y **no equivale a un dictamen legal definitivo**; cualquier ampliación hacia `/informes-publicaciones`, descarga masiva de PDFs o redistribución documental requiere validación jurídica humana previa.
- **Datos personales:** Los listados normativos contienen actos públicos oficiales (eventualmente menciones de funcionarios públicos en resoluciones); no se incorporan datos personales ciudadanos ni se almacenan copias del HTML o PDFs (`Evidence.raw_payload_json = None`).

---

## 2. Arquitectura del adaptador (`GobPeMinsaConnector`)

Implementado en [backend/apps/ingestion/connectors/gob_pe_minsa.py](../../backend/apps/ingestion/connectors/gob_pe_minsa.py) y validado con `GobPeMinsaNormRow` ([schemas.py](../../backend/apps/validation/schemas.py)):

1. **Conformidad `SourceConnector` + `PoliteHttpClient`:**
   - Exige `HTTPS` estricto sobre `www.gob.pe`, evaluación de `robots.txt` con soporte de comodines `*` en directivas `Disallow` (bloqueando `/*?sheet=` y `/*&sheet=` en solicitudes directas y redirecciones), retardo mínimo `>= 5.0 s`, concurrencia `1/dominio`, `User-Agent: SANVIA/0.1`, reintentos acotados (`max_retries=3`) y cabeceras `ETag`/`Last-Modified`.
2. **Cero descarga de PDFs y cero almacenamiento de HTML crudo:**
   - Nunca realiza solicitudes a `cdn.www.gob.pe`.
   - `Source(code="SRC-04", license_type=ART_9B_DL822, redistribution_allowed=False)` garantiza que `StagingIngestionPipeline` deje `Evidence.raw_payload_json = None`.
   - En `backend/var/staging_artifacts/SRC-04/` (excluido de Git) se escribe únicamente un sidecar `.provenance.json` de metadatos de consulta (`html_body_stored=false`, `pdf_downloaded=false`).
3. **Idempotencia resistente a `csrf-token` dinámico:**
   - `www.gob.pe` (Rails) emite un `csrf-token` y `ETag` débil distintos en cada respuesta HTML aunque el listado normativo no haya cambiado. Por ello el conector calcula un `SHA-256` canónico sobre las tarjetas normativas extraídas, garantizando `run_status = NO_CHANGES` y `0` evidencias duplicadas cuando el contenido normativo no varía.
4. **Cero interpretación jurídica y cero autopublicación:**
   - Toda ficha normalizada conserva `processing_status = ENCONTRADO`, `review_status = PENDIENTE_REVISION`, `validity_status = NO_VERIFICADA`, `publication_status = NO_PUBLICADO`, `approval_status = PENDING` y `non_clinical_disclaimer_required = True`.

---

## 3. Evidencia de verificación controlada en vivo (`2026-12-08 UTC`)

- **Run 1 (`https://www.gob.pe/institucion/minsa/normas-legales`, página 1):** `HTTP 200`, `29` normas válidas (`7` `RM`, `22` `RD`, `29/29` con enlace PDF oficial `cdn.www.gob.pe`), `0` errores, `0` advertencias, `SHA-256` canónico `2c090d917fb81f585c5c495b012c56fcef8410570c7237b792bde6989be4642f`, `Evidence.raw_payload_json` nulo en `29/29`, `pdf_downloaded = false`, `Document.objects.count() == 0`.
- **Run 2 (idempotencia en vivo con nuevo `ETag` de Rails):** `run_status = NO_CHANGES`, `evidences_created = 0`, `issues_created = 0`, mismo `SHA-256` canónico.

---

## 4. Persistencia factual y reprocesamiento controlado (`F3-06`)

Para resolver la brecha detectada en `F3-05` sin debilitar la política `METADATA_AND_LINK`:
- `Evidence.raw_payload_json` permanece estrictamente **`None`** para `SRC-04` (`redistribution_allowed=False`).
- Se añadió la columna aditiva `Evidence.factual_metadata_json` (`ingestion/migrations/0002_evidence_factual_metadata_json.py`) validada contra una lista blanca estricta de metadatos bibliográficos y de adquisición permitidos (`schema_version="src04-factual-v1"`, `source_code`, `gobpe_numeric_id`, `external_record_id`, `title`, `norm_number`, `document_type`, `institution`, `official_url`, `pdf_url`, `published_at`, `published_at_raw`, `captured_from_url`, `redistribution_policy="METADATA_AND_LINK"`, `legal_basis="ART_9B_DL822"`, `pdf_downloaded=False`, `processing_status="ENCONTRADO"`, `review_status="PENDIENTE_REVISION"`, `validity_status="NO_VERIFICADA"`, `publication_status="NO_PUBLICADO"`, `validation_status`, `validation_warnings`). Se rechaza explícitamente cualquier HTML, firma `%PDF-` o extracto editorial (`summary_excerpt`).
- `StagingIngestionPipeline.reprocess_from_evidence()` opera en modo `FACTUAL_METADATA` reconstruyendo filas vía `GobPeMinsaConnector.reconstruct_rows_from_factual_metadata()`, de forma idempotente, sin mutar `Evidence` ni hashes previos y sin consultas HTTP.
- `StagingPromotionService` promueve únicamente fichas con `Review` humana (`APROBAR`) y tipo documental canónico (rechazando `OTRO` ambiguo) hacia `Document` + `DocumentVersion(file_sha256="")` + `DocumentSource(METADATA_AND_LINK)`, siempre en `publication_status=NO_PUBLICADO`, `review_status=PENDIENTE_REVISION` y `validity_status=NO_VERIFICADA`.
