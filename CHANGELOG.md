# Changelog — SANVIA

Este archivo registra cronológicamente los hitos relevantes del proyecto siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). **Todos los hitos bajo `[Unreleased]` corresponden exclusivamente a auditoría, investigación y gobernanza documental; todavía no existe implementación funcional ni código ejecutable.**

## [Unreleased]

### Transición F1 → F2 — Exclusión de muestra XML condicionada previa al respaldo Git (`2026-12-04`)
- **Changed**
  - [.gitignore](./.gitignore): añadida regla específica para excluir `docs/research/source-samples/renipress-dcat-metadata.xml` del respaldo público en Git (conservando la copia local sin eliminarla y sin ignorar el resto de `source-samples/`).
  - [docs/research/source-samples/README.md](./docs/research/source-samples/README.md), [docs/research/source-inventory.md](./docs/research/source-inventory.md), [docs/research/feasibility-report.md](./docs/research/feasibility-report.md) y [docs/research/legal-research.md](./docs/research/legal-research.md): sustituidos los enlaces relativos al archivo XML excluido por enlaces directos a la ficha oficial verificada en PNDA, aclarando que la copia local queda fuera del respaldo público por redistribución pendiente de autorización.

### Transición F1 → F2 — Conciliación documental posterior a `F1-COHERENCIA` (`2026-12-03`, respaldo Git aún pendiente del propietario)
- **Changed**
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): registrado el diferimiento expreso de **`DEC-11`** al **primer ADR de F2** por decisión del propietario (manteniendo `DEC-11` abierta, sin licencia seleccionada ni archivo `LICENSE` y conservando intacto el insumo técnico de `F1-02`); registrado el alcance inicial confirmado de F2.
  - [README.md](./README.md), [ROADMAP.md](./ROADMAP.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) y [ARCHITECTURE.md](./ARCHITECTURE.md): conciliados para reflejar **`DEC-11`** diferida al primer ADR de F2 y el **alcance inicial confirmado de F2** (`INCLUIR` directorio de establecimientos y biblioteca normativa con metadatos y enlaces oficiales; `POSPONER` orientación sobre mordeduras/profilaxis antirrábica y OCR masivo; `NO IMPLEMENTAR por ahora` integraciones sin licencia o autorización verificada), preservando F1 sin cierre formal, F2 `PENDIENTE DE AUTORIZACIÓN` y cero stack/ADRs aprobados.
  - [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md): sanitizadas todas las rutas absolutas locales que exponían el nombre de usuario del equipo mediante `[RUTA_LOCAL_REDACTADA]`, sin alterar hashes, comandos ni conclusiones técnicas.
- **Note**
  - No se realizó respaldo Git (`commit`/`push`), no se creó `LICENSE` ni ADRs, no se cerró formalmente F1 ni se inició F2.

### Fase F1 — Cierre administrativo y reconciliación documental (`2026-12-02`, pendiente de respaldo Git por el propietario)
- **Changed**
  - [docs/research/source-inventory.md](./docs/research/source-inventory.md): anonimizados dos datos de contacto públicos (correo nominal de la ficha PNDA de SUSALUD y número telefónico repetido citado como ejemplo de anomalía) preservando entidad, fuente y trazabilidad estadística.
  - [ROADMAP.md](./ROADMAP.md): actualizado el estado real de F0 (`Completada localmente`), F1 (`F1 SUPERADA CON CONDICIONES`, listando `INV-01` a `INV-05` y `F1-06`) y F2 (`PENDIENTE DE AUTORIZACIÓN`).
  - [README.md](./README.md) y [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md): actualizados con el estado de F1, veredicto de viabilidad (`VIABLE CON CONDICIONES`), enlaces a los seis entregables de investigación y aviso explícito de ausencia de producto funcional.
  - [ARCHITECTURE.md](./ARCHITECTURE.md): actualizada la línea base conceptual con los candidatos OSS evaluados en F1 (aún no aprobados) y las restricciones legales y de fuentes verificadas.
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): actualizados los estados de `DEC-01`–`DEC-14` con los insumos de F1, manteniendo todas las decisiones pendientes de ADR en F2 y `DEC-11` pendiente de decisión expresa del propietario.

### Fase F1 — Investigación y viabilidad (`2026-12-01` a `2026-12-02`, solo documentación e investigación)
- **Added**
  - `F1-06` (`2026-12-02`) — [docs/research/feasibility-report.md](./docs/research/feasibility-report.md): informe integral de viabilidad consolidando `INV-01` a `INV-05`, matriz de viabilidad en 12 áreas, propuesta de alcance MVP (`INCLUIR`/`POSPONER`/`NO DESARROLLAR`), análisis de 6 tipos de coste y condiciones para autorizar F2 (`F1 SUPERADA CON CONDICIONES`).
  - `F1-05` / `INV-05` (`2026-12-02`) — [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md): análisis del ecosistema peruano, desambiguación de *Convocatorias de Trabajo* (`convocatoriasdetrabajo.com`), 4 referentes internacionales (`NHS.uk`, `Healthdirect Australia`, `CNES`, `GOV.UK`) y soluciones OSS reutilizables (`Wagtail`, `django-simple-history`, `django-reversion`, `django-fsm-2`).
  - `F1-04` / `INV-03` (`2026-12-02`) — [docs/research/geospatial-research.md](./docs/research/geospatial-research.md): análisis empírico geoespacial de RENIPRESS (`483` clústeres duplicados, `20` desviaciones `>500 km`, confirmación `NORTE=Latitud`/`ESTE=Longitud`), límites oficiales IGN (`ODC-By`), políticas OSM/Nominatim, `PMTiles`, taxonomía de `7` estados de confianza y modelo conceptual de trazabilidad de `17` metadatos.
  - `F1-03` / `INV-02` (`2026-12-02`) — [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md): evaluación de `31` herramientas OSS en `10` categorías con versiones y licencias verificadas, `3` pruebas locales reversibles sin instalación (`pandas`, `Pydantic`, `SQLite FTS5`) y comparativa de `3` enfoques arquitectónicos.
  - `F1-02` / `INV-04` (`2026-12-02`) — [docs/research/legal-research.md](./docs/research/legal-research.md): investigación del marco jurídico peruano (`Ley 29733`/`D.S. 016-2024-JUS`, `TUO Ley 27806`/`D.S. 007-2024-JUS`, `D.L. 822`, `Ley 30096`, `Ley 26842`, `NTS 131-MINSA/2017`), licencias por fuente y evaluación comparativa de `DEC-11`.
  - `F1-01` / `INV-01` (`2026-12-01`) — [docs/research/source-inventory.md](./docs/research/source-inventory.md) y [docs/research/source-samples/README.md](./docs/research/source-samples/README.md) (junto con el resumen comparativo propio JSON `30-10` vs. `30-11-2026` de RENIPRESS y enlace oficial al metadato DCAT XML en PNDA, cuya copia local se excluyó del respaldo público el `2026-12-04`).

### Fase F0 — `BLOCK-00: Repository Audit & Project Initialization` (`2026-12-01`, pendiente de respaldo Git por el propietario)
- **Added**
  - [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ROADMAP.md](./ROADMAP.md), [ARCHITECTURE.md](./ARCHITECTURE.md), [docs/decisions/decision-register.md](./docs/decisions/decision-register.md), [.gitignore](./.gitignore), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md) y [CHANGELOG.md](./CHANGELOG.md).
- **Changed**
  - [README.md](./README.md): ampliado conservando el título original `# SANVIA`.
- **Preserved**
  - Historial previo en `main` (`2952dff` → `d48edbf`) y vínculo con `origin` conservados íntegramente.

---

## Historial inicial previo en `main` (verificado en auditoría)

- `d48edbf` (2026-12-01): `Rename project from 'salud-publica-platform' to 'SANVIA'` — actualización de `README.md` a `# SANVIA`.
- `2952dff` (2026-12-01): `Initial commit` — creación inicial de `README.md`.
