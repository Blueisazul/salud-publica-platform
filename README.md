# SANVIA

**SANVIA** es una plataforma independiente de orientación y acceso informativo a servicios públicos de salud del Perú. Busca transformar información oficial dispersa (establecimientos sanitarios, normativa y rutas de orientación) en información comprensible, verificable y trazable para la ciudadanía.

> **Estado actual:** Fase `F1 — Investigación y viabilidad` con veredicto **`F1 SUPERADA CON CONDICIONES`** *(no cerrada formalmente todavía; respaldo Git pendiente del propietario)*. Fase `F2 — Arquitectura y diseño funcional` **`PENDIENTE DE AUTORIZACIÓN`** *(no iniciada)*.
> **Aviso importante:** Este repositorio contiene únicamente **auditoría e investigación documental**. **Todavía no existe producto funcional, código ejecutable, dependencias instaladas ni arquitectura o stack tecnológico aprobados.**

## Límites del proyecto

SANVIA **no** diagnostica, prescribe ni realiza triaje clínico excluyente, **no** sustituye al personal sanitario ni a los canales oficiales de emergencia (como la **Línea 113 Salud**), **no** garantiza disponibilidad de vacunas o servicios en tiempo real y **no** representa al MINSA ni a SUSALUD.

## Alcance inicial confirmado para F2

El propietario confirmó el siguiente alcance inicial para el diseño de F2 *(sin autorizar todavía la publicación de datos, el piloto sanitario ni el inicio formal de F2)*:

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
- [ARCHITECTURE.md](./ARCHITECTURE.md) — Línea base conceptual y candidatos OSS evaluados (sin arquitectura implementada ni aprobada).
- [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) — Registro de decisiones abiertas `DEC-01`–`DEC-14` (incluida `DEC-11` diferida al primer ADR de F2).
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

**Abierta — selección diferida al primer ADR de F2 por decisión expresa del propietario (`DEC-11`).** Todavía no se ha seleccionado ni aprobado `Apache-2.0`, `MIT`, `AGPL-3.0` ni otra licencia, y no existe archivo `LICENSE` en el repositorio. La evaluación técnica comparativa de F1-02 se conserva como insumo en [docs/research/legal-research.md](./docs/research/legal-research.md) y su estado en [docs/decisions/decision-register.md](./docs/decisions/decision-register.md).
