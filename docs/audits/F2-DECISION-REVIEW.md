# Auditoría Técnica y Estratégica de Decisiones F2 — SANVIA (`F2-DECISION-GATE`)

- **Identificador de trabajo:** `F2-DECISION-GATE`
- **Fase:** F2 — Arquitectura y diseño funcional (**Cerrada formalmente el `2026-12-06`** tras resolución expresa del propietario) | **F3:** **Iniciada / Autorizada (`2026-12-06`, sin código, dependencias ni despliegue todavía)**
- **Fecha de verificación:** `2026-12-06`
- **Línea base remota previa al cierre:** `main` = `origin/main` = `f503276af9af6de88bc7370d61dbeac57cd16bca` (`41` archivos respaldados; GitHub detecta `license: Apache-2.0`; `protected: False`)
- **Nota de resolución (`2026-12-06`):** Tras esta auditoría técnica, el propietario aprobó expresamente **`ADR-02`–`ADR-11`** (núcleo F3, **Opción 1** para `SUSTITUIDO`, `ADR-04`/`05`, `MapLibre GL JS + PMTiles` compacto + vista Lista, **Paquete 1** `Vue 3 + TS + Vite + Tailwind CSS v4` + `Topología A` y color principal **`#4DC6E2`**), difirió la descarga de `DISTRITOS_LIMITES.zip` (IGN), confirmó pendientes los controles manuales de GitHub y autorizó el cierre formal de F2 y el inicio de F3. **Sin código funcional, dependencias instaladas ni servicios desplegados todavía.**
- **Documento complementario de resolución:** [docs/decisions/owner-decision-brief.md](../decisions/owner-decision-brief.md)

---

## 1. Estado real verificado del repositorio

Comprobado directamente el `2026-12-06` antes de emitir cambios locales:

- **Git y remoto:** `HEAD` local, `origin/main` local y `refs/heads/main` en vivo en `Blueisazul/salud-publica-platform` coinciden en `f503276af9af6de88bc7370d61dbeac57cd16bca` (`0` commits divergentes).
- **Licencia (`DEC-11` / [ADR-01](../decisions/ADR-01-software-license.md)):** **`Aprobado`** (`Apache-2.0`), formalizada en [LICENSE](../../LICENSE) y ya detectada por GitHub (`spdx_id: Apache-2.0`).
- **ADRs técnicos (`ADR-02`–`ADR-11`):** los `10` permanecen en estado **`Propuesto`**. `DEC-06` (OCR masivo) permanece **pospuesta**.
- **Implementación:** `0` archivos de código funcional, `0` manifiestos de dependencias instalados, `0` migraciones y `0` servicios desplegados.
- **Exclusión de muestra externa:** `docs/research/source-samples/renipress-dcat-metadata.xml` sigue ignorado en [.gitignore](../../.gitignore#L65), ausente del árbol público `origin/main` y preservado localmente.
- **Brechas de continuidad detectadas tras `f503276` (corregidas en este bloque):** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [SECURITY.md](../../SECURITY.md), [README.md](../../README.md), [ARCHITECTURE.md](../../ARCHITECTURE.md) y [docs/decisions/decision-register.md](../decisions/decision-register.md) conservaban menciones heredadas del estado anterior al respaldo (`280b276` / *"respaldo remoto pendiente"*). Se actualizan para reflejar `f503276` sin alterar historia ni resultados históricos.

---

## 2. Evaluación integral por grupos de ADR

### 2.1 Grupo A — Arquitectura y persistencia (`ADR-02`, `ADR-03`, `ADR-05`, `ADR-06`)

- **Evaluación `Django + DRF + GeoDjango` vs. `FastAPI + SQLAlchemy + Alembic` (`ADR-02`):**
  - Para un desarrollador individual con presupuesto **US\$0** y un dominio que exige **revisión humana obligatoria** (`ValidationIssue`, `Review`, vigencia normativa, curaduría de `193` IPRESS públicas sin coordenadas, RBAC de 3 roles y auditoría `AuditEvent`), **`Django + DRF` como monolito modular aporta una ventaja operativa real y verificable**: entrega de fábrica `Django Admin`, autenticación, sesiones seguras, CSRF, ORM, migraciones, permisos por modelo e integración nativa con `PostgreSQL FTS` y `GeoDjango`.
  - `FastAPI + SQLAlchemy + Alembic` ofrece excelente validación `Pydantic` y ligero ahorro de RAM (~60–120 MB vs. ~100–200 MB), pero traslada al desarrollador el coste de construir y mantener un backoffice administrativo completo, CSRF/sesiones y RBAC desde cero.
  - **Riesgo técnico a controlar en Windows:** `GeoDjango` depende de librerías nativas `GDAL`/`GEOS` en Windows. Mitigación viable: usar `SQLite` en pruebas unitarias de dominio/ingesta no espaciales en local, y ejecutar la suite espacial contra `PostgreSQL + PostGIS` en Linux/CI (o instalación controlada de OSGeo4W/PostgreSQL Windows) antes de F4.
- **Evaluación de persistencia y búsqueda (`ADR-03` + `ADR-05`):**
  - Unificar persistencia relacional, `JSONB`, validación espacial (`PostGIS`: `ST_Contains`, `bbox`, índices `GiST`) y búsqueda textual en español (`PostgreSQL FTS` `spanish` + `unaccent` + `pg_trgm`) en **un único motor `PostgreSQL`** elimina servicios redundantes (`Elasticsearch`, `OpenSearch`, `Meilisearch`, `Redis`), garantiza consistencia transaccional inmediata cuando un revisor deroga una norma o desactiva una IPRESS y mantiene la base de datos holgadamente por debajo de `500 MB` en el MVP.
- **Modelo de datos y trazabilidad (`ADR-06`):**
  - Las `17` entidades de [data-model.md](../architecture/data-model.md) en 3 capas (crudo → normalizado/revisión → publicado) están proporcionadas al problema real (`317` cambios/mes en RENIPRESS, `483` clústeres, ausencia de vigencia en `Gob.pe`) y ya reconciliadas con las 4 dimensiones de estado documental de `ADR-11`.
- **Veredicto del Grupo A:** **Coherente, maduro y sin conflictos internos.** Es el núcleo que conviene aprobar primero para desbloquear F3.

### 2.2 Grupo B — Geografía y cartografía (`ADR-04`, `ADR-10`)

- **Calidad empírica RENIPRESS (`INV-03` / `ADR-04`):** `6,967` IPRESS activas (`25.71%`) carecen de coordenadas, `2,123` se concentran en `483` clústeres duplicados (`104` multi-UBIGEO, hasta `126` en un solo punto), `20` caen a `>500 km` de su departamento declarado y el diccionario PDF oficial invierte `NORTE`/`ESTE`. Las reglas de `ADR-04` (`7` estados de confianza, `is_mappable`, prohibición de centroides y de publicar pines dudosos, revisión prioritaria de `193` IPRESS públicas con `QGIS` offline) son **irrenunciables** para no inducir errores sanitarios.
- **Separación librería cliente vs. provisión de teselas (`ADR-10`):**
  - Elegir `MapLibre GL JS` (`6.21.0`, `BSD-3-Clause`, WebGL vectorial) o `Leaflet` (`1.9.4`, `BSD-2-Clause`) + `protomaps-leaflet` (`5.1.0`, `BSD-3-Clause`, Canvas 2D sin WebGL) **no resuelve por sí solo de dónde salen ni quién aloja las teselas**.
  - Las políticas oficiales de OpenStreetMap (`OSM Tile Usage Policy` y `Nominatim Usage Policy`, verificadas HTTP 200 el `2026-12-05`) **prohíben** usar `tile.openstreetmap.org` como infraestructura de producción o `Nominatim` para geocodificación masiva.
  - Servir un archivo estático propio `peru.pmtiles` (`PMTiles 4.5.0`, `BSD-3-Clause`, datos OSM bajo `ODbL 1.0` con atribución visible `© OpenStreetMap contributors`, mantenido en tabla separada de RENIPRESS `ODC-By`) evita dependencias externas, protege la privacidad ciudadana y cuesta US\$0 en licencias, **pero su tamaño real (`80–250 MiB` para Perú completo) choca con el límite de `25 MiB` por archivo de Cloudflare Pages (`ADR-08` `Topología A`)**.
- **Compuerta IGN (`DISTRITOS_LIMITES.zip`):** **No descargado ni inspeccionado** (respetando restricción expresa). Esta compuerta es bloqueante antes de activar validación punto-en-polígono `ST_Contains` en **F4**, pero **no impide iniciar F3** gracias al respaldo determinista en dos niveles (catálogo `UBIGEO` + *bounding box* departamental, manteniendo registros en `DECLARADA_EN_PERU` sin ascenderlos a `COINCIDENTE_CON_DISTRITO`).
- **Veredicto del Grupo B:** `ADR-04` es sólido e independiente; `ADR-10` es técnicamente sólido y **fácilmente intercambiable entre `MapLibre` y `Leaflet`** (ambos consumen el mismo `peru.pmtiles`), pero su despliegue de archivo completo está acoplado a `ADR-08`.

### 2.3 Grupo C — Frontend y alojamiento como paquete acoplado (`ADR-07`, `ADR-08`)

Este es el **único acoplamiento con tensión real** en toda la arquitectura F2. Evaluar `ADR-07` y `ADR-08` por separado conduciría a una arquitectura inviable en US\$0:

| Restricción real verificada (`2026-12-05`) | `Topología A` (`Cat. 3` — US\$0 estrictamente sin tarjeta: `CF Pages/Workers` + `Render Free` + `Neon Free` + `GH Actions`) | `Topología B` (`Cat. 4` tarjeta en `Oracle Always Free` / `CF R2`, o micro-VPS ~US\$4–6/mes) | `Topología C` (dominios separados: `sanvia.org` + `api.sanvia.org`) |
| :--- | :--- | :--- | :--- |
| **Memoria y CPU** | `Render Free`: `512 MB` RAM, ~`0.1` CPU; `CF Workers`: **`10 ms` CPU/req** | VPS `1–24 GB` RAM, `1–4` vCPU/OCPU dedicadas | Igual al PaaS base, sin mejora de recursos |
| ***Cold starts* y suspensión** | `Render Free` duerme tras `15 min` (**~`50–60 s` de espera**); `Neon Free` escala a cero tras `5 min` (despierta en ms) | **Sin *cold starts* HTTP** *(nota: OCI Free tiene riesgo documentado de reclamación si queda ociosa)* | Igual a `Topología A` si usa PaaS Free |
| **Límite de tamaño de archivo (`PMTiles`)** | `Cloudflare Pages` limita a **`25 MiB`/archivo** → **bloquea `peru.pmtiles` completo (`80–250 MiB`)**; exige extracto `<25 MiB` (zoom bajo) o vista Lista prioritaria | **Sin límite `25 MiB`:** `Nginx`/`Caddy` o `CF R2` (`10 GB`) sirven `peru.pmtiles` completo con **`HTTP 206 Range`** | No resuelve el límite de Pages sin `R2`/VPS |
| **Compatibilidad con `Nuxt 4 SSR`** | **Inestable/restringida:** SSR dinámico bajo `10 ms` CPU en Workers o añadir un segundo Render Free (doble *cold start* de 60 s). **Favorece `Vue 3 + Vite` estático o `Nuxt` prerenderizado estático** | **Plena compatibilidad** con `Nuxt 4 Nitro` híbrido SSR/cliente (mejor SEO para `27,101` fichas) | Añade doble TLS, CORS en producción y fricción `CSRF`/cookies |
| **Persistencia, transferencia y backups** | `Neon Free`: `1 GB`/proyecto, `100 CU-h/mes`, `5 GB` egress/mes, `PostGIS` sí, sin cobros por exceso (`pg_dump` vía `GH Actions`); **`Render Free Postgres` descartado (`Cat. 5`: borra a los 30 días)** | Disco local persistente + `pg_dump` cifrado en `Cron` (en `R2` `Cat. 4` existe riesgo de cobro si se excede cuota) | Igual al proveedor elegido |
| **Tarjeta / coste real** | **US\$0 sin tarjeta** | **Exige tarjeta** (`Cat. 4`) o micro-presupuesto (~US\$4–6/mes) | Según proveedores elegidos |

- **Conclusión crítica del Grupo C:**
  1. **No se debe convertir una alternativa con tarjeta o de pago en requisito implícito para arrancar SANVIA.**
  2. Bajo presupuesto **US\$0 estrictamente sin tarjeta**, la única combinación honesta y libre de fallos ocultos para el piloto inicial es **`Topología A` + Frontend estático (`Vue 3 + TypeScript + Vite + Tailwind CSS v4`, o `Nuxt 4` compilado en modo estático/prerenderizado sin proceso Node en producción) + extracto `PMTiles` `<25 MiB` con vista Lista como canal primario**.
  3. Si más adelante el propietario desea SSR completo para las `27,101` fichas (`Nuxt 4 Nitro`), eliminación de *cold starts* de 60 s y `peru.pmtiles` detallado (`80–250 MiB`), la migración limpia hacia **`Topología B`** queda preparada sin reescribir lógica de negocio (porque `Vue 3 + TS + Tailwind v4` comparte el 100 % de componentes con `Nuxt 4` y el backend usa variables estándar + `pg_dump`).

### 2.4 Grupo D — Adquisición y publicación (`ADR-09`, `ADR-11`)

- **Adquisición (`ADR-09`):** `HTTPX + BeautifulSoup4 + Pydantic + pandas + pytest` bajo interfaz `SourceConnector` hacia staging, orquestado con `Cron` / `Task Scheduler` / `GitHub Actions`, es estrictamente proporcional a las 2 fuentes autorizadas del MVP (`SRC-01` RENIPRESS `ODC-By` y `SRC-04` Gob.pe metadatos+enlaces respetando `robots.txt` con `>=5 s`). Descartar `Scrapy`, `Playwright`, `Celery`, `RQ` y `APScheduler` (incompatible con sleep de `Render Free`) evita costes de RAM/Redis innecesarios.
- **Publicación y conservación (`ADR-11`):** El ciclo de 9 etapas con **4 dimensiones separadas** (`processing_status`, `review_status`, `validity_status`, `publication_status`), `AuditEvent` *append-only*, `SHA-256`, metadatos+enlaces sin redistribuir PDFs (`D.L. N.° 822`) y retirada en `<15 min` protege contra los dos riesgos editoriales más graves verificados en F1 (normas derogadas que siguen respondiendo HTTP `200` y sobrescritura silenciosa de coordenadas curadas).
- **Veredicto del Grupo D:** Sólido, compatible con `Apache-2.0` y **bloqueante para F3** (define cómo ingieren datos los conectores y qué garantías de trazabilidad deben cumplir).

---

## 3. Verificación OSS-first actualizada (`2026-12-06`, fuentes primarias)

Verificación en vivo ejecutada el `2026-12-06` contra PyPI (`pypi.org/pypi/*/json`) y npm (`registry.npmjs.org/*`), sin instalar ningún paquete ni atribuir integración funcional (`0` aprobadas, `0` instaladas):

| Tecnología recomendada | Repositorio oficial | Versión / Release (`2026-12-06`) | Licencia y compat. `Apache-2.0` | Dependencias relevantes | Madurez / Docs | Win / Linux | Coste operativo | Alternativa OSS comparada | Por qué se recomienda |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **Django + DRF** | `github.com/django/django`, `github.com/encode/django-rest-framework` | `6.1.4` (`2026-12-02`) / `3.18.3` (`2026-10-06`) | `BSD-3-Clause` (**Sí**) | `asgiref`, `sqlparse`, `psycopg` (`LGPL-3.0`) | Muy alta | Sí *(nota GDAL)* | US\$0 (~100–200 MB RAM) | `FastAPI` `0.165.2` (`2026-12-05`, `MIT`) + `SQLAlchemy` | Backoffice Admin, RBAC, CSRF y `GeoDjango` listos para 1 desarrollador. |
| **PostgreSQL + PostGIS** | `postgresql.org`, `postgis.net` | Servidor estable + `psycopg 3.3.9` (`2026-11-12`) | `PostgreSQL` + `GPL-2.0` servidor separado (**Sí**) | `GEOS`/`GDAL`/`PROJ` en servidor | Muy alta | Sí (prod Linux) | US\$0 (`Neon Free` `1 GB`) | `SQLite` (solo tests locales) | Unifica ACID, `JSONB`, `FTS`/`pg_trgm` y `ST_Contains` en 1 servicio. |
| **Vue 3 + Vite + TS** *(o **Nuxt 4**)* | `github.com/vuejs/core`, `vitejs/vite`, `nuxt/nuxt`, `microsoft/TypeScript` | `Vue 3.5.47` (`12-03`), `Vite 8.4.1` (`12-02`), `Nuxt 4.7.1` (`11-30`), `TS 7.0.2` (`07-08`) | `MIT` / `Apache-2.0` (**Sí**) | Node.js LTS en build (y runtime si SSR) | Muy alta | Sí | US\$0 estático (`0 MB` srv); SSR pide Node/VPS | `React 19 + TS` (`MIT`) | Mismo ecosistema de componentes: arranca estático en US\$0 (`Topología A`) y escala a `Nuxt 4 SSR` en `Topología B`. |
| **Tailwind CSS v4** | `github.com/tailwindlabs/tailwindcss` | `4.3.5` + `@tailwindcss/vite 4.3.5` (`2026-11-06`) | `MIT` (**Sí**) | Motor Oxide nativo en build | Muy alta | Sí | US\$0 (<15 KB CSS gzip) | CSS puro / UnoCSS | *CSS-first* (`@theme`) alineado con directriz del propietario y `docs/design-system/`. |
| **HTTPX + BS4 + Pydantic + pandas + pytest** | `encode/httpx`, `crummy.com/bs4`, `pydantic/pydantic`, `pandas-dev/pandas`, `pytest-dev/pytest` | `0.29.0` (`11-26`), `4.15.0` (`06-07`), `2.14.4` (`11-19`), `3.1.2` (`11-30`), `9.2.0` (`10-27`) | `BSD-3` / `MIT` (**Sí**) | `anyio`, `httpcore`, `numpy`, `pydantic-core` | Muy alta | Sí | US\$0 (batch por segundos) | `Requests`, `Scrapy`, `Playwright` | Suficiente para 2 fuentes, sin navegadores pesados ni broker `Redis`. |
| **django-simple-history + django-fsm-2** | `django-commons/django-simple-history`, `django-commons/django-fsm-2` | `3.13.0` (`2026-07-22`), `4.3.0` (`2026-10-28`) | `BSD-3` / `MIT` (**Sí**) | `Django` | Alta | Sí | US\$0 | `django-reversion` (`6.5.2`), lógica propia | Refuerzan `AuditEvent` y validación de transiciones de estado en `ADR-11`. |
| **MapLibre GL JS + PMTiles** *(alt. Leaflet)* | `maplibre/maplibre-gl-js`, `protomaps/PMTiles`, `protomaps/basemaps`, `Leaflet/Leaflet`, `protomaps/protomaps-leaflet` | `6.21.0` (`12-04`), `4.5.0` (`08-10`), `5.7.2` (`03-10`), `1.9.4` (`2023-05-18`), `5.1.0` (`2025-06-18`) | `BSD-3` / `BSD-2` (**Sí**) + datos OSM `ODbL` | WebGL en MapLibre; Canvas 2D en Leaflet | Muy alta | Sí (cliente web) | US\$0 lic.; `PMTiles` completo >`25 MiB` exige `R2`/VPS | `Leaflet + protomaps-leaflet` | Vectorial fluido sin `tile.openstreetmap.org`; mismo `peru.pmtiles` sirve a ambas librerías. |

---

## 4. Análisis de la decisión funcional pendiente: visibilidad de documentos `SUSTITUIDO` (`ADR-11`)

Con las cuatro dimensiones ya unificadas en [data-model.md](../architecture/data-model.md), [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md), [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md) y [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md) (`processing_status`, `review_status`, `validity_status`, `publication_status`), el dilema funcional es cómo exponer registros con `publication_status = 'SUSTITUIDO'` en `GET /api/v1/documents`:

- **Riesgo de mostrar `SUSTITUIDO` en la búsqueda por defecto:** Un ciudadano o buscador web podría abrir una norma técnica sanitaria reemplazada y aplicarla por error como vigente.
- **Riesgo de ocultar `SUSTITUIDO` totalmente incluso en consulta histórica:** Se pierde transparencia y capacidad de verificar por qué una norma antigua (p. ej. una resolución previa citada en un trámite) fue modificada o derogada, y se rompen enlaces citados previamente (`404` abrupto).
- **Resolución aprobada (`2026-12-06` — Opción 1 en `ADR-11`):**
  1. **Ocultos por defecto en `GET /api/v1/documents`:** sin parámetros adicionales, el catálogo devuelve **exclusivamente** `publication_status = 'PUBLICADO'` y `review_status = 'APROBADO_PUBLICACION'`.
  2. **Accesibles únicamente como consulta histórica explícita:** (a) mediante parámetro opt-in explícito (`include_superseded=true`, desactivado por defecto en la UI), y (b) al abrir su ficha directa `GET /api/v1/documents/{id}` o seguir un enlace desde el bloque `NormativeRelationship` de la norma vigente que la sustituyó.
  3. **Salvaguardas visuales y semánticas obligatorias cuando se consulte un registro `SUSTITUIDO`:**
     - Banner superior permanente de alta prominencia (`status-error` + icono + texto exacto: **`DOCUMENTO SUSTITUIDO — NO VIGENTE`**).
     - Enlace primario directo hacia la norma vigente sucesora (`replaced_by_document_id` / `NormativeRelationship`).
     - Etiqueta `noindex` para que buscadores no lo posicionen por encima de la norma vigente, conservando intactas `DocumentVersion`, `DocumentSource`, `NormativeRelationship` y `AuditEvent`.

---

## 5. Revisión de seguridad, privacidad y gobernanza

| Control / Dimensión | Estado real verificado (`2026-12-06`) | Brecha / Acción requerida |
| :--- | :--- | :--- |
| **Protección de rama `main` en GitHub** | `protected: False` (API pública GitHub) | **Acción manual del propietario** en `Settings → Rules → Rulesets` (*Block force pushes*, *Restrict deletions*). |
| ***Secret Scanning* y *Push Protection*** | No verificables sin sesión administrativa (`security_and_analysis: None` en API pública) | **Acción manual del propietario** en `Settings → Code security and analysis`. |
| **Licencia detectada en GitHub** | **`Apache-2.0`** detectada automáticamente tras `f503276` | Cumplido (`DEC-11` / `ADR-01` aprobados). |
| **Privacidad (`Ley N.° 29733` / `D.S. N.° 016-2024-JUS`)** | Diseño sin cuentas ciudadanas, sin PHI, sin almacenamiento de GPS/búsquedas y sin teléfonos placeholder | Mantener como requisito bloqueante en F3–F9 ([security-privacy-model.md](../architecture/security-privacy-model.md)). |
| **Límites de publicación y no clínicos** | Separación estricta staging vs. catálogo + revisión humana + orientación rabia pospuesta | Ratificar al aprobar `ADR-11`. |
| **Licencias de datos y atribución** | Separación estricta: código `Apache-2.0`; RENIPRESS `ODC-By`; OSM `ODbL`; `Gob.pe` metadatos+enlaces (`D.L. 822`); excluidos `REUNIS`/`GEOMINSA`/`GEOIDEP`/`DIGEMID`/`IMAGEN_1..3` y `renipress-dcat-metadata.xml` | Cumplido documentalmente; auditar antes de F9. |
| **Compuertas de autorización activas** | (1) Aprobación `ADR-02`–`ADR-11`; (2) Descarga/inspección `DISTRITOS_LIMITES.zip` (IGN) previa a F4; (3) Cierre formal F2 e inicio F3 | Ninguna vulnerada; todas vigentes. |

---

## 6. Resumen de riesgos clave y evidencias

1. **Tensión `ADR-07`/`ADR-10` vs. `ADR-08` (`Alta`):** Aprobar `Nuxt 4 SSR` + `peru.pmtiles` completo junto con `Topología A` (US\$0 sin tarjeta) generaría fallos inmediatos por límite `25 MiB` en Pages y `10 ms` CPU en Workers. Debe aprobarse un **paquete coherente** ([owner-decision-brief.md](../decisions/owner-decision-brief.md)).
2. **Arranque en frío en `Topología A` (`Media-Alta`):** `Render Free` (~`50–60 s`) es aceptable para piloto/validación, no para tráfico ciudadano sostenido.
3. **Controles administrativos en GitHub (`Media-Alta`):** `main` permanece sin protección contra *force push* o borrado hasta configuración manual del propietario.
4. **Cuello de botella editorial humano (`Media`):** La verificación manual de vigencia normativa y de `193` IPRESS públicas requiere disciplina operativa continua.
5. **Compuerta IGN pendiente (`Media` para F4):** Sin inspeccionar `DISTRITOS_LIMITES.zip`, las coordenadas válidas no pueden ascender a `COINCIDENTE_CON_DISTRITO` (permanecen en `DECLARADA_EN_PERU` sin bloquear F3).

**Evidencias primarias consultadas:** `git` local y remoto (`f503276af9af6de88bc7370d61dbeac57cd16bca`), API pública de GitHub (`2026-12-06`), consultas en vivo a PyPI y npm (`2026-12-06`), entregables F1 (`docs/research/*`) y diseños F2 (`docs/architecture/*`, `docs/design-system/*`, `docs/decisions/ADR-01..11`).
