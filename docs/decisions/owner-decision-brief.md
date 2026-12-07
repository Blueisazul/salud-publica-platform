# Paquete Ejecutivo de Decisiones F2 para el Propietario — SANVIA

- **Identificador de trabajo:** `F2-DECISION-GATE` *(**resolución formalizada el `2026-12-06`**)*
- **Fecha:** `2026-12-06`
- **Estado de fases:** **F0** completada y respaldada (`280b276`) | **F1** cerrada formalmente y respaldada (`f503276`) | **F2** **`Cerrada formalmente (2026-12-06)`** | **F3** **`Iniciada / Autorizada (2026-12-06 — sin código, dependencias ni despliegue todavía)`**
- **Base respaldada en GitHub previa a este cierre (`origin/main`):** `f503276af9af6de88bc7370d61dbeac57cd16bca` (`license: Apache-2.0` detectada; `protected: False`)
- **Auditoría técnica detallada:** [docs/audits/F2-DECISION-REVIEW.md](../audits/F2-DECISION-REVIEW.md)

> **Resolución del propietario formalizada el `2026-12-06`:** El propietario aprobó **`ADR-02` a `ADR-11`** bajo **Paquete 1** (`Vue 3 + TypeScript + Vite + Tailwind CSS v4` + `Cloudflare Pages/Workers` + `Render Free Web` + `Neon Free PostGIS` + `GitHub Actions`), **color principal `#4DC6E2`** (reemplazando `#0F5C6E`), **Opción 1 para `SUSTITUIDO`** (`ADR-11`), **MapLibre GL JS + PMTiles compacto `<25 MiB` + vista Lista** (`ADR-10`), **cierre de F2 e inicio autorizado de F3**. Siguen **pendientes/diferidos**: configuración manual de seguridad en GitHub, descarga de `DISTRITOS_LIMITES.zip` (IGN), `DEC-06` (OCR masivo) y orientación rabia/mordeduras. **No existe aún aplicación funcional, BD desplegada ni servicios operativos.**

---

## 1. Resumen ejecutivo: qué decide cada compuerta (sin obligar a aprobar todo a la vez)

| Compuerta de avance | ADRs requeridos | ¿Por qué se agrupan aquí? |
| :--- | :--- | :--- |
| **Nivel 1 — Bloqueantes para iniciar F3** *(Adquisición y procesamiento)* | **`ADR-02`** (Backend), **`ADR-03`** (BD), **`ADR-06`** (Modelo de datos), **`ADR-09`** (Conectores/actualización), **`ADR-11`** (Publicación/conservación + regla `SUSTITUIDO`) | Definen el repositorio backend, esquema de BD, interfaz `SourceConnector`, staging y garantías de auditoría antes de escribir una sola línea en F3. |
| **Nivel 2 — Necesarias antes de implementar F4 / F5** *(Directorio y Biblioteca)* | **`ADR-04`** (Geografía y compuerta IGN), **`ADR-05`** (Búsqueda textual), **`ADR-10`** (Cartografía cliente + `PMTiles`) | Definen las reglas espaciales, índices `FTS`/`pg_trgm` y cliente de mapa. *(Pueden aprobarse hoy junto al Nivel 1 o inmediatamente antes de abrir F4/F5 sin bloquear F3.)* |
| **Nivel 3 — Paquete acoplado de experiencia y despliegue** *(Aprobado en Paquete 1 el `2026-12-06`)* | **`ADR-07`** (Frontend `Vue 3 + TS + Vite + Tailwind v4` + color principal `#4DC6E2`), **`ADR-08`** (Hosting `Topología A` US\$0 sin tarjeta) | Aprobadas en conjunto con `ADR-10` (`MapLibre GL JS + PMTiles` `<25 MiB` + vista Lista) respetando límites de `Cloudflare Pages`/`Workers` y `Render Free`. |
| **Pospuesta fuera del MVP** | `DEC-06` (OCR masivo) y orientación rabia/mordeduras | Ya pospuestas por decisión expresa del propietario. |

---

## 2. Paquetes tecnológicos coherentes recomendados (Frontend + Cartografía + Hosting)

Para evitar incompatibilidades reales (límite `25 MiB` por archivo en `Cloudflare Pages` y `10 ms` CPU en `Cloudflare Workers`), el propietario debe elegir **un paquete completo** para el Grupo C (`ADR-07` + `ADR-08`) + `ADR-10`:

### Paquete 1 — Arranque y piloto estrictamente US\$0 sin tarjeta *(APROBADO por el propietario el `2026-12-06`)*

- **Núcleo compartido:** `Django + DRF` (`ADR-02`) + `PostgreSQL/PostGIS` (`ADR-03`) + `PostgreSQL FTS/unaccent/pg_trgm` (`ADR-05`) + `17` entidades (`ADR-06`) + `HTTPX/BS4/Pydantic/pandas/pytest` + `GitHub Actions`/`Cron` (`ADR-09`) + `7` estados geográficos (`ADR-04`, IGN diferido) + ciclo 9 etapas + Opción 1 `SUSTITUIDO` (`ADR-11`).
- **Frontend (`ADR-07`):** **`Vue 3 + TypeScript + Vite + Tailwind CSS v4`** + Sistema de Diseño SANVIA (**color principal aprobado `#4DC6E2`** con tinta oscura `#121212` `9.36:1` y derivado accesible `#0E6B82` `6.10:1` para enlaces/foco, `WCAG 2.2 AA`).
- **Cartografía (`ADR-10`):** **`MapLibre GL JS + PMTiles`** en isla cliente con degradación automática a vista Lista (extracto compacto `<25 MiB` durante piloto sin tarjeta).
- **Alojamiento (`ADR-08`):** **`Topología A` (`Cat. 3`, US\$0 sin tarjeta)** — `Cloudflare Pages/Workers` (mismo dominio) + `Render Free Web` + `Neon Free PostGIS` + `GitHub Actions`.
- **Consecuencias reales (sin costes ocultos):**
  - Coste real **US\$0 sin tarjeta** y sin cobros automáticos por exceso.
  - Arranque en frío de `~50–60 s` en `Render Free` tras 15 min de inactividad (aceptable en piloto, no en tráfico alto).
  - Mapa inicial con detalle acotado (`<25 MiB`) y menor SEO nativo en fichas dinámicas si se usa SPA pura.
  - **Ruta limpia de evolución:** al compartir componentes `Vue 3 + TS + Tailwind v4` y `pg_dump` estándar, se puede migrar a Paquete 2 sin reescribir la aplicación.

### Paquete 2 — Producción ciudadana estable *(Recomendado al pasar de piloto a uso público continuo)*

- **Núcleo compartido:** idéntico al Paquete 1 (`ADR-02`, `03`, `04`, `05`, `06`, `09`, `11`).
- **Frontend (`ADR-07`):** **`Nuxt 4 + Vue 3 + TypeScript + Tailwind CSS v4`** en modo **híbrido SSR/cliente** (SEO completo para las `27,101` fichas IPRESS y biblioteca normativa).
- **Cartografía (`ADR-10`):** **`MapLibre GL JS + peru.pmtiles` completo (`80–250 MiB`)** servido con `HTTP 206 Range`.
- **Alojamiento (`ADR-08`):** **`Topología B`** — VPS Linux único (`Nginx`/`Caddy` bajo mismo dominio): `Oracle Cloud Always Free` (`Cat. 4`, **exige tarjeta + verificación telefónica** y conlleva riesgo de reclamación por inactividad) o micro-VPS Linux (~US\$4–6/mes). *(Alternativa intermedia: `Topología A` + `Cloudflare R2` `Cat. 4` con tarjeta solo para `peru.pmtiles`.)*
- **Consecuencias reales:** elimina *cold starts* de 60 s, habilita SSR completo y `peru.pmtiles` detallado, pero **exige tarjeta (`Cat. 4`) o presupuesto mensual futuro** (por lo que **no** se impone como requisito para iniciar F3).

### Variante compatible con ambos paquetes (compatibilidad extrema sin WebGL)

- Sustituir únicamente `MapLibre GL JS` por **`Leaflet + protomaps-leaflet`** en `ADR-10`: utiliza exactamente el mismo archivo `peru.pmtiles`, reduce el bundle JS (~60–80 KB vs. ~220 KB) y funciona en teléfonos muy antiguos sin WebGL.

---

## 3. Matriz consolidada de decisiones (`ADR-02` a `ADR-11`)

*(Licencias y versiones reconfirmadas en fuentes primarias el `2026-12-06`. **`ADR-02`–`ADR-11` formalmente APROBADOS por el propietario el `2026-12-06`**; `0` dependencias instaladas y `0` código implementado todavía.)*

| ID / DEC | Problema que resuelve | Alternativa aprobada (`2026-12-06`) | Alternativas no seleccionadas | Evidencia principal | Licencias | Coste | Riesgos | Dependencias | Impacto si se pospone | Compuerta | Recomendación del agente | Estado formal (`2026-12-06`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **[ADR-02](./ADR-02-backend-framework.md)** (`DEC-01`) | Framework backend, API REST y backoffice de curaduría | Monolito modular **`Django 6.1.4 + DRF 3.18.3`** (`/api/v1/*` + `/admin/*` aislado) | `FastAPI + SQLAlchemy + Alembic`, `Directus` (no-OSI), `CKAN` (`AGPL-3.0`) | `F1-03`, `F1-05`, PyPI `2026-12-06`, comparativa 14 criterios | `BSD-3-Clause` (compat. `Apache-2.0`) | US\$0 lic. (~100–200 MB RAM) | `GDAL`/`GeoDjango` en Windows | `ADR-03`, `06`, `07`, `08`, `09` | Bloqueaba F3 | **Núcleo F3** | Aprobar `Django + DRF` | **`APROBADO`** (`2026-12-06`) |
| **[ADR-03](./ADR-03-database-engine.md)** (`DEC-03`) | Persistencia relacional, `JSONB` y operaciones espaciales | **`PostgreSQL + PostGIS`** (`psycopg 3.3.9`) + `SQLite` solo tests no espaciales en Windows | `PostgreSQL` sin `PostGIS`; `SQLite + SpatiaLite` en producción | `F1-03`, `F1-04`, PyPI `2026-12-06`, soporte en `Neon Free` | `PostgreSQL` + `GPL-2.0` servidor + `LGPL-3.0` driver | US\$0 lic.; <500 MB (`Neon Free` `1 GB`) | Paridad `SQLite` vs. `PostGIS`; límite `100 CU-h` | `ADR-04`, `05`, `06`, `08` | Bloqueaba F3 | **Núcleo F3** | Aprobar `PostgreSQL + PostGIS` | **`APROBADO`** (`2026-12-06`) |
| **[ADR-04](./ADR-04-geospatial-and-territorial-limits.md)** (`DEC-07`) | Anomalías espaciales RENIPRESS y límites territoriales | **`7` estados de confianza**, `is_mappable`, anti-clúster, `QGIS` offline; **IGN diferido** | Geocodificación masiva `Nominatim`/`Photon`; omitir capa espacial | `INV-03` (`25.71%` sin coord., `483` clústeres, `20` `>500 km`) | `ODC-By` (RENIPRESS/IGN); `QGIS` `GPL-2.0` offline | US\$0 (esfuerzo en `193` IPRESS públicas) | `25.71%` sin pin inicial; cobertura `2026` IGN sin validar | `ADR-03`, `06`, `10`, compuerta IGN | Bloqueaba F4 | **Pre-F4** | Aprobar reglas `DEC-07` | **`APROBADO`** (`2026-12-06`; IGN **diferido**) |
| **[ADR-05](./ADR-05-search-strategy.md)** (`DEC-09`) | Búsqueda textual en español tolerante a tildes/typos | **`PostgreSQL FTS` (`spanish` + `unaccent`) + `pg_trgm`** (`GIN`/`B-tree`) | `Meilisearch` (contingencia), `OpenSearch`, `Elasticsearch` (`AGPL`/`SSPL`) | `F1-03` (`SQLite FTS5` `0.27 ms`), <50k registros MVP | `PostgreSQL License` | US\$0 y **0 MB RAM extra** | Menos sinónimos automáticos que `Meilisearch` | `ADR-03`, `06` | Bloqueaba F4/F5 | **Pre-F4/F5** | Aprobar `PostgreSQL FTS + pg_trgm` | **`APROBADO`** (`2026-12-06`) |
| **[ADR-06](./ADR-06-data-model-and-traceability.md)** (`DEC-10`) | Separación crudo/validado y linaje auditable | **`17` entidades en 3 capas** + 4 dimensiones de estado + `AuditEvent` *append-only* | Modelo plano con *upsert* destructivo; Event Sourcing puro | `F1-01` (`317` cambios/mes), `F1-04`, [data-model.md](../architecture/data-model.md) | Código `Apache-2.0`; aux. `BSD-3`/`MIT` | US\$0 | Mayor disciplina de migraciones y JOINs | `ADR-02`, `03`, `04`, `11` | Bloqueaba F3 | **Núcleo F3** | Aprobar modelo de 17 entidades | **`APROBADO`** (`2026-12-06`) |
| **[ADR-07](./ADR-07-frontend-architecture.md)** (`DEC-02`) | Frontend ciudadano desacoplado, estilos y paleta | **Paquete 1: `Vue 3 + TS + Vite + Tailwind v4`** + color principal **`#4DC6E2`** | `Nuxt 4` SSR (ruta futura Paquete 2); `Django Templates + HTMX`; `React 19`; `#0F5C6E` | npm `2026-12-06`, `docs/design-system/` (WCAG 2.2 AA verificado) | `MIT` / `Apache-2.0` | US\$0 (`0 MB` srv estático) | Menor SEO inicial en SPA pura | `ADR-02`, **`ADR-08`**, `ADR-10` | Bloqueaba F6 | **Paquete 1** | Aprobar Paquete 1 | **`APROBADO`** (`2026-12-06` — Paquete 1 + `#4DC6E2`) |
| **[ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md)** (`DEC-04`) | Despliegue real con presupuesto inicial US\$0 | **Paquete 1 / `Topología A`**: `CF Pages/Workers` + `Render Free Web` + `Neon Free PostGIS` + `GH Actions` | `Topología B` (ruta futura); `Render Free Postgres` (30d); `PythonAnywhere`; `Koyeb` | Planes verificados `2026-12-05`, [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md) | Servicios externos (app portable `Apache-2.0`) | US\$0 sin tarjeta | *Cold starts* ~`50–60 s`, tope `25 MiB` Pages, `10 ms` CPU Workers, `1 GB`/`100 CU-h` Neon | `ADR-02`, `03`, **`ADR-07`**, `09`, **`ADR-10`** | Bloqueaba F9 | **Paquete 1** | Aprobar `Topología A` piloto | **`APROBADO`** (`2026-12-06` — sin desplegar todavía) |
| **[ADR-09](./ADR-09-data-acquisition-and-update-strategy.md)** (`DEC-05` / `DEC-14`) | Conectores de fuentes y estrategia de actualización | **`HTTPX + BS4 + Pydantic + pandas + pytest`** (`SourceConnector`) + **`Cron`/`Task Scheduler`/`GH Actions`** + `SHA-256` | `Scrapy`, `Playwright`, `Celery`, `RQ`, `APScheduler` | PyPI `2026-12-06`, PNDA `ODC-By`, `gob.pe/robots.txt` | `BSD-3` / `MIT` | US\$0 (sin Redis ni workers 24/7) | Cambios de esquema/HTML en RENIPRESS o `Gob.pe` | `ADR-06`, `08`, `11` | Bloqueaba F3 | **Núcleo F3** | Aprobar stack ligero `SourceConnector` | **`APROBADO`** (`2026-12-06`) |
| **[ADR-10](./ADR-10-cartography-and-map-rendering.md)** (`DEC-08`) | Renderizado de mapa sin `tile.openstreetmap.org` ni APIs pagas | **`MapLibre GL JS 6.21.0 + PMTiles 4.5.0`** compacto (`<25 MiB`) + **vista Lista obligatoria** | `Leaflet + protomaps-leaflet` (contingencia); `tile.openstreetmap.org` (prohibido) | npm `2026-12-06`, políticas OSM HTTP 200 | `BSD-3` + datos OSM `ODbL` | US\$0 lic.; `PMTiles` `<25 MiB` en Pages | Equipos sin WebGL; detalle limitado por `25 MiB` | `ADR-04`, `07`, **`ADR-08`** | Bloqueaba F4/F6 | **Pre-F4/F6** | Aprobar `MapLibre GL JS + PMTiles` | **`APROBADO`** (`2026-12-06`) |
| **[ADR-11](./ADR-11-publication-retention-and-traceability.md)** (`DEC-12` / `DEC-13`) | Ciclo editorial, conservación legal y retirada | **Ciclo 9 etapas**, 4 dimensiones, `AuditEvent` *append-only*, metadatos+enlaces, retirada `<15 min` + **Opción 1 `SUSTITUIDO`** | Auto-publicación; redistribución PDFs (`D.L. 822`); Opciones 2 y 3 `SUSTITUIDO` | `F1-01`, `F1-02`, PyPI `2026-12-06`, [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md) | Código `Apache-2.0`; aux. `BSD-3`/`MIT` | US\$0 lic. (tiempo editorial humano) | Cuello de botella editorial humano | `ADR-02`, `06`, `09` | Bloqueaba F3 | **Núcleo F3** | Aprobar `ADR-11` + Opción 1 | **`APROBADO`** (`2026-12-06` — con Opción 1) |

---

## 4. Decisión funcional formalizada: visibilidad de documentos `SUSTITUIDO` (`ADR-11`)

Estado actual: **`Opción 1 APROBADA por el propietario el 2026-12-06`** en [ADR-11](./ADR-11-publication-retention-and-traceability.md).

| Opción | Comportamiento en `/api/v1/documents` | Ventajas / Riesgos | Estado |
| :--- | :--- | :--- | :---: |
| **Opción 1 — Ocultos por defecto + acceso histórico explícito** | El listado por defecto devuelve **solo `PUBLICADO`**. Los registros `SUSTITUIDO` se consultan únicamente con filtro explícito `include_superseded=true` o por enlace desde `NormativeRelationship` de la norma vigente, con advertencia prominente **`DOCUMENTO SUSTITUIDO — NO VIGENTE`**, enlace directo a la sucesora y `noindex`, conservando versiones, relaciones y auditoría. | Máxima seguridad sanitaria en búsquedas ordinarias **y** trazabilidad histórica transparente sin enlaces rotos (`404`). | **`APROBADA`** (`2026-12-06`) |
| **Opción 2 — Ocultos permanentemente en API pública** | Solo `PUBLICADO` es accesible; cualquier `SUSTITUIDO` devuelve `404` al ciudadano. | Rompe enlaces históricos citados e impide verificar derogaciones. | No seleccionada |
| **Opción 3 — Visibles por defecto en búsquedas** | Aparecen mezclados con normas vigentes. | Alto riesgo de confusión ciudadana. | Descartada |

---

## 5. Registro de resoluciones del propietario (`2026-12-06`) y pendientes vigentes

1. **Aprobado (`2026-12-06`):** Núcleo F3 (`ADR-02`, `03`, `06`, `09`, `11`), Opción 1 para `SUSTITUIDO`, geografía/búsqueda (`ADR-04`, `05`), cartografía `MapLibre GL JS + PMTiles` compacto + Lista (`ADR-10`), Paquete 1 Frontend/Hosting (`ADR-07`, `08`), color principal `#4DC6E2`, cierre formal de F2 e inicio autorizado de F3.
2. **Pendiente / Diferido (sigue bloqueado hasta acción independiente):**
   - **GitHub manual (PENDIENTE):** protección de rama `main`, *Secret Scanning* y *Push Protection* a cargo del propietario.
   - **IGN `DISTRITOS_LIMITES.zip` (DIFERIDO):** descarga e inspección bloqueadas/diferidas; no descargar ni incorporar.
   - **Alcance post-MVP (POSPUESTO):** `DEC-06` (OCR masivo) y orientación sobre mordeduras/rabia.
   - **No autorizado por el inicio de F3:** desplegar servicios en nube, crear cuentas externas, asumir costes o descargar datos no autorizados.
