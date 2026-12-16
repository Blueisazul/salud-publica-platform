# Arquitectura del MVP — SANVIA (Diseño Aprobado F2)

> **Estado arquitectónico actual (`2026-12-12`):** **DISEÑO F2 CERRADO FORMALMENTE (`2026-12-06`, `ADR-01`–`ADR-11` APROBADOS), FASE F3 `COMPLETADA Y VERIFICADA` (`2026-12-09`) Y FASE F4 `PARCIAL` (`F4-01` `COMPLETADA Y VERIFICADA`; `F4-02` `COMPLETADA Y VERIFICADA` en `origin/main` `294772a` con [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md) + respaldo documental en [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4); `F4-03` auditoría IGN `APTA CON LIMITACIONES` [`ODC-By 1.0`, `99.95%`] e integración PostGIS `COMPLETADA Y VERIFICADA` en `main` (`d6ffc96`, [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5), CI post-merge `48924357343` `8/8` PostGIS `PASSED`, validación `1,891/1,891` `48922136225` e inspección visual QGIS `3.44.16-Solothurn` LTR); `SANVIA_PUBLIC_CATALOG_ENABLED = False`, `DECLARADA_EN_PERU` no mapeable, SIN PRODUCTO PÚBLICO, SIN FRONTEND NI SERVICIOS DESPLEGADOS).**
> - **Licencia aprobada (`DEC-11`):** **`Apache-2.0`** ([ADR-01](./docs/decisions/ADR-01-software-license.md), [LICENSE](./LICENSE)).
> - **ADRs técnicos en estado `Aprobado` (`10`, `2026-12-06`):** [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`), [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`), [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`, IGN diferido), [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`), [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`), [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) (`DEC-02`, Paquete 1 + `#4DC6E2`), [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, Paquete 1 / `Topología A`), [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`), [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`, `MapLibre GL JS + PMTiles` `<25 MiB` + Lista) y [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`, Opción 1 `SUSTITUIDO`).
> - **Documentación detallada de diseño F2 (`Aprobado`):** [Informe Integral de Diseño F2](./docs/architecture/f2-design-report.md) | [Modelo de Datos](./docs/architecture/data-model.md) | [Modelo de Seguridad y Privacidad](./docs/architecture/security-privacy-model.md) | [UX/UI y Contratos API](./docs/architecture/ux-ui-and-api-contracts.md) | [Evaluación de Despliegue US\$0](./docs/architecture/deployment-and-hosting-evaluation.md) | [Política de Publicación y Conservación](./docs/architecture/publication-and-retention-policy.md) | [Sistema de Diseño SANVIA (`#4DC6E2`)](./docs/design-system/sanvia-design-system.md) | [Paquete de Decisión](./docs/decisions/owner-decision-brief.md).

---

## 1. Estado real verificado y alcance confirmado del MVP

Comprobado en el repositorio local y remoto (`origin/main` @ `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c`, auditoría `F4-02-CIERRE` el `2026-12-10`):
- **Estado técnico real:**
  - **F3 (`COMPLETADA Y VERIFICADA`, `2026-12-09`, [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) `da8ad25` + [PR `#2`](https://github.com/Blueisazul/salud-publica-platform/pull/2) `6df66b1`, [F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md)):** Implementado y validado en [backend/](./backend/README.md) el motor completo de F3 (`Django 6.1.4 + DRF 3.18.3`, `17` entidades aprobadas, `SourceConnector`, `PoliteHttpClient`, conectores `SRC-01` RENIPRESS y `SRC-04` Gob.pe/MINSA en modo `METADATA_AND_LINK`, `StagingIngestionPipeline`, `StagingPromotionService` con conciliación protectora de campos curados y reversibilidad auditable, reprocesamiento factual `SRC-04` sin HTML/PDFs, endurecimiento solo lectura de `EvidenceAdmin`/`IngestionRunAdmin`/`AuditEventAdmin` y comprobación de frescura `DEC-14`), con validación CI PostgreSQL 17 + PostGIS 3.5 en `push` ([`48087729279`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48087729279)), `pull_request` ([`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442) / [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268)) y post-merge ([`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003), `15/15` pasos `success`), Ruleset `29032373` (`Protect main` + check obligatorio CI) y `Dependency Graph` verificados vía API y controles de seguridad confirmados por el propietario.
  - **F4 (`PARCIAL`, `2026-12-13`, [F4-readiness-audit.md](./docs/audits/F4-readiness-audit.md) + [F4-02-CIERRE-AUDIT.md](./docs/audits/F4-02-CIERRE-AUDIT.md) + [F4-03-ign-territorial-audit.md](./docs/audits/F4-03-ign-territorial-audit.md)):** `F4-01` (`COMPLETADA Y VERIFICADA`); `F4-02` **`COMPLETADA Y VERIFICADA`** en `origin/main` (`294772a` + respaldo documental [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) `00f2f73`); **`F4-03` (`COMPLETADA Y VERIFICADA`, `2026-12-12`)** integrada en `main` (`d6ffc96`, [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) + respaldo documental [PR `#6`](https://github.com/Blueisazul/salud-publica-platform/pull/6) `6158022`) incorporando `ign_shapefile.py`, `IgnTerritorialImportService`, `PostgisSpatialCorroborationService` (`ST_Contains`/`ST_Covers`, `160109` en `NO_COVERAGE`), migración aditiva `0004`, constraint `chk_admin_area_geom_srid_4326`, comandos CLI (`import_ign_territorial_limits`, `corroborate_establishments_spatial`, `validate_ign_territorial_postgis`), CI post-merge [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343) (`69 passed, 2 skipped` + `8/8` `@pytest.mark.postgis` `PASSED`), validación de los `1,891/1,891` polígonos reales en PostGIS `3.5` ([`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225)) e inspección visual aprobada en QGIS `3.44.16-Solothurn` LTR + GDAL `3.13.3`.
  - **F4 (`F4-04` — API de consulta del directorio de establecimientos, `COMPLETADA Y VERIFICADA`, `2026-12-14`, [PR `#7`](https://github.com/Blueisazul/salud-publica-platform/pull/7) `99b4a2b`):** Integrada en `main` con CI post-merge [`49408147487`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49408147487) (`success`): `GET /api/v1/establishments`, `GET /api/v1/establishments/{cod_ipress}` y `GET /api/v1/establishments/locations` (`GeoJSON FeatureCollection` `EPSG:4326` con `bbox` PostGIS y FTS/`sanvia_unaccent`/`pg_trgm`), lista blanca estricta, RFC 7807, `4` consultas SQL constantes y throttling anónimo `60/min` (`LocMemCache`, limitación por proceso documentada), manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False`.
  - **F4 (`F4-05` — Frontend ciudadano independiente del directorio, `COMPLETADA Y VERIFICADA`, `2026-12-15`, [PR `#8`](https://github.com/Blueisazul/salud-publica-platform/pull/8) `9b094e8`):** Integrado en `main` con ambos workflows post-merge en verde ([`49432602906`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49432602906) frontend y [`49432602733`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49432602733) backend): `Vue 3 + TypeScript + Vite + Tailwind CSS v4`, lista accesible WCAG 2.2 AA y mapa `MapLibre GL JS` diferido con adaptador `PMTiles` desacoplado; generación y validación reproducible de `peru.pmtiles` (`22.32 MiB < 25 MiB`, `z0–z10`, `ODbL 1.0`) verificada en [F4-pmtiles-cartography-audit.md](./docs/audits/F4-pmtiles-cartography-audit.md) (sin desplegar ni publicar).
  - **F5 (Biblioteca documental y gestión normativa, `COMPLETADA Y VERIFICADA`, `2026-12-15`, [PR `#13`](https://github.com/Blueisazul/salud-publica-platform/pull/13) `3a21ca9`):** Integrada en `main` con ambos workflows post-merge en verde ([`49553860839`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860839) backend `83 passed` + `10/10` PostGIS/FTS y [`49553860745`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860745) frontend `19/19` Vitest + `axe-core`). Reutiliza las `4` entidades documentales aprobadas (`17` totales, `0` migraciones y `0` dependencias nuevas): Admin solo lectura en `backend/apps/documents/admin.py`, `DocumentEditorialService` (`editorial.py`), API REST v1 de solo lectura (`/api/v1/documents`, `/api/v1/documents/{id}`) sobre índices PostgreSQL FTS existentes (`idx_document_fts`, `idx_document_title_trgm`, `idx_document_norm_number_trgm`) con Opción 1 `ADR-11` (`SUSTITUIDO` + `X-Robots-Tag: noindex`) y vistas `/normativa` + `/normativa/:id` en `frontend/`, manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False`.
  - **Pendientes vigentes conservados:** decisión y autorización de alojamiento de `peru.pmtiles` (`Cloudflare Pages` `ADR-08`), revisión editorial de datos reales en staging/Capa 2, evaluación de la rama UX/UI independiente y alertas Dependabot de `frontend/`, investigación/validación normativa y profesional previa antes de iniciar `F6`, advertencia no bloqueante de Node.js 20 en `actions/checkout@v4`/`actions/setup-python@v5`, provisión SQL `REVOKE` DBA en F9 y `0` endpoints públicos activos (`SANVIA_PUBLIC_CATALOG_ENABLED = False`) ni servicios desplegados.
- **Alcance estricto del MVP (confirmado por el propietario):**

| Componente | Decisión confirmada |
| :--- | :--- |
| Directorio de establecimientos sanitarios | **INCLUIR** |
| Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
| Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
| OCR masivo | **POSPONER** |
| IA conversacional / RAG y fuentes sin licencia verificada (`GEOMINSA`, `GEOIDEP`, `REUNIS`, `DIGEMID`, `IMAGEN_1..3`) | **NO IMPLEMENTAR por ahora** |

---

## 2. Diagrama 1 — Contexto del sistema

```mermaid
flowchart LR
    Citizen["Ciudadanía (acceso anónimo, sin cuentas ni PII)"]
    Admin["Equipo curador / validador (acceso autenticado RBAC)"]
    SANVIA["SANVIA MVP (Directorio IPRESS + Biblioteca Normativa)"]
    RENIPRESS["PNDA / SUSALUD RENIPRESS (SRC-01, ODC-By)"]
    GOBPE["Gob.pe MINSA Normas (SRC-04, metadatos + enlaces)"]
    IGN["PNDA / IGN Límites (ODC-By, pendiente inspección local)"]
    EXT["Servicios Oficiales Externos (Línea 113, SIS, EsSalud, DIGEMID)"]

    Citizen -->|"Consulta pública (solo lectura)"| SANVIA
    Admin -->|"Revisión humana, aprobación y auditoría"| SANVIA
    RENIPRESS -->|"Snapshot CSV mensual + DCAT XML"| SANVIA
    GOBPE -->|"Metadatos HTML corteses (robots.txt)"| SANVIA
    IGN -.->|"Límites territoriales (compuerta F3/F4)"| SANVIA
    SANVIA -->|"Derivación y enlaces oficiales externos"| EXT
```

---

## 3. Diagrama 2 — Arquitectura de componentes (frontend desacoplado + backend monolito modular)

Siguiendo la directriz expresa del propietario (`DEC-02` / [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md)), el **frontend ciudadano es una aplicación independiente** que consume únicamente la API REST `/api/v1/*`, mientras el **backend opera como monolito modular** con administración interna aislada (`Django Admin`, aprobado en `ADR-02`) y proceso batch de ingesta separado:

```mermaid
flowchart TD
    subgraph Frontend["Frontend Ciudadano Independiente (Aprobado Paquete 1: Vue 3 + TS + Vite + Tailwind CSS v4)"]
        UI["1. Presentación Ciudadana y Sistema de Diseño (solo lectura)"]
        MAP["Isla Cliente de Mapa Interactivo (MapLibre GL JS + PMTiles compacto)"]
    end

    subgraph Backend["Backend Monolito Modular (Aprobado: Django + DRF)"]
        API["2. API REST v1 (/api/v1/*) y Servicios de Aplicación"]
        ADM["3. Backoffice de Administración Aislado (RBAC)"]
        EST["4. Catálogo de Establecimientos"]
        DOC["5. Biblioteca Documental"]
        SRC["6. Registro de Fuentes"]
        QA["8. Calidad y Validación"]
        GEO["9. Geografía y Confianza"]
        AUD["10. Auditoría y Trazabilidad"]
        SEC["11. Seguridad y Permisos"]
    end

    subgraph Batch["Proceso Batch Aislado (CLI / Scheduler)"]
        ING["7. Ingesta y Conectores Independientes"]
    end

    DB[("PostgreSQL + PostGIS + FTS")]
    TILES[("Archivo Estático PMTiles Perú")]

    UI -->|"JSON REST /api/v1/*"| API
    UI --> MAP
    MAP -->|"HTTP Range"| TILES
    API --> EST
    API --> DOC
    API --> SRC
    API --> GEO
    ADM --> QA
    ADM --> EST
    ADM --> DOC
    ADM --> AUD
    ING --> SRC
    ING --> QA
    ING --> DB
    EST --> DB
    DOC --> DB
    GEO --> DB
    AUD --> DB
    SEC -.-> API
    SEC -.-> ADM
```

---

## 4. Diagrama 3 — Flujo de adquisición, calidad y validación humana

Los conectores **nunca** escriben ni publican directamente en el catálogo ciudadano:

```mermaid
flowchart LR
    S["Fuente Oficial Verificada (SRC-01 / SRC-04)"]
    C["Conector Independiente (HTTPX + BS4 / pandas)"]
    R["IngestionRun + Evidence (Hash SHA-256 + Capa Cruda)"]
    V["Validación Determinista (Pydantic + Reglas Espaciales y Clústeres)"]
    I["Cola ValidationIssue (Anomalías, Clústeres, Vigencias)"]
    H["Revisión Humana (Review + AuditEvent)"]
    P["Catálogo Ciudadano Publicado (Solo ACTIVO / PUBLICADO)"]

    S --> C
    C --> R
    R --> V
    V -->|"Incidencias críticas / normas nuevas"| I
    I --> H
    H -->|"Aprobado"| P
    V -->|"Lote sin bloqueos críticos (sujeto a aprobación)"| H
```

---

## 5. Diagrama 4 — Resumen del modelo de entidades

*(Especificación completa de las 17 entidades y reglas en [docs/architecture/data-model.md](./docs/architecture/data-model.md) y [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md)).*

```mermaid
erDiagram
    Source ||--o{ SourceResource : "expone"
    SourceResource ||--o{ IngestionRun : "ejecuta"
    IngestionRun ||--o{ Evidence : "produce"
    Organization ||--o{ Establishment : "administra"
    EstablishmentType ||--o{ Establishment : "clasifica"
    AdministrativeArea ||--o{ Address : "ubica"
    Establishment ||--o{ Address : "tiene"
    Establishment ||--o{ GeographicLocation : "tiene"
    Organization ||--o{ Document : "emite"
    Document ||--o{ DocumentVersion : "versiona"
    DocumentVersion ||--o{ DocumentSource : "enlaza"
    Document ||--o{ NormativeRelationship : "relaciona"
    IngestionRun ||--o{ ValidationIssue : "detecta"
    ValidationIssue ||--o{ Review : "resuelve"
    Review ||--o{ AuditEvent : "audita"
```

---

## 6. Diagrama 5 — Despliegue conceptual (mismo dominio vía proxy inverso, presupuesto US\$0)

```mermaid
flowchart TB
    Browser["Navegador Ciudadano / Móvil (HTTPS)"]
    AdminUser["Curador / Administrador (HTTPS + 2FA)"]

    subgraph Hosting["Entorno Aprobado Paquete 1 / Topología A bajo Mismo Dominio (ADR-08, sin desplegar todavía)"]
        Proxy["Cloudflare Workers Proxy TLS + Cabeceras CSP/HSTS + Rate Limit"]
        Front["Frontend Ciudadano Estático (Cloudflare Pages: Vue 3 + TS + Vite + Tailwind v4)"]
        App["Backend API REST /api/v1/* + Admin Aislado /admin/* (Render Free Web)"]
        Cron["Planificador Periódico (GitHub Actions / Cron)"]
        Static["Almacenamiento Estático (Fuentes Inter + PMTiles compacto <25 MiB con HTTP Range)"]
        PG[("Neon Free: PostgreSQL + PostGIS + FTS")]
        Backup[("Respaldos Cifrados Periódicos pg_dump")]
    end

    Browser --> Proxy
    AdminUser --> Proxy
    Proxy -->|"/*"| Front
    Proxy -->|"/api/v1/* y /admin/*"| App
    Proxy -->|"/tiles/* y assets"| Static
    Front -->|"SSR interno /api/v1/*"| App
    App --> PG
    Cron --> PG
    PG --> Backup
```

> **Advertencia de realismo presupuestal ([ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) / [deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md), `Aprobado` bajo Paquete 1 — sin desplegar todavía):** Software libre (US\$0 en licencias) **no** equivale a alojamiento gratuito ilimitado. El **Paquete 1 (`Topología A`, estrictamente US\$0 sin tarjeta)** aprobado el `2026-12-06` opera bajo restricciones reales documentadas: arranques en frío de `~50–60 s` en `Render Free`, límite de `25 MiB` por archivo en `Cloudflare Pages` (que requiere `PMTiles` compacto y vista Lista accesible), `10 ms` CPU en `Cloudflare Workers` y `1 GB` / `100 CU-h/mes` en `Neon Free`. La migración futura a `Topología B` queda documentada como contingencia si se superan estos umbrales.

---

## 7. Stack arquitectónico aprobado (`2026-12-06`; núcleo backend y pruebas instalados localmente en `.venv` durante F3)

| Capa / Función | Decisión aprobada (`Aprobado`) | Alternativa evaluada / contingencia | Decisión (`decision-register.md`) |
| :--- | :--- | :--- | :---: |
| **Backend y backoffice** | Monolito modular **`Django` + `DRF`** (API REST + Admin aislado) | `FastAPI` + `SQLAlchemy` + `Alembic` | `DEC-01` ([ADR-02](./docs/decisions/ADR-02-backend-framework.md)) |
| **Frontend ciudadano, estilos y color** | **Paquete 1:** **`Vue 3 + TypeScript + Vite + Tailwind CSS v4`** + color principal **`#4DC6E2`** | `Nuxt 4` SSR (ruta evolutiva futura en `Topología B`) | `DEC-02` ([ADR-07](./docs/decisions/ADR-07-frontend-architecture.md)) |
| **Base de datos** | **`PostgreSQL` + `PostGIS`** (+ `SQLite` dev/tests locales Windows) | `PostgreSQL` sin `PostGIS` | `DEC-03` ([ADR-03](./docs/decisions/ADR-03-database-engine.md)) |
| **Despliegue US\$0** | **Paquete 1 (`Topología A`, sin tarjeta):** `Cloudflare Pages/Workers` + `Render Free Web` + `Neon Free PostGIS` + `GitHub Actions` *(sin desplegar)* | `Topología B` (VPS Linux `Cat. 4` o micro-VPS ~US\$4–6/mes) | `DEC-04` ([ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md)) |
| **Adquisición y actualización** | **`HTTPX` + `BeautifulSoup4` + `Pydantic` + `pandas` + `pytest`** + `Cron`/`Task Scheduler`/`GitHub Actions` | `Requests`; `Scrapy`/`Playwright`/`Celery`/`APScheduler` descartados en MVP | `DEC-05`, `DEC-14` ([ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md)) |
| **Procesamiento / OCR** | **`POSPUESTO`** (`pypdf`+`pdfplumber` solo si aplica; `PyMuPDF` prohibido) | `Tesseract` sujeto a benchmark y revisión legal futura | `DEC-06` *(pospuesta)* |
| **Georreferenciación** | **`7` estados de confianza** + reglas anti-clúster + `QGIS` offline *(descarga IGN **diferida**)* | Sin geocodificación masiva automática | `DEC-07` ([ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md)) |
| **Mapas y cartografía** | **`MapLibre GL JS` + `PMTiles` compacto (`<25 MiB`)** + **vista Lista obligatoria** (`ODbL` con atribución; sin `tile.openstreetmap.org`) | `Leaflet` + `protomaps-leaflet` + `PMTiles` (contingencia sin WebGL) | `DEC-08` ([ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md)) |
| **Búsqueda** | **`PostgreSQL FTS` (`spanish` + `unaccent`) + `pg_trgm`** | `Meilisearch` solo si FTS resultara insuficiente | `DEC-09` ([ADR-05](./docs/decisions/ADR-05-search-strategy.md)) |
| **Modelo, publicación y retención** | **`17` entidades** en 3 capas + 4 dimensiones de estado + ciclo 9 etapas + **`AuditEvent` *append-only*** + **Opción 1 `SUSTITUIDO`** (`include_superseded=true` / `NormativeRelationship`, `DOCUMENTO SUSTITUIDO — NO VIGENTE`, sucesora, `noindex`) | Metadatos + enlaces sin redistribuir PDFs | `DEC-10`, `DEC-12`, `DEC-13` ([ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md), [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)) |
| **Licencia del software** | **`Apache-2.0` (`APROBADA`)** | `MIT`, `AGPL-3.0` (no seleccionadas) | `DEC-11` ([ADR-01](./docs/decisions/ADR-01-software-license.md)) |

---

## 8. Restricciones permanentes legales, sanitarias y de privacidad

Ver detalle completo en [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) y [docs/research/legal-research.md](./docs/research/legal-research.md):
1. **Privacidad (`Ley N.° 29733` / `D.S. N.° 016-2024-JUS`):** Cero cuentas ciudadanas, cero historiales clínicos, cero almacenamiento de consultas/GPS del usuario.
2. **Fuentes y derechos (`D.L. N.° 822` / `Ley N.° 30096`):** Solo fuentes con base verificada (`SRC-01` `ODC-By`, `SRC-04` metadatos + enlaces respetando `robots.txt`); excluidas `GEOMINSA`/`GEOIDEP`/`REUNIS`/`DIGEMID`/`IMAGEN_1..3` y redistribución de PDFs no autorizados.
3. **Integridad geográfica:** Prohibido publicar pines de coordenadas dudosas o clústeres multi-UBIGEO y prohibido usar centroides distritales como coordenadas de IPRESS.
4. **Límites no clínicos:** Cero diagnóstico, prescripción o triaje; piloto antirrábico pospuesto y sujeto a validación sanitaria y legal antes de cualquier publicación futura.
