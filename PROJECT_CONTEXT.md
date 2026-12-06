# Contexto del Proyecto — SANVIA

> **Estado del documento:** Actualizado el `2026-12-05` tras la **Segunda Ola de Decisiones Arquitectónicas de F2** (`ADR-01` aprobado para `DEC-11`; `ADR-02`–`ADR-11` en estado **`Propuesto`**; **F2 sigue en curso** y **F3 bloqueada**).
> **Última actualización:** 2026-12-05.

## 1. Identidad y estado de continuidad

- **Nombre del proyecto:** SANVIA
- **Repositorio GitHub:** [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) *(conserva el slug inicial; renombrado internamente a SANVIA en `d48edbf`)*.
- **Jurisdicción inicial verificada en F1:** Perú.
- **Estado por fases:**
  - **F0 (Auditoría e inicialización):** Completada y respaldada en `origin/main` (commit `280b276`).
  - **F1 (Investigación y viabilidad):** **`Cerrada formalmente (`2026-12-04`)`** — `6/6` entregables de investigación (`INV-01` a `INV-05` + `F1-06`) aceptados y respaldados en `origin/main` (commit `280b276`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml` del respaldo público); veredicto histórico preservado: **`VIABLE CON CONDICIONES`**.
  - **F2 (Arquitectura y diseño funcional):** **`En curso — pendiente de aprobación (`2026-12-05`)`** — [ADR-01](./docs/decisions/ADR-01-software-license.md) (`DEC-11`: `Apache-2.0`) **`Aprobado`**; diseño completo del MVP (`docs/architecture/*`, `docs/design-system/*`, [ARCHITECTURE.md](./ARCHITECTURE.md)) y **`10` ADRs técnicos** ([ADR-02](./docs/decisions/ADR-02-backend-framework.md)–[ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)) en estado **`Propuesto`** (`DEC-06` pospuesta). **F2 NO cerrada todavía.**
  - **F3–F9:** **F3 bloqueada / No iniciada** (sujeta a cierre formal de F2, aprobación de ADRs y compuertas).
- **Estado técnico real:** Sin código fuente implementado, sin dependencias de aplicación aprobadas o instaladas y sin stack tecnológico definitivo aprobado (`1` ADR de gobernanza/licencia aprobado; `10` ADRs técnicos en estado `Propuesto`; `0` ADRs de stack aprobados).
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

## 6. Estado de transición F1 → F2 y acciones pendientes

- **Hitos completados y verificados (`2026-12-04`):**
  1. Exclusión de `docs/research/source-samples/renipress-dcat-metadata.xml` del respaldo público vía `.gitignore` (copia local conservada; referencias enlazadas a la fuente oficial PNDA).
  2. Respaldo Git de la línea base F0–F1 (`18` archivos) publicado y verificado en `origin/main` (commit `280b2764604ba9ea796a68f9b292beef9bcff152`).
  3. **Cierre formal de F1** (preservando veredicto `VIABLE CON CONDICIONES` y bloqueos de F3–F6), **inicio formal de F2**, **aprobación expresa de `DEC-11` (`Apache-2.0`)** mediante [ADR-01](./docs/decisions/ADR-01-software-license.md) y [LICENSE](./LICENSE), actualización de [CONTRIBUTING.md](./CONTRIBUTING.md), entrega del **diseño completo propuesto del MVP** (`docs/architecture/*`, `docs/design-system/*`, `ADR-02`–`ADR-11` en estado `Propuesto`).
- **Acciones y compuertas pendientes del propietario antes de cerrar F2 y habilitar F3:**
  1. **Respaldo Git (riesgo activo sin respaldo remoto):** Revisar y ejecutar o autorizar `commit`/`push` de los archivos acumulados de F1-CIERRE y F2 (inventario en [f2-design-report.md](./docs/architecture/f2-design-report.md)).
  2. **Controles manuales de seguridad en GitHub:** Configurar protección de la rama `main` (`protected: false`), *Secret Scanning* y *Push Protection*.
  3. **Aprobación expresa de ADRs técnicos (`10`):** Decidir sobre `ADR-02`–`ADR-11` (`DEC-01`–`DEC-05`, `DEC-07`–`DEC-10`, `DEC-12`–`DEC-14`), especialmente la modalidad de alojamiento US\$0 (`ADR-08`), framework frontend (`ADR-07`) y librería cartográfica (`ADR-10`).
  4. **Compuerta de autorización del IGN:** Autorizar la descarga e inspección técnica local (fuera de Git) de `DISTRITOS_LIMITES.zip` (`ODC-By`) antes de activar validación punto-en-polígono en F4.
  5. **Cierre formal de F2 y autorización expresa de inicio de F3** (**F3 continúa bloqueada**).

## 7. Documentación relacionada

- [README.md](./README.md) | [ROADMAP.md](./ROADMAP.md) | [ARCHITECTURE.md](./ARCHITECTURE.md) | [CHANGELOG.md](./CHANGELOG.md) | [LICENSE](./LICENSE)
- [SECURITY.md](./SECURITY.md) | [CONTRIBUTING.md](./CONTRIBUTING.md)
- [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md) | [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) | [ADR-01](./docs/decisions/ADR-01-software-license.md) | [ADR-02](./docs/decisions/ADR-02-backend-framework.md) | [ADR-03](./docs/decisions/ADR-03-database-engine.md) | [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) | [ADR-05](./docs/decisions/ADR-05-search-strategy.md) | [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) | [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) | [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) | [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) | [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) | [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)
- [docs/architecture/f2-design-report.md](./docs/architecture/f2-design-report.md) | [docs/architecture/data-model.md](./docs/architecture/data-model.md) | [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) | [docs/architecture/ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md) | [docs/architecture/deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md) | [docs/architecture/publication-and-retention-policy.md](./docs/architecture/publication-and-retention-policy.md)
- [docs/design-system/sanvia-design-system.md](./docs/design-system/sanvia-design-system.md) | [design-tokens.md](./docs/design-system/design-tokens.md) | [component-guidelines.md](./docs/design-system/component-guidelines.md) | [accessibility.md](./docs/design-system/accessibility.md) | [page-specifications.md](./docs/design-system/page-specifications.md)
- [docs/research/source-inventory.md](./docs/research/source-inventory.md) | [docs/research/legal-research.md](./docs/research/legal-research.md) | [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md) | [docs/research/geospatial-research.md](./docs/research/geospatial-research.md) | [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md) | [docs/research/feasibility-report.md](./docs/research/feasibility-report.md)
