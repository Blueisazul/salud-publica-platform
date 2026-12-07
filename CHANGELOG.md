# Changelog — SANVIA

Este archivo registra cronológicamente los hitos relevantes del proyecto siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). **Los hitos de F0–F2 bajo `[Unreleased]` corresponden a auditoría, investigación, gobernanza y arquitectura aprobada; a partir de F3 (`2026-12-06`) se incorpora el backend `Django + DRF`, el pipeline offline con fixtures sintéticos y la validación real PostgreSQL 17/PostGIS 3.5 en GitHub Actions CI (`F3` continúa en estado `PARCIAL`), todavía sin producto público, sin conectores de fuentes reales y sin servicios desplegados.**

## [Unreleased]

### Fase F3 — Respaldo controlado de F3 y validación real PostgreSQL/PostGIS en CI (`2026-12-07`, F3 continúa `PARCIAL`)
- **Added**
  - [.github/workflows/backend-postgis-ci.yml](./.github/workflows/backend-postgis-ci.yml) (commits `acd850b` y `ace09ad`): workflow de GitHub Actions con contenedor efímero fijado por digest `postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6`, permisos mínimos `contents: read`, credenciales sintéticas de pruebas, disparadores `workflow_dispatch` y `push` acotado a rutas backend/CI en `main`.
- **Changed**
  - **Respaldo Git del primer bloque F3:** Publicados los `76` archivos exactos preparados en `F3-01` en `origin/main` mediante el commit `9af0ea9287e383661bbe161ee444adc622fed923` (`feat(backend): initialize F3 backend skeleton, 17 entities, and offline staging pipeline`), manteniendo excluidos `renipress-dcat-metadata.xml` y `.venv/`.
  - [backend/tests/integration_postgis/test_postgis_integration.py](./backend/tests/integration_postgis/test_postgis_integration.py): ampliada la suite real a `4` pruebas `@pytest.mark.postgis` (extensiones/tipos `geometry(4326)`/`ST_IsValid`/`ST_Contains`/`bbox`, `FTS spanish` + `sanvia_unaccent` + `pg_trgm`, `7` índices `GiST`/`GIN` + bloqueo SQL `UPDATE`/`DELETE` por trigger `trg_audit_event_append_only`, y ejecución real del ORM Django + `StagingIngestionPipeline` sobre PostgreSQL) con modo estricto `SANVIA_REQUIRE_POSTGIS=1` en CI.
  - [ROADMAP.md](./ROADMAP.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [CHANGELOG.md](./CHANGELOG.md) y [backend/README.md](./backend/README.md): actualizados con la evidencia real de ejecución en GitHub Actions run [`47889514632`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47889514632) (`conclusion: success`; `23/23` pruebas no espaciales + `4/4` pruebas PostgreSQL/PostGIS aprobadas, `0` fallidas, `0` omitidas; intento inicial [`47889159323`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47889159323) fallido por digest SHA-256 truncado y corregido en `ace09ad`).
- **Note**
  - F3 permanece en estado **`PARCIAL`** (conectores reales `SRC-01` RENIPRESS y `SRC-04` Gob.pe pendientes; compuerta IGN diferida para F4; controles manuales de GitHub pendientes del propietario; cero cambios sobre el PostgreSQL local de Windows).

### Fase F3 — Auditoría independiente del bloque inicial, endurecimiento de staging/auditoría y preparación de validación PostgreSQL/PostGIS (`2026-12-07`, resultado global `PARCIAL`; sin commit ni push)
- **Changed**
  - [backend/apps/ingestion/pipeline.py](./backend/apps/ingestion/pipeline.py): añadido rechazo explícito de fuentes inactivas o con `license_type = NO_VERIFICADA` (`UnverifiedSourceError`) y manejo de identificadores externos duplicados en un mismo lote mediante `ValidationIssue` (`DUPLICATE_EXTERNAL_RECORD_ID`) sin abortar la transacción.
  - [backend/apps/audit/models.py](./backend/apps/audit/models.py): reforzado `AppendOnlyAuditManager` bloqueando también `update_or_create()` y `bulk_create(..., update_conflicts=True)` en capa ORM.
  - [backend/apps/establishments/models.py](./backend/apps/establishments/models.py) y [backend/apps/documents/models.py](./backend/apps/documents/models.py): añadidas validaciones de longitud `UBIGEO` por nivel (`DEP`/`PROV`/`DIST`), exigencia de coordenadas en `GeographicLocation` cuando `is_mappable = True` y guarda anti-autopublicación en `DocumentVersion`.
  - [backend/apps/establishments/postgis_extensions.sql](./backend/apps/establishments/postgis_extensions.sql) y [backend/tests/integration_postgis/test_postgis_integration.py](./backend/tests/integration_postgis/test_postgis_integration.py): añadidos índices `PostgreSQL FTS` (`spanish` + `unaccent`), `pg_trgm` sobre `norm_number`, trigger PostgreSQL `trg_audit_event_append_only` + plantilla `REVOKE UPDATE, DELETE` y suite real de `3` pruebas `PostGIS`/`FTS`/`AuditEvent` (todas **`PENDIENTE` / omitidas** al comprobarse que el PostgreSQL `18.4` local carece de `postgis.control` y de base aislada autorizada).
  - [CHANGELOG.md](./CHANGELOG.md), [README.md](./README.md), [ARCHITECTURE.md](./ARCHITECTURE.md), [SECURITY.md](./SECURITY.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ROADMAP.md](./ROADMAP.md) y [backend/README.md](./backend/README.md): corregida la discrepancia documental que declaraba ausencia total de código pese a existir el primer bloque técnico local de F3 (`23` pruebas locales no espaciales aprobadas; `3` pruebas reales PostgreSQL/PostGIS omitidas; F3 continúa `PARCIAL`).

### Fase F3 — Primer bloque técnico: esqueleto backend `Django + DRF`, `17` entidades y pipeline offline de staging (`2026-12-06`, local Windows; sin commit/push, sin descargas reales y sin despliegues)
- **Added**
  - [pyproject.toml](./pyproject.toml), [.env.example](./.env.example), [backend/requirements.lock](./backend/requirements.lock) y [backend/README.md](./backend/README.md): entorno reproducible Python `3.13` con dependencias OSS aprobadas (`Django 6.1.4`, `djangorestframework 3.18.3`, `httpx 0.29.0`, `beautifulsoup4 4.15.0`, `pydantic 2.14.4`, `pytest 9.2.0`, `pytest-django 4.14.0`).
  - `backend/config/` y `backend/manage.py`: configuración modular por entorno (`base`, `local`, `test`, `production`) sin secretos en repositorio y endpoint técnico `GET /api/v1/health/` (sin publicación ciudadana).
  - `backend/apps/{sources,ingestion,establishments,documents,validation,audit}/`: implementación de las `17` entidades aprobadas en `docs/architecture/data-model.md`, migraciones iniciales `0001_initial.py`, cuatro dimensiones de estado documental + Opción 1 `SUSTITUIDO`, `AuditEvent` append-only y [postgis_extensions.sql](./backend/apps/establishments/postgis_extensions.sql) (pendiente de validación contra PostgreSQL + PostGIS reales).
  - `backend/apps/ingestion/connectors/` y `backend/apps/ingestion/pipeline.py`: contrato desacoplado `SourceConnector`, `PoliteHttpClient` (`User-Agent`, timeout, reintentos `429`/`5xx`/timeout máx. 3, concurrencia `1`/dominio, `robots.txt` + `>=5 s` `gob.pe`, `ETag`/`Last-Modified`/`304`, `SHA-256`), `SyntheticFixtureConnector` y `StagingIngestionPipeline`.
  - `backend/tests/`: fixtures sintéticos y suite `pytest` separada (`unit`, `models`, `connectors`, `idempotency`, `audit`, `postgis`) — `21` pruebas aprobadas localmente y `1` prueba real `PostGIS` omitida por falta de instancia PostgreSQL local.
- **Changed**
  - [.gitignore](./.gitignore): añadidas reglas de exclusión para entorno Python/Django/pytest (`.venv/`, `__pycache__/`, `.pytest_cache/`, etc.) preservando la exclusión de `renipress-dcat-metadata.xml`.
  - [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) y [ROADMAP.md](./ROADMAP.md): actualizado estado de F3 a **`En curso — PARCIAL`** (sin marcar F3 completa).

### Transición F2 → F3 — Formalización de decisiones aprobadas (`ADR-02`–`ADR-11`), cierre de F2 e inicio autorizado de F3 (`2026-12-06`, gobernanza y documentación; sin código, dependencias ni despliegues)
- **Changed**
  - [docs/decisions/ADR-02-backend-framework.md](./docs/decisions/ADR-02-backend-framework.md) a [ADR-11-publication-retention-and-traceability.md](./docs/decisions/ADR-11-publication-retention-and-traceability.md) y [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): formalizados como **`Aprobado`** por decisión expresa del propietario (`2026-12-06`): núcleo F3 (`Django + DRF`, `PostgreSQL + PostGIS`, `17` entidades en 3 capas + 4 dimensiones + `AuditEvent`, `HTTPX/BS4/Pydantic/pandas/pytest` + `Cron`/`Task Scheduler`/`GitHub Actions`), **Opción 1 para `SUSTITUIDO`** (`ADR-11`: ocultos por defecto en `/api/v1/documents`, consulta histórica vía `include_superseded=true` o relaciones normativas, advertencia `DOCUMENTO SUSTITUIDO — NO VIGENTE`, sucesora y `noindex`), geografía/búsqueda (`ADR-04`/`05`), `MapLibre GL JS + PMTiles` compacto `<25 MiB` + vista Lista (`ADR-10`), **Paquete 1** (`Vue 3 + TypeScript + Vite + Tailwind CSS v4` + `Cloudflare Pages/Workers + Render Free Web + Neon Free PostGIS + GitHub Actions`) y color principal **`#4DC6E2`** (reemplazando `#0F5C6E`).
  - [docs/design-system/sanvia-design-system.md](./docs/design-system/sanvia-design-system.md), [design-tokens.md](./docs/design-system/design-tokens.md), [component-guidelines.md](./docs/design-system/component-guidelines.md), [accessibility.md](./docs/design-system/accessibility.md) y [page-specifications.md](./docs/design-system/page-specifications.md): formalizado `#4DC6E2` como color principal (emparejado con `#121212` `9.36:1` en botones/superficies y derivado cian oscuro `#0E6B82` `6.10:1` para enlaces/foco sobre blanco conforme a WCAG 2.2 AA) y advertencia `DOCUMENTO SUSTITUIDO — NO VIGENTE`.
  - [docs/architecture/data-model.md](./docs/architecture/data-model.md), [deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md), [f2-design-report.md](./docs/architecture/f2-design-report.md), [publication-and-retention-policy.md](./docs/architecture/publication-and-retention-policy.md), [security-privacy-model.md](./docs/architecture/security-privacy-model.md), [ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md), [docs/audits/F2-DECISION-REVIEW.md](./docs/audits/F2-DECISION-REVIEW.md), [docs/decisions/owner-decision-brief.md](./docs/decisions/owner-decision-brief.md), [ARCHITECTURE.md](./ARCHITECTURE.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ROADMAP.md](./ROADMAP.md), [SECURITY.md](./SECURITY.md) y [README.md](./README.md): actualizados con el **cierre formal de F2** y el **inicio autorizado de F3**, manteniendo `DEC-06` pospuesta, descarga de `DISTRITOS_LIMITES.zip` (IGN) **diferida**, controles manuales de GitHub **pendientes**, y `renipress-dcat-metadata.xml` excluido.
- **Note**
  - Sin código implementado, sin dependencias instaladas, sin base de datos desplegada ni servicios operativos todavía.

### Fase F2 — `F2-DECISION-GATE`: Revisión técnica integral y paquete de decisiones para el propietario (`2026-12-06`, auditoría y documentación previa a la formalización)
- **Added**
  - [docs/audits/F2-DECISION-REVIEW.md](./docs/audits/F2-DECISION-REVIEW.md): auditoría consolidada de los 4 grupos de ADRs (`ADR-02`–`ADR-11`), verificación OSS-first contra fuentes primarias (`PyPI`/`npm`/`GitHub`, `2026-12-06`), análisis del paquete acoplado frontend/hosting (`ADR-07` + `ADR-08` + `ADR-10`), análisis de la decisión pendiente sobre documentos `SUSTITUIDO` (`ADR-11`) y revisión de seguridad y gobernanza.
  - [docs/decisions/owner-decision-brief.md](./docs/decisions/owner-decision-brief.md): paquete ejecutivo de decisión para el propietario con matriz consolidada de `ADR-02`–`ADR-11` clasificada por compuerta de fase (bloqueante F3 / pre-F4–F5 / paquete acoplado pre-F6–F9), paquetes tecnológicos coherentes (`Paquete 1` US\$0 sin tarjeta vs. `Paquete 2` producción estable) y lista compacta de aprobación.
- **Changed**
  - [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ROADMAP.md](./ROADMAP.md), [SECURITY.md](./SECURITY.md), [README.md](./README.md), [ARCHITECTURE.md](./ARCHITECTURE.md) y [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): actualizadas las referencias heredadas del estado anterior al respaldo para reflejar el commit remoto verificado **`f503276`** (`F1` cerrada y respaldada; `F2` en curso, no cerrada; `F3` `BLOQUEADA / NO INICIADA`; `ADR-01` aprobado y `ADR-02`–`ADR-11` propuestos).
- **Note**
  - Respaldo documental previo verificado en `origin/main` en el commit `f503276af9af6de88bc7370d61dbeac57cd16bca` (`docs(sanvia): back up reconciled F2 documentation`, `31` archivos, `Apache-2.0` detectada por GitHub, `renipress-dcat-metadata.xml` excluido). Los cambios de `F2-DECISION-GATE` se conservan locales para revisión del propietario (sin `commit` ni `push`).

### Fase F2 — Segunda Ola de Decisiones Arquitectónicas (`2026-12-05`, propuesta documental; sin código, sin despliegues y F3 bloqueada)
- **Added**
  - [docs/architecture/deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md): evaluación comparativa con fuentes primarias de alojamiento US\$0 en 5 categorías de coste (`Neon`, `Render`, `Supabase`, `Cloudflare Pages/Workers/R2`, `Oracle Always Free`, `Koyeb`, `PythonAnywhere`, `GitHub Actions`) y topologías bajo mismo dominio vs. dominios separados.
  - [docs/architecture/publication-and-retention-policy.md](./docs/architecture/publication-and-retention-policy.md): ciclo editorial de 9 etapas con diagrama Mermaid, matriz de estados y transiciones para normativa y establecimientos, política de hashes `SHA-256`, `AuditEvent` *append-only*, backups y protocolo de retirada de emergencia.
  - Cuatro ADRs técnicos en estado **`Propuesto`**: [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`), [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05` y `DEC-14`), [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`) y [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12` y `DEC-13`).
- **Changed**
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md), [ARCHITECTURE.md](./ARCHITECTURE.md), [docs/architecture/f2-design-report.md](./docs/architecture/f2-design-report.md), [ROADMAP.md](./ROADMAP.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) y [README.md](./README.md): actualizados con los `10` ADRs técnicos en estado `Propuesto` (`ADR-02`–`ADR-11`), manteniendo F2 en curso sin cierre, F3 bloqueada, `LICENSE`/`ADR-01` intactos y compuerta IGN sin ejecutar.
- **Note**
  - Sin instalaciones, sin descargas de datasets ni ZIP del IGN, sin creación de cuentas externas, sin cambios en GitHub y sin `commit` ni `push`.

### Fase F2 — `DEC-02`: Frontend Desacoplado, Sistema de Diseño SANVIA y Tailwind CSS v4 (`2026-12-04`, propuesta documental; sin instalación ni código funcional)
- **Added**
  - [docs/decisions/ADR-07-frontend-architecture.md](./docs/decisions/ADR-07-frontend-architecture.md): `ADR-07` en estado **`Propuesto`** para `DEC-02`, evaluando frontend desacoplado en monorepo bajo mismo dominio vía proxy inverso, comparando `Nuxt 4 + Vue 3 + TypeScript` (híbrido SSR/cliente recomendado), `Vue 3 + TypeScript + Vite` (respaldo estático) y `React 19 + TypeScript`, junto con `Tailwind CSS v4.3.5` (`@tailwindcss/vite`, `MIT`).
  - [docs/design-system/sanvia-design-system.md](./docs/design-system/sanvia-design-system.md), [design-tokens.md](./docs/design-system/design-tokens.md), [component-guidelines.md](./docs/design-system/component-guidelines.md), [accessibility.md](./docs/design-system/accessibility.md) y [page-specifications.md](./docs/design-system/page-specifications.md): sistema de diseño tokenizado en 5 capas inspirado en la estructura visual de referencia (adaptado a salud pública, corrigiendo `radius.md = 22369600px` a `14px`/`9999px`), paleta semántica con `24/24` pares validados matemáticamente contra WCAG 2.2 AA, guía de componentes con 7 estados interactivos, pruebas de aceptación WCAG 2.2 AA y especificación de páginas y 8 estados generales del MVP.
- **Changed**
  - [docs/architecture/ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md): añadida Sección 5 sobre comunicación frontend desacoplado ↔ API bajo mismo dominio, CORS/CSRF, cabeceras de seguridad, variables de entorno, caché HTTP, *rate limiting* y recuperación accesible ante errores de red.
  - [ARCHITECTURE.md](./ARCHITECTURE.md), [docs/decisions/ADR-02-backend-framework.md](./docs/decisions/ADR-02-backend-framework.md), [docs/architecture/f2-design-report.md](./docs/architecture/f2-design-report.md), [docs/decisions/decision-register.md](./docs/decisions/decision-register.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ROADMAP.md](./ROADMAP.md) y [README.md](./README.md): actualizados para reflejar el frontend independiente propuesto (`ADR-07` / `DEC-02`) y los enlaces a `docs/design-system/`.
- **Note**
  - `DEC-02` / `ADR-07` permanecen en estado `Propuesto`; Tailwind CSS está evaluado y especificado (no instalado); no existe aplicación frontend funcional ni se ejecutó `commit` o `push`.

### Fase F2 — Bloque Integral F2: Reconciliación, Arquitectura y Diseño del MVP (`2026-12-04`, solo diseño y documentación; sin código funcional ni stack aprobado)
- **Added**
  - [docs/architecture/f2-design-report.md](./docs/architecture/f2-design-report.md): informe integral de diseño F2 (reconciliación, estado observable de GitHub, inventario de respaldo con plan de commits, evaluación OSS C.1–C.6, patrón de conectores de adquisición, estrategia geoespacial e informe de no disponibilidad local de `DISTRITOS_LIMITES.zip` del IGN).
  - [docs/architecture/data-model.md](./docs/architecture/data-model.md): modelo de datos inicial en 17 entidades, diagrama ER Mermaid, separación crudo/normalizado/validado y reglas de calidad RENIPRESS y Biblioteca Normativa.
  - [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md): modelo de seguridad, RBAC, minimización de datos y matriz proporcional de amenazas del MVP.
  - [docs/architecture/ux-ui-and-api-contracts.md](./docs/architecture/ux-ui-and-api-contracts.md): flujos UX/UI del Directorio y Biblioteca Normativa y contratos REST `/api/v1/*`.
  - ADRs técnicos en estado **`Propuesto`** (`5`): [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`), [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`), [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`), [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`) y [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`).
- **Changed**
  - [CONTRIBUTING.md](./CONTRIBUTING.md): eliminada la nota obsoleta de F0 sobre licencia pendiente, reflejando `Apache-2.0` con enlaces a [LICENSE](./LICENSE) y [ADR-01](./docs/decisions/ADR-01-software-license.md).
  - [ARCHITECTURE.md](./ARCHITECTURE.md): consolidada la arquitectura propuesta del MVP con los 5 diagramas Mermaid exigidos (contexto, componentes, adquisición/validación, entidades y despliegue conceptual).
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md), [ROADMAP.md](./ROADMAP.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) y [README.md](./README.md): actualizados con los enlaces y estados de `ADR-02`–`ADR-06` (`Propuesto`) y `docs/architecture/`.
- **Note**
  - No se aprobó ningún ADR técnico, no se instalaron dependencias, no se implementó código funcional, no se modificó `DEC-11`/`LICENSE`, no se incluyó `renipress-dcat-metadata.xml` y no se realizó `commit` ni `push`.

### Fase F2 — `F2-DEC11`: Formalización de la licencia `Apache-2.0` (`2026-12-04`, gobernanza y documentación; sin implementación funcional)
- **Added**
  - [LICENSE](./LICENSE): incorporado el texto oficial íntegro de **Apache License, Version 2.0** (`https://www.apache.org/licenses/LICENSE-2.0.txt`, sin modificaciones ni titularidad de copyright inventada).
- **Changed**
  - [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md): actualizado a estado **`Aprobado`** (`2026-12-04`) registrando la adopción de `Apache-2.0` por decisión expresa del propietario, sus consecuencias y la conservación de `MIT` y `AGPL-3.0` como alternativas evaluadas no seleccionadas.
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): `DEC-11` actualizada a **`Aprobada (con ADR)`** con enlace a `ADR-01` y `LICENSE` (sin alterar los estados abiertos de `DEC-01`–`DEC-10` y `DEC-12`–`DEC-14`).
  - [README.md](./README.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [ARCHITECTURE.md](./ARCHITECTURE.md) y [ROADMAP.md](./ROADMAP.md): reconciliados para reflejar la adopción de `Apache-2.0` en `LICENSE`, preservando ausencia de stack aprobado, ausencia de software funcional, alcance MVP confirmado y controles de seguridad de GitHub a cargo manual del propietario.
- **Note**
  - Decisión de gobernanza y documentación únicamente (sin código funcional ni dependencias instaladas). No se creó archivo `NOTICE` por no existir aún código ni avisos de terceros aplicables. Cambios locales pendientes de revisión y commit/push por el propietario.

### Fase F1 → F2 — Respaldo Git verificado, cierre formal de F1, inicio formal de F2 y `ADR-01` propuesto (`2026-12-04`)
- **Added**
  - [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md): primer ADR de F2 en estado **`Propuesto`** dedicado a `DEC-11` (licencia del software SANVIA), comparando `Apache-2.0`, `MIT` y `AGPL-3.0` con verificación actualizada de licencias y separación código/datos/documentos/servicios (`DEC-11` permanece abierta y sin archivo `LICENSE`).
- **Changed**
  - **Respaldo Git verificado:** Línea base documental F0–F1 (`18` archivos) confirmada en `origin/main` mediante commit `280b2764604ba9ea796a68f9b292beef9bcff152` (`docs: preserve SANVIA F0-F1 baseline and research`), excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml` vía `.gitignore`.
  - [ROADMAP.md](./ROADMAP.md), [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md), [README.md](./README.md), [ARCHITECTURE.md](./ARCHITECTURE.md) y [docs/decisions/decision-register.md](./docs/decisions/decision-register.md): registrados el **cierre formal de F1** (preservando el veredicto histórico `VIABLE CON CONDICIONES` y todos los bloqueos de F3–F6), el **inicio formal de F2** con `ADR-01` (`Propuesto`) y el estado real de seguridad en GitHub (`main` `protected: false`; *Secret Scanning* y *Push Protection* pendientes de activación manual).
- **Note**
  - No se aprobó ninguna licencia, no se creó `LICENSE`, no se aprobó ningún stack tecnológico y no se implementó código funcional.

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
