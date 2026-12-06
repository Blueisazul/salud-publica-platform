# SANVIA

**SANVIA** es una plataforma independiente de orientación y acceso informativo a servicios públicos de salud del Perú. Busca transformar información oficial dispersa (establecimientos sanitarios, normativa y rutas de orientación) en información comprensible, verificable y trazable para la ciudadanía.

> **Estado actual:** Fase `F1 — Investigación y viabilidad` **`Cerrada formalmente`** (`2026-12-04`; veredicto histórico preservado: **`VIABLE CON CONDICIONES`**; línea base F0–F1 respaldada en `origin/main` en commit `280b276`). Fase `F2 — Arquitectura y diseño funcional` **`En curso`** (`2026-12-05`): **`ADR-01` aprobado (`DEC-11`: `Apache-2.0` en [LICENSE](./LICENSE))**; diseño completo del MVP, Sistema de Diseño SANVIA y **`ADR-02`–`ADR-11` en estado `Propuesto`** (pendientes de aprobación del propietario; **F3 bloqueada**).
> **Aviso importante:** Este repositorio contiene únicamente **auditoría, investigación, gobernanza y diseño arquitectónico propuesto**. **Todavía no existe producto funcional, código ejecutable, dependencias instaladas ni stack tecnológico definitivo aprobado.**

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
- [ARCHITECTURE.md](./ARCHITECTURE.md) — Arquitectura propuesta del MVP con 5 diagramas Mermaid (sin stack aprobado ni código implementado).
- [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) — Registro de decisiones `DEC-01`–`DEC-14` (`DEC-11` aprobada; `12` decisiones activas en `ADR-02`–`ADR-11` propuestas; `DEC-06` pospuesta).
- [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md) — `ADR-01` (**`Aprobado`**): licencia `Apache-2.0` (`DEC-11`).
- ADRs técnicos propuestos (`Estado: Propuesto`): [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`) | [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`) | [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`) | [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`) | [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`) | [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) (`DEC-02`) | [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`) | [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`) | [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`) | [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`).
- Diseño detallado F2 (`Estado: Propuesto`): [Informe Integral de Diseño F2](./docs/architecture/f2-design-report.md) | [Modelo de Datos](./docs/architecture/data-model.md) | [Seguridad y Privacidad](./docs/architecture/security-privacy-model.md) | [UX/UI y Contratos API](./docs/architecture/ux-ui-and-api-contracts.md) | [Despliegue US\$0](./docs/architecture/deployment-and-hosting-evaluation.md) | [Publicación y Conservación](./docs/architecture/publication-and-retention-policy.md).
- Sistema de Diseño SANVIA (`Estado: Propuesto`, Tailwind CSS v4 evaluado): [Sistema de Diseño](./docs/design-system/sanvia-design-system.md) | [Tokens](./docs/design-system/design-tokens.md) | [Componentes](./docs/design-system/component-guidelines.md) | [Accesibilidad WCAG 2.2 AA](./docs/design-system/accessibility.md) | [Especificación de Páginas](./docs/design-system/page-specifications.md).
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
