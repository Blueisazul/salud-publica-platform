# Informe Integral de Diseño — SANVIA (Bloque F2)

- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha:** `2026-12-04` *(ampliado el `2026-12-05` con la Segunda Ola y **formalizado como aprobado el `2026-12-06`** tras `F2-DECISION-GATE`)*
- **Estado global:** **`Aprobado (F2 cerrada el 2026-12-06)`** *(`ADR-01`–`ADR-11` aprobados por decisión expresa del propietario bajo Paquete 1, color principal `#4DC6E2` y Opción 1 para `SUSTITUIDO`; `DEC-06` pospuesta; IGN `DISTRITOS_LIMITES.zip` diferido; controles manuales de GitHub pendientes; **sin código funcional, dependencias instaladas ni servicios desplegados todavía** — F3 autorizada para iniciar).*
- **Licencia vigente (`DEC-11` aprobada):** `Apache-2.0` ([LICENSE](../../LICENSE), [ADR-01](../decisions/ADR-01-software-license.md)).
- **Documentos complementarios de F2:** [ARCHITECTURE.md](../../ARCHITECTURE.md), [data-model.md](./data-model.md), [security-privacy-model.md](./security-privacy-model.md), [ux-ui-and-api-contracts.md](./ux-ui-and-api-contracts.md), [deployment-and-hosting-evaluation.md](./deployment-and-hosting-evaluation.md), [publication-and-retention-policy.md](./publication-and-retention-policy.md), [Sistema de Diseño SANVIA](../design-system/sanvia-design-system.md) y ADRs propuestos [ADR-02](../decisions/ADR-02-backend-framework.md) a [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md).

---

## 1. Fase A y B — Continuidad, Seguridad GitHub e Inventario de Respaldo

### 1.1 Verificación de continuidad (`2026-12-04`)
- **Línea base remota verificada:** `main` y `origin/main` coinciden en `280b2764604ba9ea796a68f9b292beef9bcff152` (`docs: preserve SANVIA F0-F1 baseline and research`, `18` archivos respaldados).
- **Contradicción resuelta:** Se actualizó [CONTRIBUTING.md](../../CONTRIBUTING.md) eliminando la nota obsoleta de F0 que indicaba licencia pendiente y vinculando explícitamente `Apache-2.0`, [LICENSE](../../LICENSE) y [ADR-01](../decisions/ADR-01-software-license.md).
- **Exclusión preservada:** `docs/research/source-samples/renipress-dcat-metadata.xml` permanece ignorado por [.gitignore](../../.gitignore#L65) y fuera del conjunto versionado, conservando su copia local.

### 1.2 Estado observable de controles de seguridad en GitHub *(gestión manual del propietario)*
Comprobado el `2026-12-04` únicamente en modo lectura (`gh auth status` → no autenticado; API pública de GitHub sin cambios remotos):

| Control en GitHub (`Blueisazul/salud-publica-platform`) | Estado observable | Clasificación | Acción manual para el propietario |
| :--- | :--- | :---: | :--- |
| Protección de rama `main` | `protected: false` (API pública) | **Pendiente del propietario** | `Settings → Rules → Rulesets` (o `Branches`) sobre `main`. |
| Restricción de *force push* y borrado de `main` | No activa (`protected: false`) | **Pendiente del propietario** | Activar *Block force pushes* y *Restrict deletions* en el ruleset de `main`. |
| Revisión obligatoria mediante Pull Request | No activa (`protected: false`) | **Pendiente del propietario** | Activar *Require a pull request before merging* cuando encaje con el flujo de trabajo. |
| *Secret Scanning* | `security_and_analysis: None` (API pública) | **No verificada / Pendiente del propietario** | Verificar y habilitar en `Settings → Code security and analysis`. |
| *Push Protection* | `security_and_analysis: None` (API pública) | **No verificada / Pendiente del propietario** | Verificar y habilitar junto a *Secret Scanning* en `Settings → Code security and analysis`. |
| Detección de licencia en GitHub | `license: None` en remoto *(hasta subir `LICENSE`)* | **Pendiente de respaldo Git** | Se actualizará automáticamente cuando el propietario publique `LICENSE` en `origin/main`. |

### 1.3 Inventario para respaldo Git seguro *(sin ejecutar `commit` ni `push`)*

| Grupo | Archivos | Motivo de inclusión / exclusión |
| :--- | :--- | :--- |
| **Modificados de transición F1-CIERRE + F2-DEC11 + F2 Diseño y Reconciliación (`8`)** | `ARCHITECTURE.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `PROJECT_CONTEXT.md`, `README.md`, `ROADMAP.md`, `SECURITY.md`, `docs/decisions/decision-register.md` | **Incluir:** formalizan el cierre de F1, aprobación de `DEC-11` (`Apache-2.0`), corrección de `CONTRIBUTING.md`/`SECURITY.md` y propuesta arquitectónica F2 reconciliada. |
| **Nuevos de `F2-DEC11` (`2`)** | `LICENSE`, `docs/decisions/ADR-01-software-license.md` | **Incluir:** formalización aprobada de `Apache-2.0` (`DEC-11`). |
| **Nuevos de Diseño F2, Sistema de Diseño y ADRs propuestos (`21`)** | `docs/architecture/{f2-design-report,data-model,security-privacy-model,ux-ui-and-api-contracts,deployment-and-hosting-evaluation,publication-and-retention-policy}.md`, `docs/design-system/{sanvia-design-system,design-tokens,component-guidelines,accessibility,page-specifications}.md`, `docs/decisions/ADR-02..11*.md` | **Incluir:** entregables completos de diseño F2 (ola 1 + ola 2), sistema de diseño SANVIA (Tailwind CSS v4) y `10` ADRs técnicos en estado `Propuesto` (sin código ni dependencias). |
| **Excluidos (`1`)** | `docs/research/source-samples/renipress-dcat-metadata.xml` | **Excluir:** muestra externa sin licencia de redistribución acreditada; ignorada vía `.gitignore:65`. |

**Agrupación orientativa para revisión y respaldo futuro cuando el propietario lo autorice expresamente (sin operaciones Git en este bloque):**
1. **Gobernanza y licencia aprobada (`F1-CIERRE` + `F2-DEC11`):** [LICENSE](../../LICENSE), [ADR-01](../decisions/ADR-01-software-license.md), [CONTRIBUTING.md](../../CONTRIBUTING.md) y notas de cierre formal de F1 / licencia `Apache-2.0`.
2. **Diseño arquitectónico, sistema de diseño y ADRs técnicos propuestos (F2 completo):** `docs/architecture/*` (`6` documentos), `docs/design-system/*` (`5` documentos), `docs/decisions/ADR-02` a `ADR-11` (`10` ADRs en estado `Propuesto`) y la documentación reconciliada de seguimiento (`ARCHITECTURE.md`, `ROADMAP.md`, `PROJECT_CONTEXT.md`, `CHANGELOG.md`, `README.md`, `SECURITY.md`, `decision-register.md`), manteniendo siempre excluido `docs/research/source-samples/renipress-dcat-metadata.xml`.

---

## 2. Fase C — Diseño Arquitectónico y Evaluación Comparativa OSS (MVP)

Alcance estricto del MVP: **Directorio de establecimientos** (`INCLUIR`) + **Biblioteca normativa con metadatos y enlaces oficiales** (`INCLUIR`). Pospuestos: orientación mordeduras/rabia, OCR masivo, IA/RAG e integraciones sin licencia verificada.

### C.1 Arquitectura lógica: frontend desacoplado + backend monolito modular (`11` módulos)
En coherencia con [ARCHITECTURE.md](../../ARCHITECTURE.md) y [ADR-07](../decisions/ADR-07-frontend-architecture.md) (`Propuesto`), se propone separar el **frontend ciudadano independiente** (Módulo 1, consumiendo `/api/v1/*`) de un **backend monolito modular** (Módulos 2–6 y 8–11 en un único artefacto backend) más un **proceso batch/CLI aislado** (Módulo 7), evitando la sobrecarga operativa de microservicios para un desarrollador individual con presupuesto US\$0:

| Módulo lógico | Responsabilidad | Separación lógica | Despliegue propuesto en MVP |
| :--- | :--- | :--- | :--- |
| 1. Presentación ciudadana | Vistas públicas de búsqueda, fichas, biblioteca normativa y mapa (`ADR-07`, `Propuesto`) | **Frontend ciudadano independiente** (solo lectura sobre `/api/v1/*`) | **Aplicación frontend desacoplada** (servida bajo mismo dominio vía proxy inverso) |
| 2. API y servicios de aplicación | Contratos `/api/v1/*`, validación y casos de uso | Capa de aplicación/API | Backend monolito modular |
| 3. Administración | Curaduría, colas de `ValidationIssue` y aprobaciones `Review` | Aislado por autenticación/RBAC | Backend monolito modular (`/admin/*` aislado) |
| 4. Catálogo de establecimientos | Dominio `Establishment`, `Organization`, `Address` | App/módulo propio | Backend monolito modular |
| 5. Biblioteca documental | Dominio `Document`, `DocumentVersion`, `NormativeRelationship` | App/módulo propio | Backend monolito modular |
| 6. Registro de fuentes | Dominio `Source`, `SourceResource`, atribución y licencias | App/módulo transversal | Backend monolito modular |
| 7. Ingesta y procesamiento | Conectores aislados, `IngestionRun`, `Evidence` (`ADR-09`, `Propuesto`) | **Separado operativamente** (CLI/batch, sin escritura pública directa) | Proceso batch/CLI (mismo repo) |
| 8. Calidad y validación | Reglas deterministas RENIPRESS/Gob.pe y `ValidationIssue` | Módulo de dominio puro (testeable sin red) | Backend + CLI |
| 9. Geografía | `AdministrativeArea`, `GeographicLocation`, `7` estados y `PMTiles` (`ADR-04`/`ADR-10`, `Propuesto`) | Módulo espacial dedicado | Backend + archivo estático `PMTiles` |
| 10. Auditoría y trazabilidad | `AuditEvent` append-only e historial reconstruible (`ADR-06`/`ADR-11`, `Propuesto`) | Módulo transversal | Backend monolito modular |
| 11. Seguridad y permisos | RBAC, cabeceras, validación, variables de entorno | Transversal | Backend + proxy inverso |

### C.2 Backend (`DEC-01` → [ADR-02](../decisions/ADR-02-backend-framework.md))
Comparación detallada en los 14 criterios exigidos entre **`Django + Django REST Framework`** y **`FastAPI + SQLAlchemy + Alembic`**:

| Criterio | `Django` (`6.1.x`) + `DRF` (`3.18.x`) | `FastAPI` (`0.165.x`) + `SQLAlchemy` + `Alembic` |
| :--- | :--- | :--- |
| Madurez y mantenimiento | Altísima (>20 años, ciclos LTS, parches de seguridad formales) | Alta y moderna, ecosistema más fragmentado entre paquetes |
| Licencias | `BSD-3-Clause` (plenamente compatible con `Apache-2.0`) | `MIT` (plenamente compatible con `Apache-2.0`) |
| Seguridad integrada | CSRF, sesiones seguras, auth, RBAC, clickjacking y ORM incluidos | Excelente validación `Pydantic`; auth/sesiones/CSRF requieren ensamblaje propio |
| Administración (backoffice) | **Ventaja decisiva:** `Django Admin` listo para curar `ValidationIssue`, `Review` y vigencia normativa sin construir UI administrativa desde cero | Requiere construir o integrar un panel externo (`SQLAdmin`/SPA aparte) |
| ORM, migraciones y geografía | ORM + migraciones integradas + `GeoDjango` nativo para `PostGIS` | `SQLAlchemy` + `Alembic` + `GeoAlchemy2` (más piezas que mantener) |
| Validación y API | `DRF` + `Pydantic` reutilizable en el pipeline de ingesta | `Pydantic` nativo + OpenAPI automático sobresaliente |
| Pruebas | `pytest-django` o `TestCase` integrado | `pytest` + `TestClient` muy rápido |
| Complejidad, recursos y Windows | Monolito cohesionado, ~100–200 MB RAM, excelente en `venv` Windows (nota: `GeoDjango`/GDAL en Windows requiere cuidado o usar `SQLite` en dev local y `PostGIS` en Linux) | Menor consumo base (~60–120 MB RAM), pero mayor código boilerplate para backoffice y permisos |
| Coste total para 1 desarrollador | **Menor coste total** en MVP al ahorrar semanas de backoffice/RBAC/auditoría | Mayor esfuerzo inicial para construir administración y flujos editoriales |

- **Propuesta (estado `Propuesto`):** Monolito modular **`Django + DRF`** ([ADR-02](../decisions/ADR-02-backend-framework.md)).

### C.3 Frontend desacoplado y sistema de diseño (`DEC-02` → [ADR-07](../decisions/ADR-07-frontend-architecture.md))
- **Revisión arquitectónica (`2026-12-04`):** La propuesta inicial integrada (`Django Templates + HTMX`) fue revisada conforme a la directriz expresa del propietario de separar arquitectónicamente el frontend ciudadano del backend y utilizar **Tailwind CSS** (`v4.3.5`, `MIT`) con un sistema de diseño tokenizado ([sanvia-design-system.md](../design-system/sanvia-design-system.md)).
- **Alternativas evaluadas en [ADR-07](../decisions/ADR-07-frontend-architecture.md):** (1) **`Nuxt 4 + Vue 3 + TypeScript + Tailwind CSS v4`** (renderizado híbrido: SSR cacheado para SEO de `27,101` fichas y normativa + isla cliente `<ClientOnly>` para el mapa `PMTiles`), (2) **`Vue 3 + TypeScript + Vite + Tailwind CSS v4`** (SPA estática ultra-ligera como respaldo si `DEC-04` impone alojamiento sin Node.js) y (3) **`React 19 + TypeScript`** como contraste.
- **Topología recomendada:** Monorepo (`backend/` + `frontend/`) servido **bajo el mismo dominio vía proxy inverso** para eliminar complejidad CORS en producción, manteniendo `Django Admin` aislado del frontend ciudadano (`DEC-02` permanece en estado **`Propuesto`**).

### C.4 Base de datos (`DEC-03` → [ADR-03](../decisions/ADR-03-database-engine.md))
- **Producción propuesta:** **`PostgreSQL` + `PostGIS`** (`PostgreSQL License` + `GPL-2.0` como servidor independiente; driver `psycopg` `LGPL-3.0`).
- **Desarrollo/pruebas locales Windows:** **`SQLite`** para pruebas rápidas de dominio/ingesta sin requerir instalación inmediata de servidor, complementado con pruebas contra `PostgreSQL+PostGIS` antes de F4/F9.
- **¿Es realmente necesario `PostGIS` en el MVP?** **Sí**, específicamente para: (a) validación punto-en-polígono `ST_Contains` contra `DISTRITOS_LIMITES.zip` del IGN (detectando los errores `>500 km` y clústeres multi-UBIGEO de RENIPRESS), (b) consultas `bbox` eficientes en `/api/v1/establishments/locations`, y (c) consultas espaciales futuras (`ST_DWithin`) sin cambiar de motor.
- **Estructurado en BD vs. referencia externa:** Se almacenan estructurados el padrón RENIPRESS (`ODC-By`), las `AdministrativeArea`, los metadatos normativos propios, relaciones normativas, incidencias y auditoría. Permanecen como **referencia externa** (URL oficial verificada, sin copia local redistribuida) los PDFs de guías/normas de `Gob.pe`, las fotos `IMAGEN_1..3` (excluidas) y los portales externos (`Línea 113`, `SIS`, `EsSalud`, `DIGEMID`).

### C.5 Búsqueda (`DEC-09` → [ADR-05](../decisions/ADR-05-search-strategy.md))
- **Propuesta:** **`PostgreSQL Full Text Search`** (configuración `spanish` + extensión `unaccent`) combinado con **`pg_trgm`** (trigramas para tolerancia a errores tipográficos) e índices B-tree/GIN convencionales sobre `UBIGEO`, categoría, sector, institución y vigencia (con `SQLite FTS5` en pruebas locales, ya probado en `F1-03` en `0.27 ms`).
- **Descartados para el MVP:** `OpenSearch` y `Elasticsearch` (desproporcionados en RAM/licencia); `Meilisearch` queda únicamente como contingencia futura si benchmarks reales con usuarios demostraran insuficiencia de `PostgreSQL FTS + pg_trgm`.

### C.6 Mapas, cartografía y alojamiento (`DEC-08` → [ADR-10](../decisions/ADR-10-cartography-and-map-rendering.md) y `DEC-04` → [ADR-08](../decisions/ADR-08-deployment-and-zero-budget-hosting.md), ambos `Propuesto`)
- **Librería cliente (`DEC-08` / [ADR-10](../decisions/ADR-10-cartography-and-map-rendering.md), `Propuesto`):** Se propone **`MapLibre GL JS` (`6.21.0`, `BSD-3-Clause`) + `PMTiles` (`4.5.0`, `BSD-3-Clause`) + `@protomaps/basemaps` (`5.7.2`, `BSD-3-Clause`)** en isla cliente `<ClientOnly>` con degradación automática a vista Lista si falta WebGL, conservando **`Leaflet` (`1.9.4`, `BSD-2-Clause`) + `protomaps-leaflet` (`5.1.0`, `BSD-3-Clause`)** como alternativa sin WebGL sobre el mismo archivo `PMTiles` (pendiente de aprobación del propietario).
- **Fuente cartográfica y teselas:** Archivo estático **`PMTiles` recortado a Perú** (datos OSM bajo `ODbL 1.0` con atribución obligatoria `© OpenStreetMap contributors`, alojado con soporte HTTP `Range`, separado de RENIPRESS `ODC-By`).
- **Restricciones estrictas:** **Prohibido** depender de `tile.openstreetmap.org` como infraestructura de producción y **prohibido** usar `nominatim.openstreetmap.org` para geocodificación masiva.
- **Alojamiento US\$0 (`DEC-04` / [ADR-08](../decisions/ADR-08-deployment-and-zero-budget-hosting.md) y [deployment-and-hosting-evaluation.md](./deployment-and-hosting-evaluation.md), `Propuesto`):** La evaluación de segunda ola confirmó que `Cloudflare Pages` (`Cat. 3`, sin tarjeta) limita archivos individuales a **`25 MiB`** (frente a ~`80–250 MiB` de un `peru.pmtiles` detallado) y `Render Free` sufre arranques en frío de ~`50–60 s`. El propietario debe decidir entre `Topología A` (piloto `Cat. 3` sin tarjeta con extracto `<25 MiB`) o `Topología B` (`Cat. 4` con tarjeta en `R2`/`OCI` o micro-VPS ~US\$4–6/mes).

---

## 3. Fase D — Arquitectura de Adquisición y Procesamiento (`DEC-05` y `DEC-14` → [ADR-09](../decisions/ADR-09-data-acquisition-and-update-strategy.md), `Propuesto`; `DEC-06` pospuesta)

### 3.1 Evaluación consolidada de componentes OSS de adquisición y procesamiento
| Componente | Licencia verificada (`F1-03`) | Estado propuesto en MVP | Motivo |
| :--- | :--- | :---: | :--- |
| **`HTTPX`** (alt. `Requests`) | `BSD-3` (`Apache-2.0`) | **Recomendado (propuesto)** | Cliente HTTP moderno con timeouts, reintentos y soporte `async`/TLS. |
| **`BeautifulSoup`** (`bs4`) | `MIT` | **Recomendado (propuesto)** | Suficiente para extraer metadatos HTML corteses de `Gob.pe` respetando `robots.txt`. |
| **`Pydantic`** | `MIT` | **Recomendado (propuesto)** | Validación estricta de contratos/esquemas por fila (probado en `F1-03`: `19.9 ms`/1k filas). |
| **`pandas`** | `BSD-3` | **Recomendado (propuesto)** | Perfilado y comparación de cortes completos RENIPRESS (`36,388` filas en `191.5 ms`). |
| **`pytest`** | `MIT` | **Recomendado (propuesto)** | Pruebas unitarias y de regresión de parsers y reglas espaciales con fixtures locales. |
| **`Pandera`** | `MIT` | Opcional / complementario | Útil si crecen validaciones tabulares en F3; `Pydantic` cubre el MVP inicial. |
| **`pypdf` + `pdfplumber`** | `BSD-3` / `MIT` | Reservado para PDFs nativos *(solo con base legal)* | Sin copias redistribuidas; útil solo si se autoriza lectura puntual de metadatos de normas. |
| **`Scrapy`** | `BSD-3` | **No necesario en MVP** | Sobredimensionado para 2 fuentes (`SRC-01` CSV directo + `SRC-04` paginado cortés). |
| **`Playwright`** | `Apache-2.0` | **Descartado en MVP** | HTTP directo es suficiente; prohibido automatizar navegadores donde no se necesite. |
| **`Tesseract` / `OCRmyPDF`** | `Apache-2.0` / `MPL-2.0` (+ `Ghostscript` `AGPL-3.0`) | **POSPUESTO** (`DEC-06`) | OCR masivo pospuesto por el propietario; requiere benchmark en español y revisión legal `D.L. 822` / `Ghostscript`. |
| **`Apache Tika`** | `Apache-2.0` | **Descartado** | Requiere servidor JVM pesado incompatible con presupuesto cero y simplicidad MVP. |
| **`PyMuPDF`** | **`AGPL-3.0` / Comercial** | **PROHIBIDO / DESCARTADO** | Incompatibilidad de licencia con `Apache-2.0` (`DEC-11`) y presupuesto US\$0. |

### 3.2 Patrón de conector independiente y ciclo de ejecución
Cada fuente autorizada implementa una interfaz desacoplada (`SourceConnector`: `fetch_metadata() → download_or_collect() → parse_to_staging() → validate() → emit_run_report()`):
1. **Aislamiento total:** Un fallo o cambio HTML en `Gob.pe` (`SRC-04`) nunca afecta la ingesta mensual de `RENIPRESS` (`SRC-01`).
2. **Registro obligatorio por `IngestionRun`:** Identificador de fuente, URL consultada, fecha/hora UTC, método de extracción, hash SHA-256 del recurso, versión/fecha de publicación en origen, cantidad de registros leídos/cambiados, errores, resultado de validación, estado de aprobación (`PENDING`/`APPROVED`/`REJECTED`) e historial de cambios (`AuditEvent`).
3. **Prohibición de publicación directa:** Los conectores escriben únicamente en staging/capa cruda y generan `ValidationIssue`; la promoción al catálogo público exige superar reglas deterministas y aprobación humana (`Review`) para lotes con anomalías críticas o normas nuevas.

---

## 4. Fase F — Estrategia Geoespacial y Estado de `DISTRITOS_LIMITES.zip` (IGN)

### 4.1 Traducción de hallazgos empíricos de `INV-03` en reglas deterministas
| Hallazgo empírico `INV-03` (`RENIPRESS_30-11-2026.csv`) | Regla de calidad / revisión obligatoria (sin corrección automática sin evidencia) |
| :--- | :--- |
| `NORTE` = Latitud, `ESTE` = Longitud (diccionario PDF invertido) | El parser fija `lat = NORTE`, `lon = ESTE` en `WGS84` y falla el lote si >5% de coordenadas válidas caen fuera del bounding box de Perú (`lat [-18.5, 0.1]`, `lon [-81.5, -68.5]`). |
| `6,967` activos sin coordenadas (`25.71%`; `193` públicos, `6,673` privados) | Estado `SIN_COORDENADAS`, `is_mappable = false`. Visibles en lista/búsqueda UBIGEO con aviso explícito; cola prioritaria de revisión manual para las `193` IPRESS públicas. |
| `7` coordenadas en `(0,0)` o corruptas | Estado `COORDENADA_INVALIDA`, `is_mappable = false`, `ValidationIssue` severidad `ALTA`. |
| `2,123` activos en `483` clústeres duplicados (`104` multi-UBIGEO, `4` multi-departamento, máximo `126` en un punto y `37` en punto por defecto de Lima) | Regla de detección de clústeres por redondeo a 5 decimales: cualquier clúster con `crosses_ubigeo = true` o `cluster_size >= 3` se clasifica `INCONSISTENCIA_TERRITORIAL` / `DUPLICADO_PENDIENTE`, `is_mappable = false` y se envía a revisión humana. |
| `20` activos a `>500 km` de su departamento declarado (hasta `983 km`) | Cruce punto-en-polígono contra `AdministrativeArea`: discrepancia de departamento/distrito marca `INCONSISTENCIA_TERRITORIAL`, `is_mappable = false`, `ValidationIssue` `CRITICA`. |
| Tentación de sustituir faltantes con centroides | **Prohibido** asignar centroides distritales como coordenadas de un establecimiento. |

### 4.2 Inspección de `DISTRITOS_LIMITES.zip` del IGN
- **Resultado de búsqueda local (`2026-12-04`):** El archivo **`DISTRITOS_LIMITES.zip` no se encuentra disponible localmente** ni en el repositorio ni en los directorios de trabajo accesibles (`scratch`, `Downloads`). En cumplimiento estricto de las restricciones del bloque (no descargar conjuntos de datos sin autorización expresa ni inventar resultados), **no se ejecutó su descarga ni su inspección geométrica interna**.
- **Evidencia previa verificada en `INV-03` ([geospatial-research.md](../research/geospatial-research.md)):** Publicado por el **IGN** en PNDA (`https://www.datosabiertos.gob.pe/dataset/limites-departamentales`, recurso `limites-departamentales`), licencia **`ODC-By 1.0`** (requiere atribución a IGN/PNDA), última modificación declarada **`2023-08-01`**.
- **Pendiente obligatorio previo a F4 (compuerta técnica):** Una vez que el propietario autorice su descarga en entorno local de trabajo, ejecutar una auditoría técnica reproducible sobre los 9 puntos exigidos: (1) procedencia/hash SHA-256, (2) estructura interna ZIP/Shapefile, (3) `.prj`/CRS real (`EPSG:4326` vs. UTM), (4) esquema y formato de códigos `UBIGEO` de 6 dígitos, (5) geometrías inválidas (`ST_IsValid`), (6) cobertura real frente a los `1,891` UBIGEOs `2026` de RENIPRESS (identificando distritos creados `2023–2026`), (7) confirmación de términos `ODC-By`, (8) carga de prueba en `PostGIS`/`QGIS` y (9) dictamen de idoneidad.
- **Estrategia territorial de respaldo determinista:** Mientras `DISTRITOS_LIMITES.zip` no supere esa compuerta, el pipeline aplicará validación en dos niveles con procedencia explícita: (a) integridad del catálogo jerárquico `UBIGEO` (6 dígitos validado al `100%` en `INV-01`), y (b) *bounding box* nacional y departamental como filtro de rechazo de anomalías gruesas (`>500 km`), manteniendo las coordenadas no corroboradas por polígono distrital en estado `DECLARADA_EN_PERU` (nunca promovidas a `COINCIDENTE_CON_DISTRITO` sin polígono oficial verificado).

---

## 5. Cierre de F2 y habilitación de F3 (`2026-12-06`)

Con la aprobación expresa del propietario sobre **`ADR-02` a `ADR-11`** (`2026-12-06`, sumados a `ADR-01` / `Apache-2.0`), **F2 queda formalmente cerrada** y **F3 autorizada para iniciar** bajo las siguientes condiciones vigentes:

1. **Núcleo y paquete aprobados (`ADR-02`–`ADR-11`):**
   - [ADR-02](../decisions/ADR-02-backend-framework.md) (`DEC-01`): **`Django + DRF`** (Aprobado).
   - [ADR-03](../decisions/ADR-03-database-engine.md) (`DEC-03`): **`PostgreSQL + PostGIS`** + `SQLite` dev local (Aprobado).
   - [ADR-04](../decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`): `7` estados y reglas anti-clúster (Aprobado; descarga IGN **diferida**).
   - [ADR-05](../decisions/ADR-05-search-strategy.md) (`DEC-09`): **`PostgreSQL FTS + unaccent + pg_trgm`** (Aprobado).
   - [ADR-06](../decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`): `17` entidades + 3 capas + `AuditEvent` (Aprobado).
   - [ADR-07](../decisions/ADR-07-frontend-architecture.md) (`DEC-02`): **Paquete 1 — `Vue 3 + TypeScript + Vite + Tailwind CSS v4`** + color principal **`#4DC6E2`** (Aprobado).
   - [ADR-08](../decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`): **Paquete 1 — `Topología A`** (`Cloudflare Pages/Workers` + `Render Free Web` + `Neon Free PostGIS` + `GitHub Actions`, con sus límites y *cold starts* documentados; sin despliegue autorizado todavía) (Aprobado).
   - [ADR-09](../decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`): **`HTTPX + BS4 + Pydantic + pandas + pytest`** + `Cron`/`Task Scheduler`/`GitHub Actions` (Aprobado).
   - [ADR-10](../decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`): **`MapLibre GL JS + PMTiles`** compacto (`<25 MiB`) + vista Lista obligatoria (Aprobado).
   - [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`): Ciclo 9 etapas + **Opción 1 para `SUSTITUIDO`** (Aprobado).
2. **Decisiones pospuestas/diferidas que siguen vigentes:** `DEC-06` (OCR masivo) y orientación rabia/mordeduras siguen **pospuestas**; la descarga e inspección de `DISTRITOS_LIMITES.zip` (IGN) sigue **diferida/bloqueada** para tareas dependientes de F4; los controles manuales de GitHub (`main` protegida, *Secret Scanning*, *Push Protection*) siguen **pendientes** del propietario.
3. **Restricción de inicio de F3:** El inicio autorizado de F3 **no** autoriza todavía desplegar servicios en producción, asumir costes ni descargar datos no autorizados.
