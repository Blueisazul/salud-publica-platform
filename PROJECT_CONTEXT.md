# Contexto del Proyecto — SANVIA

> **Estado del documento:** Actualizado el `2026-12-09` tras verificar el CI `pull_request` en [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) ([docs/audits/F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md)): **F3 continúa en estado `PARCIAL`** — alcance técnico (`f9d0e67`) y CI `pull_request` en [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) (run [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442), `15/15` pasos `success`) validados en PostgreSQL 17 + PostGIS 3.5; Ruleset `29032373` (`Protect main`) y `Dependency Graph` **activos y verificados**. Pendientes del propietario en GitHub UI para cerrar F3: añadir el check `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` al Ruleset `29032373`, confirmar *Secret Scanning*/*Alerts*/*Push Protection*/*Dependabot alerts* y fusionar [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1).
> **Última actualización:** 2026-12-09.

## 1. Identidad y estado de continuidad

- **Nombre del proyecto:** SANVIA
- **Repositorio GitHub:** [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) *(conserva el slug inicial; renombrado internamente a SANVIA en `d48edbf`)*.
- **Jurisdicción inicial verificada en F1:** Perú.
- **Estado por fases:**
  - **F0 (Auditoría e inicialización):** Completada y respaldada en `origin/main` (commit `280b276`).
  - **F1 (Investigación y viabilidad):** **`Cerrada formalmente y respaldada (`2026-12-04`, respaldo completo en `f503276`)`** — `6/6` entregables de investigación (`INV-01` a `INV-05` + `F1-06`) aceptados y respaldados en `origin/main` (línea base `280b276` y acta de cierre formal en `f503276`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml` del respaldo público); veredicto histórico preservado: **`VIABLE CON CONDICIONES`**.
  - **F2 (Arquitectura y diseño funcional):** **`Cerrada formalmente (`2026-12-06`)`** — Línea base documental reconciliada respaldada en `origin/main` (`f503276`) y decisiones formalizadas por aprobación expresa del propietario: **`11/11` ADRs del MVP aprobados** ([ADR-01](./docs/decisions/ADR-01-software-license.md)–[ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)), bajo **Paquete 1** (`Django + DRF`, `PostgreSQL + PostGIS`, `17` entidades, `HTTPX/BS4/Pydantic/pandas/pytest`, `Vue 3 + TS + Vite + Tailwind CSS v4`, `MapLibre GL JS + PMTiles` `<25 MiB` + Lista, `Cloudflare Pages/Workers + Render Free Web + Neon Free PostGIS + GitHub Actions`), **color principal `#4DC6E2`** y **Opción 1** para `SUSTITUIDO`; `DEC-06` (OCR masivo) y orientación rabia/mordeduras siguen **pospuestas**.
  - **F3 (Adquisición y procesamiento):** **`PARCIAL` (`2026-12-07`)** —
    - *Auditoría de código F3:* **`COMPLETADA Y VERIFICADA`** (`73` archivos auditados + hallazgos corregidos).
    - *Respaldo Git del primer bloque F3:* **`COMPLETADA Y VERIFICADA`** (`76` archivos en `origin/main`, commit `9af0ea9287e383661bbe161ee444adc622fed923`).
    - *Workflow CI PostgreSQL/PostGIS efímero:* **`COMPLETADA Y VERIFICADA`** ([.github/workflows/backend-postgis-ci.yml](./.github/workflows/backend-postgis-ci.yml), commits `acd850b` / `ace09ad`, imagen `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`).
    - *Validación local no espacial (`SQLite`):* **`COMPLETADO Y VERIFICADO`** (`47` pruebas `pytest` offline aprobadas tras `F3-06`, `0` advertencias; `4` pruebas `@pytest.mark.postgis` y `2` `@pytest.mark.live_source` omitidas por defecto).
    - *Validación real PostgreSQL/PostGIS, búsqueda (`FTS`, `unaccent`, `pg_trgm`) y `AuditEvent` DB en CI:* **`COMPLETADA Y VERIFICADA`** sobre `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` (runs [`47889514632`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47889514632), [`47890049644`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47890049644), [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254), [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646), [`47971401629`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47971401629) y [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) — job `147552707951` `completed / success`).
    - *Conector real `SRC-01` RENIPRESS / PNDA (`F3-03` + `F3-03-VALIDACIÓN`):* **`COMPLETADA Y VERIFICADA`** (respaldado en `24cca7a7a66f55b4d20674bf78ea38951f96603d` y validado en CI run [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254); licencia `ODC-By`, `robots.txt` `Crawl-delay: 10`, descarga streaming controlada `RENIPRESS_30-11-2026.csv` [`36,388` leídos / `36,368` válidos en staging / `20` sin `NOMBRE` rechazados], idempotencia `HTTP 304` + `SHA-256`, artefacto crudo en `backend/var/` excluido de Git y `0` publicaciones automáticas; ver [connector-src01-renipress.md](./docs/architecture/connector-src01-renipress.md)).
    - *Conector controlado `SRC-04` Gob.pe / MINSA (`F3-04` + `F3-04-RESPALDO-CI`):* **`COMPLETADO Y VALIDADO`** (respaldado en `ac631b6945a7b316bb9da22a351c0fea4143ecbb` y validado en CI runs [`47970900646`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47970900646) y [`47971401629`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47971401629); modo estricto `METADATA_AND_LINK` bajo `Art. 9.b D.L. N.° 822`, prohibiendo `?sheet=`/`&sheet=` y descarga de PDFs; ver [connector-src04-gobpe-minsa.md](./docs/architecture/connector-src04-gobpe-minsa.md)).
    - *Auditoría de cierre `F3-05` (`2026-12-08`):* **`COMPLETADA Y VERIFICADA`** (respaldada en `c9bbb345cd7c9bee93573505168a9225b3552fea`; [F3-05-closure-audit.md](./docs/audits/F3-05-closure-audit.md)).
    - *Resolución de brechas `F3-06` + `F3-06-RESPALDO-CI` (`2026-12-08`):* **`COMPLETADA Y VERIFICADA`** ([F3-06-implementation-audit.md](./docs/audits/F3-06-implementation-audit.md)) — respaldada en `f9d0e67afc29c0763fcf3f82f16602ca12af9f40` y validada en CI PostgreSQL 17 + PostGIS 3.5 run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279) (`job 147552707951` `completed / success`): `StagingPromotionService` + `promote_staging_records`, `Evidence.factual_metadata_json` + reprocesamiento `FACTUAL_METADATA` para `SRC-04` (`raw_payload_json=None`), `EvidenceAdmin`/`IngestionRunAdmin`/`AuditEventAdmin` en solo lectura, `SourceFreshnessChecker` + `check_source_freshness` (`DEC-14`), ampliación no destructiva de `EstablishmentType.classification` (`512` chars) y reconciliación documental.
    - *Auditoría independiente de cierre de F3 (`2026-12-08` / `2026-12-09`, [F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md)):* **`F3 PARCIAL`** *(código, pruebas locales, CI `push` `48087729279` y CI `pull_request` `48323714442` en [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1): `COMPLETADA Y VERIFICADA`, cero bloqueos técnicos; Ruleset `29032373` `Protect main` y `Dependency Graph` activos; cierre formal condicionado a añadir el check CI al Ruleset `29032373`, confirmar *Secret Protection*/*Dependabot* en GitHub UI y fusionar PR `#1`)*.
  - **F4–F9:** No iniciadas *(no iniciar F4 hasta completar los cierres administrativos/documentales de F3 y contar con autorización expresa del propietario)*.
- **Estado técnico real:** Esqueleto backend `Django + DRF`, `17` entidades, `SourceConnector`, `StagingIngestionPipeline`, conector real **`SRC-01` RENIPRESS** (`24cca7a`), conector controlado **`SRC-04` Gob.pe/MINSA** (`ac631b6`), promoción controlada staging → Capa 2, reprocesamiento factual `SRC-04`, endurecimiento Admin y frescura `DEC-14` (`f9d0e67`) respaldados en `origin/main` y validados en **PostgreSQL `17` + PostGIS `3.5` + `FTS`/`unaccent`/`pg_trgm` reales en GitHub Actions CI** (run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279), `47` pruebas no espaciales + `4` pruebas reales PostGIS aprobadas); sin frontend, sin publicación ciudadana, sin servicios desplegados y sin modificaciones al PostgreSQL local del host Windows.
- **Licencia (`DEC-11`):** **`Apache License 2.0 (Apache-2.0)`** — **aprobada por decisión expresa del propietario el `2026-12-04`** en [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md) y formalizada con el texto oficial íntegro en [LICENSE](./LICENSE). Aplica exclusivamente al código fuente de SANVIA (separada de datos `ODC-By`/`ODbL`, normativa bajo `D.L. N.° 822` y servicios externos).

## 2. Visión y propósito

SANVIA busca ser una plataforma independiente de orientación y acceso informativo a servicios públicos de salud del Perú, transformando información oficial dispersa en información comprensible, verificable y trazable para la ciudadanía. Sus dominios objetivo abarcan:

1. **Adquisición de información oficial:** Ingesta controlada y verificable de fuentes gubernamentales con licencia verificada.
2. **Procesamiento documental y OCR:** Extracción estructurada solo cuando exista respaldo legal y calidad probada.
3. **Gestión de fuentes y trazabilidad:** Registro del origen, vigencia, fecha de corte, captura y hash de evidencia.
4. **Directorio de establecimientos sanitarios:** Catálogo de IPRESS activas con búsqueda y filtros por `UBIGEO`, sector y categoría.
5. **Georreferenciación confiable:** Visualización con **estados explícitos de confianza geográfica**, ocultando pines dudosos o inconsistentes.
6. **Biblioteca normativa:** Índice de metadatos y enlaces a normas oficiales con control humano de vigencia.
7. **Orientación ciudadana:** Guías informativas revisadas dentro de límites no clínicos estrictos *(el módulo de orientación sobre mordeduras y profilaxis antirrábica queda **pospuesto** fuera del alcance inicial de F2 y no está aprobado para desarrollo ni publicación en esta etapa; requerirá validación sanitaria y legal antes de cualquier publicación futura)*.
8. **Administración y actualización:** Backoffice de revisión humana, aprobaciones y auditoría de cambios.

## 3. Límites estrictos y no-objetivos

Para proteger a la ciudadanía y controlar riesgos legales y sanitarios, SANVIA **NO**:

- **No proporciona diagnóstico médico, triaje clínico excluyente ni prescripción terapéutica.**
- **No sustituye al personal sanitario, a la Línea 113 Salud ni a los canales oficiales de emergencia.**
- **No representa al MINSA, SUSALUD ni a ninguna entidad estatal.**
- **No garantiza disponibilidad en tiempo real de vacunas, citas ni horarios en una IPRESS concreta.**
- **No almacena cuentas ciudadanas, datos clínicos ni consultas/geolocalización personal en el MVP** (privacidad por diseño conforme a `Ley N.° 29733` y `D.S. N.° 016-2024-JUS`).
- **No incorpora servicios SaaS pagos obligatorios ni extrae fuentes sin licencia verificada** (`REUNIS`, `DIGEMID`, `GEOMINSA`/`GEOIDEP` sin autorización, fotografías `IMAGEN_1..3` de RENIPRESS).

## 4. Conclusiones principales de viabilidad (F1)

Según [docs/research/feasibility-report.md](./docs/research/feasibility-report.md):

- **Viabilidad del MVP:** **`VIABLE CON CONDICIONES`** bajo estrategia *OSS-first* y presupuesto inicial de **US\$0 en licencias**, reconociendo expresamente que **software gratuito no equivale a operación gratuita** (requiere hosting productivo proporcional, revisión editorial/sanitaria humana y cumplimiento legal).
- **Fuentes con base verificada para el MVP:** **RENIPRESS en PNDA (`SRC-01`, `ODC-By`)** filtrando `ESTADO = 'ACTIVO'` (`27,101` registros), corregido el mapeo `NORTE = Latitud` / `ESTE = Longitud` y aplicando `7` estados de confianza; **metadatos + enlaces a `Gob.pe/MINSA` (`SRC-04`)** respetando `robots.txt` y Art. 9.b del `D.L. N.° 822`; y evaluación de `DISTRITOS_LIMITES.zip` del **IGN (`ODC-By`, `2023-08-01`)** previa comprobación de cobertura `2026`.
- **Candidatos OSS evaluados (aún NO aprobados; pendientes de ADR en F2):** `Django` vs. `FastAPI`, `PostgreSQL + PostGIS + FTS` (y `SQLite` local), `Vue 3 + TypeScript`, `MapLibre GL JS` / `Leaflet` + `PMTiles` estático de Perú, `HTTPX` / `Requests` + `Beautiful Soup`, `Pydantic` + `pandas` + `pytest`, `django-simple-history` + `django-fsm-2` (+ evaluar `Wagtail`) y `QGIS` solo como herramienta offline de QA.
- **Restricciones legales y sanitarias críticas:** El módulo de orientación sobre mordeduras y profilaxis antirrábica queda **pospuesto** fuera del alcance inicial de F2 y, en cualquier fase futura, su publicación seguirá bloqueada hasta completar verificación normativa consolidada (`NTS N.° 131-MINSA/2017/DGIESP` + `RM N.° 1176-2023-MINSA`), revisión profesional sanitaria y validación legal de descargos. El **OCR masivo** también queda **pospuesto** hasta contar con revisión legal (`D.L. N.° 822` / `Ghostscript` `AGPL-3.0`) y benchmark en español, y toda integración sin licencia o autorización verificada queda excluida por ahora.

### Alcance inicial confirmado para F2 (`2026-12-03`)

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo | **POSPONER** |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

> **Alcance de esta confirmación:** Acota el diseño de F2, pero **no autoriza todavía la publicación de datos sanitarios, el piloto antirrábico ni la aprobación de un stack tecnológico**.

## 5. Principios rectores y metodología

1. **Basado en evidencia:** Diferenciar hechos verificados, inferencias, hipótesis y decisiones pendientes.
2. **Trazabilidad de extremo a extremo:** Toda ficha y norma publicada debe mostrar origen, fecha de corte y estado de revisión.
3. **Privacidad y seguridad por diseño:** Ver [SECURITY.md](./SECURITY.md) y [docs/research/legal-research.md](./docs/research/legal-research.md).
4. **OSS-first con decisiones formales (ADR):** Ninguna herramienta se integra sin ADR aprobado en F2 ([decision-register.md](./docs/decisions/decision-register.md)).
5. **Avance controlado por autorización expresa:** Ver [ROADMAP.md](./ROADMAP.md) y [CONTRIBUTING.md](./CONTRIBUTING.md).

## 6. Estado de transición F2 → F3 y condiciones pendientes

- **Hitos completados y verificados (`2026-12-04` a `2026-12-06`):**
  1. Exclusión permanente de `docs/research/source-samples/renipress-dcat-metadata.xml` vía `.gitignore` (copia local conservada).
  2. Respaldo Git de la línea base F0–F1 (`280b276`) y de la documentación reconciliada de F2 (`f503276af9af6de88bc7370d61dbeac57cd16bca`, `Apache-2.0` detectada en GitHub).
  3. **Aprobación expresa de `ADR-01`–`ADR-11`** (`DEC-11` el `2026-12-04`; `DEC-01`–`DEC-05`, `DEC-07`–`DEC-10`, `DEC-12`–`DEC-14`, **Paquete 1**, color **`#4DC6E2`** y **Opción 1 `SUSTITUIDO`** el `2026-12-06`), **cierre formal de F2** e **inicio autorizado de F3**.
- **Pendientes y compuertas que siguen abiertas durante F3:**
  1. **Controles manuales de seguridad en GitHub (PARCIAL — verificado `2026-12-08`):** Protección de `main` **activa** vía Ruleset `29032373` (`deletion`, `non_fast_forward`, `pull_request`) y `Dependency Graph` **activo**; pendientes de configuración/verificación autenticada del propietario: status check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` tras validar PR, *Secret Scanning*, *Secret scanning alerts*, *Push Protection* y *Dependabot alerts*.
  2. **Compuerta del IGN (DIFERIDA / BLOQUEADA para F4):** Descarga e inspección técnica local de `DISTRITOS_LIMITES.zip` (`ODC-By`) expresamente diferida; no descargar ni incorporar sin autorización posterior.
  3. **Restricciones operativas de F3:** El inicio de F3 autoriza estructurar y desarrollar el pipeline conforme a `ADR-01`–`ADR-11` en el siguiente bloque técnico, pero **no** autoriza desplegar servicios externos, asumir costes ni descargar datos no autorizados.

## 7. Documentación relacionada

- [README.md](./README.md) | [ROADMAP.md](./ROADMAP.md) | [ARCHITECTURE.md](./ARCHITECTURE.md) | [CHANGELOG.md](./CHANGELOG.md) | [LICENSE](./LICENSE)
- [SECURITY.md](./SECURITY.md) | [CONTRIBUTING.md](./CONTRIBUTING.md)
- [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md) | [docs/audits/F2-DECISION-REVIEW.md](./docs/audits/F2-DECISION-REVIEW.md) | [docs/decisions/owner-decision-brief.md](./docs/decisions/owner-decision-brief.md) | [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) | [ADR-01](./docs/decisions/ADR-01-software-license.md) | [ADR-02](./docs/decisions/ADR-02-backend-framework.md) | [ADR-03](./docs/decisions/ADR-03-database-engine.md) | [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) | [ADR-05](./docs/decisions/ADR-05-search-strategy.md) | [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) | [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) | [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) | [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) | [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) | [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)
- [docs/architecture/f2-design-report.md](./docs/architecture/f2-design-report.md) | [docs/architecture/data-model.md](./docs/architecture/data-model.md) | [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) | [docs/architecture/ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md) | [docs/architecture/deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md) | [docs/architecture/publication-and-retention-policy.md](./docs/architecture/publication-and-retention-policy.md)
- [docs/design-system/sanvia-design-system.md](./docs/design-system/sanvia-design-system.md) | [design-tokens.md](./docs/design-system/design-tokens.md) | [component-guidelines.md](./docs/design-system/component-guidelines.md) | [accessibility.md](./docs/design-system/accessibility.md) | [page-specifications.md](./docs/design-system/page-specifications.md)
- [docs/research/source-inventory.md](./docs/research/source-inventory.md) | [docs/research/legal-research.md](./docs/research/legal-research.md) | [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md) | [docs/research/geospatial-research.md](./docs/research/geospatial-research.md) | [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md) | [docs/research/feasibility-report.md](./docs/research/feasibility-report.md)
