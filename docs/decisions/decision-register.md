# Registro de Decisiones Pendientes — SANVIA

> **Estado:** Actualizado el `2026-12-05` tras la **Segunda Ola de Decisiones Arquitectónicas de F2** (`ADR-01` aprobado para `DEC-11`; `ADR-02` a `ADR-11` redactados en estado **`Propuesto`** cubriendo las `12` decisiones activas del MVP; `DEC-06` pospuesta).
> **Regla fundamental:** Los insumos de investigación de F1 (`INV-01` a `INV-05` y `F1-06`) fueron aceptados y respaldados en `280b276`. En **F2** únicamente **`DEC-11` (`Apache-2.0`) ha sido aprobada** mediante [ADR-01-software-license.md](./ADR-01-software-license.md); **las `13` decisiones técnicas y operativas restantes (`DEC-01`–`DEC-10` y `DEC-12`–`DEC-14`) permanecen abiertas** (`12` con ADR en estado **`Propuesto`** en `ADR-02`–`ADR-11`, y `DEC-06` pospuesta por el propietario). Todavía **no existe un stack tecnológico aprobado** y **F3 sigue bloqueada**.

## Convenciones

- **Estados posibles:** `Pendiente de investigación` | `En investigación (F1)` | `Investigada en F1 — pendiente de ADR en F2` | `Investigada en F1 — pendiente de validación/benchmark` | `ADR propuesto — pendiente de aprobación del propietario` | `Aprobada (con ADR)` | `Diferida`.
- **Prioridad:** `Crítica` (bloquea diseño base, legalidad o seguridad) | `Alta` (define componentes centrales) | `Media` (puede detallarse después del núcleo).
- **Documentos relacionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [f2-design-report.md](../architecture/f2-design-report.md), [data-model.md](../architecture/data-model.md), [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md), [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [feasibility-report.md](../research/feasibility-report.md).

---

## Matriz de decisiones pendientes

| ID | Decisión pendiente | Categoría | Prioridad | Fase objetivo | Estado actual (`2026-12-05`) | Insumo F1 / ADR | Requiere ADR |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **DEC-01** | Framework backend | Arquitectura / Stack | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [oss-evaluation.md](../research/oss-evaluation.md), [ADR-02](./ADR-02-backend-framework.md) | Sí (`ADR-02` Propuesto) |
| **DEC-02** | Framework frontend | Arquitectura / Stack | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [oss-evaluation.md](../research/oss-evaluation.md), [sanvia-design-system.md](../design-system/sanvia-design-system.md), [ADR-07](./ADR-07-frontend-architecture.md) | Sí (`ADR-07` Propuesto) |
| **DEC-03** | Base de datos | Datos / Persistencia | Crítica | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [oss-evaluation.md](../research/oss-evaluation.md), [geospatial-research.md](../research/geospatial-research.md), [ADR-03](./ADR-03-database-engine.md) | Sí (`ADR-03` Propuesto) |
| **DEC-04** | Arquitectura de despliegue | Infraestructura | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md), [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) | Sí (`ADR-08` Propuesto) |
| **DEC-05** | Sistema de adquisición de datos | Ingesta / Fuentes | Crítica | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [source-inventory.md](../research/source-inventory.md), [ADR-09](./ADR-09-data-acquisition-and-update-strategy.md) | Sí (`ADR-09` Propuesto) |
| **DEC-06** | Motor OCR y procesamiento documental | Procesamiento / OCR | Crítica | Post-MVP *(pospuesta)* | Investigada en F1 — pendiente de validación/benchmark *(OCR masivo pospuesto por el propietario)* | [oss-evaluation.md](../research/oss-evaluation.md), [legal-research.md](../research/legal-research.md) | Sí *(post-MVP)* |
| **DEC-07** | Sistema de georreferenciación | Geografía / Directorio | Crítica | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [geospatial-research.md](../research/geospatial-research.md), [ADR-04](./ADR-04-geospatial-and-territorial-limits.md) | Sí (`ADR-04` Propuesto) |
| **DEC-08** | Proveedor cartográfico | Geografía / Licencias | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [geospatial-research.md](../research/geospatial-research.md), [ADR-10](./ADR-10-cartography-and-map-rendering.md) | Sí (`ADR-10` Propuesto) |
| **DEC-09** | Sistema de búsqueda | Consulta / Normativa | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [oss-evaluation.md](../research/oss-evaluation.md), [ADR-05](./ADR-05-search-strategy.md) | Sí (`ADR-05` Propuesto) |
| **DEC-10** | Modelo de datos | Datos / Trazabilidad | Crítica | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [data-model.md](../architecture/data-model.md), [ADR-06](./ADR-06-data-model-and-traceability.md) | Sí (`ADR-06` Propuesto) |
| **DEC-11** | Licencia del software | Legalidad / Gobernanza | Crítica | Primer ADR de F2 | **Aprobada (con ADR)** — **`Apache-2.0`** (`2026-12-04`, formalizada en [LICENSE](../../LICENSE)) | [legal-research.md](../research/legal-research.md), [ADR-01](./ADR-01-software-license.md) | Sí (`ADR-01` Aprobado) |
| **DEC-12** | Política de publicación y validación de información | Calidad / Editorial | Crítica | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ADR-11](./ADR-11-publication-retention-and-traceability.md) | Sí (`ADR-11` Propuesto) |
| **DEC-13** | Política de conservación de documentos y datos | Gobernanza / Legalidad | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ADR-11](./ADR-11-publication-retention-and-traceability.md) | Sí (`ADR-11` Propuesto) |
| **DEC-14** | Estrategia de actualización de fuentes | Operación / Mantenimiento | Alta | F2 | **ADR propuesto — pendiente de aprobación del propietario** | [source-inventory.md](../research/source-inventory.md), [ADR-09](./ADR-09-data-acquisition-and-update-strategy.md) | Sí (`ADR-09` Propuesto) |

---

## Detalle de cada decisión (alineado con ADRs propuestos en F2 — ninguno aprobado salvo `DEC-11`)

### DEC-01 — Framework backend
- **Qué debe decidirse:** Lenguaje y framework principal de servicios/APIs y backoffice de SANVIA.
- **Propuesta F2 ([ADR-02](./ADR-02-backend-framework.md), `Propuesto` — no aprobada):** Monolito modular **`Django` + `Django REST Framework (DRF)`** (`BSD-3-Clause`) actuando exclusivamente como API REST `/api/v1/*`, capa de dominio/ingesta (`Pydantic`) y backoffice interno aislado (`Django Admin`); alternativa evaluada: `FastAPI` + `SQLAlchemy` + `Alembic`.
- **Dependencias:** `DEC-02` (`ADR-07`), `DEC-03` (`ADR-03`), `DEC-04` (`ADR-08`), `DEC-05` (`ADR-09`), `DEC-10` (`ADR-06`).

### DEC-02 — Framework frontend
- **Qué debe decidirse:** Arquitectura frontend independiente, framework ciudadano y tecnología de estilos (`Tailwind CSS v4.3.5`) junto con el sistema de diseño tokenizado SANVIA.
- **Propuesta F2 ([ADR-07](./ADR-07-frontend-architecture.md), `Propuesto` — no aprobada):** Monorepo desacoplado servido bajo mismo dominio vía proxy inverso con **`Nuxt 4` (`4.7.1`, `MIT`) + `Vue 3` (`3.5.47`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`) + `Tailwind CSS` (`4.3.5`, `MIT`)** en modo híbrido SSR/cliente (alternativa estática recomendada si `DEC-04` / `ADR-08` adopta `Topología A` sin tarjeta: `Vue 3 + TS + Vite`; contraste: `React 19 + TS`). Sistema de diseño especificado en [docs/design-system/](../design-system/sanvia-design-system.md).
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-04` (`ADR-08`), `DEC-08` (`ADR-10`), aprobación expresa del propietario sobre `ADR-07`.

### DEC-03 — Base de datos
- **Qué debe decidirse:** Motor(es) de persistencia para entidades sanitarias, datos geoespaciales, trazabilidad y biblioteca normativa.
- **Propuesta F2 ([ADR-03](./ADR-03-database-engine.md), `Propuesto` — no aprobada):** **`PostgreSQL` + `PostGIS`** (`PostgreSQL License` + `GPL-2.0` servidor, driver `psycopg 3` `LGPL-3.0-only`) en producción/staging, con **`SQLite`** únicamente para pruebas unitarias locales rápidas en Windows de lógica no espacial.
- **Dependencias:** `DEC-04` (`ADR-08`), `DEC-07` (`ADR-04`), `DEC-09` (`ADR-05`), `DEC-10` (`ADR-06`).

### DEC-04 — Arquitectura de despliegue
- **Qué debe decidirse:** Topología de despliegue, empaquetado, hosting compatible con presupuesto inicial US\$0 y respaldos.
- **Propuesta F2 ([ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) y [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md), `Propuesto` — no aprobada):** Evaluación completada en 5 categorías de coste real: **Topología A (`Cat. 3`, piloto estrictamente US\$0 sin tarjeta)** con `Cloudflare Pages/Workers` + `Render Free Web` + `Neon Free PostGIS` + `GitHub Actions` (sujeta a arranques en frío ~`50–60 s`, límite `25 MiB`/archivo para `PMTiles` y `10 ms` CPU en Workers), frente a **Topología B (producción estable)** en VPS Linux único (`Oracle Always Free` `Cat. 4` con tarjeta/identidad o micro-VPS ~US\$4–6/mes). Descartados `Render Free PostgreSQL` (`Cat. 5`, expira en 30 días), `PythonAnywhere Free` y `Koyeb Free`.
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-02` (`ADR-07`), `DEC-03` (`ADR-03`), `DEC-08` (`ADR-10`).

### DEC-05 — Sistema de adquisición de datos
- **Qué debe decidirse:** Herramientas y arquitectura para recolectar información oficial con base legal verificada.
- **Propuesta F2 ([ADR-09](./ADR-09-data-acquisition-and-update-strategy.md), `Propuesto` — no aprobada):** Conectores Python desacoplados bajo interfaz conceptual `SourceConnector` con **`HTTPX` + `BeautifulSoup4` + `Pydantic` + `pandas` + `pytest`**, escribiendo exclusivamente en staging (`IngestionRun`/`Evidence`/`ValidationIssue`, prohibida publicación directa), priorizando `RENIPRESS` (`SRC-01`, `ODC-By`) y metadatos corteses de `Gob.pe` (`SRC-04`, respetando `robots.txt` con `>=5 s`). Descartados `Scrapy` y `Playwright` en el MVP; excluidas fuentes sin licencia verificada (`REUNIS`, `DIGEMID`, `GEOMINSA`, `GEOIDEP`, `IMAGEN_1..3`).
- **Dependencias:** `DEC-10` (`ADR-06`), `DEC-12` y `DEC-13` (`ADR-11`), `DEC-14` (`ADR-09`).

### DEC-06 — Motor OCR y procesamiento documental
- **Qué debe decidirse:** Cadena de extracción para PDFs nativos y eventual OCR en español.
- **Insumos F1 (pospuesta por el propietario — sin ADR en el MVP):** `pypdf` + `pdfplumber` para PDFs nativos (`PyMuPDF` prohibido/descartado por `AGPL-3.0`); `Tesseract 5.5.5` (`Apache-2.0`) y `OCRmyPDF` (`MPL-2.0`, requiere revisión legal de `Ghostscript` `AGPL-3.0`) pendientes de benchmark en español y validación jurídica bajo `D.L. N.° 822`. OCR masivo **pospuesto** fuera del MVP.
- **Dependencias:** Revisión legal humana (`F1-02`), pruebas sobre muestras de `Gob.pe` en fase posterior.

### DEC-07 — Sistema de georreferenciación
- **Qué debe decidirse:** Reglas de validación espacial, estados de confianza y estrategia para el `25.71%` de IPRESS activas sin coordenadas y los `483` clústeres duplicados.
- **Propuesta F2 ([ADR-04](./ADR-04-geospatial-and-territorial-limits.md), `Propuesto` — no aprobada):** Taxonomía de `7` estados de confianza con flag `is_mappable`, corrección `NORTE=Latitud`/`ESTE=Longitud`, bloqueo de clústeres multi-UBIGEO y anomalías `>500 km`, prohibición de centroides distritales y de `Nominatim` masivo, revisión manual prioritaria de `193` IPRESS públicas (`QGIS` offline) y compuerta técnica obligatoria de 9 puntos previa a F4 para `DISTRITOS_LIMITES.zip` del IGN (`ODC-By`, no descargado).
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-08` (`ADR-10`), autorización expresa para inspeccionar `DISTRITOS_LIMITES.zip`.

### DEC-08 — Proveedor cartográfico
- **Qué debe decidirse:** Fuente de mapas base, librería cliente y estrategia de tiles sin depender de servidores comunitarios OSM ni servicios pagos.
- **Propuesta F2 ([ADR-10](./ADR-10-cartography-and-map-rendering.md), `Propuesto` — no aprobada):** **`MapLibre GL JS` (`6.21.0`, `BSD-3-Clause`) + `PMTiles` (`4.5.0`, `BSD-3-Clause`) + `@protomaps/basemaps` (`5.7.2`, `BSD-3-Clause`)** sobre archivo estático `peru.pmtiles` (datos OSM `ODbL 1.0` con atribución visible y separación estricta de RENIPRESS `ODC-By`), con degradación automática a vista Lista si falta WebGL; alternativa sin WebGL sobre el mismo `PMTiles`: **`Leaflet` (`1.9.4`, `BSD-2-Clause`) + `protomaps-leaflet` (`5.1.0`, `BSD-3-Clause`)**. Prohibido usar `tile.openstreetmap.org` o `Nominatim` público.
- **Dependencias:** `DEC-02` (`ADR-07`), `DEC-04` (`ADR-08` por límite `25 MiB` en `Cloudflare Pages`), `DEC-07` (`ADR-04`).

### DEC-09 — Sistema de búsqueda
- **Qué debe decidirse:** Estrategia de búsqueda textual en español y filtros territoriales/normativos.
- **Propuesta F2 ([ADR-05](./ADR-05-search-strategy.md), `Propuesto` — no aprobada):** Búsqueda nativa en **`PostgreSQL FTS`** (`spanish` + `unaccent`) combinada con **`pg_trgm`** e índices `GIN`/`B-tree` (y `SQLite FTS5` solo en pruebas unitarias locales); descartados `Elasticsearch` y `OpenSearch`; `Meilisearch` reservado solo como contingencia futura si métricas reales demostraran insuficiencia.
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-10` (`ADR-06`).

### DEC-10 — Modelo de datos
- **Qué debe decidirse:** Esquema canónico de entidades, trazabilidad geográfica (`17` metadatos propuestos), metadatos normativos y auditoría de cambios.
- **Propuesta F2 ([ADR-06](./ADR-06-data-model-and-traceability.md) y [data-model.md](../architecture/data-model.md), `Propuesto` — no aprobada):** Modelo relacional normalizado en **`17` entidades** y **3 capas** (crudo/evidencia → normalizado/revisión → publicado), separando explícitamente en `Document` las dimensiones `processing_status`, `review_status`, `validity_status` y `publication_status` (en coherencia con `ADR-11`), con `AuditEvent` *append-only* y soporte evaluado de `django-simple-history` (`BSD-3`) y `django-fsm-2` (`MIT`) si se aprueba `ADR-02`.
- **Dependencias:** `DEC-01` (`ADR-02`), `DEC-03` (`ADR-03`), `DEC-12` y `DEC-13` (`ADR-11`).

### DEC-11 — Licencia del software
- **Qué debía decidirse:** Licencia legal bajo la cual se publica el código fuente de SANVIA en GitHub.
- **Decisión adoptada (`2026-12-04`):** **`Apache License 2.0 (Apache-2.0)`**, aprobada por decisión expresa del propietario en **[ADR-01-software-license.md](./ADR-01-software-license.md)** y formalizada con el texto oficial íntegro en **[LICENSE](../../LICENSE)**.
- **Trazabilidad e insumos previos:** Comparativa técnica de `F1-02` ([legal-research.md](../research/legal-research.md)), auditoría de dependencias `F1-03` ([oss-evaluation.md](../research/oss-evaluation.md)) y evaluación formal en `ADR-01` (`MIT` y `AGPL-3.0` conservadas como alternativas evaluadas y no seleccionadas; durante toda la fase F1 la decisión permaneció abierta).
- **Estado actual:** **`Aprobada (con ADR)`** (`2026-12-04`). Aplica exclusivamente al código fuente propio de SANVIA (separada de datos `ODC-By`/`ODbL`, normativa bajo `D.L. N.° 822` y servicios externos).

### DEC-12 — Política de publicación y validación de información
- **Qué debe decidirse:** Flujos de moderación humana, separación captura vs. publicación, estados normativos/editoriales, descargos no clínicos y caducidad de revisiones (patrón `NHS.uk`).
- **Propuesta F2 ([ADR-11](./ADR-11-publication-retention-and-traceability.md) y [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), `Propuesto` — no aprobada):** Ciclo de vida obligatorio de **9 etapas** con cuatro dimensiones de estado separadas (`processing_status`, `review_status`, `validity_status`, `publication_status`), prohibición absoluta de auto-publicación desde conectores, de inferir vigencia por HTTP `200` y de sobrescritura silenciosa de campos curados; regla provisional conservadora de exponer en `/api/v1/documents` únicamente `publication_status = 'PUBLICADO'` (decisión sobre visibilidad histórica de `SUSTITUIDO` pendiente del propietario). *(La orientación sobre mordeduras/rabia continúa **pospuesta** fuera del MVP; si se reactivara en una fase futura exigirá además validación profesional sanitaria y revisión legal.)*
- **Dependencias:** `DEC-05` (`ADR-09`), `DEC-10` (`ADR-06`), `DEC-13` (`ADR-11`), aprobación del propietario.

### DEC-13 — Política de conservación de documentos y datos
- **Qué debe decidirse:** Reglas de almacenamiento, hashes `SHA-256`, retención de snapshots, backups, protocolo de retirada y manejo de PDFs estatales sin licencia abierta.
- **Propuesta F2 ([ADR-11](./ADR-11-publication-retention-and-traceability.md) y [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), `Propuesto` — no aprobada):** Conservar metadatos de cortes `ODC-By` (`RENIPRESS`) + hash `SHA-256` y snapshots crudos fuera de Git; para normativa (`Gob.pe`), almacenar **solo metadatos propios + URL oficial + fecha de verificación** sin redistribuir PDFs; `AuditEvent` *append-only*; backups lógicos diarios cifrados (`pg_dump`) y protocolo de retirada de emergencia (`RETIRADO` en `<15 min` con trazabilidad auditada).
- **Dependencias:** `DEC-03` (`ADR-03`), `DEC-04` (`ADR-08`), `DEC-10` (`ADR-06`), `DEC-12` (`ADR-11`).

### DEC-14 — Estrategia de actualización de fuentes
- **Qué debe decidirse:** Frecuencia de ejecución periódica, detección de cambios y alertas ante caídas/desacople de metadatos.
- **Propuesta F2 ([ADR-09](./ADR-09-data-acquisition-and-update-strategy.md), `Propuesto` — no aprobada):** Orquestación ligera mediante **`Cron` (VPS Linux) / `Task Scheduler` (Windows local) o `GitHub Actions` programado** (chequeo semanal/mensual de `RENIPRESS` con alerta `>40 días` y consulta semanal cortés en `Gob.pe`), con detección idempotente por `ETag`, `Last-Modified` y **`SHA-256`** real del recurso. Descartados `Celery`, `RQ` y `APScheduler` (este último incompatible con servicios `Cat. 3` que suspenden por inactividad como `Render Free`).
- **Dependencias:** `DEC-04` (`ADR-08`), `DEC-05` (`ADR-09`), `DEC-12` (`ADR-11`).

---

## Decisiones operativas y de alcance del propietario (fuera de ADRs)

### Decisiones ya confirmadas por el propietario (`2026-12-03` a `2026-12-04`)

1. **Aprobación de `DEC-11` (`2026-12-04`):** Adoptar **`Apache License 2.0 (Apache-2.0)`** mediante [ADR-01-software-license.md](./ADR-01-software-license.md) (`Aprobado`) y formalizarla en [LICENSE](../../LICENSE) *(previamente diferida al primer ADR de F2 el `2026-12-03`)*.
2. **Alcance inicial confirmado para F2 (`2026-12-03`):**

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo | **POSPONER** |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

> **Alcance de esta aprobación:** Acota el diseño de F2, pero **no autoriza todavía la publicación de datos sanitarios, el piloto antirrábico ni la aprobación de un stack tecnológico**.

*(Jurisdicción inicial: definida en **Perú** durante F1. Respaldo Git de la línea base F0–F1 verificado en `origin/main` el `2026-12-04` mediante commit `280b276`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml`; F1 cerrada formalmente y F2 iniciada el `2026-12-04`.)*

### Acciones y autorizaciones aún pendientes del propietario

- **Revisión y respaldo Git de los cambios acumulados de F1-CIERRE, `F2-DEC11` y F2 (ola 1 + ola 2):** Revisar el inventario en [f2-design-report.md](../architecture/f2-design-report.md) y ejecutar o autorizar el `commit`/`push` correspondiente (existe riesgo de pérdida local mientras no exista respaldo remoto).
- **Revisión y aprobación de los `10` ADRs técnicos propuestos (`ADR-02` a `ADR-11`):** Decidir expresamente sobre [ADR-02](./ADR-02-backend-framework.md) (`DEC-01`), [ADR-03](./ADR-03-database-engine.md) (`DEC-03`), [ADR-04](./ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`), [ADR-05](./ADR-05-search-strategy.md) (`DEC-09`), [ADR-06](./ADR-06-data-model-and-traceability.md) (`DEC-10`), [ADR-07](./ADR-07-frontend-architecture.md) (`DEC-02`), [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`), [ADR-09](./ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`), [ADR-10](./ADR-10-cartography-and-map-rendering.md) (`DEC-08`) y [ADR-11](./ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`).
- **Compuerta de autorización del IGN:** Autorizar la descarga e inspección técnica local (fuera de Git) de `DISTRITOS_LIMITES.zip` (`ODC-By`) antes de activar validación punto-en-polígono en F4.
- **Controles de seguridad en GitHub (gestión manual del propietario):** Configurar manualmente en GitHub la protección de rama en `main` (`protected: false`), *Secret Scanning* y *Push Protection*.
- **Cierre formal de F2 y autorización de inicio de F3:** Solo tras aprobar los ADRs núcleo y resolver las compuertas anteriores (**F3 continúa bloqueada**).
- **Desambiguación opcional de *Convocatorias de Trabajo*:** Confirmar si `convocatoriasdetrabajo.com` corresponde a la referencia prevista en `F1-05`.
