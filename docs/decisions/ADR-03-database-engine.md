# ADR-03 — Motor de base de datos relacional y espacial (`DEC-03`)

- **Identificador:** `ADR-03`
- **Decisión asociada:** `DEC-03` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; sin motor instalado, base de datos desplegada ni migraciones creadas todavía).*

---

## 1. Contexto
SANVIA requiere persistir el padrón nacional RENIPRESS (`36,388` registros totales / `27,101` activos + historial de cortes mensuales), jerarquías `UBIGEO` (`1,891` distritos), polígonos territoriales oficiales del IGN (`ODC-By`), metadatos y relaciones de la biblioteca normativa, incidencias de calidad (`ValidationIssue`), revisiones humanas (`Review`) y bitácora inmutable (`AuditEvent`), bajo presupuesto inicial de US\$0.

## 2. Problema
Se necesita definir un motor de base de datos único y proporcional que soporte integridad transaccional relacional, búsqueda textual en español, validación espacial punto-en-polígono (`ST_Contains`) y consultas por caja delimitadora (`bbox`) para el mapa, manteniendo al mismo tiempo un flujo ágil de desarrollo local en Windows sin requerir `Docker Desktop`.

## 3. Requisitos
- Integridad referencial ACID y soporte JSON estructurado (`JSONB`) para trazabilidad (`Evidence`, `AuditEvent`).
- Operaciones geoespaciales estándar (`EPSG:4326`, `ST_Contains`, `ST_DWithin`, índices `GiST`).
- Búsqueda textual en español con remoción de tildes y trigramas sin motores externos adicionales.
- Licencia OSS sin costes y compatibilidad legal con `Apache-2.0` (`DEC-11`).
- Portabilidad entre desarrollo local en Windows y despliegue Linux en producción.

## 4. Alternativas evaluadas
1. **Alternativa A — `PostgreSQL` + `PostGIS` en producción/staging + `SQLite` únicamente para pruebas rápidas locales de lógica no espacial.**
2. **Alternativa B — `PostgreSQL` puro sin `PostGIS`** *(haciendo validación punto-en-polígono solo en Python con `Shapely` en el proceso batch)*.
3. **Alternativa C — `SQLite` + `SpatiaLite` como único motor incluso en producción.**

## 5. Evidencia
- `F1-03` ([oss-evaluation.md](../research/oss-evaluation.md)): verificación de licencias de `PostgreSQL`, `PostGIS`, `psycopg 3.3.9` y pruebas locales exitosas con `SQLite 3.49.1` (`FTS5` en `0.27 ms`).
- `F1-04` ([geospatial-research.md](../research/geospatial-research.md)): evidencia de `20` IPRESS desviadas `>500 km`, `483` clústeres duplicados y necesidad de validación punto-en-polígono contra `DISTRITOS_LIMITES.zip` del IGN.
- Análisis de necesidad de `PostGIS` y datos estructurados vs. referencias externas en [docs/architecture/f2-design-report.md](../architecture/f2-design-report.md) (Sección C.4).

## 6. Licencias
- **`PostgreSQL`:** *PostgreSQL License* (permisiva, compatible con `Apache-2.0`).
- **`PostGIS`:** `GPL-2.0` — opera como extensión dentro del proceso servidor `PostgreSQL` separado (no enlazado en el proceso Python de SANVIA), por lo que **no impone *copyleft* sobre el código `Apache-2.0` de SANVIA**.
- **Driver `psycopg 3`:** `LGPL-3.0-only` (compatible como librería externa con `Apache-2.0`).
- **`SQLite`:** Dominio público.

## 7. Seguridad
- Control de acceso por roles de BD con mínimo privilegio (rol de aplicación sin `SUPERUSER`, rol de ingesta restringido), conexiones cifradas vía TLS en producción, consultas parametrizadas vía ORM y respaldos lógicos cifrados diarios (`pg_dump`).
- Sin almacenamiento de cuentas ciudadanas ni datos clínicos (minimización de riesgo bajo `Ley N.° 29733` / `D.S. N.° 016-2024-JUS`).

## 8. Coste operativo
- **Licencias:** US\$0.
- **Alojamiento:** El volumen inicial del MVP es muy moderado (<500 MB incluyendo índices y polígonos IGN), compatible con instancias pequeñas o tiers gratuitos con soporte `PostGIS` evaluados en [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, `Propuesto`, p. ej. `Neon Free` con `1 GB` y `100 CU-hours/mes`, pendiente de aprobación del propietario).

## 9. Ventajas (opción recomendada: `PostgreSQL + PostGIS` + `SQLite` dev/tests)
- Unifica persistencia relacional, `JSONB`, búsqueda textual (`DEC-09`) y validación espacial (`DEC-07`) en **un único servicio**, eliminando Redis, Elasticsearch y servidores SIG dedicados.
- `PostGIS` ejecuta `ST_Contains` e índices `GiST` de forma nativa y reproducible para detectar anomalías territoriales y servir `/api/v1/establishments/locations`.
- Permite pruebas unitarias instantáneas en Windows con `SQLite` para reglas no espaciales, reservando pruebas espaciales completas a `PostgreSQL + PostGIS`.

## 10. Desventajas
- `SQLite` no soporta `PostGIS` ni `pg_trgm`/`unaccent` nativos, por lo que no puede ser el único entorno de pruebas: las pruebas de integración espacial y de búsqueda deberán ejecutarse contra `PostgreSQL + PostGIS` antes de F4/F9.
- Requiere instalar `PostgreSQL + PostGIS` en el entorno de integración o aprobar una modalidad compatible en [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, `Propuesto`).

## 11. Consecuencias
- Habilita el modelo de datos de 17 entidades ([data-model.md](../architecture/data-model.md)) y la búsqueda textual sin motor externo ([ADR-05](./ADR-05-search-strategy.md)).
- Define una frontera clara: datos estructurados y metadatos en `PostgreSQL`; PDFs oficiales y portales externos como referencias externas (sin blobs binarios pesados en BD).
- Condiciona [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, `Propuesto`: el hosting elegido deberá soportar `PostGIS`, `unaccent` y `pg_trgm`).

## 12. Recomendación
Se recomienda adoptar **`PostgreSQL` + `PostGIS`** como motor único de producción/staging (con `SQLite` únicamente para pruebas unitarias locales rápidas en Windows de lógica no espacial), manteniendo como alternativa de respaldo `PostgreSQL` sin `PostGIS` + validación espacial en Python solo si la decisión final sobre [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) (`DEC-04`, `Propuesto`) impidiera habilitar la extensión `PostGIS`.

## 13. Estado
**`Aprobado`** (`2026-12-06`, por decisión expresa del propietario; sin instalaciones, base de datos desplegada ni migraciones creadas todavía).

## 14. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente **`PostgreSQL` + `PostGIS`** como motor de persistencia relacional y espacial del núcleo F3 (operando sobre `Neon Free PostGIS` en el Paquete 1 aprobado en [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md), con `SQLite` reservado únicamente para pruebas unitarias locales no espaciales en Windows). Esta decisión cierra `DEC-03`.
