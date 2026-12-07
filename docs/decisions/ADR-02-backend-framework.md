# ADR-02 — Framework backend y arquitectura de aplicación (`DEC-01`)

- **Identificador:** `ADR-02`
- **Decisión asociada:** `DEC-01` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; todavía sin dependencias instaladas ni código funcional implementado).*

---

## 1. Contexto
SANVIA operará un MVP acotado a dos módulos (**Directorio de establecimientos sanitarios** y **Biblioteca normativa con metadatos y enlaces oficiales**), con un desarrollador individual en entorno **Windows**, presupuesto inicial de **US\$0**, licencia aprobada **`Apache-2.0`** (`ADR-01` / `DEC-11`) y una necesidad crítica de backoffice humano para revisar anomalías espaciales de RENIPRESS y vigencias normativas de Gob.pe.

## 2. Problema
Se requiere seleccionar un framework backend OSS que soporte un monolito modular, exponga contratos API REST v1 (`/api/v1/*`), permita construir un backoffice de curaduría/validación humana con mínimo esfuerzo operativo, ofrezca compatibilidad con `PostGIS` y sea sostenible a largo plazo sin licencias comerciales ni sobreingeniería.

## 3. Requisitos
- Licencia OSS plenamente compatible con `Apache-2.0`.
- Soporte maduro para ORM relacional, migraciones versionadas, consultas espaciales (`PostGIS`) y búsqueda textual (`PostgreSQL FTS`).
- Controles nativos o estándar de seguridad web (CSRF, autenticación administrativa, RBAC, sesiones seguras).
- Desarrollo fluido en Windows (`venv` nativo sin requerir `Docker Desktop`) y despliegue sencillo en Linux.
- Bajo coste de mantenimiento para un desarrollador individual.

## 4. Alternativas evaluadas
1. **Alternativa A — Monolito modular con `Django` + `Django REST Framework (DRF)`** *(evaluando también `GeoDjango` y `Django Admin`)*.
2. **Alternativa B — `FastAPI` + `SQLAlchemy` + `Alembic` (+ `GeoAlchemy2` + panel admin externo)**.
3. **Alternativa C — `Directus` / `CKAN` (descartadas ya en `F1-05` / `F1-06`):** `Directus` por licencia no-OSI (`BSL`/`Monospace Sustainable Core License 1.0`) y `CKAN` por `AGPL-3.0` y peso operativo excesivo (`Solr` + `Redis` + `PostgreSQL`).

## 5. Evidencia
- `F1-03` ([oss-evaluation.md](../research/oss-evaluation.md)): verificación en PyPI/GitHub de `Django 6.1.4` (`BSD-3-Clause`), `DRF 3.18.3` (`BSD-3-Clause`), `FastAPI 0.165.0` (`MIT`), `SQLAlchemy 2.1.9` (`MIT`) y `Alembic 1.20.1` (`MIT`); además de verificación en vivo de `Django LICENSE` el `2026-12-04`.
- `F1-05` ([competitive-analysis.md](../research/competitive-analysis.md)): validación de paquetes maduros de auditoría/flujos editoriales para Django (`django-simple-history`, `django-fsm-2`, `django-reversion`).
- Análisis comparativo en 14 criterios en [docs/architecture/f2-design-report.md](../architecture/f2-design-report.md) (Sección C.2).

## 6. Licencias
- **`Django` + `DRF`:** `BSD-3-Clause` — permisiva, 100% compatible con `Apache-2.0` (`DEC-11`).
- **`FastAPI` + `SQLAlchemy` + `Alembic`:** `MIT` — permisiva, 100% compatible con `Apache-2.0` (`DEC-11`).
- Ambas opciones permiten usar `Pydantic` (`MIT`) en el pipeline de ingesta sin conflicto de licencias.

## 7. Seguridad
- **`Django`:** Incluye de fábrica protección CSRF, sesiones seguras, hashing de contraseñas robusto, escape automático de plantillas contra XSS, ORM parametrizado contra SQLi y sistema RBAC de permisos por modelo.
- **`FastAPI`:** Ofrece validación estricta por tipos con `Pydantic`, pero exige ensamblar y mantener manualmente sesiones, CSRF, RBAC y backoffice administrativo (mayor superficie de error de configuración para 1 desarrollador).

## 8. Coste operativo
- **Licencias:** US\$0 en ambas alternativas.
- **Mantenimiento y recursos:** `Django` consume ~100–200 MB de RAM en producción ligera (un único proceso WSGI/ASGI) y ahorra semanas de desarrollo de backoffice al proveer `Django Admin` + permisos + ecosistema de auditoría. `FastAPI` consume ligeramente menos RAM base (~60–120 MB), pero aumenta el coste humano al exigir desarrollar y mantener una interfaz administrativa separada.

## 9. Ventajas (opción recomendada: `Django + DRF`)
- Monolito modular cohesionado ideal para 1 desarrollador y 2 módulos MVP.
- `Django Admin` cubre inmediatamente las necesidades de curaduría humana (`ValidationIssue`, `Review`, vigencia normativa) y reduce deuda de mantenimiento.
- Integración nativa con `GeoDjango` (`PostGIS`), `PostgreSQL FTS` (`django.contrib.postgres.search`) y paquetes auditados (`django-simple-history`, `django-fsm-2`).
- Mantiene plena vigencia bajo la directriz de frontend desacoplado ([ADR-07](./ADR-07-frontend-architecture.md) / `DEC-02`): `Django + DRF` se concentra en la API REST `/api/v1/*`, servicios de dominio, ingesta y el backoffice interno aislado (`Django Admin`), sin mezclar la capa ciudadana.

## 10. Desventajas
- `GeoDjango` en Windows requiere librerías nativas `GDAL`/`GEOS` si se ejecuta `PostGIS` directamente en local (mitigable usando abstracción espacial/SQLite en pruebas unitarias locales y `PostGIS` en entorno Linux/staging o instalación controlada de OSGeo4W).
- Menor rendimiento bruto en concurrencia asíncrona extrema que `FastAPI` (no crítico para el tráfico de lectura de un MVP cívico con caché HTTP).

## 11. Consecuencias
- Si se aprueba, la estructura de código en F3 se organizará en apps/módulos Django desacoplados (`sources`, `ingestion`, `establishments`, `documents`, `geography`, `reviews`, `audit`), conservando los conectores de ingesta desacoplados del ORM para facilitar pruebas unitarias con `Pydantic` + `pytest`.
- **Actualización de coherencia con `DEC-02` (`2026-12-04`):** Tras la solicitud del propietario de adoptar un frontend independiente ([ADR-07](./ADR-07-frontend-architecture.md)), `Django` **no** servirá plantillas ciudadanas; expondrá únicamente `/api/v1/*` para el frontend independiente y `/admin/*` como interfaz administrativa interna aislada. Esto reduce acoplamiento visual, exige mantener contratos API estrictos y mantiene intacto el ahorro operativo de `Django Admin`.
- Impacta directamente `DEC-02` (contratos REST + proxy en mismo dominio), `DEC-03` (`GeoDjango`/`psycopg`), `DEC-04` (despliegue WSGI/ASGI junto al frontend) y `DEC-10` (modelos y auditoría).

## 12. Recomendación
Se recomienda adoptar un **monolito modular en `Django` + `Django REST Framework`** (con `Pydantic` en la capa de validación de ingesta), reservando `FastAPI + SQLAlchemy + Alembic` como alternativa válida únicamente si el propietario prioriza una arquitectura estrictamente *API-first* con frontend SPA y panel administrativo construidos por separado.

## 13. Estado
**`Aprobado`** (`2026-12-06`, por decisión expresa del propietario; sin dependencias instaladas ni código implementado todavía — se implementará en F3+).

## 14. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente **`Django` + `Django REST Framework (DRF)`** como monolito modular del núcleo F3 (API REST `/api/v1/*`, capa de dominio/ingesta con `Pydantic` y backoffice aislado `/admin/*`), conservando `FastAPI + SQLAlchemy + Alembic` como alternativa evaluada y no seleccionada. Esta decisión cierra `DEC-01`.
