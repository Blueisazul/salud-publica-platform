# Registro de Decisiones Pendientes — SANVIA

> **Estado:** Decisiones arquitectónicas formalizadas al cierre de F2 (`2026-12-06`: `ADR-01`–`ADR-11` **`Aprobado`** cubriendo las `13` decisiones activas del MVP; `DEC-06` pospuesta; **F2 `CERRADA FORMALMENTE`**) y estado operativo reconciliado el `2026-12-09` tras el cierre post-merge de F3 (**`F3 COMPLETADA Y VERIFICADA`**, merge commit `da8ad25`, CI post-merge `48377341003`; **F4 `NO INICIADA`**).
> **Regla fundamental:** Los `11` ADRs del MVP ([ADR-01](./ADR-01-software-license.md)–[ADR-11](./ADR-11-publication-retention-and-traceability.md)) permanecen intactos y **aprobados por decisión expresa del propietario** (`DEC-11` el `2026-12-04`; `DEC-01`–`DEC-05`, `DEC-07`–`DEC-10` y `DEC-12`–`DEC-14` el `2026-12-06`, bajo **Paquete 1**, color principal **`#4DC6E2`** y **Opción 1** para `SUSTITUIDO`). `DEC-06` (OCR masivo) y la orientación sobre mordeduras/rabia continúan **pospuestas**. El motor interno de adquisición/procesamiento F3 está completado y validado en CI, pero **no existe todavía producto público, frontend, catálogo ciudadano ni servicios desplegados**; IGN (`DISTRITOS_LIMITES.zip`) sigue **diferido a F4** y la provisión SQL `REVOKE` DBA reservada a **F9**.

## Convenciones

- **Estados posibles:** `Pendiente de investigación` | `En investigación (F1)` | `Investigada en F1 — pendiente de ADR en F2` | `Investigada en F1 — pendiente de validación/benchmark` | `ADR propuesto — pendiente de aprobación del propietario` | `Aprobada (con ADR)` | `Diferida`.
- **Prioridad:** `Crítica` (bloquea diseño base, legalidad o seguridad) | `Alta` (define componentes centrales) | `Media` (puede detallarse después del núcleo).
- **Documentos relacionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [f2-design-report.md](../architecture/f2-design-report.md), [data-model.md](../architecture/data-model.md), [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md), [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [feasibility-report.md](../research/feasibility-report.md).

---

## Matriz de decisiones pendientes

| ID | Decisión | Categoría | Prioridad | Fase objetivo | Estado actual (`2026-12-06`) | Insumo F1 / ADR | Requiere ADR |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **DEC-01** | Framework backend | Arquitectura / Stack | Alta | F2 | **Aprobada (con ADR)** — `Django + DRF` (`2026-12-06`) | [oss-evaluation.md](../research/oss-evaluation.md), [ADR-02](./ADR-02-backend-framework.md) | Sí (`ADR-02` Aprobado) |
| **DEC-02** | Framework frontend | Arquitectura / Stack | Alta | F2 | **Aprobada (con ADR)** — Paquete 1: `Vue 3 + TS + Vite + Tailwind v4` + `#4DC6E2` (`2026-12-06`) | [oss-evaluation.md](../research/oss-evaluation.md), [sanvia-design-system.md](../design-system/sanvia-design-system.md), [ADR-07](./ADR-07-frontend-architecture.md) | Sí (`ADR-07` Aprobado) |
| **DEC-03** | Base de datos | Datos / Persistencia | Crítica | F2 | **Aprobada (con ADR)** — `PostgreSQL + PostGIS` + `SQLite` dev (`2026-12-06`) | [oss-evaluation.md](../research/oss-evaluation.md), [geospatial-research.md](../research/geospatial-research.md), [ADR-03](./ADR-03-database-engine.md) | Sí (`ADR-03` Aprobado) |
| **DEC-04** | Arquitectura de despliegue | Infraestructura | Alta | F2 | **Aprobada (con ADR)** — Paquete 1 / `Topología A` US\$0 sin tarjeta (`2026-12-06`, sin desplegar) | [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md), [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) | Sí (`ADR-08` Aprobado) |
| **DEC-05** | Sistema de adquisición de datos | Ingesta / Fuentes | Crítica | F2 | **Aprobada (con ADR)** — `HTTPX + BS4 + Pydantic + pandas + pytest` (`2026-12-06`) | [source-inventory.md](../research/source-inventory.md), [ADR-09](./ADR-09-data-acquisition-and-update-strategy.md) | Sí (`ADR-09` Aprobado) |
| **DEC-06** | Motor OCR y procesamiento documental | Procesamiento / OCR | Crítica | Post-MVP *(pospuesta)* | **Diferida** *(OCR masivo pospuesto por el propietario)* | [oss-evaluation.md](../research/oss-evaluation.md), [legal-research.md](../research/legal-research.md) | Sí *(post-MVP)* |
| **DEC-07** | Sistema de georreferenciación | Geografía / Directorio | Crítica | F2 | **Aprobada (con ADR)** — `7` estados + anti-clúster; IGN diferido (`2026-12-06`) | [geospatial-research.md](../research/geospatial-research.md), [ADR-04](./ADR-04-geospatial-and-territorial-limits.md) | Sí (`ADR-04` Aprobado) |
| **DEC-08** | Proveedor cartográfico | Geografía / Licencias | Alta | F2 | **Aprobada (con ADR)** — `MapLibre GL JS + PMTiles` `<25 MiB` + Lista (`2026-12-06`) | [geospatial-research.md](../research/geospatial-research.md), [ADR-10](./ADR-10-cartography-and-map-rendering.md) | Sí (`ADR-10` Aprobado) |
| **DEC-09** | Sistema de búsqueda | Consulta / Normativa | Alta | F2 | **Aprobada (con ADR)** — `PostgreSQL FTS + unaccent + pg_trgm` (`2026-12-06`) | [oss-evaluation.md](../research/oss-evaluation.md), [ADR-05](./ADR-05-search-strategy.md) | Sí (`ADR-05` Aprobado) |
| **DEC-10** | Modelo de datos | Datos / Trazabilidad | Crítica | F2 | **Aprobada (con ADR)** — `17` entidades + 3 capas + 4 dim. + `AuditEvent` (`2026-12-06`) | [data-model.md](../architecture/data-model.md), [ADR-06](./ADR-06-data-model-and-traceability.md) | Sí (`ADR-06` Aprobado) |
| **DEC-11** | Licencia del software | Legalidad / Gobernanza | Crítica | Primer ADR de F2 | **Aprobada (con ADR)** — **`Apache-2.0`** (`2026-12-04`, formalizada en [LICENSE](../../LICENSE)) | [legal-research.md](../research/legal-research.md), [ADR-01](./ADR-01-software-license.md) | Sí (`ADR-01` Aprobado) |
| **DEC-12** | Política de publicación y validación de información | Calidad / Editorial | Crítica | F2 | **Aprobada (con ADR)** — Ciclo 9 etapas + Opción 1 `SUSTITUIDO` (`2026-12-06`) | [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ADR-11](./ADR-11-publication-retention-and-traceability.md) | Sí (`ADR-11` Aprobado) |
| **DEC-13** | Política de conservación de documentos y datos | Gobernanza / Legalidad | Alta | F2 | **Aprobada (con ADR)** — `SHA-256`, metadatos+enlaces, retirada `<15 min` (`2026-12-06`) | [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ADR-11](./ADR-11-publication-retention-and-traceability.md) | Sí (`ADR-11` Aprobado) |
| **DEC-14** | Estrategia de actualización de fuentes | Operación / Mantenimiento | Alta | F2 | **Aprobada (con ADR)** — `Cron`/`Task Scheduler`/`GH Actions` + `SHA-256` (`2026-12-06`) | [source-inventory.md](../research/source-inventory.md), [ADR-09](./ADR-09-data-acquisition-and-update-strategy.md) | Sí (`ADR-09` Aprobado) |

---

## Detalle de cada decisión (formalizado al `2026-12-06` — `ADR-01`–`ADR-11` aprobados; `DEC-06` pospuesta)

### DEC-01 — Framework backend
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-02](./ADR-02-backend-framework.md)) — Monolito modular **`Django` + `Django REST Framework (DRF)`** (`BSD-3-Clause`) actuando como API REST `/api/v1/*`, capa de dominio/ingesta (`Pydantic`) y backoffice interno aislado (`Django Admin`). Alternativa evaluada no seleccionada: `FastAPI + SQLAlchemy + Alembic`.
- **Dependencias:** `DEC-02` (`ADR-07`), `DEC-03` (`ADR-03`), `DEC-04` (`ADR-08`), `DEC-05` (`ADR-09`), `DEC-10` (`ADR-06`).

### DEC-02 — Framework frontend
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-07](./ADR-07-frontend-architecture.md) — **Paquete 1**) — Frontend independiente estático en monorepo bajo mismo dominio con **`Vue 3 + TypeScript + Vite + Tailwind CSS v4`** (`@tailwindcss/vite`) y **color principal de identidad visual `#4DC6E2`** (reemplazando `#0F5C6E`; emparejado con `#121212` `9.36:1` en botones/superficies y `#0E6B82` `6.10:1` en enlaces/foco sobre blanco conforme a WCAG 2.2 AA). `Nuxt 4` queda como ruta evolutiva futura no seleccionada para el arranque US\$0.
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-04` (`ADR-08`), `DEC-08` (`ADR-10`).

### DEC-03 — Base de datos
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-03](./ADR-03-database-engine.md)) — **`PostgreSQL` + `PostGIS`** (`psycopg 3`) en producción/staging (sobre `Neon Free PostGIS` en Paquete 1), con **`SQLite`** únicamente para pruebas unitarias locales rápidas en Windows de lógica no espacial.
- **Dependencias:** `DEC-04` (`ADR-08`), `DEC-07` (`ADR-04`), `DEC-09` (`ADR-05`), `DEC-10` (`ADR-06`).

### DEC-04 — Arquitectura de despliegue
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) — **Paquete 1 / `Topología A`**) — **`Cloudflare Pages/Workers`** + **`Render Free Web`** + **`Neon Free PostGIS`** + **`GitHub Actions`**, estrictamente US\$0 sin tarjeta, manteniendo documentadas sus cuotas y límites (*cold starts* `~50–60 s` en Render Free, tope `25 MiB`/archivo en Pages, `10 ms` CPU en Workers, `1 GB`/`100 CU-h` en Neon). `Topología B` queda como ruta futura de migración; sin despliegue autorizado todavía.
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-02` (`ADR-07`), `DEC-03` (`ADR-03`), `DEC-08` (`ADR-10`).

### DEC-05 — Sistema de adquisición de datos
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-09](./ADR-09-data-acquisition-and-update-strategy.md)) — Conectores Python desacoplados bajo interfaz `SourceConnector` con **`HTTPX + BeautifulSoup4 + Pydantic + pandas + pytest`**, escribiendo exclusivamente en staging (`IngestionRun`/`Evidence`/`ValidationIssue`). Descartados `Scrapy` y `Playwright` en el MVP; excluidas fuentes sin licencia verificada (`REUNIS`, `DIGEMID`, `GEOMINSA`, `GEOIDEP`, `IMAGEN_1..3`).
- **Dependencias:** `DEC-10` (`ADR-06`), `DEC-12` y `DEC-13` (`ADR-11`), `DEC-14` (`ADR-09`).

### DEC-06 — Motor OCR y procesamiento documental
- **Qué debe decidirse:** Cadena de extracción para PDFs nativos y eventual OCR en español.
- **Estado actual (pospuesta por el propietario — sin ADR en el MVP):** `pypdf` + `pdfplumber` para PDFs nativos (`PyMuPDF` prohibido/descartado por `AGPL-3.0`); `Tesseract 5.5.5` (`Apache-2.0`) y `OCRmyPDF` (`MPL-2.0`, requiere revisión legal de `Ghostscript` `AGPL-3.0`) permanecen **diferidos** fuera del MVP.
- **Dependencias:** Revisión legal humana (`F1-02`), benchmark en español en fase posterior.

### DEC-07 — Sistema de georreferenciación
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-04](./ADR-04-geospatial-and-territorial-limits.md)) — Taxonomía de `7` estados de confianza con flag `is_mappable`, `NORTE=Latitud`/`ESTE=Longitud`, bloqueo de clústeres multi-UBIGEO y anomalías `>500 km`, prohibición de centroides y de `Nominatim` masivo, y revisión prioritaria con `QGIS` offline. **Compuerta diferida:** descarga e inspección de `DISTRITOS_LIMITES.zip` del IGN permanecen **diferidas/bloqueadas** hasta autorización independiente.
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-08` (`ADR-10`), autorización futura IGN antes de validación poligonal en F4.

### DEC-08 — Proveedor cartográfico
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-10](./ADR-10-cartography-and-map-rendering.md)) — **`MapLibre GL JS + PMTiles`** (`@protomaps/basemaps`, `BSD-3-Clause` + datos OSM `ODbL 1.0` con atribución visible) con **`PMTiles` compacto compatible con el límite de `25 MiB` de `Cloudflare Pages`** y **vista de Lista accesible obligatoria** cuando la cartografía no sea viable o falte WebGL. Prohibido usar `tile.openstreetmap.org` o `Nominatim` público.
- **Dependencias:** `DEC-02` (`ADR-07`), `DEC-04` (`ADR-08`), `DEC-07` (`ADR-04`).

### DEC-09 — Sistema de búsqueda
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-05](./ADR-05-search-strategy.md)) — Búsqueda nativa en **`PostgreSQL FTS`** (`spanish` + `unaccent`) + **`pg_trgm`** e índices `GIN`/`B-tree` (`SQLite FTS5` solo en pruebas unitarias locales); descartados `Elasticsearch` y `OpenSearch`; `Meilisearch` solo contingencia futura.
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-10` (`ADR-06`).

### DEC-10 — Modelo de datos
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-06](./ADR-06-data-model-and-traceability.md) y [data-model.md](../architecture/data-model.md)) — Modelo relacional normalizado en **`17` entidades** y **3 capas** (`crudo → normalizado/revisión → publicado`), cuatro dimensiones de estado documental (`processing_status`, `review_status`, `validity_status`, `publication_status`), `AuditEvent` *append-only* y soporte `django-simple-history`/`django-fsm-2`.
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-03` (`ADR-03`), `DEC-12` y `DEC-13` (`ADR-11`).

### DEC-11 — Licencia del software
- **Qué se decidió (`2026-12-04`):** **`Aprobada`** ([ADR-01](./ADR-01-software-license.md) y [LICENSE](../../LICENSE)) — **`Apache License 2.0 (Apache-2.0)`** (detectada automáticamente en GitHub). Aplica exclusivamente al código fuente propio de SANVIA.

### DEC-12 — Política de publicación y validación de información
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-11](./ADR-11-publication-retention-and-traceability.md) y [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md)) — Ciclo de vida de **9 etapas** con 4 dimensiones de estado, prohibición de auto-publicación, de inferir vigencia por HTTP `200` y de sobrescritura silenciosa, y **Opción 1 aprobada para `SUSTITUIDO`**: ocultos por defecto en `GET /api/v1/documents`, consulta histórica explícita mediante `include_superseded=true` o relaciones normativas, advertencia prominente `DOCUMENTO SUSTITUIDO — NO VIGENTE`, enlace a norma sucesora y `noindex`. *(Orientación rabia/mordeduras sigue pospuesta.)*
- **Dependencias:** `DEC-05` (`ADR-09`), `DEC-10` (`ADR-06`), `DEC-13` (`ADR-11`).

### DEC-13 — Política de conservación de documentos y datos
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-11](./ADR-11-publication-retention-and-traceability.md)) — Snapshots `ODC-By` con `SHA-256` fuera de Git, normativa mediante metadatos propios + enlaces oficiales sin redistribuir PDFs, `AuditEvent` *append-only*, backups `pg_dump` cifrados y protocolo de retirada de emergencia `<15 min`.
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-04` (`ADR-08`), `DEC-10` (`ADR-06`), `DEC-12` (`ADR-11`).

### DEC-14 — Estrategia de actualización de fuentes
- **Qué se decidió (`2026-12-06`):** **`Aprobada`** ([ADR-09](./ADR-09-data-acquisition-and-update-strategy.md)) — Orquestación ligera mediante **`Cron` / `Task Scheduler` / `GitHub Actions` programado** con detección idempotente por `ETag`, `Last-Modified` y **`SHA-256`**. Descartados `Celery`, `RQ` y `APScheduler`.
- **Dependencias:** `DEC-04` (`ADR-08`), `DEC-05` (`ADR-09`), `DEC-12` (`ADR-11`).

---

## Decisiones operativas y de alcance del propietario (fuera de ADRs)

### Decisiones ya confirmadas por el propietario (`2026-12-03` a `2026-12-06`)

1. **Aprobación de `DEC-11` (`2026-12-04`):** Adoptar **`Apache License 2.0 (Apache-2.0)`** mediante [ADR-01-software-license.md](./ADR-01-software-license.md) (`Aprobado`) y [LICENSE](../../LICENSE).
2. **Aprobación de `ADR-02` a `ADR-11`, color `#4DC6E2`, Opción 1 `SUSTITUIDO`, Paquete 1, cierre de F2 e inicio de F3 (`2026-12-06`):** Formalizados todos los ADRs técnicos del MVP (`DEC-01`–`DEC-05`, `DEC-07`–`DEC-10`, `DEC-12`–`DEC-14`), cerrando F2 y habilitando el inicio de F3 *(sin autorizar todavía despliegue en producción, costes ni descarga de datos no autorizados)*.
3. **Alcance confirmado del MVP (`2026-12-03`, vigente):**

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo (`DEC-06`) | **POSPONER** |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

### Acciones y autorizaciones aún pendientes / diferidas del propietario (`2026-12-09`)

- **Controles de seguridad en GitHub (RESUELTO al cierre de F3 el `2026-12-09`):** Protección de `main` vía Ruleset `29032373` (con check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` y `Require branches to be up to date` ON) y `Dependency Graph` **verificados directamente vía API**; *Dependabot alerts*, *Dependabot security updates*, *Secret scanning*, *Secret scanning alerts* y *Push protection* **confirmados ON por el propietario en GitHub UI** (ver [SECURITY.md](../../SECURITY.md) y [F3-closure-audit-consolidated.md](../audits/F3-closure-audit-consolidated.md)).
- **Autorización expresa de F4 (PENDIENTE):** El cierre documental de F3 (`COMPLETADA Y VERIFICADA`) **no** autoriza por sí mismo la implementación de **F4** (`NO INICIADA`).
- **Compuerta de autorización del IGN (DIFERIDA / BLOQUEADA para F4):** Descarga e inspección técnica local (fuera de Git) de `DISTRITOS_LIMITES.zip` (`ODC-By`) expresamente diferida; no descargar ni incorporar hasta autorización independiente.
- **Despliegue externo, provisión DBA y publicación pública:** No existe autorización para desplegar infraestructura, crear cuentas externas, asumir costes ni publicar datos sanitarios; la provisión SQL `REVOKE` de rol DBA queda reservada a **F9** y el mantenimiento de la advertencia de Node.js 20 en GitHub Actions (`actions/checkout@v4`, `actions/setup-python@v5`) queda registrado como pendiente no bloqueante.
- **Desambiguación opcional de *Convocatorias de Trabajo*:** Confirmar si `convocatoriasdetrabajo.com` corresponde a la referencia prevista en `F1-05`.
