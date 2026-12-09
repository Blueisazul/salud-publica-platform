# SANVIA

**SANVIA** es una plataforma independiente de orientación y acceso informativo a servicios públicos de salud del Perú. Busca transformar información oficial dispersa (establecimientos sanitarios, normativa y rutas de orientación) en información comprensible, verificable y trazable para la ciudadanía.

> **Estado actual:** Fases `F0` (`280b276`), `F1` (`VIABLE CON CONDICIONES`, `280b276`/`f503276`) y `F2` (`Cerrada formalmente`, `6df20a7`, `ADR-01`–`ADR-11` aprobados) completadas. Fase **`F3 — Adquisición y procesamiento`** en estado **`PARCIAL`** (`2026-12-08`, alcance técnico **`COMPLETADA Y VERIFICADA`**): base backend (`9af0ea9`), conector real `SRC-01` RENIPRESS (`24cca7a`), conector controlado `SRC-04` Gob.pe/MINSA (`ac631b6`, modo `METADATA_AND_LINK`) y bloque `F3-06` (`f9d0e67`: promoción controlada con revisión humana, reprocesamiento factual `SRC-04`, Admin solo lectura y frescura `DEC-14`) respaldados en `origin/main` y validados en GitHub Actions con PostgreSQL `17` + PostGIS `3.5` (run [`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279), `15/15` pasos en `success`; ver [backend/README.md](./backend/README.md) y [F3-05-closure-audit.md](./docs/audits/F3-05-closure-audit.md)).
> **Aviso importante:** **Todavía no existe producto público, frontend, publicación ciudadana ni servicios desplegados.** La protección de `main` está activa vía Ruleset `29032373`; F3 permanece **`PARCIAL`** a la espera de validar y fusionar el PR con el workflow `pull_request` y documentación de cierre ([F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md)), configurar el status check obligatorio y confirmar *Secret Protection*/*Dependabot* en GitHub UI. F4 sigue **`NO INICIADA`**.

## Límites del proyecto

SANVIA **no** diagnostica, prescribe ni realiza triaje clínico excluyente, **no** sustituye al personal sanitario ni a los canales oficiales de emergencia (como la **Línea 113 Salud**), **no** garantiza disponibilidad de vacunas o servicios en tiempo real y **no** representa al MINSA ni a SUSALUD.

## Alcance inicial confirmado para F2

El propietario confirmó el siguiente alcance inicial para el diseño de F2 *(sin autorizar todavía la publicación de datos sanitarios, el piloto antirrábico ni la aprobación de un stack tecnológico)*:

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo | **POSPONER** |
| Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

## Documentación del proyecto

### Gobernanza y línea base (F0)
- [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) — Identidad, visión, límites, estado de viabilidad y condiciones para F2.
- [ROADMAP.md](./ROADMAP.md) — Fases `F0`–`F9`, estados verificados, entregables y criterios de aceptación.
- [ARCHITECTURE.md](./ARCHITECTURE.md) — Arquitectura aprobada del MVP con 5 diagramas Mermaid y estado real de avance en F3 (sin producto público ni servicios desplegados).
- [backend/README.md](./backend/README.md) — Documentación técnica del primer bloque F3 (esqueleto `Django + DRF`, `17` entidades, contrato `SourceConnector`, pruebas locales e instrucciones PostgreSQL/PostGIS).
- [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) — Registro de decisiones `DEC-01`–`DEC-14` (`13` aprobadas en `ADR-01`–`ADR-11`; `DEC-06` pospuesta).
- [docs/decisions/owner-decision-brief.md](./docs/decisions/owner-decision-brief.md) | [docs/audits/F2-DECISION-REVIEW.md](./docs/audits/F2-DECISION-REVIEW.md) — Paquete de resolución y auditoría técnica de decisiones F2 (`F2-DECISION-GATE`).
- ADRs aprobados (`Estado: Aprobado`): [ADR-01](./docs/decisions/ADR-01-software-license.md) (`DEC-11`) | [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`) | [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`) | [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`) | [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`) | [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`) | [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) (`DEC-02`, Paquete 1 + `#4DC6E2`) | [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, Paquete 1) | [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`) | [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`) | [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`, Opción 1 `SUSTITUIDO`).
- Diseño detallado F2 (`Estado: Aprobado`, sin implementación todavía): [Informe Integral de Diseño F2](./docs/architecture/f2-design-report.md) | [Modelo de Datos](./docs/architecture/data-model.md) | [Seguridad y Privacidad](./docs/architecture/security-privacy-model.md) | [UX/UI y Contratos API](./docs/architecture/ux-ui-and-api-contracts.md) | [Despliegue US\$0](./docs/architecture/deployment-and-hosting-evaluation.md) | [Publicación y Conservación](./docs/architecture/publication-and-retention-policy.md).
- Sistema de Diseño SANVIA (`Estado: Aprobado`, Tailwind CSS v4 + color principal `#4DC6E2`, sin instalación todavía): [Sistema de Diseño](./docs/design-system/sanvia-design-system.md) | [Tokens](./docs/design-system/design-tokens.md) | [Componentes](./docs/design-system/component-guidelines.md) | [Accesibilidad WCAG 2.2 AA](./docs/design-system/accessibility.md) | [Especificación de Páginas](./docs/design-system/page-specifications.md).
- [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md) — Auditoría técnica inicial del repositorio y matriz de riesgos.
- [SECURITY.md](./SECURITY.md) | [CONTRIBUTING.md](./CONTRIBUTING.md) | [CHANGELOG.md](./CHANGELOG.md)

### Investigación y viabilidad (F1)
- [docs/research/source-inventory.md](./docs/research/source-inventory.md) — `INV-01` (`F1-01`): inventario y verificación de `16` fuentes oficiales peruanas + [muestras RENIPRESS](./docs/research/source-samples/README.md).
- [docs/research/legal-research.md](./docs/research/legal-research.md) — `INV-04` (`F1-02`): marco jurídico peruano, licencias, privacidad y evaluación comparativa de `DEC-11`.
- [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md) — `INV-02` (`F1-03`): evaluación de `31` herramientas OSS y enfoques arquitectónicos proporcionales.
- [docs/research/geospatial-research.md](./docs/research/geospatial-research.md) — `INV-03` (`F1-04`): calidad espacial de RENIPRESS, límites oficiales IGN, OSM/`PMTiles` y trazabilidad.
- [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md) — `INV-05` (`F1-05`): ecosistema peruano, referentes internacionales y soluciones OSS reutilizables.
- [docs/research/feasibility-report.md](./docs/research/feasibility-report.md) — `F1-06`: informe integral de viabilidad, propuesta de alcance MVP y condiciones para F2.

## Licencia

El código fuente de SANVIA se licencia bajo **Apache License 2.0 (`Apache-2.0`)**, formalizada con el texto oficial íntegro en [LICENSE](./LICENSE) y aprobada por decisión expresa del propietario el `2026-12-04` en [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md) (`DEC-11` en [docs/decisions/decision-register.md](./docs/decisions/decision-register.md)). Esta licencia aplica exclusivamente al código fuente de SANVIA; los conjuntos de datos oficiales (`ODC-By`, `ODbL`), documentos normativos (`D.L. N.° 822`) y servicios externos conservan sus propias licencias y condiciones de uso.
