# ADR-09 — Arquitectura de adquisición de fuentes y estrategia de actualización (`DEC-05` y `DEC-14`)

- **Identificador:** `ADR-09`
- **Decisiones asociadas:** `DEC-05` (Sistema de adquisición de datos) y `DEC-14` (Estrategia de actualización de fuentes) ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional (segunda ola)
- **Fecha de redacción:** `2026-12-05`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; sin conectores implementados ni descargas ejecutadas todavía).*

---

## 1. Problema y contexto
SANVIA depende de fuentes públicas heterogéneas y con ritmos distintos:
- **`SRC-01` — RENIPRESS en PNDA (SUSALUD):** snapshots CSV completos mensuales (~20 MB) descubribles vía XML DCAT (`ODC-By 1.0`, verificado nuevamente HTTP `200` el `2026-12-05`), con `317` registros cambiados en un solo mes y riesgo documentado de desacople entre fecha de metadato y contenido real en PNDA.
- **`SRC-04` — Gob.pe MINSA:** fichas HTML y enlaces oficiales a PDFs de normas, sin API ni RSS oficial y con `robots.txt` activo (`24` líneas, `Crawl-delay` presente, verificado HTTP `200` el `2026-12-05`).

Las fuentes **`REUNIS`** (`© Derechos Reservados 2026`), **`GEOMINSA`**, **`GEOIDEP`**, **`DIGEMID`** y fotografías **`IMAGEN_1..3`** carecen de licencia abierta verificada y **permanecen excluidas** (`NO IMPLEMENTAR por ahora`).

## 2. Alternativas
### Adquisición (`DEC-05`)
1. **Alternativa A — Conectores Python independientes con `HTTPX` (o `Requests`) + `BeautifulSoup4` + `Pydantic` + `pandas` + `pytest`**, ejecutados por interfaz `SourceConnector` hacia capa de staging.
2. **Alternativa B — Framework crawler completo (`Scrapy`) + automatización de navegador (`Playwright`)**.
### Orquestación y actualización (`DEC-14`)
1. **Alternativa 1 — Planificador ligero nativo (`Cron` en Linux / `Task Scheduler` en Windows / `GitHub Actions` programado en repo público)** + detección por `ETag`, `Last-Modified`, XML DCAT y hash `SHA-256`.
2. **Alternativa 2 — Colas distribuidas (`Celery` + `Redis` / `RQ`)**.

## 3. Criterios de evaluación
Licencia compatible con `Apache-2.0`, respeto estricto de `robots.txt` y tasas bajas, idempotencia y trazabilidad, manejo de errores parciales y reprocesamiento, compatibilidad Windows/Linux, bajo consumo de recursos (US\$0) y aislamiento absoluto respecto del catálogo ciudadano publicado.

## 4. Evidencia verificable (`2026-12-05`)
Verificación directa en PyPI y fuentes primarias el `2026-12-05`:
- `httpx` `0.29.0` (`2026-11-26`, `BSD-3-Clause`, `github.com/encode/httpx`) | `requests` `2.34.2` (`2026-05-14`, `Apache-2.0`, `github.com/psf/requests`).
- `beautifulsoup4` `4.15.0` (`2026-06-07`, `MIT`) | `pydantic` `2.14.4` (`2026-11-19`, `MIT`, `github.com/pydantic/pydantic`).
- `pandas` `3.1.2` (`2026-11-30`, `BSD-3-Clause`) | `pytest` `9.2.0` (`2026-10-27`, `MIT`, `github.com/pytest-dev/pytest`).
- `apscheduler` `3.11.3` (`2026-06-28`, `MIT`) | `scrapy` `2.20.0` (`2026-11-06`, `BSD-3-Clause`) | `playwright` `1.65.3` (`2026-12-01`, `Apache-2.0`).
- **Gobernanza de fuentes verificada (`2026-12-05`):** ficha PNDA RENIPRESS respondió HTTP `200` confirmando **`Open Data Commons Attribution License (ODC-By)`** (atribución obligatoria a SUSALUD/PNDA; no demuestra derecho automático a redistribuir el XML del portal, por lo que `renipress-dcat-metadata.xml` sigue excluido); `gob.pe/robots.txt` respondió HTTP `200` (`24` líneas, `Crawl-delay` activo).

## 5. Comparación y contrato conceptual de conectores
- **`HTTPX + BeautifulSoup4 + Pydantic + pandas + pytest`** supera a `Scrapy`/`Playwright` en el MVP porque `SRC-01` es descarga HTTP directa y `SRC-04` es HTML paginado cortés donde HTTP basta (evitando el coste en RAM/binarios de Chromium en `Playwright` y la sobrecarga de `Scrapy` para solo 2 fuentes).
- **`Cron` / `Task Scheduler` / `GitHub Actions`** supera a `Celery`/`RQ` al no requerir broker `Redis` adicional (US\$0) ni `fork()` POSIX (que falla en Windows en `RQ`).

### Contrato conceptual obligatorio `SourceConnector`
Todo conector independiente debe emitir y persistir en `IngestionRun` + `Evidence` + `ValidationIssue`:
1. **Identificación:** `source_code`, `source_resource_id`, `canonical_url`, `extraction_method`.
2. **Parámetros y cortesía HTTP:** `User-Agent` identificable de SANVIA, `timeout` acotado (`15–30 s`), reintentos con *exponential backoff* + *jitter* solo en `429`/`5xx`/timeout (máx. `3`), concurrencia `1` por dominio, lectura previa de `robots.txt` y `Crawl-delay` mínimo (`>= 5 s` en `gob.pe`).
3. **Detección de cambios e idempotencia:** envío de `If-None-Match` (`ETag`) y `If-Modified-Since` (`Last-Modified`), cálculo obligatorio de **`SHA-256`** del recurso descargado; si el `SHA-256` coincide con el último `IngestionRun` exitoso, se registra ejecución sin cambios (`NO_CHANGES`) sin duplicar registros.
4. **Salida y métricas:** `started_at`, `finished_at`, `source_published_at`, `resource_hash_sha256`, `records_seen`, `records_changed`, `errors_count`, `warnings_count`, lista de `ValidationIssue` y `approval_status = 'PENDING'`.
5. **Recuperación y reprocesamiento:** un error en una fila o página registra error parcial sin abortar ni corromper lotes previos validados; cada `IngestionRun` puede reprocesarse de forma idempotente usando la `Evidence` conservada.
6. **Frontera estricta:** **Ningún conector tiene permisos para publicar en `/api/v1/*`**; solo escribe en staging y dispara la cola de revisión humana (`Review`, ver [ADR-11](./ADR-11-publication-retention-and-traceability.md)).

### Frecuencias y monitoreo (`DEC-14`)
- **`SRC-01` (RENIPRESS):** chequeo semanal del XML DCAT + verificación reforzada entre los días 28 y 5 de cada mes (corte mensual); alerta si pasan `>40 días` sin nuevo `SHA-256`.
- **`SRC-04` (Gob.pe MINSA):** consulta cortés paginada por rango de fechas (`start_date`/`end_date`) con frecuencia semanal sobre metadatos + enlaces oficiales; alerta ante cambios de estructura HTML (`0` registros parseados o HTTP `4xx`/`5xx` repetidos).

## 6. Riesgos y limitaciones
- Cambios silenciosos de columnas en RENIPRESS o HTML en `Gob.pe` → mitigado con validación estricta `Pydantic` + alertas automáticas que bloquean promoción a catálogo.
- Falsa sensación de actualización por fecha de metadato PNDA sin cambio real de datos → mitigado validando siempre `SHA-256` real del CSV.
- Bloqueo por términos de uso o `robots.txt` → cualquier cambio restrictivo en `gob.pe/robots.txt` detiene automáticamente el conector hasta revisión humana.
- `PyMuPDF` (`AGPL-3.0`) y OCR masivo (`DEC-06`) quedan estrictamente fuera de esta arquitectura.

## 7. Recomendación
Aprobar:
- Para **`DEC-05`:** conectores independientes en Python con **`HTTPX` + `BeautifulSoup4` + `Pydantic` + `pandas` + `pytest`** (descartando `Scrapy` y `Playwright` en el MVP) bajo el contrato `SourceConnector` hacia staging.
- Para **`DEC-14`:** orquestación ligera mediante **`Cron` (VPS Linux) / `Task Scheduler` (Windows local) o `GitHub Actions` programado** (descartando `Celery` y `RQ`), con detección por `ETag`/`Last-Modified`/`SHA-256` y alertas de frescura/fallo.

## 8. Consecuencias técnicas
- El código de conectores vivirá en un módulo desacoplado del ORM web (`ingestion/connectors/`), con pruebas unitarias offline sobre fixtures pequeños en `pytest`.
- Cada ejecución alimenta `IngestionRun`, `Evidence`, `ValidationIssue` y `AuditEvent` definidos en [data-model.md](../architecture/data-model.md).

## 9. Consecuencias operativas y económicas
- Coste de licencias: **US\$0** (todas las librerías son `BSD-3`/`MIT`/`Apache-2.0`).
- Coste operativo mínimo: ejecución mensual/semanal que tarda segundos y no requiere workers 24/7 ni `Redis`.

## 10. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente la **Alternativa A (`DEC-05`)** (`HTTPX + BeautifulSoup4 + Pydantic + pandas + pytest` bajo el contrato `SourceConnector` hacia staging) y la **Alternativa 1 (`DEC-14`)** (`Cron` / `Task Scheduler` / `GitHub Actions` programado con `ETag`/`Last-Modified`/`SHA-256`), manteniendo descartados `Scrapy`, `Playwright`, `Celery`, `RQ` y `APScheduler` en el MVP y **manteniendo excluidas todas las fuentes sin licencia verificada** (`REUNIS`, `GEOMINSA`, `GEOIDEP`, `DIGEMID`, fotos `IMAGEN_1..3` y redistribución de PDFs). Esta decisión cierra `DEC-05` y `DEC-14`.

## 11. Criterios que obligarían a revisar la decisión
Incorporación futura autorizada de `>5` portales institucionales complejos (que justifique `Scrapy`), aparición de una API oficial REST de `Gob.pe` o `SUSALUD`, reactivación futura de OCR (`DEC-06`) que exija colas asíncronas, o restricciones nuevas en `robots.txt`.
