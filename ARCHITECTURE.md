# Arquitectura del MVP — SANVIA (Diseño Propuesto F2)

> **Estado arquitectónico actual:** **DISEÑO F2 COMPLETO EN ESTADO PROPUESTO (EN REVISIÓN DEL PROPIETARIO) — SIN CÓDIGO FUNCIONAL, SIN DEPENDENCIAS INSTALADAS, SIN STACK TECNOLÓGICO APROBADO Y F3 BLOQUEADA.**
> - **Licencia aprobada (`DEC-11`):** **`Apache-2.0`** ([ADR-01](./docs/decisions/ADR-01-software-license.md), [LICENSE](./LICENSE)).
> - **ADRs técnicos en estado `Propuesto` (`10`):** [ADR-02](./docs/decisions/ADR-02-backend-framework.md) (`DEC-01`), [ADR-03](./docs/decisions/ADR-03-database-engine.md) (`DEC-03`), [ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md) (`DEC-07`), [ADR-05](./docs/decisions/ADR-05-search-strategy.md) (`DEC-09`), [ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md) (`DEC-10`), [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md) (`DEC-02`), [ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`), [ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md) (`DEC-05`/`DEC-14`), [ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md) (`DEC-08`) y [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md) (`DEC-12`/`DEC-13`). **Ningún ADR técnico está aprobado todavía.**
> - **Documentación detallada de diseño F2:** [Informe Integral de Diseño F2](./docs/architecture/f2-design-report.md) | [Modelo de Datos](./docs/architecture/data-model.md) | [Modelo de Seguridad y Privacidad](./docs/architecture/security-privacy-model.md) | [UX/UI y Contratos API](./docs/architecture/ux-ui-and-api-contracts.md) | [Evaluación de Despliegue US\$0](./docs/architecture/deployment-and-hosting-evaluation.md) | [Política de Publicación y Conservación](./docs/architecture/publication-and-retention-policy.md) | [Sistema de Diseño SANVIA](./docs/design-system/sanvia-design-system.md).

---

## 1. Estado real verificado y alcance confirmado del MVP

Comprobado directamente en el repositorio local (`main` @ `280b276`, verificado en `F2-AUDI` el `2026-12-05` y reconciliado documentalmente el `2026-12-06`):
- **Código ejecutable e integraciones:** `0` archivos de código funcional, `0` manifiestos de dependencias, `0` migraciones y `0` servicios externos conectados.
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

Siguiendo la directriz expresa del propietario (`DEC-02` / [ADR-07](./docs/decisions/ADR-07-frontend-architecture.md)), el **frontend ciudadano es una aplicación independiente** que consume únicamente la API REST `/api/v1/*`, mientras el **backend opera como monolito modular** con administración interna aislada (`Django Admin` si se aprueba `ADR-02`) y proceso batch de ingesta separado:

```mermaid
flowchart TD
    subgraph Frontend["Frontend Ciudadano Independiente (Propuesto: Nuxt 4 + Vue 3 + TS + Tailwind CSS v4)"]
        UI["1. Presentación Ciudadana y Sistema de Diseño (solo lectura)"]
        MAP["Isla Cliente de Mapa Interactivo (PMTiles)"]
    end

    subgraph Backend["Backend Monolito Modular (Propuesto: Django + DRF)"]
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

    subgraph Hosting["Entorno Productivo Linux bajo Mismo Dominio (propuesto en ADR-08 / DEC-04, pendiente de aprobación)"]
        Proxy["Proxy Inverso TLS + Cabeceras CSP/HSTS + Rate Limit"]
        Front["Frontend Ciudadano Independiente (Nuxt Nitro híbrido o Estático Vue+Vite)"]
        App["Backend API REST /api/v1/* + Admin Aislado /admin/*"]
        Cron["Planificador Periódico (Cron / Jobs Batch)"]
        Static["Almacenamiento Estático (Fuentes Inter + PMTiles Perú con HTTP Range)"]
        PG[("PostgreSQL + PostGIS + FTS")]
        Backup[("Respaldos Cifrados Diarios pg_dump")]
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

> **Advertencia de realismo presupuestal ([ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md) / [deployment-and-hosting-evaluation.md](./docs/architecture/deployment-and-hosting-evaluation.md), en estado `Propuesto`):** Software libre (US\$0 en licencias) **no** equivale a alojamiento gratuito ilimitado. La evaluación propuesta de `DEC-04` (`ADR-08`) documenta las restricciones reales de `Cat. 3` sin tarjeta (arranques en frío ~`50–60 s` en `Render Free`, límite `25 MiB` por archivo en `Cloudflare Pages` para `PMTiles` y `10 ms` CPU en Workers para SSR) frente a `Topología B` (`Cat. 4` con tarjeta o micro-VPS Linux); la modalidad definitiva sigue **pendiente de aprobación expresa del propietario**.

---

## 7. Candidatos OSS propuestos (NO aprobados todavía)

| Capa / Función | Propuesta F2 (estado `Propuesto`) | Alternativa evaluada | Decisión (`decision-register.md`) |
| :--- | :--- | :--- | :---: |
| **Backend y backoffice** | Monolito modular **`Django` + `DRF`** (API REST + Admin aislado) | `FastAPI` + `SQLAlchemy` + `Alembic` | `DEC-01` ([ADR-02](./docs/decisions/ADR-02-backend-framework.md)) |
| **Frontend ciudadano y estilos** | Desacoplado: **`Nuxt 4 + Vue 3 + TypeScript` + `Tailwind CSS v4.3.5`** (híbrido SSR/cliente) | `Vue 3 + TypeScript + Vite` (SPA estática) / `React 19 + TS` | `DEC-02` ([ADR-07](./docs/decisions/ADR-07-frontend-architecture.md)) |
| **Base de datos** | **`PostgreSQL` + `PostGIS`** (+ `SQLite` dev/tests locales Windows) | `PostgreSQL` sin `PostGIS` | `DEC-03` ([ADR-03](./docs/decisions/ADR-03-database-engine.md)) |
| **Despliegue US\$0** | `Cat. 3` sin tarjeta (`Cloudflare Pages/Workers` + `Render Free` + `Neon Free` + `GitHub Actions`) | VPS Linux (`Oracle Always Free` `Cat. 4` o micro-VPS ~US\$4–6/mes) | `DEC-04` ([ADR-08](./docs/decisions/ADR-08-deployment-and-zero-budget-hosting.md)) |
| **Adquisición y actualización** | **`HTTPX` + `BeautifulSoup4` + `Pydantic` + `pandas` + `pytest`** + `Cron`/`GitHub Actions` | `Requests`; `Scrapy`/`Playwright`/`Celery` descartados en MVP | `DEC-05`, `DEC-14` ([ADR-09](./docs/decisions/ADR-09-data-acquisition-and-update-strategy.md)) |
| **Procesamiento / OCR** | **`POSPUESTO`** (`pypdf`+`pdfplumber` solo si aplica; `PyMuPDF` prohibido) | `Tesseract` sujeto a benchmark y revisión legal futura | `DEC-06` *(pospuesta)* |
| **Georreferenciación** | **`7` estados de confianza** + reglas anti-clúster + compuerta IGN `ODC-By` | Sin geocodificación masiva automática | `DEC-07` ([ADR-04](./docs/decisions/ADR-04-geospatial-and-territorial-limits.md)) |
| **Mapas y cartografía** | **`MapLibre GL JS` + `PMTiles` estático Perú** (`ODbL` con atribución; sin `tile.openstreetmap.org`) | `Leaflet` + `protomaps-leaflet` + `PMTiles` (sin WebGL) | `DEC-08` ([ADR-10](./docs/decisions/ADR-10-cartography-and-map-rendering.md)) |
| **Búsqueda** | **`PostgreSQL FTS` (`spanish` + `unaccent`) + `pg_trgm`** | `Meilisearch` solo si FTS resultara insuficiente | `DEC-09` ([ADR-05](./docs/decisions/ADR-05-search-strategy.md)) |
| **Modelo, publicación y retención** | **17 entidades** (crudo/normalizado/validado + ciclo 9 etapas + `AuditEvent` *append-only* + `django-simple-history`/`django-fsm-2`) | Metadatos + enlaces sin redistribuir PDFs | `DEC-10`, `DEC-12`, `DEC-13` ([ADR-06](./docs/decisions/ADR-06-data-model-and-traceability.md), [ADR-11](./docs/decisions/ADR-11-publication-retention-and-traceability.md)) |
| **Licencia del software** | **`Apache-2.0` (`APROBADA`)** | `MIT`, `AGPL-3.0` (no seleccionadas) | `DEC-11` ([ADR-01](./docs/decisions/ADR-01-software-license.md)) |

---

## 8. Restricciones permanentes legales, sanitarias y de privacidad

Ver detalle completo en [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) y [docs/research/legal-research.md](./docs/research/legal-research.md):
1. **Privacidad (`Ley N.° 29733` / `D.S. N.° 016-2024-JUS`):** Cero cuentas ciudadanas, cero historiales clínicos, cero almacenamiento de consultas/GPS del usuario.
2. **Fuentes y derechos (`D.L. N.° 822` / `Ley N.° 30096`):** Solo fuentes con base verificada (`SRC-01` `ODC-By`, `SRC-04` metadatos + enlaces respetando `robots.txt`); excluidas `GEOMINSA`/`GEOIDEP`/`REUNIS`/`DIGEMID`/`IMAGEN_1..3` y redistribución de PDFs no autorizados.
3. **Integridad geográfica:** Prohibido publicar pines de coordenadas dudosas o clústeres multi-UBIGEO y prohibido usar centroides distritales como coordenadas de IPRESS.
4. **Límites no clínicos:** Cero diagnóstico, prescripción o triaje; piloto antirrábico pospuesto y sujeto a validación sanitaria y legal antes de cualquier publicación futura.
