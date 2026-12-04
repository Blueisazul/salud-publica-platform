# Línea Base Arquitectónica — SANVIA

> **Estado arquitectónico actual:** **ARQUITECTURA CONCEPTUAL PENDIENTE DE DISEÑO FORMAL EN F2 — SIN CÓDIGO, SIN STACK APROBADO NI INTEGRACIONES IMPLEMENTADAS.**
> Este documento consolida el estado real verificado del repositorio tras la conciliación documental posterior a `F1-COHERENCIA` (`2026-12-03`). **Todas las tecnologías mencionadas aquí son candidatas evaluadas en F1; ninguna está aprobada ni integrada todavía.** Su selección definitiva requiere ADRs formales en **F2** (aún `PENDIENTE DE AUTORIZACIÓN`, no iniciada), comenzando por la selección de licencia (`DEC-11`) diferida expresamente al primer ADR de F2.

## 1. Estado real verificado (hechos)

Comprobado directamente en el repositorio local (`main` @ `d48edbf`, `2026-12-03`):

- **Código fuente implementado:** Ninguno (`0` archivos de código ejecutable).
- **Dependencias instaladas e integraciones activas:** Ninguna (`0` manifiestos de dependencias, `0` conectores, `0` migraciones, `0` contenedores).
- **ADRs aprobados y licencia:** Ninguno (`0` archivos ADR; `DEC-11` abierta y diferida al primer ADR de F2; sin archivo `LICENSE`).
- **Servicios externos conectados:** Ninguno.
- **Documentación e investigación producida:** Línea base F0 (`BLOCK-00`) y `6/6` entregables de investigación F1 ([feasibility-report.md](./docs/research/feasibility-report.md)).

> **Advertencia de integridad documental:** Las herramientas presentes globalmente en el host Windows (`Python 3.13.3`, `Node v24.22.2`, `Git 2.49.0`) pertenecen al entorno local y **no constituyen decisiones arquitectónicas aprobadas**.

## 2. Restricciones de alcance y dominios conceptuales objetivo para F2

El diseño futuro de **F2** (cuando se autorice su inicio) deberá acotarse estrictamente al **alcance inicial confirmado por el propietario (`2026-12-03`)**, sin asumir un stack aprobado todavía:

| Componente | Decisión confirmada para alcance inicial de F2 |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** *(objetivo de diseño de F2)* |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** *(objetivo de diseño de F2)* |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** *(fuera del alcance inicial de F2)* |
| OCR masivo | **POSPONER** *(fuera del alcance inicial de F2)* |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

*(Este alcance confirmado no autoriza todavía la publicación de datos, el piloto antirrábico ni el inicio formal de F2.)*

Separación conceptual obligatoria entre **ingesta/procesamiento**, **validación humana** y **publicación ciudadana** para los módulos incluidos:

```text
+-----------------------------------------------------------------------+
|              FUENTES OFICIALES CON BASE VERIFICADA (MVP)              |
|  - RENIPRESS PNDA (SRC-01, ODC-By)                                    |
|  - Gob.pe MINSA metadatos + enlaces oficiales (SRC-04, robots.txt)    |
|  - IGN límites PNDA (ODC-By, sujeto a verificación de cobertura 2026) |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|  [F3] ADQUISICIÓN, NORMALIZACIÓN Y AUDITORÍA DE CALIDAD               |
|  - Descarga periódica verificable con hash SHA-256                    |
|  - Corrección NORTE=Lat/ESTE=Lon, 7 estados de confianza geográfica   |
|  - OCR masivo POSPUESTO fuera del alcance inicial de F2               |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|  [F7] VALIDACIÓN HUMANA, TRAZABILIDAD Y ADMINISTRACIÓN                |
|  - Revisión de ubicaciones dudosas y vigencia normativa               |
|  - Orientación sobre mordeduras/rabia POSPUESTA fuera del alcance     |
|    inicial de F2 (sujeta a validación sanitaria y legal futura)       |
+-------------------+-------------------------------+-------------------+
                    |                               |
                    v                               v
+-----------------------------------+   +-------------------------------+
| [F4] DIRECTORIO SANITARIO Y       |   | [F5] BIBLIOTECA NORMATIVA     |
|      GEORREFERENCIACIÓN           |   | - Metadatos propios + enlaces |
| - Solo IPRESS ACTIVO en vista     |   |   directos a PDFs oficiales   |
|   ciudadana + confianza explícita |   | - Vigencia revisada a mano    |
+-------------------+---------------+   +---------------+---------------+
                    |                                   |
                    +-----------------+-----------------+
                                      v
+-----------------------------------------------------------------------+
|  [F6] INTERFAZ CIUDADANA ANÓNIMA (MVP sin datos personales)           |
|  - Sin cuentas ciudadanas ni persistencia de consultas/GPS en server  |
|  - Derivación visible a Línea 113 Salud, emergencias y canales MINSA  |
+-----------------------------------------------------------------------+
```

## 3. Candidatos OSS evaluados en F1 (NO aprobados — insumos para ADRs en F2)

Consolidado de [oss-evaluation.md](./docs/research/oss-evaluation.md), [geospatial-research.md](./docs/research/geospatial-research.md) y [competitive-analysis.md](./docs/research/competitive-analysis.md):

| Capa / Función | Candidatos recomendados para evaluación en F2 | Alternativas / Notas | Decisión ADR pendiente |
| :--- | :--- | :--- | :---: |
| **Enfoque y Backend** | **Monolito modular `Django` + `DRF`** *(hipótesis principal por Admin/permisos/GeoDjango para F7)* | **`FastAPI`** + `SQLAlchemy` + `Alembic` como alternativa en ADR | `DEC-01` |
| **Base de datos y búsqueda** | **`PostgreSQL` + `PostGIS` + `PostgreSQL FTS`** (`spanish`+`unaccent`+`pg_trgm`) | `SQLite + FTS5` para desarrollo/pruebas locales en Windows; `Meilisearch` solo si FTS resulta insuficiente | `DEC-03`, `DEC-09` |
| **Frontend ciudadano** | **`Vue 3` + `TypeScript`** | Enfoque mobile-first y accesible | `DEC-02` |
| **Mapas y cartografía** | **`MapLibre GL JS` (o `Leaflet`) + `PMTiles` estático de Perú** | `QGIS` solo como herramienta offline de QA; **sin depender de `tile.openstreetmap.org` ni `Nominatim` público** | `DEC-07`, `DEC-08` |
| **Adquisición y validación** | **`HTTPX` (o `Requests`) + `Beautiful Soup` + `Pydantic` + `pandas` + `pytest`** | Orquestación con `Cron` / `Task Scheduler` (alt. `APScheduler`); `Scrapy`/`Playwright` solo si se justifica | `DEC-05`, `DEC-14` |
| **Procesamiento documental / OCR** | **`pypdf` + `pdfplumber`** (PDFs nativos); `Tesseract` / `OCRmyPDF` **pendientes de benchmark y revisión legal** | `PyMuPDF` (`AGPL-3.0`), `Apache Tika` y `EasyOCR` descartados | `DEC-06` |
| **Auditoría y flujos editoriales** | **`django-simple-history` + `django-fsm-2`** (+ `django-reversion`; evaluar `Wagtail`) | Flujos de orientación en **esquema declarativo JSON/YAML versionado** (sin CDSS clínico) | `DEC-10`, `DEC-12` |
| **Desarrollo local y despliegue** | **`venv` nativo en Windows** (sin Docker Desktop obligatorio); `Docker Engine` / `Podman` opcional en Linux | Verificar viabilidad real de hosting gratuito/presupuesto cero en F2 | `DEC-04` |

## 4. Restricciones legales, de fuentes y de privacidad verificadas en F1

Conforme a [source-inventory.md](./docs/research/source-inventory.md), [legal-research.md](./docs/research/legal-research.md) y [geospatial-research.md](./docs/research/geospatial-research.md):

1. **Privacidad por diseño (`Ley N.° 29733` y `D.S. N.° 016-2024-JUS`):** El MVP debe operar sin cuentas ciudadanas, sin almacenar consultas personales ni geolocalización precisa del ciudadano en el servidor y minimizando fugas a terceros mediante `PMTiles` estático.
2. **Fuentes restringidas excluidas del MVP:** No ingerir capas de `GEOMINSA`/`GEOIDEP` sin licencia verificada, no extraer datos de `REUNIS` (`© Derechos Reservados 2026`), no hacer scraping de `DIGEMID` ni redistribuir fotografías `IMAGEN_1..3` de RENIPRESS ni PDFs de guías narrativas sin validación jurídica (`D.L. N.° 822`).
3. **Confianza geográfica obligatoria:** No mostrar pines de `SIN_COORDENADAS`, `COORDENADA_INVALIDA`, `FUERA_DE_PERU`, `INCONSISTENCIA_TERRITORIAL` ni clústeres multi-UBIGEO, ni presentar centroides distritales como ubicaciones exactas de IPRESS.
4. **Responsabilidad sanitaria:** Cero diagnóstico, prescripción o triaje clínico; la publicación del piloto de mordeduras/rabia queda condicionada a validación normativa consolidada, revisión profesional sanitaria y descargos validados legalmente.

## 5. Decisiones arquitectónicas abiertas

Todas las decisiones **`DEC-01` a `DEC-14`** permanecen **abiertas** en [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) (`0` ADRs creados o aprobados). En particular, la selección de licencia (**`DEC-11`**) fue **diferida expresamente por el propietario al primer ADR de F2** (sin licencia seleccionada ni archivo `LICENSE`).

## 6. Evolución esperada de este documento

- **F0:** Línea base inicial sin arquitectura implementada *(completada localmente)*.
- **F1 (actual):** Incorporación de insumos de viabilidad, candidatos OSS no aprobados, restricciones legales/geoespaciales y alcance inicial confirmado para F2 *(superada con condiciones; pendiente de cierre formal y respaldo Git)*.
- **F2 (`PENDIENTE DE AUTORIZACIÓN`, no iniciada):** Diseño formal de arquitectura, modelo de datos, contratos y creación/aprobación de ADRs en `docs/decisions/` (iniciando por `DEC-11` en el primer ADR).
