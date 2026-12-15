# Roadmap de SANVIA

> **Estado del documento:** Actualizado el `2026-12-11` tras el cierre verificado de `F4-02` ([PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) `294772a`, [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md), respaldo documental en `docs/f4-02-closure-evidence` @ `b6a7280`) y la ejecución de [`F4-03`](./docs/audits/F4-03-ign-territorial-audit.md): **F0 `COMPLETADA Y RESPALDADA`**, **F1 `CERRADA FORMALMENTE`** (`VIABLE CON CONDICIONES`), **F2 `CERRADA FORMALMENTE`** (`ADR-01`–`ADR-11` aprobados), **F3 `COMPLETADA Y VERIFICADA`** y **F4 `PARCIAL`** (`F4-01` `COMPLETADA Y VERIFICADA`; `F4-02` `COMPLETADA Y VERIFICADA`; `F4-03` auditoría de `9` criterios IGN [`APTA CON LIMITACIONES`, `ODC-By 1.0`, `1,890/1,891` `99.95%`] e integración PostGIS **`IMPLEMENTADA, PENDIENTE DE VALIDACIÓN`** en CI PostgreSQL `17` + PostGIS `3.5` en rama `feat/f4-03-ign-territorial-integration`; `public_catalog_enabled = False`, `DECLARADA_EN_PERU` no mapeable, sin publicación ciudadana).
> **Convención:** No se incluyen porcentajes de avance ni fechas estimadas de finalización; el avance se gobierna por criterios de aceptación verificados y autorización expresa entre fases.

## Resumen de fases

| Fase | Nombre | Dependencias principales | Estado actual |
| :--- | :--- | :--- | :--- |
| **F0** | Auditoría e inicialización | Ninguna | **`COMPLETADA Y RESPALDADA`** (`BLOCK-00` verificado y publicado en `origin/main`, commit `280b276`) |
| **F1** | Investigación de fuentes, OSS y viabilidad | Cierre verificado de F0 | **`CERRADA FORMALMENTE`** (`2026-12-04`; veredicto histórico preservado: `VIABLE CON CONDICIONES` / `F1 SUPERADA CON CONDICIONES`; `6/6` entregables en `280b276` y cierre formal en `f503276`, excluyendo `renipress-dcat-metadata.xml`) |
| **F2** | Arquitectura y diseño funcional | Cierre formal de F1 + autorización expresa | **`CERRADA FORMALMENTE`** (`2026-12-06`; `ADR-01`–`ADR-11` **`Aprobado`** bajo Paquete 1, `#4DC6E2` y Opción 1 `SUSTITUIDO`; `DEC-06` pospuesta; IGN diferido a F4) |
| **F3** | Adquisición y procesamiento de información | F2 cerrada formalmente + ADRs aprobados | **`COMPLETADA Y VERIFICADA`** (`2026-12-09`; backend `17` entidades, `SRC-01`, `SRC-04`, promoción controlada con `Review`, Admin solo lectura, frescura `DEC-14`, `47/47` pruebas locales, CI PostGIS 3.5 en `push`/`pull_request`/post-merge [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279)/[`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442)/[`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003), [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) fusionado en `da8ad25`, Ruleset `29032373` con check obligatorio verificado por API y controles de seguridad confirmados por el propietario) |
| **F4** | Directorio sanitario y georreferenciación | F2, F3 + autorización expresa | **`PARCIAL`** (`2026-12-11`; `F4-01` `COMPLETADA Y VERIFICADA`; `F4-02` `COMPLETADA Y VERIFICADA` vía [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) `294772a` + [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md); `F4-03` auditoría IGN [`APTA CON LIMITACIONES`, `ODC-By 1.0`, `99.95%`] e integración PostGIS **`IMPLEMENTADA, PENDIENTE DE VALIDACIÓN`** en CI en rama `feat/f4-03-ign-territorial-integration`; `public_catalog_enabled = False`, sin catálogo público) |
| **F5** | Biblioteca documental y gestión normativa | F2, F3 | **No iniciada** |
| **F6** | Orientación ciudadana | F2, F4, F5 | **No iniciada** |
| **F7** | Actualización y administración | F3, F4, F5 | **No iniciada** |
| **F8** | Inteligencia asistida y expansión | F5, F6, F7 | **No iniciada** |
| **F9** | Calidad, publicación y lanzamiento | F3–F8 (según alcance MVP definido en F2) | **No iniciada** |

---

## F0 — Auditoría e inicialización

- **Objetivo:** Verificar con evidencia el estado real del repositorio, sincronizar el entorno local con `origin`, identificar riesgos y decisiones abiertas, y establecer la base documental y de gobernanza de SANVIA sin desarrollar funcionalidades.
- **Alcance:** Auditoría de Git, estructura, entorno, tecnologías existentes, calidad y seguridad inicial; creación de documentación fundacional (`PROJECT_CONTEXT.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `BLOCK-00-repository-audit.md`, `decision-register.md`, `.gitignore`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`) y ampliación breve de `README.md` conservando `# SANVIA`.
- **Dependencias:** Acceso al repositorio remoto [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) y autorización del propietario.
- **Entregables:**
  - [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)
  - [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md)
  - [ROADMAP.md](./ROADMAP.md)
  - [ARCHITECTURE.md](./ARCHITECTURE.md)
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md)
  - [README.md](./README.md), [.gitignore](./.gitignore), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), [CHANGELOG.md](./CHANGELOG.md)
- **Criterios de aceptación:** Repositorio local clonado y vinculado a `origin/main`; historial previo preservado y título `# SANVIA` conservado en `README.md`; hechos diferenciados de hipótesis; riesgos y decisiones pendientes registrados (sin licencia definitiva seleccionada); documentos verificados en existencia, consistencia y enlaces internos; cero funcionalidades implementadas y cero commits/pushes no autorizados.
- **Riesgos conocidos:** Repositorio público sin protección en `main` ni licencia definida (`DEC-11`); ausencia de herramientas de contenedores/BD/OCR en el host actual.
- **Estado:** Completada y respaldada en `origin/main` (`BLOCK-00` verificado; commit `280b2764604ba9ea796a68f9b292beef9bcff152`).

---

## F1 — Investigación de fuentes, OSS y viabilidad

- **Objetivo:** Investigar con evidencia las fuentes oficiales de salud pública del Perú, analizar el marco jurídico, las herramientas *open-source*, la calidad geoespacial y el ecosistema comparable para determinar la viabilidad de un MVP con presupuesto inicial de US\$0 antes de diseñar arquitectura.
- **Alcance ejecutado:**
  - `INV-01` (`F1-01`): Inventario y verificación de `16` fuentes oficiales peruanas y comparación empírica de dos cortes mensuales de RENIPRESS (`30-10-2026` y `30-11-2026`).
  - `INV-04` (`F1-02`): Investigación legal peruana (protección de datos, transparencia, D.L. N.° 822, delitos informáticos, responsabilidad sanitaria/piloto de rabia y evaluación comparativa de `DEC-11`).
  - `INV-02` (`F1-03`): Evaluación de `31` herramientas/componentes OSS en `10` categorías con pruebas locales reversibles sin instalación.
  - `INV-03` (`F1-04`): Investigación geoespacial integral (calidad espacial RENIPRESS, fuentes oficiales IGN/INEI/GEOMINSA/GEOIDEP, políticas OSM/Nominatim, `PMTiles` y trazabilidad).
  - `INV-05` (`F1-05`): Análisis competitivo y de productos existentes (Perú, referentes internacionales y soluciones OSS reutilizables).
  - Consolidación (`F1-06`): Informe integral de viabilidad y propuesta de alcance MVP.
- **Dependencias:** Cierre verificado de F0 y autorización expresa del usuario para iniciar F1.
- **Entregables verificados en disco:**
  - [docs/research/source-inventory.md](./docs/research/source-inventory.md) (`INV-01` / `F1-01`) + [docs/research/source-samples/README.md](./docs/research/source-samples/README.md)
  - [docs/research/legal-research.md](./docs/research/legal-research.md) (`INV-04` / `F1-02`)
  - [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md) (`INV-02` / `F1-03`)
  - [docs/research/geospatial-research.md](./docs/research/geospatial-research.md) (`INV-03` / `F1-04`)
  - [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md) (`INV-05` / `F1-05`)
  - [docs/research/feasibility-report.md](./docs/research/feasibility-report.md) (`F1-06` — Informe integral de viabilidad)
- **Criterios de aceptación:** `6/6` entregables de investigación aceptados y respaldados en `origin/main` (commit `280b2764604ba9ea796a68f9b292beef9bcff152`, `2026-12-04`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml` del respaldo público por redistribución pendiente de autorización); veredicto histórico de viabilidad preservado (`VIABLE CON CONDICIONES`); cero código de producción implementado ni dependencias instaladas; diferimiento de `DEC-11` al primer ADR de F2 y alcance inicial de F2 confirmados por el propietario; cierre formal de F1 e inicio de F2 autorizados por el propietario. *(Nota histórica de F1: los controles manuales de GitHub registrados como pendientes en `2026-12-04` quedaron configurados y verificados/confirmados al cierre de F3 el `2026-12-09`.)*
- **Riesgos conocidos (permanecen vigentes para fases posteriores):** Licencias no verificadas en `GEOMINSA`/`GEOIDEP`/`Gob.pe` guías/`IMAGEN_1..3` y derechos reservados en `REUNIS`; brecha geográfica y duplicidad en RENIPRESS (`25.71%` activos sin coord., `483` clústeres, `20` `>500 km`); necesidad de revisión profesional sanitaria y legal para el piloto de rabia (pospuesto); benchmark OCR y cobertura `2026` de `DISTRITOS_LIMITES.zip` (IGN) pendientes.
- **Veredicto histórico y estado formal:** **`Cerrada formalmente (`2026-12-04`)`** *(veredicto histórico preservado: `VIABLE CON CONDICIONES` / `F1 SUPERADA CON CONDICIONES`; condiciones y bloqueos de F3–F6 intactos)*.

---

## F2 — Arquitectura y diseño funcional

- **Objetivo:** Definir la arquitectura técnica, el modelo de datos canónico y los flujos funcionales y editoriales de SANVIA dentro del alcance inicial confirmado, resolviendo mediante ADRs las decisiones abiertas registradas en [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) (iniciando con **`ADR-01`** para **`DEC-11` — Licencia del software**).
- **Alcance inicial confirmado por el propietario (`2026-12-03`):**

  | Componente | Decisión confirmada |
  | :--- | :--- |
  | Directorio de establecimientos | **INCLUIR** |
  | Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
  | Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
  | OCR masivo | **POSPONER** |
  | Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

  *(Este alcance confirmado orienta el diseño de F2, pero **no autoriza todavía la publicación de datos sanitarios, el piloto antirrábico ni la aprobación de un stack tecnológico**.)*
- **Actividades en curso y previstas en F2:**
  - Primer ADR completado y **`Aprobado`** (`2026-12-04`): [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md) (`DEC-11`: **`Apache-2.0`**, formalizada en [LICENSE](./LICENSE)).
  - Diseño integral del MVP y Sistema de Diseño SANVIA redactados en estado **`Propuesto`** (`2026-12-04` a `2026-12-05`): [ARCHITECTURE.md](./ARCHITECTURE.md) (5 diagramas Mermaid), `docs/architecture/` ([f2-design-report.md](./docs/architecture/f2-design-report.md), [data-model.md](./docs/architecture/data-model.md), [security-privacy-model.md](./docs/architecture/security-privacy-model.md), [ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md), [deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md), [publication-and-retention-policy.md](./docs/architecture/publication-and-retention-policy.md)), `docs/design-system/` ([sanvia-design-system.md](./docs/design-system/sanvia-design-system.md), [design-tokens.md](./docs/design-system/design-tokens.md), [component-guidelines.md](./docs/design-system/component-guidelines.md), [accessibility.md](./docs/design-system/accessibility.md), [page-specifications.md](./docs/design-system/page-specifications.md)) y **`10` ADRs técnicos en estado `Propuesto`**: [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`), [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`), [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`), [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`), [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`), [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) (`DEC-02`), [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`), [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`), [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`) y [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`). (`DEC-06` pospuesta fuera del MVP.)
  - **Formalización de aprobaciones y cierre de F2 (`2026-12-06`):** El propietario aprobó **`ADR-02`–`ADR-11`** (sumados a `ADR-01` / `Apache-2.0`): núcleo F3 (`Django + DRF`, `PostgreSQL + PostGIS`, `17` entidades en 3 capas + 4 dimensiones + `AuditEvent`, `HTTPX/BS4/Pydantic/pandas/pytest` + `Cron`/`Task Scheduler`/`GitHub Actions`), **Opción 1 para `SUSTITUIDO`** (`ADR-11`), `ADR-04`/`05`, `MapLibre GL JS + PMTiles` compacto `<25 MiB` + Lista (`ADR-10`), **Paquete 1** (`Vue 3 + TS + Vite + Tailwind CSS v4` + `Cloudflare Pages/Workers + Render Free Web + Neon Free PostGIS + GitHub Actions`) y color principal **`#4DC6E2`**.
  - **Pendientes trasladados en el corte de F2 (`2026-12-06`):** (1) configuración manual de seguridad en GitHub a cargo del propietario *(resuelta al cierre de F3 el `2026-12-09`)*; (2) descarga e inspección de `DISTRITOS_LIMITES.zip` (IGN) **diferida/bloqueada** para tareas dependientes de F4 *(permanece vigente)*.
- **Dependencias:** Cierre formal de F1, respaldo Git (`280b276` y `f503276` en `origin/main`) y autorización expresa del propietario *(cumplidas)*.
- **Entregables completados:** [ADR-01](./docs/decisions/ADR-01-software-license.md)–[ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`Aprobado`) + [LICENSE](./LICENSE), [ARCHITECTURE.md](./ARCHITECTURE.md), `docs/architecture/`, `docs/design-system/` (`#4DC6E2`), [docs/audits/F2-DECISION-REVIEW.md](./docs/audits/F2-DECISION-REVIEW.md) y [docs/decisions/owner-decision-brief.md](./docs/decisions/owner-decision-brief.md).
- **Criterios de aceptación:** Decisiones críticas (`DEC-01`–`DEC-14`, con `DEC-06` pospuesta) aprobadas y formalizadas; controles de privacidad, confianza geográfica y límites sanitarios integrados en el diseño; paquete tecnológico coherente definido sin ambigüedad; validaciones documentales aprobadas y respaldo Git autorizado.
- **Riesgos conocidos (vigentes para F4–F9):** Cuotas y *cold starts* (`~50–60 s`) de `Topología A` / Paquete 1 y tope `25 MiB` en `Cloudflare Pages` para `PMTiles`; compuerta IGN diferida antes de validación poligonal en F4.
- **Estado:** **`CERRADA FORMALMENTE`** (`2026-12-06`; `ADR-01`–`ADR-11` aprobados).

---

## F3 — Adquisición y procesamiento de información

- **Objetivo:** Implementar el pipeline trazable de ingesta de fuentes oficiales, almacenamiento crudo/versionado y procesamiento documental/OCR con control de calidad.
- **Alcance:** Conectores de adquisición según fuentes aprobadas en F1/F2, preservación de evidencia original (metadatos, fechas, hashes), pipeline de extracción/OCR, validación automática de esquemas y colas de revisión ante baja confianza.
- **Dependencias:** Arquitectura, modelo de datos y políticas aprobadas en F2.
- **Entregables:** Módulos de ingesta y procesamiento documental/OCR, pruebas automatizadas sobre muestras representativas, registro de linaje de fuentes y documentación operativa.
- **Criterios de aceptación:** Trazabilidad verificable desde cada registro procesado hasta su documento/fuente original; errores de ingesta y baja confianza OCR detectados y aislados sin sobrescribir datos validados; cobertura de pruebas definida en F2 superada.
- **Riesgos conocidos:** Errores silenciosos de OCR en tablas o escaneos degradados; caídas o cambios de estructura en fuentes externas; consumo elevado de recursos en procesamiento por lotes.
- **Estado actual:** **`COMPLETADA Y VERIFICADA` (`2026-12-09`)** — Desglose verificado en [backend/README.md](./backend/README.md) y [F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md):
  - **Auditoría de código F3:** **`COMPLETADA Y VERIFICADA`** (`73` archivos auditados; corregidas validaciones de fuentes no verificadas, duplicados en lote, `AuditEvent` ORM, `AdministrativeArea`, `DocumentVersion`, `GeographicLocation` y DDL `FTS`/`AuditEvent`).
  - **Respaldo Git del primer bloque F3:** **`COMPLETADA Y VERIFICADA`** (`76` archivos respaldados en `origin/main`, commit `9af0ea9287e383661bbe161ee444adc622fed923`, excluyendo `renipress-dcat-metadata.xml` y `.venv/`).
  - **Workflow de CI con PostgreSQL/PostGIS efímero:** **`COMPLETADA Y VERIFICADA`** ([.github/workflows/backend-postgis-ci.yml](./.github/workflows/backend-postgis-ci.yml), commits `acd850b`, `ace09ad`, `fe9e8ac` y merge `da8ad25`; imagen fijada `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`).
  - **Validación local no espacial (`SQLite`):** **`COMPLETADA Y VERIFICADA`** (`47` pruebas `pytest` offline aprobadas tras `F3-06`, `0` fallidas, `0` warnings; `4` `@pytest.mark.postgis` y `2` `@pytest.mark.live_source` omitidas en local sin simularse).
  - **Validación real PostgreSQL/PostGIS y búsqueda (`FTS`, `unaccent`, `pg_trgm`) + `AuditEvent` DB en CI:** **`COMPLETADA Y VERIFICADA`** *(GitHub Actions runs [`47889514632`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47889514632), [`47890049644`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47890049644), [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254), [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646), [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279), `pull_request` [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442)/[`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268) y post-merge [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003): `15/15` pasos `success`, `47/47` pruebas no espaciales y `4/4` pruebas reales `PostGIS`/`FTS`/`unaccent`/`pg_trgm`/`AuditEvent` DB/ORM PostgreSQL aprobadas)*.
  - **Conector real `SRC-01` RENIPRESS / PNDA (`F3-03` + `F3-03-VALIDACIÓN`):** **`COMPLETADA Y VERIFICADA`** *(respaldado en `origin/main` mediante el commit `24cca7a7a66f55b4d20674bf78ea38951f96603d` y validado en CI PostgreSQL 17/PostGIS 3.5 run [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254); adquisición controlada real `RENIPRESS_30-11-2026.csv` [`36,388` leídos, `36,368` válidos en staging, `20` sin `NOMBRE` rechazados, idempotencia `HTTP 304`/`SHA-256`, `0` publicaciones automáticas]; ver [connector-src01-renipress.md](./docs/architecture/connector-src01-renipress.md))*.
  - **Conector controlado `SRC-04` Gob.pe / MINSA (`F3-04` + `F3-04-RESPALDO-CI`):** **`COMPLETADO Y VALIDADO`** *(respaldado en `origin/main` mediante el commit `ac631b6945a7b316bb9da22a351c0fea4143ecbb` y validado en CI PostgreSQL 17/PostGIS 3.5 runs [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646) y [`47971401629`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47971401629); modo estricto `METADATA_AND_LINK`, sin descarga de PDFs ni HTML crudo ni `?sheet=`/`&sheet=`; ver [connector-src04-gobpe-minsa.md](./docs/architecture/connector-src04-gobpe-minsa.md))*.
  - **Auditoría de cierre `F3-05` (`2026-12-08`, corte histórico):** **`F3 PARCIAL — BLOQUEOS RESOLUBLES IDENTIFICADOS`** ([docs/audits/F3-05-closure-audit.md](./docs/audits/F3-05-closure-audit.md)).
  - **Resolución de brechas `F3-06` + `F3-06-RESPALDO-CI` (`2026-12-08`):** **`COMPLETADA Y VERIFICADA`** ([docs/audits/F3-06-implementation-audit.md](./docs/audits/F3-06-implementation-audit.md)) — respaldada en `origin/main` mediante `c9bbb345cd7c9bee93573505168a9225b3552fea` (`F3-05`) y `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` (`F3-06`, `26` archivos) y validada en GitHub Actions PostgreSQL 17 + PostGIS 3.5 run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951`, `completed / success`).
  - **Cierre post-merge y DevSecOps (`2026-12-09`, [F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md)):** **`COMPLETADA Y VERIFICADA`** — [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) fusionado en `main` (`da8ad25e626965386e5521b2ee28da53bd2fe7b5`), CI post-merge run [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003) (`15/15` pasos `success`), Ruleset `29032373` (`Protect main`: check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` + `Require branches to be up to date` ON) y `Dependency Graph` **verificados directamente vía API**, y *Dependabot alerts*, *Dependabot security updates*, *Secret scanning*, *Secret scanning alerts* y *Push protection* **confirmados ON por el propietario en GitHub UI**.
  - **Riesgos y pendientes conservados fuera del cierre de F3:** (1) advertencia no bloqueante de GitHub Actions sobre Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5` (mantenimiento futuro); (2) provisión SQL `REVOKE` del rol DBA reservada a **F9**; (3) validación territorial IGN (`DISTRITOS_LIMITES.zip`) diferida a **F4**; (4) sin producto público ni catálogo ciudadano habilitado; (5) OCR masivo (`DEC-06`) y piloto antirrábico pospuestos; (6) restricciones legales, de privacidad, trazabilidad y publicación intactas. *(Nota histórica al cierre de F3 el `2026-12-09`: F4 permanecía `NO INICIADA` en ese corte; posteriormente F4 fue iniciada y se encuentra `EN CURSO — PARCIAL`.)*

---

## F4 — Directorio sanitario y georreferenciación

- **Objetivo:** Construir y validar el directorio estructurado de establecimientos sanitarios con georreferenciación verificable y consulta cartográfica confiable.
- **Alcance:** Catálogo de establecimientos, normalización de direcciones, geocodificación con registro de precisión/fuente, visualización y búsqueda geográfica conforme a `DEC-07` y `DEC-08`, y mecanismos de verificación de ubicaciones.
- **Dependencias:** F2 (modelo de datos y ADRs cartográficos) y F3 (datos ingeridos y trazables).
- **Entregables:** API/capa de consulta del directorio sanitario, pipeline de normalización/georreferenciación, interfaz de consulta geográfica y pruebas de precisión y regresión.
- **Criterios de aceptación:** Cada establecimiento muestra fuente oficial, última fecha de verificación y nivel de precisión geográfica; las ubicaciones ambiguas o no verificadas se señalan explícitamente y no se presentan como validadas.
- **Riesgos conocidos:** Coordenadas erróneas que conduzcan a un centro inexistente o mal ubicado; duplicidad de registros entre distintas fuentes oficiales; límites de uso o licencias de proveedores cartográficos.
- **Estado actual:** **`PARCIAL` (`2026-12-12`)**:
  - **`F4-01` (Auditoría de preparación F4):** **`COMPLETADA Y VERIFICADA`** ([docs/audits/F4-readiness-audit.md](./docs/audits/F4-readiness-audit.md)).
  - **`F4-02` (Cierre bypass Admin, flujo editorial Capa 2 → Capa 3, sincronización PostGIS `geom_point` y motor de calidad geográfica):** **`COMPLETADA Y VERIFICADA`** ([docs/audits/F4-02-CIERRE-AUDIT.md](./docs/audits/F4-02-CIERRE-AUDIT.md)) — código integrado en `main` mediante [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) (`294772a`, CI [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) + `LOGS-F4`) y respaldo documental integrado en `main` mediante [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) (`00f2f73e2ebe3d44084a98ca7cbda4dad097c180`, CI post-merge [`48923932662`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48923932662) `success`).
  - **`F4-03` (Auditoría de los `9` criterios IGN e integración territorial PostGIS — `F4-03-CIERRE-INTEGRACION`):** **`COMPLETADA Y VERIFICADA` (`2026-12-12`)** ([docs/audits/F4-03-ign-territorial-audit.md](./docs/audits/F4-03-ign-territorial-audit.md)) — integrado en `main` mediante [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) (`d6ffc961c6df5d85617e3626075657578d660455`, padres `00f2f73` y `aa5f7bd`) + respaldo documental [PR `#6`](https://github.com/Blueisazul/salud-publica-platform/pull/6) (`6158022`), con CI post-merge [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343) (`job 150471090345`, `15/15` pasos `success`, PostgreSQL `17.5` + PostGIS `3.5`, migración aditiva `0004` `OK`, `69 passed, 2 skipped` + **`8/8` `@pytest.mark.postgis` `PASSED`** incluida reversibilidad `0003 → 0004 → 0003 → 0004`), validación real de los **`1,891/1,891` polígonos completos** ([`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225): `100%` `ST_IsValid = TRUE`, `0` solapamientos 2D, importación idempotente `25 DEP → 196 PROV → 1,891 DIST`, `ODC-By 1.0`, `160109` en `NO_COVERAGE`, dictamen `APTA CON LIMITACIONES`) e **inspección visual offline aprobada en QGIS `3.44.16-Solothurn` LTR + GDAL `3.13.3`** (`7` capturas en `EPSG:4326`, `0` anomalías críticas).
  - **`F4-04` (API de consulta de solo lectura `/api/v1/establishments*`):** **`COMPLETADA Y VERIFICADA` (`2026-12-14`)** — integrada en `main` mediante [PR `#7`](https://github.com/Blueisazul/salud-publica-platform/pull/7) (`99b4a2b004c6f56d7d248efefa10a5b7f2c66cf0`, CI post-merge [`49408147487`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49408147487) `success`): `GET /api/v1/establishments`, `GET /api/v1/establishments/{cod_ipress}` y `GET /api/v1/establishments/locations` (`GeoJSON FeatureCollection` `EPSG:4326` con `bbox` PostGIS), lista blanca estricta, RFC 7807, throttling `60/min` (`LocMemCache`, limitación por proceso documentada), `4` consultas SQL constantes (cero N+1), `0` dependencias nuevas, `0` migraciones nuevas y `SANVIA_PUBLIC_CATALOG_ENABLED = False` (`503` con `0` consultas SQL).
  - **`F4-05` (Frontend ciudadano independiente del directorio — `frontend/`):** **`COMPLETADA Y VERIFICADA` (`2026-12-15`)** ([frontend/README.md](./frontend/README.md)) — integrada en `main` mediante [PR `#8`](https://github.com/Blueisazul/salud-publica-platform/pull/8) (`9b094e8a258260460a163656d4fc979ec56beda5`), con ambos workflows post-merge en verde ([`49432602906`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49432602906) frontend y [`49432602733`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49432602733) backend PostgreSQL/PostGIS): `Vue 3 + TypeScript + Vite + Tailwind CSS v4`, vista de lista accesible WCAG 2.2 AA (`axe-core` `0` violaciones), mapa `MapLibre GL JS` diferido y adaptador `PMTiles` desacoplado (`peru.pmtiles` pendiente).
  - **Cierre cartográfico `peru.pmtiles` (`F4`, `COMPLETADA Y VERIFICADA` en generación y validación técnica, `2026-12-15`):** ([docs/audits/F4-pmtiles-cartography-audit.md](./docs/audits/F4-pmtiles-cartography-audit.md), [scripts/cartography/build_peru_pmtiles.py](./scripts/cartography/build_peru_pmtiles.py)) — artefacto reproducible `peru.pmtiles` generado fuera de Git (`backend/var/cartography/peru.pmtiles`) desde Protomaps/OSM (`20261215.pmtiles`, `ODbL 1.0`, estrictamente separado de RENIPRESS/IGN `ODC-By 1.0`) con `go-pmtiles v1.31.2` (`BSD-3-Clause`): **`22.32 MiB`** (`23,408,755` B, `<25 MiB` compatible con `Cloudflare Pages` / `ADR-08`), `SHA-256: ce1b7671f9e244872343ceda8c48bbbe59e769cbb8a49dbdd8ea097295f3932c`, `z0–z10`, Perú completo (`[-81.4, -18.4, -68.6, 0.05]`), `pmtiles verify` `PASS`, `9` capas Protomaps v4 y `20/20` pruebas frontend (`lint`/`typecheck`/`vitest`+`axe-core`/`build`); **alojamiento y publicación continúan pendientes de autorización**.
  - **Pendiente para cierre de `F4` (`PENDIENTE`):** Decisión y autorización de alojamiento de `peru.pmtiles` (`Cloudflare Pages` `ADR-08`), revisión editorial controlada de datos reales en staging/Capa 2 y validación integral de cierre de F4 (manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False` hasta autorización expresa).

---

## F5 — Biblioteca documental y gestión normativa

- **Objetivo:** Proveer una biblioteca estructurada de normativa y documentación oficial sanitaria con búsqueda confiable, clasificación temática y control de vigencia.
- **Alcance:** Indexación textual y por metadatos (`DEC-09`), gestión de versiones y estados de vigencia (vigente, modificada, derogada), enlaces verificables a publicaciones oficiales y relaciones entre normas y servicios.
- **Dependencias:** F2 y F3 (procesamiento documental y modelo normativo).
- **Entregables:** Repositorio/índice normativo, interfaz de búsqueda y consulta documental, metadatos de vigencia y pruebas de integridad de búsqueda.
- **Criterios de aceptación:** Los documentos muestran estado de vigencia, fecha de publicación y enlace a la fuente oficial; la búsqueda devuelve resultados consistentes y verificables sin alterar el texto normativo original.
- **Riesgos conocidos:** Normativa derogada presentada como vigente; pérdida de contexto en fragmentación de documentos largos; derechos de redistribución de textos oficiales.
- **Estado actual:** **`COMPLETADA Y VERIFICADA` (`2026-12-15`)** ([docs/audits/F5-post-merge-closure-audit.md](./docs/audits/F5-post-merge-closure-audit.md)) — integrada en `main` mediante [PR `#13`](https://github.com/Blueisazul/salud-publica-platform/pull/13) (`3a21ca92de044989c128dd51cbe6d744ee79e8ba`) con ambos workflows post-merge (`push` en `main`) en verde: backend [`49553860839`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860839) (`83 passed, 2 skipped` + **`10/10` `@pytest.mark.postgis` `PASSED`** incluida `test_postgis_f5_documents_fts_unaccent_trgm_and_superseded_guards`) y frontend [`49553860745`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860745) (`eslint`, `vue-tsc`, `19/19` Vitest + `axe-core`, `vite build`). Reutiliza íntegramente las `4` entidades aprobadas (`17` entidades totales, `0` migraciones y `0` dependencias nuevas): Admin solo lectura, `DocumentEditorialService` (idempotencia, versionado no destructivo, revisión humana de vigencia + `Review`/`AuditEvent`, relaciones normativas con evidencia), API REST v1 de solo lectura (`/api/v1/documents`, `/api/v1/documents/{id}` con FTS español + `sanvia_unaccent` + `pg_trgm`, Opción 1 `ADR-11` `SUSTITUIDO` + `X-Robots-Tag: noindex`, lista blanca, RFC 7807, throttling `60/min` sobre `LocMemCache`) y vistas `/normativa` + `/normativa/:id` en `frontend/`. Permanecen intactos `SANVIA_PUBLIC_CATALOG_ENABLED = False`, `SRC-04` en modo `METADATA_AND_LINK`, cero OCR masivo y cero publicación pública.

---

## F6 — Orientación ciudadana

- **Objetivo:** Ofrecer flujos claros, accesibles y seguros para que la ciudadanía localice servicios oficiales, requisitos administrativos y documentación sanitaria pertinente.
- **Alcance:** Interfaz ciudadana accesible, recorridos de orientación informativa basados exclusivamente en fuentes verificadas, avisos visibles de límites no clínicos y derivación explícita a canales oficiales de atención y emergencia.
- **Dependencias:** F2 (diseño UX y política editorial), F4 (directorio sanitario) y F5 (biblioteca normativa).
- **Entregables:** Interfaz de orientación ciudadana, guías de contenido con descargos claros, pruebas de accesibilidad y validación de cumplimiento de límites no médicos.
- **Criterios de aceptación:** Ningún flujo emite diagnósticos ni recomendaciones médicas; toda orientación enlaza a fuentes oficiales verificadas; cumplimiento de criterios básicos de accesibilidad y claridad lingüística definidos en F2.
- **Riesgos conocidos:** Interpretación errónea por parte del usuario como consejo clínico (responsabilidad sanitaria); lenguaje técnico inaccesible; exposición accidental de información personal si existen formularios abiertos.
- **Estado actual:** **`PARCIAL` (`2026-12-15` — investigación, consolidación normativa, expedientes de validación profesional, auditoría de privacidad y borrador `ADR-12` documentados; implementación y publicación `BLOQUEADA` hasta validación normativa literal y profesional):**
  - *Investigación y consolidación normativa (matriz de concordancia §1B e informe de fuentes inaccesibles SPIJ/El Peruano/Gob.pe §1C):* **`PARCIAL`** — acceso SPA/dinámico impide lectura literal automática de `RM N.° 024-2017/MINSA` (`NTS N.° 131-MINSA/2017/DGIESP`) y `RM N.° 1176-2023-MINSA`; vigencia consolidada `2026` continúa `PENDIENTE DE VERIFICACIÓN` ([docs/f6/rabies-pilot-normative-research.md](./docs/f6/rabies-pilot-normative-research.md)).
  - *Diseño funcional no clínico (Etapas A–F y `EXC-01`–`EXC-09`), `5` expedientes independientes de validación profesional (todos `PENDIENTE`), auditoría de privacidad anónima (`Ley N.° 29733` + `D.S. N.° 016-2024-JUS`) y propuesta arquitectónica en borrador (`ADR-12`, no aprobada, `0` dependencias nuevas):* **`COMPLETADA Y VERIFICADA`** en alcance documental ([rabies-pilot-citizen-flow-and-safety.md](./docs/f6/rabies-pilot-citizen-flow-and-safety.md), [configurable-procedure-model-and-oss.md](./docs/f6/configurable-procedure-model-and-oss.md), [rabies-pilot-validation-and-feasibility.md](./docs/f6/rabies-pilot-validation-and-feasibility.md), [professional-validation-dossiers.md](./docs/f6/professional-validation-dossiers.md), [privacy-and-compliance-audit.md](./docs/f6/privacy-and-compliance-audit.md) y [ADR-12-configurable-guidance-procedures.md](./docs/decisions/ADR-12-configurable-guidance-procedures.md)).
  - *Implementación funcional y publicación del piloto:* **`BLOQUEADA`** — requiere verificación jurídica consolidada en SPIJ/El Peruano de `RM N.° 024-2017/MINSA` (`NTS N.° 131-MINSA/2017/DGIESP`) + `RM N.° 1176-2023-MINSA`, revisión profesional en los `5` expedientes independientes (médico, epidemiológico/zoonosis, normativo, legal y accesibilidad), aprobación formal de `ADR-12` y autorización expresa del propietario. `SANVIA_PUBLIC_CATALOG_ENABLED = False` permanece intacto.

---

## F7 — Actualización y administración

- **Objetivo:** Dotar al proyecto de herramientas de administración, revisión humana, publicación controlada y monitoreo continuo de vigencia de fuentes.
- **Alcance:** Panel/flujos de moderación y publicación (`DEC-12`), auditoría de cambios, alertas de frescura o fallos de ingesta (`DEC-14`), control de acceso y permisos administrativos, y políticas de respaldo y conservación (`DEC-13`).
- **Dependencias:** F3, F4 y F5.
- **Entregables:** Flujos administrativos y de publicación con control de permisos, bitácora de auditoría, alertas de frescura de datos y procedimientos documentados de mantenimiento.
- **Criterios de aceptación:** Separación clara entre datos en borrador/revisión y datos publicados; registro auditable de aprobaciones y ediciones; detección automatizada de fuentes desactualizadas o rotas.
- **Riesgos conocidos:** Acumulación de deuda operativa en revisión manual; vulnerabilidades de autenticación/autorización en interfaces administrativas; pérdida de historial ante actualizaciones destructivas.
- **Estado inicial:** No iniciada.

---

## F8 — Inteligencia asistida y expansión

- **Objetivo:** Evaluar e incorporar, solo si resulta seguro, trazable y financieramente viable, capacidades de asistencia inteligente (por ejemplo, búsqueda semántica o asistencia sobre documentos oficiales) y extensiones planificadas.
- **Alcance:** Evaluación estricta de riesgos de alucinación y responsabilidad sanitaria, diseño de recuperación estrictamente anclada a fuentes oficiales con citas obligatorias, salvaguardas de rechazo ante consultas médicas personales y expansión modular validada.
- **Dependencias:** F5, F6 y F7 estables y con fuentes verificadas.
- **Entregables:** Evaluación de riesgos específica de IA sanitaria, prototipo controlado con evaluación de fidelidad a fuentes, salvaguardas auditadas y decisión de habilitación.
- **Criterios de aceptación:** Respuestas verificablemente fundamentadas en fuentes oficiales vigentes con citas explícitas; rechazo consistente de consultas de diagnóstico/tratamiento; tasa de error evaluada bajo umbral aprobado antes de cualquier exposición pública.
- **Riesgos conocidos:** Alucinaciones con impacto en salud pública; dependencia de APIs pagas o cerradas; filtración de datos personales introducidos por usuarios en consultas libres.
- **Estado inicial:** No iniciada.

---

## F9 — Calidad, publicación y lanzamiento

- **Objetivo:** Verificar de forma integral la calidad técnica, seguridad, privacidad, cumplimiento legal/editorial y estabilidad operativa de SANVIA antes de su publicación pública.
- **Alcance:** Pruebas integrales (funcionales, carga, seguridad, accesibilidad), auditoría previa a lanzamiento, revisión humana de políticas legales/descargos/licencia, documentación de despliegue y operación, y plan de respuesta a incidentes.
- **Dependencias:** Fases del alcance MVP completadas (F3–F7 como mínimo, y F8 solo si fue aprobada).
- **Entregables:** Informe de auditoría pre-lanzamiento, checklist de seguridad y privacidad, runbooks operativos, documentación pública de usuario y autorización formal de publicación.
- **Criterios de aceptación:** Ausencia de vulnerabilidades críticas o altas abiertas; datos iniciales verificados contra fuentes oficiales; licencia y descargos aprobados; procedimientos de respaldo, monitoreo y rollback probados.
- **Riesgos conocidos:** Publicación prematura con datos sin verificar o descargos incompletos; picos de demanda no probados; ausencia de responsable operativo tras el lanzamiento.
- **Estado inicial:** No iniciada.
