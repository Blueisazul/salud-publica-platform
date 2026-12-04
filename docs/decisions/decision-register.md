# Registro de Decisiones Pendientes — SANVIA

> **Estado:** Conciliado el `2026-12-03` tras `F1-COHERENCIA` con las decisiones confirmadas por el propietario.
> **Regla fundamental:** Los insumos de investigación de F1 (`INV-01` a `INV-05` y `F1-06`) ya fueron recopilados, pero **ninguna decisión (`DEC-01` a `DEC-14`) ha sido aprobada todavía** (`0` ADRs creados). Cada decisión se formalizará mediante un *Architecture Decision Record* (ADR) en `docs/decisions/` durante **F2** (actualmente `PENDIENTE DE AUTORIZACIÓN`, no iniciada). En particular, **`DEC-11` permanece abierta** y su selección definitiva fue **diferida por decisión expresa del propietario al primer ADR de F2**.

## Convenciones

- **Estados posibles:** `Pendiente de investigación` | `En investigación (F1)` | `Investigada en F1 — pendiente de ADR en F2` | `Investigada en F1 — pendiente de validación/benchmark` | `Pendiente de decisión expresa del propietario` | `Abierta — diferida al primer ADR de F2` | `Aprobada (con ADR)` | `Diferida`.
- **Prioridad:** `Crítica` (bloquea diseño base, legalidad o seguridad) | `Alta` (define componentes centrales) | `Media` (puede detallarse después del núcleo).
- **Documentos relacionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [feasibility-report.md](../research/feasibility-report.md).

---

## Matriz de decisiones pendientes

| ID | Decisión pendiente | Categoría | Prioridad | Fase objetivo | Estado actual (`2026-12-03`) | Insumo F1 | Requiere ADR |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **DEC-01** | Framework backend | Arquitectura / Stack | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [oss-evaluation.md](../research/oss-evaluation.md) | Sí |
| **DEC-02** | Framework frontend | Arquitectura / Stack | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [oss-evaluation.md](../research/oss-evaluation.md) | Sí |
| **DEC-03** | Base de datos | Datos / Persistencia | Crítica | F2 | Investigada en F1 — pendiente de ADR en F2 | [oss-evaluation.md](../research/oss-evaluation.md), [geospatial-research.md](../research/geospatial-research.md) | Sí |
| **DEC-04** | Arquitectura de despliegue | Infraestructura | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [oss-evaluation.md](../research/oss-evaluation.md), [feasibility-report.md](../research/feasibility-report.md) | Sí |
| **DEC-05** | Sistema de adquisición de datos | Ingesta / Fuentes | Crítica | F2 | Investigada en F1 — pendiente de ADR en F2 | [source-inventory.md](../research/source-inventory.md), [oss-evaluation.md](../research/oss-evaluation.md) | Sí |
| **DEC-06** | Motor OCR y procesamiento documental | Procesamiento / OCR | Crítica | F2 | Investigada en F1 — pendiente de validación/benchmark | [oss-evaluation.md](../research/oss-evaluation.md), [legal-research.md](../research/legal-research.md) | Sí |
| **DEC-07** | Sistema de georreferenciación | Geografía / Directorio | Crítica | F2 | Investigada en F1 — pendiente de ADR en F2 | [geospatial-research.md](../research/geospatial-research.md) | Sí |
| **DEC-08** | Proveedor cartográfico | Geografía / Licencias | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [geospatial-research.md](../research/geospatial-research.md), [legal-research.md](../research/legal-research.md) | Sí |
| **DEC-09** | Sistema de búsqueda | Consulta / Normativa | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [oss-evaluation.md](../research/oss-evaluation.md) | Sí |
| **DEC-10** | Modelo de datos | Datos / Trazabilidad | Crítica | F2 | Investigada en F1 — pendiente de ADR en F2 | [geospatial-research.md](../research/geospatial-research.md), [competitive-analysis.md](../research/competitive-analysis.md) | Sí |
| **DEC-11** | Licencia del software | Legalidad / Gobernanza | Crítica | Primer ADR de F2 | **Abierta — diferida al primer ADR de F2** *(diferimiento confirmado por el propietario; sin licencia aprobada)* | [legal-research.md](../research/legal-research.md) | Sí |
| **DEC-12** | Política de publicación y validación de información | Calidad / Editorial | Crítica | F2 | Investigada en F1 — pendiente de validación/benchmark | [legal-research.md](../research/legal-research.md), [geospatial-research.md](../research/geospatial-research.md) | Sí |
| **DEC-13** | Política de conservación de documentos y datos | Gobernanza / Legalidad | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [legal-research.md](../research/legal-research.md), [geospatial-research.md](../research/geospatial-research.md) | Sí |
| **DEC-14** | Estrategia de actualización de fuentes | Operación / Mantenimiento | Alta | F2 | Investigada en F1 — pendiente de ADR en F2 | [source-inventory.md](../research/source-inventory.md), [oss-evaluation.md](../research/oss-evaluation.md) | Sí |

---

## Detalle de cada decisión (con insumos verificados en F1)

### DEC-01 — Framework backend
- **Qué debe decidirse:** Lenguaje y framework principal de servicios/APIs y backoffice de SANVIA.
- **Insumos F1 (no aprobados):** Candidato principal a evaluar: monolito modular `Django` (`6.1.4`, `BSD-3-Clause`) + `DRF` (por Admin integrado, permisos y `GeoDjango` para F7); alternativa: `FastAPI` (`0.165.0`, `MIT`) + `SQLAlchemy` + `Alembic`.
- **Dependencias:** `DEC-03`, `DEC-05`, `DEC-06`, alcance MVP aprobado.

### DEC-02 — Framework frontend
- **Qué debe decidirse:** Tecnología para la interfaz ciudadana accesible (F6) y su integración cartográfica.
- **Insumos F1 (no aprobados):** Candidato evaluado: `Vue 3` (`3.5.46`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`).
- **Dependencias:** `DEC-08`, requisitos funcionales de F2.

### DEC-03 — Base de datos
- **Qué debe decidirse:** Motor(es) de persistencia para entidades sanitarias, datos geoespaciales, trazabilidad y biblioteca normativa.
- **Insumos F1 (no aprobados):** Candidato productivo: `PostgreSQL` + `PostGIS` (`GPL-2.0` como servidor, driver `psycopg` `LGPL-3.0-only`); desarrollo/pruebas locales en Windows: `SQLite 3.49.1`.
- **Dependencias:** `DEC-07`, `DEC-09`, `DEC-10`.

### DEC-04 — Arquitectura de despliegue
- **Qué debe decidirse:** Topología de despliegue, empaquetado, hosting compatible con presupuesto inicial US\$0 y respaldos.
- **Insumos F1 (no aprobados):** Desarrollo local nativo en Windows (`venv`, sin `Docker Desktop` obligatorio); despliegue Linux con `Docker Engine` / `Podman` (`Apache-2.0`); requiere validar en F2 límites reales de hosting gratuito para `PostgreSQL+PostGIS` y `PMTiles`.
- **Dependencias:** `DEC-01`, `DEC-02`, `DEC-03`, `DEC-06`.

### DEC-05 — Sistema de adquisición de datos
- **Qué debe decidirse:** Herramientas y arquitectura para recolectar información oficial con base legal verificada.
- **Insumos F1 (no aprobados):** `HTTPX` (o `Requests`) + `Beautiful Soup` + `Pydantic` + `pandas` + `pytest`, priorizando `RENIPRESS` (`SRC-01`, `ODC-By` vía XML DCAT) y metadatos corteses de `Gob.pe` (`robots.txt`); excluidos `REUNIS`, `DIGEMID` y `GEOMINSA`/`GEOIDEP` sin autorización.
- **Dependencias:** `DEC-13`, `DEC-14`.

### DEC-06 — Motor OCR y procesamiento documental
- **Qué debe decidirse:** Cadena de extracción para PDFs nativos y eventual OCR en español.
- **Insumos F1 (pendiente de benchmark y revisión legal):** `pypdf` + `pdfplumber` para PDFs nativos (`PyMuPDF` descartado por `AGPL-3.0`); `Tesseract 5.5.5` (`Apache-2.0`, modelos `Apache-2.0`) y `OCRmyPDF` (`MPL-2.0`, requiere revisión legal de `Ghostscript` `AGPL-3.0`) pendientes de benchmark en español y validación jurídica bajo `D.L. N.° 822`. Propuesta F1-06: posponer OCR masivo tras el MVP.
- **Dependencias:** Revisión legal humana (`F1-02`), pruebas sobre muestras de `Gob.pe`.

### DEC-07 — Sistema de georreferenciación
- **Qué debe decidirse:** Reglas de validación espacial, estados de confianza y estrategia para el `25.71%` de IPRESS activas sin coordenadas y los `483` clústeres duplicados.
- **Insumos F1 (no aprobados):** Taxonomía de `7` estados de confianza, corrección `NORTE=Latitud`/`ESTE=Longitud`, cruce con `DISTRITOS_LIMITES.zip` del IGN (`ODC-By`, verificar cobertura `2026`), revisión manual prioritaria de `193` IPRESS públicas sin coordenadas (apoyada offline con `QGIS`) y prohibición de geocodificación masiva en Nominatim público y de centroides como pines exactos.
- **Dependencias:** `DEC-03`, `DEC-08`, verificación técnica de `DISTRITOS_LIMITES.zip`.

### DEC-08 — Proveedor cartográfico
- **Qué debe decidirse:** Fuente de mapas base, librería cliente y estrategia de tiles sin depender de servidores comunitarios OSM ni servicios pagos.
- **Insumos F1 (no aprobados):** Evaluar `MapLibre GL JS` (`BSD-3-Clause`) o `Leaflet` (`BSD-2-Clause`) + `protomaps-leaflet` sobre archivo estático **`PMTiles` de Perú** (`BSD-3-Clause` + datos `ODbL` con atribución), evitando `tile.openstreetmap.org` y protegiendo la privacidad ciudadana.
- **Dependencias:** `DEC-02`, `DEC-07`, revisión legal `ODbL` si hubiera geocodificación futura.

### DEC-09 — Sistema de búsqueda
- **Qué debe decidirse:** Estrategia de búsqueda textual en español y filtros territoriales/normativos.
- **Insumos F1 (no aprobados):** `PostgreSQL FTS` (`spanish`+`unaccent`+`pg_trgm`) en producción y `SQLite FTS5` en local; descartados `Elasticsearch` y `OpenSearch`; `Meilisearch` reservado solo si `pg_trgm` resulta insuficiente.
- **Dependencias:** `DEC-03`, `DEC-10`.

### DEC-10 — Modelo de datos
- **Qué debe decidirse:** Esquema canónico de entidades, trazabilidad geográfica (`17` metadatos propuestos), metadatos normativos y auditoría de cambios.
- **Insumos F1 (no aprobados):** Modelo conceptual de trazabilidad en [geospatial-research.md](../research/geospatial-research.md) y paquetes candidatos `django-simple-history`, `django-fsm-2` y `django-reversion`.
- **Dependencias:** `DEC-12`, `DEC-13`.

### DEC-11 — Licencia del software
- **Qué debe decidirse:** Licencia legal bajo la cual se publicará el código fuente de SANVIA en GitHub (actualmente `license: null`; no existe archivo `LICENSE`).
- **Insumos F1 ([legal-research.md](../research/legal-research.md)):** Comparativa técnica completada en `F1-02` entre `MIT`, `Apache-2.0` y `AGPL-3.0`. Recomendación técnica de `F1-02` *(insumo no aprobado)*: `Apache-2.0` (alternativas: `AGPL-3.0` si se prioriza evitar SaaS cerrado; `MIT` por simplicidad).
- **Decisión de diferimiento (tomada por el propietario, `2026-12-03`):** **Diferir la selección de licencia al primer ADR de F2**, donde se resolverá con evaluación de implicaciones jurídicas y técnicas.
- **Decisión final de licencia (abierta):** **`Abierta — ninguna licencia seleccionada ni aprobada.`** No se ha elegido `Apache-2.0`, `MIT`, `AGPL-3.0` ni otra licencia, y no existe archivo `LICENSE`.

### DEC-12 — Política de publicación y validación de información
- **Qué debe decidirse:** Flujos de moderación humana, estados de publicación, descargos sanitarios y caducidad de revisiones (patrón `NHS.uk`).
- **Insumos F1 (pendiente de validación externa):** Requiere validación profesional sanitaria de la `NTS N.° 131-MINSA/2017/DGIESP` (y modificatorias) y revisión legal humana de descargos antes de publicar el piloto de mordeduras/rabia.
- **Dependencias:** Revisión legal y profesional sanitaria; [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md).

### DEC-13 — Política de conservación de documentos y datos
- **Qué debe decidirse:** Reglas de almacenamiento, hashes SHA-256, retención de snapshots y manejo de PDFs estatales sin licencia abierta.
- **Insumos F1 (no aprobados):** Patrón conservador recomendado: conservar snapshots `ODC-By` con SHA-256 y, para fuentes sin licencia verificada (`Gob.pe` guías, `CDC PDFs`), almacenar solo metadatos propios + URL oficial + fecha de verificación sin redistribuir PDFs.
- **Dependencias:** Revisión legal sobre copia/OCR interno (`F1-02`), `DEC-03`, `DEC-04`.

### DEC-14 — Estrategia de actualización de fuentes
- **Qué debe decidirse:** Frecuencia de ejecución periódica, detección de cambios y alertas ante caídas/desacople de metadatos.
- **Insumos F1 (no aprobados):** Orquestación simple con `Cron` / `Task Scheduler` (alt. `APScheduler`), monitoreo mensual de `RENIPRESS` vía XML DCAT y validación real de contenido frente a fechas de metadato; `Celery` y `RQ` descartados para el MVP.
- **Dependencias:** `DEC-05`, `DEC-12`.

---

## Decisiones operativas y de alcance del propietario (fuera de ADRs)

### Decisiones ya confirmadas por el propietario (`2026-12-03`)

1. **Diferimiento de `DEC-11`:** La selección de licencia del proyecto queda diferida al **primer ADR de F2** (manteniendo `DEC-11` abierta y sin archivo `LICENSE`).
2. **Alcance inicial confirmado para F2:**

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo | **POSPONER** |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

> **Alcance de esta aprobación:** Confirma el marco inicial de diseño para F2, pero **no autoriza todavía la publicación de datos, el piloto antirrábico ni el inicio formal de F2**, ni implica aprobación de stack tecnológico o ADRs.

*(Jurisdicción inicial: definida en **Perú** durante F1.)*

### Acciones y autorizaciones aún pendientes del propietario

- **Respaldo Git y gobernanza de GitHub:** Revisar los cambios documentales de F0 y F1, realizar el `commit`/`push` cuando corresponda y activar protección de rama en `main` y *secret scanning* en GitHub.
- **Desambiguación opcional de *Convocatorias de Trabajo*:** Confirmar si `convocatoriasdetrabajo.com` corresponde a la referencia prevista en `F1-05`.
- **Autorización de cierre formal de F1 e inicio de F2:** Aprobación expresa del propietario antes de redactar ADRs (empezando por el primer ADR para `DEC-11`) o iniciar diseño en F2.
