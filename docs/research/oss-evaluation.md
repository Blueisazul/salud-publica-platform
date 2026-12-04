# Evaluación de Herramientas Open-Source (OSS) — SANVIA (F1-03 / INV-02)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-03` (Tarea del roadmap: `INV-02 — Evaluación OSS`)
- **Prioridad:** P1
- **Fecha de consulta y verificación oficial:** 2026-12-02
- **Estrategia:** *OSS-first*. Investigar antes de seleccionar; seleccionar mediante ADR en F2 antes de integrar. **Ninguna herramienta listada aquí está aprobada para integración ni instalada en el proyecto.**
- **Entradas verificadas:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [decision-register.md](../decisions/decision-register.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [source-inventory.md](./source-inventory.md) y [legal-research.md](./legal-research.md).

---

## 1. Resumen ejecutivo

Esta evaluación compara **31 herramientas y componentes OSS reales** en **10 categorías funcionales** necesarias para SANVIA, verificando directamente versiones estables, fechas de lanzamiento, actividad reciente, licencias (código, dependencias y modelos), compatibilidad con Python 3.13 y Windows, coste operativo y alineación con las restricciones legales de [docs/research/legal-research.md](./legal-research.md).

### Conclusiones principales
1. **Stack candidato más proporcional para evaluar en F2 (presupuesto cero y entorno Windows):**
   - **Adquisición web:** `HTTPX` (`0.29.0`, `BSD-3-Clause`) o `Requests` (`2.34.2`, `Apache-2.0`) + `Beautiful Soup` (`4.15.0`, `MIT`) para descargas directas `ODC-By` (RENIPRESS/PNDA) y metadatos corteses de `Gob.pe`, evitando `Playwright`/`Selenium` salvo necesidad legítima demostrada.
   - **PDF y OCR (sujeto a revisión legal de `F1-02`):** `pypdf` (`7.2.0`, `BSD-3-Clause`) + `pdfplumber` (`0.11.11`, `MIT`) para PDFs nativos/tablas; `Tesseract OCR` (`5.5.5`, `Apache-2.0`, modelos `tessdata_fast`/`tessdata_best` `Apache-2.0`) y `OCRmyPDF` (`17.14.2`, `MPL-2.0` — **con revisión legal de su dependencia externa `Ghostscript` `AGPL-3.0`**) o `PaddleOCR` (`3.7.0`, `Apache-2.0`) para pruebas empíricas pendientes en español. **`PyMuPDF` (`2.2`) queda descartado/en alerta por su licencia `AGPL-3.0`/comercial** mientras `DEC-11` no adopte AGPL-3.0.
   - **Validación y pruebas:** `Pydantic` (`2.14.4`, `MIT`) + `pandas` (`3.1.2`, `BSD-3-Clause`) + `pytest` (`9.2.0`, `MIT`). Las pruebas locales reversibles sin instalación confirmaron que `pandas` carga todo RENIPRESS (`36,388` filas) en `191.5 ms` (`66.2 MB` RAM) y `Pydantic` valida `1,000` filas en `19.9 ms`.
   - **Base de datos y búsqueda:** `PostgreSQL` (`PostgreSQL License`) + `PostGIS` (`GPL-2.0` como servidor independiente) con **PostgreSQL Full Text Search** (`spanish` + `unaccent` + `pg_trgm`) para producción, y **`SQLite` (`3.49.1`) + `FTS5`** (verificado en prueba local: `27,101` IPRESS activas indexadas en `86.7 ms` y 4 consultas en `0.27 ms`) para desarrollo/pruebas locales en Windows sin fricción. Esto evita introducir `Meilisearch`, `OpenSearch` o `Elasticsearch` en el MVP.
   - **Orquestación:** Comandos de gestión + **Cron (Linux) / Programador de tareas (Windows)** o `APScheduler` (`3.11.3`, `MIT`), descartando `Celery` y `RQ` para el MVP por su complejidad y limitaciones en Windows (`RQ` requiere `fork()` POSIX).
   - **Backend (sin decidir F2):** La hipótesis de **Monolito modular `Django` (`6.1.4`, `BSD-3-Clause`)** —evaluada junto con enfoque incremental— destaca por su **administración integrada, autenticación/permisos, ORM, migraciones y soporte nativo `GeoDjango`**, reduciendo significativamente el esfuerzo para F7 (moderación/validación humana del piloto sanitario) frente a ensamblar múltiples librerías alrededor de `FastAPI` (`0.165.0`, `MIT`).
   - **Frontend y mapas:** `Vue 3` (`3.5.46`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`) + `Leaflet` (`1.9.4`, `BSD-2-Clause`) o `MapLibre GL JS` (`6.20.0`, `BSD-3-Clause`), siempre separados de las licencias/políticas de datos cartográficos (`ODbL`, `OSM Tile/Nominatim Policy`).
   - **Entorno Windows y contenedores:** **No hacer Docker obligatorio en desarrollo local** (Docker Desktop en Windows tiene restricciones comerciales para organizaciones mayores y no está instalado en el host actual); usar `venv` Python + SQLite/PostgreSQL local en desarrollo y contenedores `Docker Engine` (`Apache-2.0`) / `Podman` (`Apache-2.0`) solo de forma opcional o en despliegue Linux.

---

## 2. Alcance y metodología

### 2.1 Continuidad y estado verificado
En la inspección previa del `2026-12-02` (`main` @ `d48edbf`, sin sincronizar Git ni instalar paquetes) se verificó que:
- `docs/research/oss-evaluation.md` no existía.
- No existe ninguna decisión tecnológica aprobada (`DEC-01` a `DEC-14` permanecen abiertas en [docs/decisions/decision-register.md](../decisions/decision-register.md); `LICENSE` no existe).
- El entorno local del host es Windows (`Python 3.13.3`, `Node v24.22.2`, `Git 2.49.0`) sin `docker`, `tesseract` ni `psql` instalados, pero con `pandas 3.1.2`, `pydantic 2.13.4`, `pytest 9.1.1`, `requests 2.34.2`, `beautifulsoup4 4.15.0`, `fastapi 0.136.3`, `SQLAlchemy 2.1.9` y `sqlite3 3.49.1` (con `FTS5`) presentes globalmente, lo que permitió ejecutar **3 pruebas locales reversibles sin instalar dependencias** (Sección 17.2).

### 2.2 Fuentes de evidencia verificadas el `2026-12-02`
Todas las versiones, fechas de lanzamiento, compatibilidades Python/Windows, actividad de repositorios y licencias fueron verificadas directamente el **2026-12-02** mediante consultas no destructivas a:
- **PyPI JSON API** (`https://pypi.org/pypi/<paquete>/json`) — `31` paquetes Python.
- **npm Registry** (`https://registry.npmjs.org/<paquete>`) — `4` paquetes JS/TS.
- **GitHub REST API** (`https://api.github.com/repos/<org>/<repo>` y `/releases/latest`) — `27` repositorios oficiales.
- **Archivos `LICENSE` / `COPYRIGHT` directos** en GitHub para todos los repositorios donde la API reportó `NOASSERTION` (`pypdf`, `postgres`, `meilisearch`, `elasticsearch`, `maplibre-gl-js`, `celery`, `rq`).

---

## 3. Criterios de evaluación y escala

Se aplican los **12 criterios obligatorios** con una escala explícita **`1–5`**:
- **`5` (Óptimo):** Cumple plenamente el requisito para SANVIA con evidencia verificada, mínima fricción y coste cero.
- **`4` (Bueno):** Cumple con solidez; presenta matices menores o configuración moderada.
- **`3` (Aceptable con reservas):** Viable, pero introduce complejidad, dependencias relevantes o brechas parciales.
- **`2` (Limitado):** Fricción alta en Windows, licencia restrictiva, sobrecarga operativa o mantenimiento débil.
- **`1` (Inadecuado):** Incompatible con presupuesto cero, entorno Windows, restricciones legales o escala del MVP.

| Criterio | Qué evalúa objetivamente |
| :--- | :--- |
| **Adecuación funcional** | Resuelve la necesidad concreta de SANVIA sin sobreingeniería. |
| **Madurez** | Estabilidad de versiones, adopción en producción y trayectoria. |
| **Mantenimiento** | Actividad reciente verificada al `2026-12-02` y señales de continuidad. |
| **Licencia** | Claridad de licencia principal, dependencias/modelos y compatibilidad con `DEC-11`. |
| **Seguridad** | Prácticas de seguridad, actualizaciones activas y superficie de exposición. |
| **Integración** | Compatibilidad con Python 3.12+/3.13 y stack candidato. |
| **Windows** | Ruedas binarias (`win_amd64`/`none-any`) y ejecución local sin fricción en Windows. |
| **Recursos** | Consumo de CPU, RAM y almacenamiento proporcional al MVP. |
| **Operación** | Número de servicios y simplicidad de despliegue y mantenimiento. |
| **Coste** | Uso viable con presupuesto inicial cero (sin SaaS obligatorio). |
| **Trazabilidad** | Facilidad para conservar metadatos, fechas, URLs, hashes y evidencia. |
| **Mantenimiento futuro** | Carga técnica esperada para un equipo pequeño de SANVIA. |

En cada categoría se separa explícitamente **evidencia objetiva** (versiones, licencias, pruebas medidas), **juicio técnico**, **recomendación preliminar** e **incertidumbres pendientes**.

---

## 4. Herramientas de adquisición web

*Restricción legal heredada de `F1-02`:* Priorizar descargas directas `ODC-By` (RENIPRESS CSV + XML DCAT) y consultas corteses de metadatos en `Gob.pe` respetando `robots.txt` y la **Ley N.° 30096**. **No automatizar `REUNIS` ni `DIGEMID` ni eludir CAPTCHA/autenticación.**

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia | Py / Win wheel | Repositorio oficial | Ventajas para SANVIA | Limitaciones |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| **HTTPX** | `0.29.0` (`2026-11-26`) | `BSD-3-Clause` | `>=3.10` / Sí | `encode/httpx` | API moderna síncrona/asíncrona, HTTP/2, timeouts estrictos, excelente soporte para pruebas (`MockTransport`) | Requiere añadir librería de reintentos (p. ej., `tenacity`) si se quieren políticas avanzadas |
| **Requests** | `2.34.2` (`2026-05-14`) | `Apache-2.0` | `>=3.10` / Sí | `psf/requests` | Estándar ultra maduro, sesiones con `urllib3.Retry`, mínima curva y ya presente en el host | Solo síncrono (suficiente para descargas mensuales/diarias de SANVIA); desarrollo en modo mantenimiento estable |
| **Beautiful Soup (`beautifulsoup4`)** | `4.15.0` (`2026-06-07`) | `MIT` | `>=3.7` / Sí | `wention/BeautifulSoup4` *(Launchpad oficial)* | Parseo HTML tolerante a errores (`html.parser` o `lxml`), ideal para extraer metadatos/enlaces de fichas de `Gob.pe` | No gestiona red ni concurrencia; se combina con `HTTPX`/`Requests` |
| **Scrapy** | `2.20.0` (`2026-11-06`) | `BSD-3-Clause` | `>=3.11` / Sí | `scrapy/scrapy` | Framework completo con control de frecuencia (`AUTOTHROTTLE`), respeto nativo a `robots.txt`, pipelines y reintentos | Excesivo para 2–3 fuentes iniciales (`RENIPRESS` es un XML+CSV directo); curva mayor con Twisted y más pesado de integrar dentro de un monolito web |
| **Playwright (Python)** | `1.65.3` (`2026-12-01`) | `Apache-2.0` | `>=3.10` / Sí | `microsoft/playwright-python` | Automatización moderna de navegador headless cuando un portal legítimo requiere renderizado JS | Alto consumo de RAM/CPU y descarga de binarios Chromium (~300+ MB); **innecesario para `RENIPRESS` y `Gob.pe`** (verificados en `INV-01` como HTML/XML/CSV sin JS obligatorio) |
| **Selenium** | `4.54.0` (`2026-11-23`) | `Apache-2.0` | `>=3.10` / Sí | `SeleniumHQ/selenium` | Estándar histórico de automatización de navegadores | Más lento, más frágil en esperas y sin ventaja demostrable frente a `Playwright` si alguna vez se necesitara navegador |

- **Juicio técnico y recomendación:** Para el MVP (`RENIPRESS` + metadatos `Gob.pe`), **`HTTPX` (o `Requests`) + `Beautiful Soup`** resuelven el 100% de la adquisición con mínima complejidad, control total de frecuencia/registro de ejecuciones y pruebas unitarias deterministas. `Scrapy` queda como `ALTERNATIVA` solo si crecieran decenas de fuentes web heterogéneas; `Playwright` queda como `ALTERNATIVA` excepcional (solo ante necesidad legítima con JS); **`Selenium` queda `DESCARTADO CON JUSTIFICACIÓN`**.

---

## 5. Herramientas PDF y extracción documental

*Advertencia legal heredada de `F1-02`:* **Extraer texto de un PDF no autoriza su redistribución ni publicación íntegra.** El procesamiento local de PDFs de guías/informes de `Gob.pe`, `BVS` o `CDC` requiere validación jurídica (`D.L. N.° 822`) antes de implementarse en producción.

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia verificada | Py / Win wheel | Dependencias externas | Capacidad real (texto nativo vs. escaneado / tablas) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **pypdf** | `7.2.0` (`2026-11-26`) | `BSD-3-Clause` | `>=3.10` / Sí | Python puro | Excelente para texto nativo, metadatos PDF, conteo/rotación de páginas y detección rápida de PDFs sin capa de texto. Débil en extracción de tablas complejas; no hace OCR. |
| **pdfplumber** | `0.11.11` (`2026-11-21`) | `MIT` | `>=3.8` / Sí | `pdfminer.six` (`MIT`), `pypdfium2` (`Apache-2.0`/`BSD-3-Clause`), `Pillow` | Muy fuerte en **tablas estructuradas**, coordenadas de texto y metadatos de PDFs nativos (útil en anexos normativos del MINSA). Más lento en PDFs extensos; no hace OCR. |
| **PyMuPDF (`pymupdf`)** | `2.2` (`2026-11-25`) | **`AGPL-3.0` o Comercial Artifex** | `>=3.11` / Sí | MuPDF (C embebido) | Muy rápido y robusto ante PDFs corruptos/extensos e imágenes, **PERO su licencia `AGPL-3.0` impone copyleft de red** si se enlaza en un backend no-AGPL sin comprar licencia comercial. |
| **OCRmyPDF** | `17.14.2` (`2026-11-16`) | `MPL-2.0` *(ver deps)* | `>=3.11` / Sí | **Tesseract (`Apache-2.0`), qpdf (`Apache-2.0`), Ghostscript (`AGPL-3.0`)** | Especializado en añadir capa de texto OCR a PDFs escaneados preservando el PDF original, con rotación/enderezamiento (`--deskew`, `--rotate-pages`). Requiere binarios nativos en Windows/Linux. |
| **Apache Tika (`tika`)** | `3.4.0` (`2026-11-09`) | `Apache-2.0` | `>=3.10` / Sí | **Requiere servidor JVM (Java)** | Extrae metadatos y texto de múltiples formatos (PDF, DOCX, XLSX), pero obliga a operar un servicio Java adicional pesado (el host solo tiene Java 8 antiguo; Tika 3.x requiere Java 11+). |
| **Docling** *(complementaria)* | `2.156.0` (`2026-12-02`) | `MIT` | `3.10–3.x` / Sí | PyTorch + modelos de layout/tablas | Proyecto muy activo (IBM / LF AI & Data) que convierte PDFs complejos y tablas a Markdown/JSON estructurado; alto consumo de RAM/disco por modelos ML y requiere validar licencias de modelos descargados. |

- **Juicio técnico y recomendación:** Combinar **`pypdf` + `pdfplumber`** (licencias permisivas `BSD-3-Clause` / `MIT`, cero binarios pesados) para PDFs nativos y tablas, derivando únicamente los PDFs sin capa de texto al pipeline OCR. **`PyMuPDF` queda `DESCARTADO CON JUSTIFICACIÓN`** (por incompatibilidad `AGPL-3.0` frente a presupuesto cero y recomendación `Apache-2.0` de `DEC-11`, salvo que el propietario aprobase `AGPL-3.0` en `DEC-11`). **`Apache Tika` queda `DESCARTADO CON JUSTIFICACIÓN`** por sobredimensionamiento y dependencia JVM. **`Docling`** queda como `ALTERNATIVA` / `PENDIENTE DE EVIDENCIA` para pruebas en documentos normativos con tablas complejas.

---

## 6. OCR (con enfoque en español y documentos oficiales peruanos)

*Nota metodológica (Sección 4.3):* **No se declara superioridad empírica de ningún motor en español**, dado que no hay motores OCR instalados en el host y no se ejecutaron benchmarks sobre PDFs escaneados de `Gob.pe` (ver plan de prueba en Sección 17.2).

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia código | Licencia de modelos / dependencias críticas | CPU / RAM / GPU | Despliegue Windows / Linux | Observación para escaneos estatales (rotación, tablas, sellos) |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| **Tesseract OCR** (`+ pytesseract 0.3.13`) | `5.5.5` (`2026-11-26`, pushed `2026-12-02`) | `Apache-2.0` | **`tessdata_fast` y `tessdata_best` (`spa.traineddata`): `Apache-2.0`** verificada en GitHub (`4.1.0`) | **Solo CPU**, RAM baja (~100–300 MB), sin GPU | Binario instalable en Windows (UB Mannheim / winget) y paquete estándar en Linux | Muy maduro para texto impreso en español; sensible a escaneos torcidos, sellos superpuestos y tablas complejas si no hay preprocesamiento (`OCRmyPDF` o `OpenCV`). |
| **OCRmyPDF** | `17.14.2` (`2026-11-16`) | `MPL-2.0` | Usa Tesseract (`Apache-2.0`), qpdf (`Apache-2.0`) y **Ghostscript (`AGPL-3.0`)** vía CLI; `unpaper` (`GPL-2.0`, opcional) | Solo CPU, paralelizable por páginas | Más simple en Linux/WSL2; en Windows requiere instalar Tesseract + Ghostscript + qpdf en PATH | **Ideal como orquestador OCR de PDFs escaneados:** resuelve rotación, enderezamiento (`deskew`), omite páginas con texto nativo (`--skip-text`) y conserva el PDF auditable. **Requiere revisión legal** sobre invocación externa de Ghostscript `AGPL-3.0`. |
| **PaddleOCR** | `3.7.0` (`2026-06-11`, pushed `2026-09-16`) | `Apache-2.0` | Framework `PaddlePaddle` (`Apache-2.0`); **verificar licencia específica de cada peso de modelo (`PP-OCRv4`/`v5` / `PP-Structure`)** antes de uso productivo (`PENDIENTE DE EVIDENCIA`) | CPU viable pero lento (1–3 GB RAM); GPU recomendada para lotes grandes | Instalación compleja en Windows (dependencias nativas de PaddlePaddle y conflictos frecuentes en Python 3.13) | Fuerte en detección de texto rotado, sellos y tablas complejas (`PP-Structure`), pero mayor peso operativo y fragilidad de instalación en Windows. |
| **EasyOCR** | `1.7.2` (`2024-09-24`) | `Apache-2.0` | Depende de `PyTorch` (`BSD-3-Clause`) y detector `CRAFT` (`MIT`); **sin release en PyPI desde hace >2 años** | CPU lento, RAM alta (1.5–3+ GB); GPU recomendada | Requiere instalar `PyTorch` (~2+ GB) | Menor cadencia de mantenimiento reciente, sin ventaja clara frente a `Tesseract`/`OCRmyPDF` en CPU ni frente a `PaddleOCR` en layouts complejos. |

- **Juicio técnico y recomendación:** Para el perfil CPU-only y presupuesto cero de SANVIA, **`Tesseract OCR` (`5.5.5`, `Apache-2.0`)** —opcionalmente envuelto por **`OCRmyPDF` (`17.14.2`)** previa revisión legal de su invocación a Ghostscript— es el candidato principal para evaluar en F2 con pruebas reales sobre muestras escaneadas de `Gob.pe`. **`PaddleOCR`** queda como `ALTERNATIVA` / `PENDIENTE DE EVIDENCIA` si las pruebas muestran fallos graves de Tesseract en tablas o escaneos con sellos. **`EasyOCR` queda `DESCARTADO CON JUSTIFICACIÓN`** (sin lanzamientos en PyPI desde `2024-09-24` y alto peso de PyTorch sin ventaja demostrada).

---

## 7. Normalización, validación y pruebas automatizadas

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia | Py / Win wheel | Rol en SANVIA |
| :--- | :---: | :---: | :---: | :--- |
| **Pydantic** | `2.14.4` (`2026-11-19`) | `MIT` | `>=3.10` / Sí | Validación fila-a-fila y de esquemas de contratos/metadatos con núcleo en Rust (`pydantic-core`). **Probado localmente (`2.13.4`):** validó `1,000` filas RENIPRESS (regex 8 dígitos, UBIGEO 6 dígitos, bbox Perú) en **`19.9 ms`**. |
| **pandas** | `3.1.2` (`2026-11-30`) | `BSD-3-Clause` | `>=3.11` / Sí | Carga, limpieza, deduplicación, detección de cambios entre snapshots mensuales RENIPRESS (`36k` filas). **Probado localmente (`3.1.2`):** cargó `36,388 × 31` en **`191.5 ms`** (`~66.2 MB` RAM). |
| **Polars** | `2.2.0` (`2026-11-24`) | `MIT` | `>=3.11` / Sí | Motor columnar en Rust mucho más rápido y eficiente en memoria para millones de filas; innecesario para `36k` filas de RENIPRESS, útil si en el futuro se procesaran datasets masivos (`SRC-10` SIS/SINADEF). |
| **Pandera** | `0.36.0` (`2026-11-10`) | `MIT` | `>=3.10` / Sí | Validación declarativa de DataFrames (`pandas`/`Polars`), ideal para contratos de calidad sobre columnas completas (nulos, rangos, unicidad de `COD_IPRESS`). |
| **pytest** | `9.2.0` (`2026-10-27`) | `MIT` | `>=3.10` / Sí | Estándar indiscutido de pruebas automatizadas reproducibles en Python (`9.1.1` ya presente en el host). |

- **Recomendación preliminar:** **`Pydantic` + `pytest` + `pandas`** (con **`Pandera`** como complemento opcional si crecen las reglas de calidad tabular, y **`Polars`** como `ALTERNATIVA` solo ante volúmenes >1M filas).

---

## 8. Bases de datos y almacenamiento

| Herramienta | Versión / Actividad (`2026-12-02`) | Licencia verificada | Capacidad y adecuación a SANVIA |
| :--- | :---: | :---: | :--- |
| **PostgreSQL** (`+ psycopg 3.3.9`) | `17.x+` (repo activo `2026-12-02`; `psycopg 3.3.9` `2026-11-12`) | **`PostgreSQL License`** (permisiva); driver `psycopg` es **`LGPL-3.0-only`** | Base relacional transaccional estándar: integridad referencial, auditoría/versionado de cortes RENIPRESS, búsqueda FTS nativa en español y soporte directo para `PostGIS`. |
| **PostGIS** | `3.5+` (repo activo `2026-12-02`) | **`GPL-2.0` (`GPL-2.0-or-later`)** | Extensión espacial líder sobre PostgreSQL: consultas por distancia/radio, validación punto-en-polígono por UBIGEO (`1,891` distritos), índices GiST en `EPSG:4326`. Al ejecutarse como servidor de BD accedido vía SQL, no impone GPL al código cliente de SANVIA (ver Sección 14). |
| **SQLite** *(stdlib Python)* | `3.49.1` (verificado en host Python `3.13.3`) | **Dominio público** | Cero instalación en Windows, archivo único, ideal para desarrollo local, pruebas automatizadas rápidas y prototipos sin Docker ni servidor de BD. Limitado en escritura concurrente y sin PostGIS nativo (SpatiaLite añade fricción en Windows). |
| **Sistema de archivos + manifiestos SHA-256** | Nativo OS (Windows / Linux) | N/A | Almacenamiento proporcional para copias legítimas (`ODC-By`, p. ej. snapshots mensuales RENIPRESS de `~20 MB` = `~240 MB/año`) con registro de hash `SHA-256`, fecha de descarga y URL oficial en PostgreSQL. |
| **Almacenamiento de objetos OSS (MinIO / Garage)** | — | `AGPL-3.0` (MinIO) / `AGPL-3.0` (Garage) | **Innecesario para el MVP** (el volumen anual de snapshots RENIPRESS y metadatos cabe sobradamente en disco local con copias de seguridad periódicas). |

- **Recomendación preliminar:** **`PostgreSQL` + `PostGIS`** como motor principal a evaluar en F2, **`SQLite`** para pruebas/desarrollo local ligero en Windows, y **sistema de archivos + SHA-256** para conservación de evidencia legítima (sin bases distribuidas ni *object storage* complejo en el MVP).

---

## 9. Búsqueda e indexación

*Restricción respetada:* Sin búsqueda vectorial, RAG ni IA como requisito de este bloque.

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia verificada | Español / Tolerancia errores | Recursos y operación | Adecuación al MVP SANVIA |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **PostgreSQL Full Text Search (`tsvector` + `unaccent` + `pg_trgm`)** | Integrado en PostgreSQL | `PostgreSQL License` | Stemming nativo en español (`spanish`), eliminación de tildes (`unaccent`), ranking (`ts_rank_cd`), tolerancia a errores vía trigramas (`pg_trgm`) y filtros SQL/geográficos combinados en una sola consulta | **Cero servicios extra**; RAM compartida con BD | **Óptimo para el MVP:** cubre `27k` IPRESS activas + miles de fichas normativas sin sincronizar un segundo motor. |
| **SQLite FTS5** | Integrado en SQLite `3.49.1` | Dominio público | Tokenizador `unicode61 remove_diacritics 2` (probado localmente: `clinica` == `clínica`), prefijos (`hospit*`), ranking BM25; **sin stemming español nativo** | **Cero servicios extra**; prueba local: `27,101` filas indexadas en `86.7 ms` | Excelente para pruebas locales en Windows y prototipos sin PostgreSQL. |
| **Meilisearch** | `v1.59.0` (`2026-11-30`); cliente Python `0.43.0` | **Core `MIT`** *(partes Enterprise Edition bajo licencia propietaria/separada en `LICENSE`)* | Excelente tolerancia a errores tipográficos (*typo-tolerance*) y filtros facetados | Servicio adicional en Rust (~256–512 MB RAM base) + pipeline de sincronización | `ALTERNATIVA` sólida **solo si** en F4–F6 la tolerancia a errores de `pg_trgm` resultara insuficiente. |
| **OpenSearch** | `3.10.1` (`2026-11-24`); `opensearch-py 3.2.0` | `Apache-2.0` | Excelente analizador en español, sinónimos y facetas | **Muy pesado** (JVM, mínimo 2–4 GB RAM solo para el motor) | **`DESCARTADO CON JUSTIFICACIÓN`** para el MVP (desproporcionado en RAM y operación para presupuesto cero). |
| **Elasticsearch** | `v9.5.7` (`2026-11-23`) | **Triple licencia: `AGPL-3.0` / `SSPL 1.0` / `Elastic License 2.0`** | Excelente en español y relevancia | Muy pesado (JVM, 2–4+ GB RAM) + **licencia no permisiva** | **`DESCARTADO CON JUSTIFICACIÓN`** (licencia restrictiva + alto coste de RAM/operación sin justificación). |

---

## 10. Orquestación y automatización periódica

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia | Compatibilidad Windows | Dependencias extra | Evaluación para SANVIA |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Cron (Linux) / Programador de tareas (Windows) + comandos CLI/Django** | Nativo OS | N/A | **Nativa** | **Ninguna** (la persistencia de ejecuciones se guarda en la BD de SANVIA) | **Máxima simplicidad para el MVP:** RENIPRESS se actualiza **1 vez al mes** y `Gob.pe` puede consultarse diariamente. Cero brokers (sin Redis/RabbitMQ), reintentos e idempotencia controlados en Python y trazabilidad directa en BD. |
| **APScheduler** | `3.11.3` (`2026-06-28`) | `MIT` | **Nativa** (Python puro) | Ninguna obligatoria (puede usar PostgreSQL/SQLite como *job store*) | Buena `ALTERNATIVA` liviana si se desea programación embebida en Python multiplataforma (cuidado con múltiples workers web ejecutando el mismo scheduler). |
| **Celery** | `5.7.0` (`2026-11-05`) | `BSD-3-Clause` | **Limitada** (el pool `prefork` no es soportado oficialmente en Windows; requiere workarounds `--pool=solo`/`threads`) | Requiere broker externo (**Redis** o **RabbitMQ**) + worker + Celery Beat | **`DESCARTADO CON JUSTIFICACIÓN` para el MVP** (sobreingeniería: añade 2–3 procesos/servicios y fricción en Windows para cargas mensuales/diarias). Reconsiderar solo si F3/F8 requieren colas OCR intensivas en Linux. |
| **RQ (Redis Queue)** | `3.0.1` (`2026-11-28`) | `BSD-2-Clause` | **Incompatibilidad nativa** (depende de `os.fork()` POSIX) | Requiere **Redis** | **`DESCARTADO CON JUSTIFICACIÓN`** (no ejecuta nativamente en Windows y requiere Redis). |

---

## 11. Backend y arquitectura de aplicación (`Django` vs. `FastAPI`)

*Evaluación preparatoria para `DEC-01` en F2 (no es decisión definitiva).*

| Dimensión | **Django** (`6.1.4`, `2026-12-02`, `BSD-3-Clause`, `py>=3.12`) + **DRF** (`3.18.3`) | **FastAPI** (`0.165.0`, `2026-11-18`, `MIT`, `py>=3.11`) + **SQLAlchemy** (`2.1.9`) + **Alembic** (`1.20.1`) |
| :--- | :--- | :--- |
| **Administración y moderación (F7)** | **Django Admin integrado de fábrica:** CRUD completo, filtros, búsqueda, permisos por modelo y bitácora básica listos para revisión humana de normas, alertas de fuentes y validación del piloto sanitario. | **No incluye panel administrativo:** exige construir uno a medida (Vue/frontend) o integrar librerías de terceros (`SQLAdmin`, etc.) con menor madurez. |
| **Autenticación, permisos y seguridad** | Sistema probado de usuarios, grupos, permisos, CSRF, hashing de contraseñas, cabeceras seguras y política formal de avisos/parches de seguridad. | Ofrece utilidades OAuth2/JWT básicas; autenticación, roles, sesiones, CSRF y políticas de seguridad deben ensamblarse y mantenerse manualmente. |
| **ORM, migraciones y geoespacial** | ORM integrado + migraciones automáticas + **`GeoDjango`** (soporte de primera clase para `PostGIS` y widgets de mapas en Admin). | Requiere ensamblar `SQLAlchemy` + `Alembic` + `GeoAlchemy2` (más flexible para consultas SQL complejas, pero mayor código de configuración). |
| **API REST y validación** | Excelente con `Django REST Framework` (`3.18.3`) o `Django Ninja` (Pydantic); OpenAPI vía `drf-spectacular`. | **Sobresaliente de fábrica:** validación automática con `Pydantic v2`, OpenAPI/Swagger nativo y excelente soporte `async`. |
| **Integración con procesamiento Python y Vue 3 + TS** | Total (comandos `manage.py` para pipelines de ingesta/validación + API JSON consumida por Vue 3 + TypeScript). | Total (scripts Python + API JSON + Vue 3 + TypeScript). |
| **Adecuación a monolito modular** | **Muy alta:** apps internas separadas por dominio (`sources`, `directory`, `normative`, `guidance`, `admin`) dentro de un único despliegue. | Alta si se impone disciplina estricta de estructura, pero tiende a fragmentar decisiones de infraestructura desde el día 1. |
| **Complejidad operativa y mantenimiento** | Menor carga para un equipo pequeño; actualizaciones previsibles y calendario LTS claro (nota: `Django 6.1.4` exige `Python >=3.12`, plenamente compatible con `Python 3.13.3` del host; también existen ramas LTS). | Excelente si el producto fuera una API pura sin backoffice; para SANVIA (que exige validación humana fuerte en F7), traslada más trabajo de desarrollo al equipo. |

- **Evaluación expresa de la hipótesis Django:** La evidencia técnica respalda fuertemente la hipótesis de **`Django` como backend principal con administración integrada y Python para extracción/procesamiento** para un monolito modular de presupuesto cero, porque SANVIA no es solo una API de consulta: su riesgo crítico (calidad sanitaria y vigencia normativa) exige un **backoffice auditable de moderación humana (F7)** desde etapas tempranas. **`FastAPI`** permanece como `ALTERNATIVA` legítima para evaluar en el ADR `DEC-01` de F2 (por ejemplo, si el equipo decidiera construir un panel administrativo dedicado en Vue 3).

---

## 12. Frontend y mapas

*Separación obligatoria (heredada de `F1-02`):* Las licencias abajo cubren **únicamente el software cliente**. Los datos cartográficos (`OpenStreetMap ODbL 1.0`, `RENIPRESS ODC-By`) y los servidores de tiles/geocodificación (`OSM Tile Policy`, `Nominatim Policy`) tienen condiciones independientes. **Nunca depender de `tile.openstreetmap.org` ni `nominatim.openstreetmap.org` como infraestructura gratuita ilimitada para producción o geocodificación en lote.**

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia verificada | Evaluación para SANVIA |
| :--- | :---: | :---: | :--- |
| **Vue 3 (`vue`)** | `3.5.46` (`2026-11-20`) | `MIT` | Framework maduro, ligero, reactivo, excelente rendimiento en dispositivos modestos y muy buena curva de mantenimiento. |
| **TypeScript (`typescript`)** | `7.0.2` (`2026-07-08`) | `Apache-2.0` | Tipado estático clave para contratos de directorio sanitario, estados de verificación geográfica y avisos normativos sin errores silenciosos. |
| **Leaflet (`leaflet`)** | `1.9.4` (`2023-05-18`; repo activo `2026-12-02`) | `BSD-2-Clause` | Ultra liviano (~42 KB), sin WebGL obligatorio (ideal para teléfonos de gama baja), maduro y sencillo para marcadores/clustering de IPRESS sobre tiles raster. Cadencia de lanzamientos muy conservadora. |
| **MapLibre GL JS (`maplibre-gl`)** | `6.20.0` (`2026-11-27`) | `BSD-3-Clause` | Motor moderno muy activo para **tiles vectoriales** (compatible con `PMTiles` estáticos autohospedables — gran opción de coste casi cero a evaluar en `INV-03`). Requiere WebGL y mayor peso de bundle que Leaflet. |

- **Recomendación preliminar:** **`Vue 3` + `TypeScript`** como base frontend para evaluar en F2 (`DEC-02`); evaluar **`Leaflet`** (simplicidad y compatibilidad universal) frente a **`MapLibre GL JS`** (tiles vectoriales/`PMTiles` sin costes de servidor) durante **`INV-03` (investigación geoespacial)** antes de cerrar `DEC-08`.

---

## 13. Contenedores y entorno de desarrollo local en Windows

*Realidad verificada del entorno:* El host actual (Windows 11, Python `3.13.3`, Node `v24.22.2`) **no tiene `docker` ni `docker-compose` instalados**.

| Herramienta | Versión / Fecha (`2026-12-02`) | Licencia y matiz Windows | Evaluación con presupuesto cero |
| :--- | :---: | :--- | :--- |
| **Desarrollo local nativo en Windows (`venv` + `SQLite` / `PostgreSQL` nativo)** | Python `3.13.3` + `SQLite 3.49.1` ya disponibles | Permisivas / Dominio público | **Cero fricción y cero coste:** permite desarrollar, ejecutar pipelines Python, correr `pytest` y levantar frontend Vue 3 sin virtualización ni consumo extra de RAM. |
| **Docker Engine + Docker Compose (Linux / WSL2)** | `docker-v29.10.1` (`2026-11-24`) / Compose `v5.8.1` (`2026-11-27`) | **`Apache-2.0`** *(solo Engine y Compose)* | Excelente para reproducibilidad en despliegue Linux y CI; en Windows puede ejecutarse dentro de WSL2 sin Docker Desktop. |
| **Docker Desktop (Windows)** | Producto comercial empaquetado | **Licencia comercial Docker Subscription** *(gratuito solo uso personal/educativo/pequeñas empresas <250 empleados y <\$10M ingresos)* | **No convertirlo en dependencia obligatoria** para contribuir a SANVIA (evita barreras de licencia para futuras entidades colaboradoras y evita sobrecarga de RAM en Windows). |
| **Podman** *(alternativa OSS)* | `v6.2.1` (`2026-11-24`) | **`Apache-2.0`** | Alternativa 100% abierta sin demonio root ni suscripción comercial, compatible con `Dockerfile` y Compose en Windows/WSL2 y Linux. |

- **Recomendación preliminar:** Mantener el desarrollo y las pruebas automatizadas **100% ejecutables de forma nativa en Windows sin Docker obligatorio** (`venv` + `SQLite`/`PostgreSQL`), ofreciendo `Dockerfile` / Compose opcionalmente (compatible con `Docker Engine` Linux y `Podman`) para despliegue reproducible en F2/F9.

---

## 14. Comparación de licencias y gobernanza (7 capas)

> **`DEC-11` permanece `PENDIENTE` de aprobación expresa del propietario** (no se crea `LICENSE`). Ninguna herramienta OSS otorga permisos sobre los datos o documentos que procesa.

### 14.1 Separación obligatoria de las 7 capas
1. **Código de la herramienta:** Licencia del paquete principal (ej. `MIT`, `BSD-3-Clause`, `Apache-2.0`, `MPL-2.0`, `AGPL-3.0`).
2. **Dependencias relevantes:**
   - **`psycopg` (`LGPL-3.0-only`):** Compatible con `Apache-2.0`, `MIT` y `AGPL-3.0` en Python siempre que se use como biblioteca estándar enlazada dinámicamente sin modificar su código fuente (si se modificara `psycopg`, los cambios a esa librería deben compartirse bajo LGPL).
   - **`Ghostscript` (usado por `OCRmyPDF`, `AGPL-3.0`):** Al invocarse como proceso externo CLI desde `OCRmyPDF` (`MPL-2.0`), la frontera legal de obra derivada en red **`REQUIERE REVISIÓN LEGAL`** antes de usar `OCRmyPDF` en un servicio web público (aunque en SANVIA el OCR sería un pipeline interno offline y no un servicio expuesto directamente al público).
   - **`PostGIS` (`GPL-2.0`):** Se ejecuta dentro del servidor `PostgreSQL` como proceso separado accedido vía protocolo SQL; no vuelve GPL al código de aplicación de SANVIA.
3. **Modelos OCR:** `tessdata_fast` y `tessdata_best` de Tesseract verificados bajo **`Apache-2.0`**; en `PaddleOCR` y `Docling` los pesos de modelos individuales deben verificarse caso por caso antes de adopción (`PENDIENTE DE EVIDENCIA`).
4. **Datos de entrenamiento:** Distintos de los pesos; en Tesseract/PaddleOCR/EasyOCR los corpus de entrenamiento no se redistribuyen con SANVIA, pero conviene no reempaquetar modelos de origen no verificado.
5. **Datos externos procesados:** `RENIPRESS` (`ODC-By 1.0`), `OpenStreetMap` (`ODbL 1.0` — cuidado con *Share-Alike*), `REUNIS` (`© Derechos Reservados` — excluido), `GEOMINSA`/`GEOIDEP` (`NO VERIFICADO`).
6. **Documentos obtenidos:** Normas oficiales de `Gob.pe` (Art. 9.b `D.L. N.° 822`) vs. guías/informes institucionales y fotografías `IMAGEN_1..3` (protegidos salvo licencia expresa).
7. **Servicios externos utilizados:** `OSM Tile Usage Policy` y `Nominatim Usage Policy` (prohibido uso masivo en servidores comunitarios).

### 14.2 Alertas de compatibilidad con `DEC-11` (`Apache-2.0` recomendada vs. `MIT` vs. `AGPL-3.0`)
- **Incompatibilidad directa detectada:** **`PyMuPDF` (`AGPL-3.0` / Comercial)** es incompatible con un proyecto `Apache-2.0` o `MIT` sin adquirir licencia comercial (presupuesto cero) o migrar todo el proyecto a `AGPL-3.0`.
- **Alerta de licencia mixta:** **`Meilisearch`** mezcla núcleo `MIT` con módulos `Enterprise Edition` separados; **`Elasticsearch`** usa triple licencia `AGPL-3.0`/`SSPL`/`ELv2`.
- **Compatibilidad limpia verificada:** `HTTPX`, `Requests`, `Beautiful Soup`, `pypdf`, `pdfplumber`, `Tesseract` + `tessdata`, `pandas`, `Polars`, `Pandera`, `Pydantic`, `pytest`, `PostgreSQL`, `SQLite`, `APScheduler`, `Django`, `DRF`, `FastAPI`, `SQLAlchemy`, `Alembic`, `Vue 3`, `TypeScript`, `Leaflet`, `MapLibre GL JS` y `Podman` son todas licencias permisivas (`MIT`, `BSD-2/3-Clause`, `Apache-2.0`, `PostgreSQL`, dominio público), compatibles tanto si `DEC-11` adopta `Apache-2.0` como `MIT` o `AGPL-3.0`.

---

## 15. Matriz comparativa consolidada (Escala 1–5)

*Puntuaciones basadas en la evidencia objetiva recopilada el `2026-12-02` (Secciones 4–14).*

| Herramienta (Categoría) | Adec. | Madur. | Mant. | Lic. | Seg. | Integ. | Win | Rec. | Oper. | Coste | Traz. | Mant. fut. | Prom. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **HTTPX** (Adquisición) | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **4.9** |
| **Requests** (Adquisición) | 4 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **4.8** |
| **Beautiful Soup** (Parsing HTML) | 5 | 5 | 4 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **4.8** |
| **Scrapy** (Scraping) | 3 | 5 | 5 | 5 | 5 | 4 | 4 | 4 | 3 | 5 | 5 | 3 | **4.3** |
| **Playwright** (Navegador) | 2 | 5 | 5 | 5 | 4 | 4 | 4 | 2 | 2 | 5 | 4 | 3 | **3.8** |
| **pypdf** (PDF nativo) | 5 | 5 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **4.9** |
| **pdfplumber** (PDF tablas) | 5 | 4 | 5 | 5 | 4 | 5 | 5 | 4 | 5 | 5 | 4 | 4 | **4.6** |
| **PyMuPDF** (PDF) | 5 | 5 | 5 | **1** | 4 | 5 | 5 | 5 | 5 | 2 | 5 | 3 | **4.2*** |
| **Tesseract OCR** (OCR) | 4 | 5 | 5 | 5 | 4 | 4 | 4 | 4 | 4 | 5 | 4 | 4 | **4.3** |
| **OCRmyPDF** (OCR PDF) | 5 | 5 | 5 | **3** | 4 | 4 | 3 | 4 | 3 | 5 | 5 | 4 | **4.2** |
| **PaddleOCR** (OCR) | 4 | 4 | 4 | 4 | 3 | 3 | 2 | 2 | 2 | 5 | 4 | 3 | **3.3** |
| **EasyOCR** (OCR) | 3 | 3 | **2** | 4 | 3 | 3 | 3 | 2 | 2 | 5 | 3 | 2 | **2.9** |
| **Pydantic** (Validación) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **5.0** |
| **pandas** (Datos tabulares) | 5 | 5 | 5 | 5 | 4 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | **4.8** |
| **pytest** (Pruebas) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **5.0** |
| **PostgreSQL + PostGIS** (BD) | 5 | 5 | 5 | 4 | 5 | 5 | 4 | 4 | 4 | 5 | 5 | 5 | **4.7** |
| **SQLite + FTS5** (Local/Test) | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **4.8** |
| **PostgreSQL FTS** (Búsqueda) | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | **4.9** |
| **Meilisearch** (Búsqueda) | 4 | 4 | 5 | **3** | 4 | 4 | 4 | 3 | 3 | 5 | 4 | 3 | **3.8** |
| **OpenSearch** (Búsqueda) | 3 | 5 | 5 | 5 | 5 | 4 | 3 | **1** | **1** | 4 | 4 | 2 | **3.5** |
| **Cron / Task Scheduler** (Orq.) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **4.9** |
| **APScheduler** (Orq.) | 4 | 4 | 4 | 5 | 4 | 5 | 5 | 5 | 4 | 5 | 4 | 4 | **4.4** |
| **Celery** (Orq.) | 2 | 5 | 5 | 5 | 4 | 4 | **2** | 3 | 2 | 5 | 4 | 2 | **3.6** |
| **Django + DRF** (Backend) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | **4.9** |
| **FastAPI + SQLAlchemy** (Backend) | 4 | 5 | 5 | 5 | 4 | 5 | 5 | 5 | 4 | 5 | 4 | 4 | **4.6** |
| **Vue 3 + TypeScript** (Frontend) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **4.9** |
| **Leaflet** (Mapas cliente) | 5 | 5 | 3 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **4.8** |
| **MapLibre GL JS** (Mapas vec.) | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 5 | 4 | 4 | **4.6** |

*\*Nota: `PyMuPDF` obtiene `1` en Licencia por `AGPL-3.0`/Comercial, lo que actúa como bloqueador si `DEC-11` adopta `Apache-2.0` o `MIT`.*

---

## 16. Enfoques arquitectónicos proporcionales

*Comparativa preparatoria para F2 (sin diagramas definitivos, contratos API ni modelo de datos final).*

| Criterio | **A. Monolito modular Django** | **B. FastAPI con componentes separados** | **C. Arquitectura mínima incremental** |
| :--- | :--- | :--- | :--- |
| **Complejidad inicial** | **Baja-Media:** estructura estándar clara con Admin, ORM, migraciones y seguridad incluidos. | **Media-Alta:** requiere integrar manualmente ORM, migraciones, autenticación, permisos y backoffice. | **Mínima:** empieza con scripts Python de ingesta/validación + BD + interfaz web mínima, incorporando módulos al validar necesidades. |
| **Número de servicios (MVP)** | **2** (App Django + PostgreSQL/PostGIS; frontend estático Vue 3). | **2–4** (API FastAPI + BD + panel admin separado + posibles colas). | **1–2** (procesos Python locales + BD/archivos; crece hacia A en F3/F4). |
| **Administración / moderación (F7)** | **Muy alta (inmediata)** gracias a Django Admin y permisos granulares. | **Baja inicialmente** (alto esfuerzo de construcción propia). | Diferida hasta incorporar backend (riesgo si se pospone el flujo de validación sanitaria). |
| **Facilidad de pruebas y seguridad** | Muy alta (`pytest-django`, CSRF/auth/permisos auditados por comunidad). | Alta en API (`pytest` + `TestClient`); seguridad de backoffice a cargo del equipo. | Alta en pipelines de datos; baja en gobernanza web hasta añadir framework. |
| **Despliegue y coste operativo** | **Bajo** (un único contenedor/proceso WSGI/ASGI + PostgreSQL). | **Bajo-Medio** (más piezas a versionar y coordinar). | **Muy bajo inicialmente**, con riesgo de retrabajo si no se define pronto el contenedor web. |
| **Escalabilidad proporcional** | Alta para el volumen de Perú (`36k` IPRESS + normativa + consultas ciudadanas); escalable por lectura/caché. | Muy alta en concurrencia API; sobreingeniería en backoffice. | Escala solo si evoluciona ordenadamente hacia un monolito modular. |

### Recomendación arquitectónica preliminar (para ADR en F2)
Se recomienda evaluar como opción principal un **híbrido pragmático entre Enfoque A y Enfoque C**: **Monolito modular `Django` desplegado de forma incremental** (empezando con **cero servicios auxiliares** —sin Redis, sin Celery, sin Meilisearch, sin Docker obligatorio en Windows—, usando `PostgreSQL + PostGIS + FTS` en producción y `SQLite` en desarrollo/pruebas locales, más comandos Python `manage.py` con `HTTPX` + `Pydantic` + `pandas` para F3).

**Evidencia adicional necesaria antes de aprobar el ADR en F2:**
1. Resultados de **`INV-03` (geoespacial)** sobre `PostGIS` + `Leaflet`/`MapLibre` + tiles `PMTiles` y geocodificación del `25.71%` faltante de RENIPRESS.
2. Pruebas empíricas OCR sobre una muestra real de PDFs escaneados de `Gob.pe` (tras validación legal de `F1-02`).
3. Definición del alcance exacto del MVP (piloto de mordeduras/rabia + directorio + biblioteca normativa) y aprobación de `DEC-11`.

---

## 17. Recomendaciones preliminares y estado de pruebas

### 17.1 Tabla consolidada de recomendaciones (para F2)

| Componente | Candidato recomendado | Alternativa | Evidencia | Licencia | Madurez | Complejidad | Estado de decisión |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Adquisición HTTP** | `HTTPX 0.29.0` | `Requests 2.34.2` | PyPI `2026-12-02`, Win wheel | `BSD-3-Clause` / `Apache-2.0` | Alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Parsing HTML** | `Beautiful Soup 4.15.0` | `Scrapy 2.20.0` (solo multi-sitio) | PyPI `2026-12-02` | `MIT` | Muy alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Navegador headless** | *Ninguno en MVP* | `Playwright 1.65.3` | PyPI `2026-12-02` | `Apache-2.0` | Alta | Media-Alta | **`ALTERNATIVA`** *(solo si JS obligatorio legítimo)* |
| **PDF texto nativo y tablas** | `pypdf 7.2.0` + `pdfplumber 0.11.11` | `Docling 2.156.0` | PyPI/GitHub `2026-12-02` | `BSD-3-Clause` + `MIT` | Alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** *(con revisión legal PDFs)* |
| **PDF (`PyMuPDF`)** | *No recomendado* | — | GitHub/PyPI `2026-12-02` | `AGPL-3.0` / Comercial | Muy alta | Baja | **`DESCARTADO CON JUSTIFICACIÓN`** *(salvo DEC-11 = AGPL)* |
| **OCR motor base** | `Tesseract OCR 5.5.5` (+ `tessdata` `spa`) | `PaddleOCR 3.7.0` | GitHub `2026-12-02`; sin benchmark local aún | `Apache-2.0` (código y modelos) | Muy alta | Media | **`PENDIENTE DE EVIDENCIA`** *(benchmark español pendiente)* |
| **OCR envoltorio PDF** | `OCRmyPDF 17.14.2` | Preproceso `OpenCV` + Tesseract | PyPI/GitHub `2026-12-02`; usa Ghostscript `AGPL-3.0` | `MPL-2.0` + dep. `AGPL-3.0` | Alta | Media | **`REQUIERE REVISIÓN LEGAL`** *(y benchmark español)* |
| **Validación y datos** | `Pydantic 2.14.4` + `pandas 3.1.2` + `pytest 9.2.0` | `Polars 2.2.0` + `Pandera 0.36.0` | **Probado en host** (`191.5 ms` / `19.9 ms`) | `MIT` / `BSD-3-Clause` | Muy alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Base de datos** | `PostgreSQL` + `PostGIS` | `SQLite 3.49.1` (dev/test local) | GitHub/COPYRIGHT `2026-12-02` | `PostgreSQL` + `GPL-2.0` (servidor) | Muy alta | Baja-Media | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Búsqueda textual** | `PostgreSQL FTS` (`spanish`+`unaccent`+`pg_trgm`) | `SQLite FTS5` (local) / `Meilisearch 1.59.0` | **FTS5 probado en host** (`86.7 ms` / `0.27 ms`) | `PostgreSQL` / Dominio público | Muy alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Orquestación** | `Cron` / `Task Scheduler` + comandos Python | `APScheduler 3.11.3` | Nativo OS / PyPI `2026-12-02` | Nativo / `MIT` | Muy alta | Muy baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** |
| **Backend** | `Django 6.1.4` + `DRF 3.18.3` | `FastAPI 0.165.0` + `SQLAlchemy 2.1.9` | PyPI/GitHub `2026-12-02` | `BSD-3-Clause` / `MIT` | Muy alta | Baja-Media | **`RECOMENDADO PARA EVALUACIÓN EN F2`** *(ADR `DEC-01`)* |
| **Frontend** | `Vue 3.5.46` + `TypeScript 7.0.2` | — | npm `2026-12-02` | `MIT` + `Apache-2.0` | Muy alta | Media | **`RECOMENDADO PARA EVALUACIÓN EN F2`** *(ADR `DEC-02`)* |
| **Mapas cliente** | `Leaflet 1.9.4` | `MapLibre GL JS 6.20.0` | npm/LICENSE `2026-12-02` | `BSD-2-Clause` / `BSD-3-Clause` | Muy alta | Baja | **`RECOMENDADO PARA EVALUACIÓN EN F2`** *(validar en `INV-03`)* |
| **Contenedores** | Opcional en dev (`venv` nativo en Windows); `Docker Engine`/`Podman` en Linux | `Podman 6.2.1` | GitHub `2026-12-02`; sin Docker en host | `Apache-2.0` | Muy alta | Baja-Media | **`RECOMENDADO PARA EVALUACIÓN EN F2`** *(no obligatorio en Windows)* |
| **Integración actual** | *Todas las herramientas* | — | Fase F1 (solo investigación) | — | — | — | **`NO APROBADO PARA INTEGRACIÓN`** |

### 17.2 Pruebas comparativas ejecutadas vs. plan de pruebas pendientes

#### Pruebas reales ejecutadas el `2026-12-02` (reversibles, en memoria, cero instalaciones, sobre RENIPRESS `30-11-2026`)
1. **Carga tabular (`pandas 3.1.2` en host Windows Python `3.13.3`):** `36,388` filas × `31` columnas (`RENIPRESS_30-11-2026.csv`, `;`, `utf-8-sig`) cargadas en **`191.5 ms`** consumiendo **`~66.2 MB` RAM**.
2. **Validación de esquema y reglas geográficas (`pydantic 2.13.4`):** `1,000` filas de RENIPRESS validadas (regex `COD_IPRESS` 8 dígitos, `UBIGEO` 6 dígitos, rango lat/lon Perú WGS84) en **`19.9 ms`** (`1,000` válidas, `0` inválidas en el bloque inicial).
3. **Indexación y búsqueda textual en español (`SQLite 3.49.1 FTS5` en memoria):** `27,101` IPRESS `ACTIVO` indexadas en **`86.7 ms`**; `4` consultas (`hospital AND cusco` → `3`; `clinica` → `678`; `clínica` → `678`, confirmando equivalencia sin tildes; prefijo `hospit*` → `282`) ejecutadas en **`0.27 ms`** totales.

#### Plan de pruebas comparativas pendientes (estado: **`PENDIENTE DE EVIDENCIA`** — requieren autorización de entorno de pruebas en F2/F3)
1. **PDF nativo oficial (`Gob.pe`):** Comparar `pypdf` vs. `pdfplumber` en precisión de texto, metadatos y velocidad sobre 3–5 normas oficiales autorizadas (ej. `RM 024-2017-MINSA`, `RM 1176-2023-MINSA`).
2. **PDF escaneado en español con sellos/rotación:** Comparar `Tesseract 5.5.5` (`tessdata_best` vs `tessdata_fast`, vía `OCRmyPDF`) vs. `PaddleOCR 3.7.0` midiendo CER/WER, tiempo en CPU y RAM en Windows/Linux.
3. **PDF con tablas normativas:** Comparar `pdfplumber` vs. `Docling` en preservación de filas/columnas (esquemas de profilaxis o anexos).
4. **Calidad y resiliencia de datos:** Casos automatizados con `pytest` para registros duplicados, metadatos incompletos, inversión de coordenadas y detección de URLs oficiales que devuelven `404`/timeout.
5. **Búsqueda en español con errores tipográficos:** Comparar `PostgreSQL FTS + unaccent + pg_trgm` sobre `27k` IPRESS + corpus de títulos normativos para decidir si `Meilisearch` es necesario o descartable definitivamente.

---

## 18. Riesgos y limitaciones

1. **Ausencia de benchmarks OCR locales:** Sin `Tesseract`/`PaddleOCR` instalados en el host, la calidad real sobre escaneos peruanos con sellos permanece **`PENDIENTE DE EVIDENCIA`**.
2. **Restricciones legales no resueltas (`F1-02`):** El procesamiento OCR/copia interna de PDFs de `Gob.pe`/`BVS`/`CDC`, el uso de `Ghostscript` (`AGPL-3.0`) vía `OCRmyPDF`, y la ingesta de `GEOMINSA`/`GEOIDEP` siguen sujetos a revisión legal o consulta institucional.
3. **Dependencia de entorno Windows sin Docker:** `PostGIS` y `OCRmyPDF` añaden instalación nativa adicional en Windows frente a Linux/WSL2; debe diseñarse una ruta de desarrollo local fluida (SQLite/mocks para pruebas rápidas y PostgreSQL nativo o WSL2/Podman para pruebas espaciales).
4. **Fricción por versión reciente de `Python 3.13` / `Django 6.1`:** Algunas librerías ML/OCR pesadas (`PaddlePaddle`) suelen rezagarse en soporte para versiones nuevas de Python en Windows; conviene fijar la matriz de versiones soportadas en F2.
5. **Mantenimiento de librerías de mapas y licencias mixtas:** `Leaflet 1.9.4` tiene baja cadencia de releases recientes (frente a `MapLibre GL JS`), y `Meilisearch` incluye módulos EE fuera de MIT.

---

## 19. Herramientas descartadas y justificación

| Herramienta | Estado | Justificación basada en evidencia |
| :--- | :---: | :--- |
| **PyMuPDF (`2.2`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Doble licencia `AGPL-3.0` / Comercial Artifex; incompatible con presupuesto cero si `DEC-11` elige `Apache-2.0` o `MIT`. Reemplazable por `pypdf` (`BSD-3-Clause`) + `pdfplumber` (`MIT`). |
| **EasyOCR (`1.7.2`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Sin lanzamientos en PyPI desde `2024-09-24` (>2 años) y exige `PyTorch` (~2+ GB) sin ventaja comprobada sobre `Tesseract` en CPU ni `PaddleOCR` en layouts. |
| **Apache Tika (`3.4.0`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Obliga a operar un servidor JVM adicional pesado (Java 11+, no presente en el host que tiene Java 8 antiguo) cuando Python nativo (`pypdf`/`pdfplumber`) cubre el alcance. |
| **Elasticsearch (`9.5.7`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Licencia no permisiva (`AGPL-3.0` / `SSPL 1.0` / `Elastic License 2.0`) y alto consumo de RAM/operación innecesario para el MVP. |
| **OpenSearch (`3.10.1`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Aunque es `Apache-2.0`, requiere mínimo 2–4 GB de RAM y operación de clúster JVM desproporcionada frente a `PostgreSQL FTS`. |
| **RQ (`3.0.1`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Depende de `os.fork()` (POSIX) y no ejecuta nativamente en Windows, además de exigir Redis. |
| **Celery (`5.7.0`)** | **`DESCARTADO CON JUSTIFICACIÓN`** *(para MVP)* | Soporte limitado en Windows y añade Redis/RabbitMQ + worker + beat innecesarios para cargas mensuales/diarias. |
| **Selenium (`4.54.0`)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Sin ventaja demostrable frente a `Playwright`; además, las fuentes prioritarias de SANVIA no requieren navegador headless. |
| **Docker Desktop (como requisito obligatorio en Windows)** | **`DESCARTADO CON JUSTIFICACIÓN`** | Restricciones de suscripción comercial para organizaciones mayores y sobrecarga innecesaria para desarrollo local en Windows. |

---

## 20. Decisiones que deben pasar a F2 (ADRs pendientes)

Ninguna de estas decisiones ha sido aprobada en `F1-03`:
- **`DEC-01` (Backend):** `Django + DRF` vs. `FastAPI + SQLAlchemy` (insumo clave: necesidad de backoffice de moderación F7).
- **`DEC-02` (Frontend):** `Vue 3 + TypeScript` y estrategia de accesibilidad/rendimiento.
- **`DEC-03` (Base de datos):** `PostgreSQL + PostGIS` (producción) y `SQLite` (pruebas locales), evaluando `psycopg` (`LGPL-3.0`).
- **`DEC-04` (Despliegue):** Monolito modular con despliegue Linux (`Docker Engine`/`Podman`) y desarrollo nativo sin Docker obligatorio en Windows.
- **`DEC-05` (Adquisición):** `HTTPX`/`Requests` + `Beautiful Soup` + manifiestos SHA-256 + `Cron`/`Task Scheduler`.
- **`DEC-06` (PDF y OCR):** `pypdf` + `pdfplumber` + benchmark pendiente de `Tesseract`/`OCRmyPDF` (previa revisión legal de Ghostscript y PDFs de `Gob.pe`).
- **`DEC-08` (Cartografía):** `Leaflet` vs. `MapLibre GL JS` (a completar en `INV-03`).
- **`DEC-09` (Búsqueda):** `PostgreSQL FTS` (`spanish`+`unaccent`+`pg_trgm`) vs. `Meilisearch` (solo si pruebas muestran brecha).
- **`DEC-11` (Licencia SANVIA):** Sigue **`PENDIENTE`** de aprobación expresa del propietario.

---

## 21. Referencias oficiales (consultadas el `2026-12-02`)

- **Registros oficiales consultados en vivo:** PyPI (`https://pypi.org/pypi/<paquete>/json`), npm (`https://registry.npmjs.org/<paquete>`), GitHub API (`https://api.github.com/repos/<org>/<repo>`).
- **Adquisición:** `encode/httpx`, `psf/requests`, `beautifulsoup4` (PyPI), `scrapy/scrapy`, `microsoft/playwright-python`, `SeleniumHQ/selenium`.
- **PDF y OCR:** `py-pdf/pypdf` ([LICENSE](https://raw.githubusercontent.com/py-pdf/pypdf/main/LICENSE)), `jsvine/pdfplumber`, `pymupdf/PyMuPDF`, `ocrmypdf/OCRmyPDF`, `apache/tika`, `docling-project/docling`, `tesseract-ocr/tesseract`, `tesseract-ocr/tessdata_fast`, `tesseract-ocr/tessdata_best`, `PaddlePaddle/PaddleOCR`, `JaidedAI/EasyOCR`.
- **Validación y datos:** `pydantic/pydantic`, `pandas-dev/pandas`, `pola-rs/polars`, `unionai-oss/pandera`, `pytest-dev/pytest`.
- **BD y búsqueda:** `postgres/postgres` ([COPYRIGHT](https://raw.githubusercontent.com/postgres/postgres/master/COPYRIGHT)), `postgis/postgis`, SQLite (`https://www.sqlite.org/`), `meilisearch/meilisearch` ([LICENSE](https://raw.githubusercontent.com/meilisearch/meilisearch/main/LICENSE)), `opensearch-project/OpenSearch`, `elastic/elasticsearch` ([LICENSE.txt](https://raw.githubusercontent.com/elastic/elasticsearch/main/LICENSE.txt)).
- **Orquestación, Backend, Frontend y Contenedores:** `agronholm/apscheduler`, `celery/celery`, `rq/rq`, `django/django` (`https://www.djangoproject.com/download/`), `fastapi/fastapi`, `vuejs/core`, `microsoft/TypeScript`, `Leaflet/Leaflet`, `maplibre/maplibre-gl-js`, `moby/moby`, `docker/compose`, `containers/podman`.
- **Documentos internos del proyecto:** [docs/research/source-inventory.md](./source-inventory.md), [docs/research/legal-research.md](./legal-research.md), [docs/decisions/decision-register.md](../decisions/decision-register.md).
