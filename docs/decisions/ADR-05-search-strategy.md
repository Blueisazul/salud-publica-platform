# ADR-05 — Estrategia de búsqueda textual y filtrado (`DEC-09`)

- **Identificador:** `ADR-05`
- **Decisión asociada:** `DEC-09` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; sin índices ni implementación desplegada todavía).*

---

## 1. Contexto
Los dos módulos del MVP requieren búsqueda rápida, tolerante a tildes y errores tipográficos menores en español peruano:
- **Directorio:** búsqueda sobre ~`27,101` establecimientos activos por nombre, código `COD_IPRESS`, dirección y filtros estructurados (`UBIGEO`, departamento, provincia, distrito, sector, categoría, confianza geográfica).
- **Biblioteca normativa:** búsqueda por título, número de norma (ej. `RM 1176-2023-MINSA`), resumen y filtros por institución, tipo documental, materia y estado de vigencia.

## 2. Problema
Elegir una tecnología de búsqueda que ofrezca relevancia sólida en español y filtros combinados sin introducir infraestructura extra (RAM, sincronización de índices, licencias restrictivas) incompatible con un presupuesto US\$0 y un desarrollador individual.

## 3. Requisitos
- Soporte nativo de español (lematización básica, insensibilidad a tildes y mayúsculas) y tolerancia a faltas ortográficas menores.
- Coherencia transaccional inmediata entre aprobaciones en el backoffice (`Review`) y resultados ciudadanos (sin desfase de sincronización de índices externos).
- Cero servicios adicionales obligatorios en el despliegue MVP.
- Licencia OSS compatible con `Apache-2.0`.

## 4. Alternativas evaluadas
1. **Alternativa A — Búsqueda nativa en `PostgreSQL` (`Full Text Search` en configuración `spanish` + extensión `unaccent` + extensión `pg_trgm` + índices `GIN` y `B-tree`), con `SQLite FTS5` en pruebas unitarias locales.**
2. **Alternativa B — `Meilisearch` (motor dedicado de búsqueda).**
3. **Alternativa C — `OpenSearch` / `Elasticsearch`.**

## 5. Evidencia
- `F1-03` ([oss-evaluation.md](../research/oss-evaluation.md)): verificación de licencias (`PostgreSQL License`; `Meilisearch 1.59.0` Core `MIT` + EE; `OpenSearch 3.10.1` `Apache-2.0`; `Elasticsearch 9.5.7` `AGPL-3.0`/`SSPL`/`ELv2`) y prueba local reversible con `SQLite FTS5` sobre `27,101` filas RENIPRESS (indexación `86.7 ms`, consulta `0.27 ms`).
- Volumen acotado del MVP (<30k establecimientos activos + cientos/miles de fichas de metadatos normativos, sin OCR masivo).

## 6. Licencias
- **`PostgreSQL FTS` + `unaccent` + `pg_trgm`:** *PostgreSQL License* (permisiva, 100% compatible con `Apache-2.0`).
- **`Meilisearch`:** Core `MIT` (compatible), con funcionalidades empresariales separadas.
- **`Elasticsearch`:** Descartada por licenciamiento no permisivo (`AGPL-3.0`/`SSPL`/`ELv2`) y peso operativo.

## 7. Seguridad
- Reducción de superficie de ataque al eliminar un puerto/servicio de búsqueda adicional y credenciales de sincronización entre BD y motor externo.
- Consultas parametrizadas (`websearch_to_tsquery` / ORM) que evitan inyección SQL y errores de sintaxis ante entradas libres de usuarios; límites de longitud en `q` (`120–150` caracteres).

## 8. Coste operativo
- **Alternativa A (`PostgreSQL`):** US\$0 en licencias y **0 MB de RAM adicional en otro contenedor/servicio**; respaldos cubiertos por el mismo `pg_dump`.
- **Alternativa B (`Meilisearch`):** Añade un segundo servicio persistente, memoria RAM dedicada y pipeline de reindexación/sincronización innecesarios para <50k registros.
- **Alternativa C (`OpenSearch`/`Elasticsearch`):** Requiere 2–4 GB de RAM en JVM — completamente inviable bajo presupuesto inicial US\$0.

## 9. Ventajas (Alternativa A recomendada)
- Consistencia transaccional inmediata: al marcar una norma como `DEROGADA` o una IPRESS como inactiva, el cambio impacta los resultados al instante.
- Combina relevancia lingüística (`tsvector`/`spanish`/`unaccent`), tolerancia tipográfica (`pg_trgm` con índice `GIN`) y filtros exactos (`B-tree` sobre `ubigeo_code`, `operational_status`, `validity_status`).
- Simplicidad máxima de operación, pruebas y despliegue.

## 10. Desventajas
- Menos funciones avanzadas de sinónimos automáticos o *typo-tolerance* compleja fuera de la caja que `Meilisearch` (mitigable con diccionario controlado de sinónimos médicos/abreviaturas comunes en Perú como `CS` → `Centro de Salud`, `PS` → `Puesto de Salud`, `Hosp.` → `Hospital`).
- `SQLite FTS5` en desarrollo local no replica idénticamente `pg_trgm`, requiriendo pruebas de relevancia en `PostgreSQL` antes de F9.

## 11. Consecuencias
- Las entidades `Establishment` y `Document` incluirán columnas/índices derivados de búsqueda (`search_vector` `tsvector` + índices `GIN` trigram sobre nombre/título/número de norma) mantenidos en `PostgreSQL`.
- La arquitectura mantiene encapsulada la consulta tras servicios de aplicación (`EstablishmentSearchService`, `DocumentSearchService`), permitiendo evaluar `Meilisearch` en el futuro solo si métricas reales en producción demostraran insuficiencia de `PostgreSQL`.

## 12. Recomendación
Se recomienda aprobar **búsqueda nativa en `PostgreSQL` (`FTS spanish` + `unaccent` + `pg_trgm` + índices `B-tree`/`GIN`)** y no incorporar motores externos (`Meilisearch`, `OpenSearch`, `Elasticsearch`) en el MVP.

## 13. Estado
**`Aprobado`** (`2026-12-06`, por decisión expresa del propietario; sin implementación todavía).

## 14. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente **`PostgreSQL Full Text Search` (`spanish` + `unaccent`) + `pg_trgm`** (con índices `GIN`/`B-tree` y `SQLite FTS5` solo en pruebas locales no espaciales), descartando motores de búsqueda externos (`OpenSearch`/`Elasticsearch`) y reservando `Meilisearch` únicamente como contingencia futura. Esta decisión cierra `DEC-09`.
