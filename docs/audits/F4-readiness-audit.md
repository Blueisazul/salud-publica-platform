# Auditoría de Preparación y Viabilidad Técnica — Fase F4 (`F4-01`)

- **Identificador del bloque:** `F4-01` *(verificado libre en todo el repositorio antes de adoptarlo)*
- **Proyecto:** SANVIA ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform))
- **Fase objetivo:** F4 — Directorio sanitario y georreferenciación
- **Tipo de bloque:** Preparación, auditoría técnica y evaluación de viabilidad *(sin implementación funcional, sin cambios de modelos/migraciones, sin descarga IGN, sin publicación y sin `commit`/`push`)*
- **Fecha de ejecución:** `2026-12-09`
- **Rama y commit inspeccionados:** `main` @ `6df66b1f08dfb0fd42a411fb04e7df8e1a023b92` (`HEAD == origin/main`)
- **Estado del bloque `F4-01`:** **`COMPLETADO Y VERIFICADO`**
- **Estado de fase F4:** **`NO INICIADA`** *(este bloque no autoriza ni inicia la implementación de F4)*
- **Veredicto de preparación para F4:** **`LISTA PARA DISEÑO/IMPLEMENTACIÓN CONTROLADA POR ETAPAS (CON PRECONDICIONES TÉCNICAS Y COMPUERTA IGN)`** — la base de datos/staging F3 es sólida, pero **no es apta todavía para habilitar una API pública ni un catálogo ciudadano** sin resolver antes brechas concretas de endurecimiento de revisión/Admin, calidad geográfica avanzada, sincronización espacial PostGIS y contratos API de solo lectura.

---

## 1. Resumen ejecutivo

La inspección directa del código real (`backend/apps/`, `backend/config/`, `backend/tests/`, `8` migraciones y `postgis_extensions.sql`), del snapshot local histórico `RENIPRESS_30-11-2026.csv` (excluido de Git) y de la suite de pruebas (`47 passed, 6 skipped, 0 failed`) responde con evidencia a las ocho preguntas de preparación de F4:

1. **Entidades existentes para el directorio:** Las `6` entidades nucleares del directorio (`Organization`, `EstablishmentType`, `AdministrativeArea`, `Establishment`, `Address`, `GeographicLocation`) y las `6` de gobernanza/linaje (`Source`, `SourceResource`, `IngestionRun`, `Evidence`, `ValidationIssue`, `Review`, `AuditEvent`) ya existen en `backend/apps/`, pero faltan índices de consulta pública, `CheckConstraint` en BD, un puntero explícito de ubicación vigente y la sincronización hacia la columna PostGIS `geom_point`.
2. **Datos RENIPRESS disponibles:** Existe una copia local histórica `ODC-By` (`0ebc091815f7926f_RENIPRESS_30-11-2026.csv`, `36,388` filas, `27,101` `ACTIVO`) en `backend/var/` (excluida de Git) y bases SQLite locales de prueba de F3-03 con `36,368` registros en `Evidence`, **`0` revisiones humanas**, **`0` establecimientos promovidos a Capa 2** y **`0` publicados**.
3. **Controles geográficos existentes:** Coordenadas ausentes, `(0,0)`, no numéricas, *bounding box* Perú (`NORTE = Latitud`, `ESTE = Longitud`), duplicados de `COD_IPRESS`, clústeres exactos multi-UBIGEO y mismo-UBIGEO `>=3`, y guarda de modelo `is_mappable` en `.save()`.
4. **Validaciones faltantes:** Cruce punto-en-polígono distrital (`ST_Contains`, bloqueado por compuerta IGN), cálculo de `distance_to_declared_dept_km` (`>500 km`), redondeo a 5–6 decimales en clústeres y asignación de `cluster_id`, detección explícita de ejes invertidos, detección de baja precisión (`<=2` decimales) y de direcciones incompletas/placeholder, y bloqueo de lote si `>5%` cae fuera de Perú.
5. **Condiciones legales de cartografía:** `MapLibre GL JS` + `PMTiles` + `@protomaps/basemaps` (`BSD-3-Clause`) sobre datos OSM (`ODbL 1.0` con atribución visible) y RENIPRESS (`ODC-By 1.0`, atribución a SUSALUD/PNDA), estrictamente desacoplados para evitar contaminación *Share-Alike*; prohibido `tile.openstreetmap.org` y `nominatim.openstreetmap.org`; extracto `PMTiles` `<25 MiB` bajo Paquete 1 y vista Lista accesible obligatoria.
6. **Herramientas OSS aprobadas reutilizables:** `Django 6.1.4`, `DRF 3.18.3`, `PostgreSQL 17 + PostGIS 3.5` (`FTS`/`unaccent`/`pg_trgm`), `Pydantic 2.14.4`, `pytest 9.2.0` (ya instalados/validados) y, para bloques futuros aprobados, `QGIS` (`GPL-2.0` offline), `MapLibre GL JS` + `PMTiles` (`BSD-3-Clause`) y `Vue 3 + TS + Vite + Tailwind CSS v4` (`MIT`).
7. **Limitaciones que impiden habilitar consulta pública hoy:** `0` registros revisados/publicados, **ruta de elusión en Django Admin** (`Establishment` y `GeographicLocation` usan `ModelAdmin` por defecto sin exigir `Review` ni `AuditEvent`), ausencia de servicio editorial Capa 2 → Capa 3, `0` serializadores/ViewSets/throttling/paginación pública en DRF, `geom_point` sin poblar, y compuerta IGN sin ejecutar.
8. **Primer bloque de implementación recomendado (`F4-02`):** **Endurecimiento del núcleo de dominio geográfico, flujo editorial/revisión auditado (cierre de bypass en Admin), motores deterministas de calidad geográfica faltantes y pruebas PostGIS — sin habilitar aún endpoints ciudadanos ni descargar IGN** (salvo autorización expresa independiente para la compuerta IGN).

---

## 2. Estado real del repositorio

Verificado el `2026-12-09` tras `git fetch origin` y sincronización *fast-forward* de `main`:

- **Rama activa y línea base:** `main` @ `6df66b1f08dfb0fd42a411fb04e7df8e1a023b92` (`HEAD == origin/main`), árbol de trabajo limpio antes de crear este informe.
- **Integraciones verificadas vía Git y API de GitHub:**
  - [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1): `closed / merged` (`2026-12-09T18:43:43Z`), merge commit `da8ad25e626965386e5521b2ee28da53bd2fe7b5` (`11` archivos: workflow `pull_request` + cierre técnico/auditoría F3).
  - [PR `#2`](https://github.com/Blueisazul/salud-publica-platform/pull/2): `closed / merged` (`2026-12-09T21:33:22Z`), merge commit `6df66b1f08dfb0fd42a411fb04e7df8e1a023b92` (`12` archivos Markdown: reconciliación documental post-merge F3).
- **Estado de fases confirmado en documentos vigentes:** `F0` `COMPLETADA Y RESPALDADA`, `F1` `CERRADA FORMALMENTE` (`VIABLE CON CONDICIONES`), `F2` `CERRADA FORMALMENTE` (`ADR-01`–`ADR-11` aprobados), `F3` `COMPLETADA Y VERIFICADA`, **`F4` `NO INICIADA`**.
- **Nota de estructura real:** El backend modular vive en `backend/apps/{sources,ingestion,establishments,documents,validation,audit}/`. No existen directorios `backend/geo/` ni `backend/quality/` separados: las entidades geográficas y el DDL PostGIS residen en [backend/apps/establishments/](../../backend/apps/establishments/) y los modelos/esquemas de calidad residen en [backend/apps/validation/](../../backend/apps/validation/).

---

## 3. Evidencias de F3 relevantes

- **CI PostgreSQL 17 + PostGIS 3.5 verificado vía API de GitHub Actions:**
  - Run [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003) (`push` post-merge PR `#1`, SHA `da8ad25`): `completed / success` (`15/15` pasos).
  - Run [`48399113023`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48399113023) (`pull_request` PR `#2`, SHA `3a2cf1b`): `completed / success`.
  - Run [`48410465283`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48410465283) (`push` post-merge PR `#2`, SHA `6df66b1`): `completed / success`.
- **Auditoría consolidada de cierre F3:** [docs/audits/F3-closure-audit-consolidated.md](./F3-closure-audit-consolidated.md).
- **Reglas de protección activas:** Ruleset `Protect main` (`29032373`) exigiendo PR y check obligatorio `Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm` con ramas actualizadas.

---

## 4. Inventario de componentes geográficos existentes

| Componente / Archivo | Ubicación real | Estado real | Reutilización en F4 |
| :--- | :--- | :--- | :--- |
| Modelos territoriales y de IPRESS (`6` entidades) | [backend/apps/establishments/models.py](../../backend/apps/establishments/models.py) | Implementado y probado (`0001`, `0002`) | Base directa; requiere índices, `CheckConstraint` y estrategia de ubicación vigente |
| Extensiones y DDL espacial/búsqueda | [backend/apps/establishments/postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql) | Validado en CI (`postgis`, `unaccent`, `pg_trgm`, `GiST`, `GIN`, `geom_point`, `geom_multipolygon`) | Reutilizable; falta poblar `geom_point` y corregir comentario obsoleto L5–L6 |
| Esquemas de validación y coordenadas `SRC-01` | [backend/apps/validation/schemas.py](../../backend/apps/validation/schemas.py) | Implementado (`RenipressEstablishmentRow`, `PERU_LAT/LON`, `NORTE=Lat`/`ESTE=Lon`) | Reutilizable; extender reglas de precisión, ejes invertidos y direcciones |
| Conector `SRC-01` RENIPRESS + detector de clústeres | [backend/apps/ingestion/connectors/renipress.py](../../backend/apps/ingestion/connectors/renipress.py) | Implementado y probado (offline + CI + captura controlada F3-03) | Reutilizable; alinear redondeo 5–6 dec., `cluster_id` y regla `>5%` bbox |
| Promoción controlada Capa 1 → Capa 2 | [backend/apps/ingestion/promotion.py](../../backend/apps/ingestion/promotion.py) | Implementado (`Review` obligatoria, protección `validated_*`, reversibilidad, `AuditEvent`) | Reutilizable para carga a Capa 2; no cubre publicación Capa 2 → Capa 3 |
| Comandos CLI de staging/promoción/frescura | [backend/apps/ingestion/management/commands/](../../backend/apps/ingestion/management/commands/) | `4` comandos operativos | Base para comandos futuros de auditoría geográfica y publicación |
| Pruebas de integración PostGIS + FTS | [backend/tests/integration_postgis/test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py) | `4` pruebas reales verificadas en CI | Extender para `geom_point`, `bbox`, `ST_Contains` y consultas de directorio |
| Administración Django de establecimientos | [backend/apps/establishments/admin.py](../../backend/apps/establishments/admin.py) | Registro bare `admin.site.register(...)` | **Requiere endurecimiento** (actualmente permite eludir `Review`/`AuditEvent`) |
| `django.contrib.gis` / Serializers / ViewSets / Frontend | *(no existen)* | `0` archivos (`API_OR_GIS_HITS=[]`) | Pendiente de diseño/implementación en bloques posteriores de F4 |

---

## 5. Auditoría del modelo de datos

Inspección directa de [establishments/models.py](../../backend/apps/establishments/models.py), [sources/models.py](../../backend/apps/sources/models.py), [ingestion/models.py](../../backend/apps/ingestion/models.py), [validation/models.py](../../backend/apps/validation/models.py), [audit/models.py](../../backend/apps/audit/models.py) y las `8` migraciones (`0001_initial` en `6` apps + `0002` en `establishments` e `ingestion`):

| Entidad | Campos clave verificados | Relaciones y restricciones | Capacidades confirmadas | Brechas para F4 |
| :--- | :--- | :--- | :--- | :--- |
| **`Organization`** | `name` (unique, 255), `short_name`, `sector_type` (`PUBLICO`/`PRIVADO`/`MIXTO`), `level` | `1:N` hacia `Establishment` y `Document` (`PROTECT`) | Clasificación de sector e institución | Sin slug/código estable para filtro `organization` de [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md) |
| **`EstablishmentType`** | `classification` (`512`, ampliado en `0002`), `facility_type` (`255`), `category_code` (`32`) | `UniqueConstraint(classification, facility_type, category_code)` | Soporta valores reales de hasta `257` chars sin truncamiento | Sin índice directo en `category_code` (solo en constraint compuesto) |
| **`AdministrativeArea`** | `ubigeo_code` (unique, regex 2/4/6 dígitos + `clean()`), `level` (`DEP`/`PROV`/`DIST`), `name`, `geometry_source`, `geometry_version_date` | Auto-FK `parent` (`PROTECT`); `geom_multipolygon` (`4326`) + `GiST` en `postgis_extensions.sql` | Jerarquía INEI/IGN de 3 niveles | `0` registros cargados; columna `geom_multipolygon` fuera del ORM (`GeoDjango` no activado) |
| **`Establishment`** | `cod_ipress` (unique, 8 dígitos), `name` (`255`), `operational_status` (4 estados), `editorial_status` (7 estados), `is_publicly_visible` (`False`), `phone_*`, `schedule_raw`, `disa/red/microred_name`, `captured_at`, `last_verified_at` | FK `source`, `establishment_type`, `organization`, `primary_evidence` (`PROTECT`). `clean()` exige `ACTIVO` + `PUBLICADO` para `is_publicly_visible=True` | Procedencia completa y guarda ORM anti-publicación de inactivos | Sin índices en `(is_publicly_visible, operational_status, editorial_status)`; sin `CheckConstraint` en BD (eludible por `QuerySet.update()`) |
| **`Address`** | `address_raw/normalized` (`500`), `department/province/district_raw`, `ubigeo_raw` (`16`), `is_current` (`True`) | FK `establishment`, `administrative_area` (nullable), `evidence` (`PROTECT`) | Conserva múltiples direcciones históricas por IPRESS | Sin `UniqueConstraint` parcial para garantizar a lo sumo `1` `is_current=True` por establecimiento; sin índice en `ubigeo_raw` |
| **`GeographicLocation`** | `raw_norte_lat/raw_este_lon` (`Decimal(10,7)`), `validated_lat/validated_lon` (`Decimal(10,7)`), `confidence_state` (`7` estados), `precision_level` (`3`), `cluster_id`, `cluster_size`, `crosses_ubigeo`, `distance_to_declared_dept_km`, `corroboration_source`, `is_mappable` (`False`), `captured_at`, `last_verified_at` | FK `establishment`, `evidence` (`PROTECT`). `clean()` bloquea `is_mappable=True` en los `4` estados no mapeables, sin coords., `crosses_ubigeo=True` o `cluster_size>=3` sin verificación manual. `geom_point` (`4326`) + `GiST` en `postgis_extensions.sql` | **Sí** conserva múltiples ubicaciones históricas por establecimiento y **sí** diferencia `raw_*` de `validated_*` | (1) **`geom_point` nunca se puebla** en `promotion.py` ni por trigger; (2) sin campo `is_current` ni índice en `(is_mappable, confidence_state)`; (3) `clean()` permite `is_mappable=True` en `DECLARADA_EN_PERU` sin validar bbox/(0,0) y sin `CheckConstraint` en BD; (4) `clean()` no exige `corroboration_source`/`last_verified_at` para `VERIFICADA_MANUALMENTE` |
| **`Source` / `SourceResource` / `IngestionRun` / `Evidence`** | Licencias, `redistribution_allowed`, `resource_hash_sha256`, `ETag`/`Last-Modified`, `payload_sha256`, `raw_payload_json`, `factual_metadata_json` (`0002`) | `UniqueConstraint(ingestion_run, external_record_id)`; `PROTECT` en toda la cadena | Trazabilidad completa origen → ejecución → evidencia | La BD local SQLite histórica de F3-03 (`staging_src01_verified.sqlite3`) precede a `0002` y no contiene `factual_metadata_json` |
| **`ValidationIssue` / `Review` / `AuditEvent`** | Severidad/estado de incidencias; `Review` con `reviewer_user`, `action` (`7` acciones incluida `CORREGIR_COORDENADA`, `OCULTAR_PIN`), `rationale`, `supporting_source_url`; `AuditEvent` append-only ORM + trigger PostgreSQL | `AuditEvent` protegido por manager/save/delete + trigger `trg_audit_event_append_only` | Trazabilidad auditable en promoción Capa 1 → Capa 2 | `Review.entity_id` es `CharField` polimórfico sin integridad referencial a `Establishment`/`GeographicLocation`; `Review.reviewer_user` es nullable en modelo (solo validado en `promotion.py`, no en `Review.clean()`) |

---

## 6. Auditoría de calidad geográfica

Evaluación directa de los `10` controles exigidos en el código real ([schemas.py](../../backend/apps/validation/schemas.py), [renipress.py](../../backend/apps/ingestion/connectors/renipress.py), [establishments/models.py](../../backend/apps/establishments/models.py) y [promotion.py](../../backend/apps/ingestion/promotion.py)):

| # | Control de calidad geográfica | Estado real en código | Evidencia en código y pruebas | Brecha verificada |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Coordenadas ausentes** | **Implementado y probado** | `RenipressEstablishmentRow.evaluate_coordinates()` → `SIN_COORDENADAS`, `is_mappable=False`, issue `MEDIA` (`test_renipress_connector.py`) | Ninguna en staging |
| 2 | **Coordenadas fuera de Perú** | **Implementado y probado (parcial en lote)** | Bounding box `Lat [-18.5, 0.1]`, `Lon [-81.5, -68.5]` y `(0,0)` → `FUERA_DE_PERU`/`COORDENADA_INVALIDA`, `is_mappable=False` | Falta regla de rechazo de lote si `>5%` de coordenadas válidas caen fuera de Perú ([f2-design-report.md](../architecture/f2-design-report.md) §4.1) |
| 3 | **Latitud y longitud invertidas** | **Parcial** | Fija `NORTE = Lat`, `ESTE = Lon` sin intercambio silencioso; una inversión cae en `FUERA_DE_PERU` | No existe código de incidencia específico (`SUSPECTED_LAT_LON_SWAP`) que distinga inversión de ejes frente a coordenada corrupta |
| 4 | **Coordenadas repetidas** | **Implementado y probado (parcial)** | `renipress.py` agrupa `(str(parsed_lat), str(parsed_lon))` en `DECLARADA_EN_PERU` | Agrupa por texto exacto (480 clústeres) en lugar de redondear a 5–6 dec. (483 clústeres a 6 dec.); no genera `cluster_id`; no distingue `2` consultorios en distinta dirección dentro del mismo UBIGEO |
| 5 | **Clústeres sospechosos** | **Implementado y probado (parcial)** | Marca `COORDINATE_CLUSTER_MULTI_UBIGEO` (`INCONSISTENCIA_TERRITORIAL`) y `COORDINATE_CLUSTER_SAME_UBIGEO` (`>=3`, `is_mappable=False`) | No calcula `distance_to_declared_dept_km` (`0` usos en código; omite detección automática de anomalías `>500 km` sin IGN) ni degrada precisión `<=2` decimales (`13` IPRESS activas en `30-11-2026`) a `COORDENADA_INVALIDA` |
| 6 | **Establecimientos con múltiples registros** | **Implementado y probado** | `DUPLICATE_COD_IPRESS` (`renipress.py`), `DUPLICATE_EXTERNAL_RECORD_ID` (`pipeline.py`), `cod_ipress` `unique=True` | No existe detección de posibles duplicados semánticos (mismo nombre + dirección con distinto `COD_IPRESS`) |
| 7 | **Discrepancias distrito declarado vs. ubicación** | **No implementado (bloqueado por IGN)** | `ign_polygon_validated = False` fijo; `COINCIDENTE_CON_DISTRITO` nunca se asigna automáticamente | Requiere compuerta IGN (`DISTRITOS_LIMITES.zip`) o respaldo determinista de bounding boxes departamentales (`distance_to_declared_dept_km`) |
| 8 | **Establecimientos inactivos** | **Implementado y probado** | `normalize_renipress_operational_status()` + `Establishment.clean()` impide `is_publicly_visible=True` si `!= ACTIVO` | Falta `CheckConstraint` en BD para proteger frente a `QuerySet.update()` |
| 9 | **Direcciones incompletas** | **No implementado** | Solo `_collapse_spaces(self.DIRECCION)`; sin advertencias | En `30-11-2026` existen `4` direcciones activas vacías/placeholder (`S/N`, `-`, etc.) y `1,685` con `<8` caracteres sin `ValidationIssue` |
| 10 | **Coordenadas sin evidencia suficiente de procedencia** | **Implementado y probado (parcial)** | `GeographicLocation.evidence` es FK `NOT NULL` (`PROTECT`); `promotion.py` exige `Evidence` + `Review` | `GeographicLocation.clean()` no exige `corroboration_source` + `last_verified_at` cuando se asigna `VERIFICADA_MANUALMENTE` |

Confirmado por inspección del código: **no se utilizan centroides distritales** como coordenadas en ningún módulo y **ninguna coordenada original se marca automáticamente como verificada ni mapeable** en el pipeline ni en la promoción (`is_mappable=False`, `geo_verified=False`).

---

## 7. Estado de la revisión y publicación

Cadena verificada:
`IngestionRun → Evidence → ValidationIssue → Review (action=APROBAR) → StagingPromotionService → Establishment / Address / GeographicLocation (Capa 2, NO publicado) + AuditEvent`

### Controles confirmados en [promotion.py](../../backend/apps/ingestion/promotion.py)
- Exige `Review` humana persistida (`reviewer_user != None`, `action=APROBAR`, `rationale` no vacío, sin `RECHAZAR` posterior).
- Transacción atómica (`@transaction.atomic`), idempotencia (`UNCHANGED`), protección de campos curados (`validated_lat`, `validated_lon`, `confidence_state`, `is_mappable`, `last_verified_at`, `Establishment.name`/`operational_status`/`editorial_status`/`is_publicly_visible`), apertura de `CURATED_FIELD_CONFLICT`, reversibilidad auditable (`revert_promotion`) sin borrar `Evidence` ni historial, y emisión obligatoria de `AuditEvent`.
- Garantiza `is_publicly_visible=False`, `is_mappable=False` y `editorial_status in {VALIDADO_TECNICAMENTE, EN_REVISION_MANUAL}`.

### Rutas de elusión y brechas detectadas (hallazgos críticos para F4)
1. **Bypass directo en Django Admin (`ALTA`):** [backend/apps/establishments/admin.py](../../backend/apps/establishments/admin.py) registra `Establishment`, `GeographicLocation`, `Address` y `AdministrativeArea` con `admin.site.register(...)` por defecto (sin `StrictlyReadOnlyGovernanceAdmin` ni formulario controlado). Cualquier usuario `staff` con permiso de cambio puede marcar `editorial_status=PUBLICADO`, `is_publicly_visible=True`, `confidence_state=VERIFICADA_MANUALMENTE` e `is_mappable=True` **sin crear un `Review`, sin justificación ni `supporting_source_url`, y sin emitir un `AuditEvent`**. Lo mismo ocurre en [backend/apps/validation/admin.py](../../backend/apps/validation/admin.py), donde `Review` y `ValidationIssue` son editables/borrables en Admin.
2. **Ausencia de servicio editorial Capa 2 → Capa 3 (`ALTA`):** No existe aún un servicio controlado de verificación geográfica (`CORREGIR_COORDENADA` / `OCULTAR_PIN` / `VERIFICADA_MANUALMENTE`) ni de publicación editorial (`APROBACION_LOTE` → `PUBLICADO`, `is_publicly_visible=True`). Hoy solo existe el salto Capa 1 → Capa 2.
3. **Bypass ORM (`QuerySet.update()` / `bulk_update()`) (`MEDIA`):** Las guardas de `Establishment.clean()` y `GeographicLocation.clean()` no tienen respaldo de `CheckConstraint` en PostgreSQL.
4. **Permisividad en `DECLARADA_EN_PERU` (`MEDIA`):** `GeographicLocation.clean()` admite `is_mappable=True` en estado `DECLARADA_EN_PERU` solo con `raw_norte_lat`/`raw_este_lon` presentes, sin verificar que las coordenadas estén dentro de Perú, sin `(0,0)` y sin exigir `corroboration_source` en `VERIFICADA_MANUALMENTE`.

---

## 8. Auditoría de API y seguridad

Inspección directa de [backend/config/urls.py](../../backend/config/urls.py), [backend/config/settings/base.py](../../backend/config/settings/base.py) y todo `backend/apps/`:

- **Catálogo público deshabilitado (confirmado):** Únicamente existen `admin/` y `GET /api/v1/health/` (`AllowAny`, devuelve `{"service": "sanvia-backend", "phase": "F3", "status": "ok", "public_catalog_enabled": false}`).
- **Configuración DRF vigente:** `JSONRenderer`/`JSONParser`, `DEFAULT_PERMISSION_CLASSES = [IsAdminUser]`, `PageNumberPagination` (`PAGE_SIZE = 20`), `UNAUTHENTICATED_USER = None`.
- **Componentes API existentes:** `0` Serializers, `0` ViewSets, `0` FilterBackends, `0` Throttle classes (`API_OR_GIS_HITS=[]`).
- **Controles obligatorios antes de exponer cualquier API de consulta de solo lectura (`/api/v1/establishments*`):**
  1. **Enumeración y abuso de consultas:** Configurar DRF *throttling* (`AnonRateThrottle` / `ScopedRateThrottle`, p. ej. `60 req/min` + proxy rate limit), tope estricto `page_size <= 100` y `limit <= 2000` en `/locations`, y rechazo `400` (`RFC 7807`) ante parámetros fuera de rango.
  2. **Consultas geográficas costosas:** Validar `bbox` estrictamente dentro de los límites de Perú, limitar tamaño de resultado, exigir índice `GiST` real en `geom_point`, usar `select_related`/`only()` en el endpoint GeoJSON y evitar `ST_Distance` sin prefiltro espacial (`&&` / `ST_DWithin`).
  3. **Exposición de metadatos internos y auditoría:** Serializadores de lista blanca estricta que excluyan `reviewer_user_id`, `Review`, `AuditEvent`, `ValidationIssue`, `raw_payload_json`, `primary_evidence_id`, `phone_raw` cuando `phone_is_placeholder=True`, y `raw_norte_lat`/`raw_este_lon` cuando `is_mappable=False`.
  4. **Filtrado insuficiente de registros no publicados:** Encapsular un `QuerySet`/manager obligatorio (`Establishment.objects.public_catalog()`) que filtre incondicionalmente `is_publicly_visible=True`, `operational_status=ACTIVO` y `editorial_status=PUBLICADO` (y en `/locations` además `is_mappable=True` sobre ubicación vigente), cubierto por pruebas de regresión de autorización/filtrado.
  5. **Seguridad HTTP:** Mantener `/admin/` aislado y nunca enlazado desde la API/frontend, `CORS` cerrado en producción (mismo dominio vía proxy inverso según [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md) §5) y pruebas dedicadas de autorización (`403`/`405` en escrituras anónimas, `404` en registros no publicados o inactivos).

---

## 9. Evaluación OSS-first

Revisión de componentes aprobados en `F1`/`F2` frente a lo ya instalado en `.venv` ([backend/requirements.lock](../../backend/requirements.lock), `25` paquetes exactos):

| Necesidad F4 | Componente OSS | Estado actual | Licencia | Clasificación |
| :--- | :--- | :--- | :--- | :--- |
| API REST solo lectura, paginación, throttling y serialización | `Django 6.1.4` + `DRF 3.18.3` | **Ya instalado** (`requirements.lock`) | `BSD-3-Clause` | `[INTEGRACIÓN_OSS]` |
| Motor espacial (`ST_Contains`, `bbox`, `GiST`) y búsqueda (`FTS spanish`, `unaccent`, `pg_trgm`) | `PostgreSQL 17` + `PostGIS 3.5` + `psycopg[binary] 3.3.9` (CI) | **Validado en CI** | `PostgreSQL` / `GPL-2.0` (servidor) / `LGPL-3.0` (driver) | `[INTEGRACIÓN_OSS]` |
| Validación de esquemas y parámetros | `Pydantic 2.14.4` | **Ya instalado** | `MIT` | `[INTEGRACIÓN_OSS]` |
| Pruebas automatizadas | `pytest 9.2.0` + `pytest-django 4.14.0` | **Ya instalado** | `MIT` / `BSD-3-Clause` | `[INTEGRACIÓN_OSS]` |
| Endurecimiento de Django Admin para `Establishment`/`GeographicLocation`/`Review` | `StrictlyReadOnlyGovernanceAdmin` + `ModelAdmin` controlado | **Ya existe parcialmente en `apps/audit/admin.py`** | `Apache-2.0` (propio) | `[REFACTOR_FIX]` |
| Reglas de dominio: flujo editorial Capa 2 → Capa 3, `distance_to_declared_dept_km`, precisión/clústeres/direcciones y sincronización `geom_point` | Módulos Python/Django + SQL propios | **Faltante** | `Apache-2.0` (propio) | `[DESARROLLO_PROPIO_JUSTIFICADO]` |
| QA geográfico offline y curaduría de `264` IPRESS públicas sin coordenadas | `QGIS` (herramienta de escritorio independiente) | **No instalado (externo offline)** | `GPL-2.0` (no vincula código) | `[INTEGRACIÓN_OSS]` |
| Renderizado cartográfico futuro (bloque frontend posterior) | `MapLibre GL JS` + `PMTiles` + `@protomaps/basemaps` (`ADR-10`) | **No instalado** (diferido a fase frontend/mapa) | `BSD-3-Clause` (datos OSM `ODbL 1.0`) | `[ADAPTACIÓN_OSS]` |
| Filtros API declarativos (evaluar si DRF + QuerySet manual basta) | `django-filter` *(no instalado ni autorizado aún)* | **No instalado** | `BSD-3-Clause` | Evaluar; evitable en MVP con validadores DRF/Pydantic sin sumar dependencias |

**Decisiones conservadas:** No se propone `Leaflet` (contingencia solo si falla WebGL según `ADR-10` §11), ni geocodificadores externos (`Nominatim`, `Photon`), ni servicios comerciales (`Google Maps`, `Mapbox`, `MapTiler`), ni instalación de dependencias nuevas en este bloque.

---

## 10. Matriz de fuentes, licencias y cartografía

Separación explícita de las cinco capas legales/operativas:

| Recurso / Capa | Tipo | Licencia del software | Licencia de datos / mapa | Condiciones de alojamiento / servicio externo | Estado para F4 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Código SANVIA** | Software | `Apache-2.0` ([LICENSE](../../LICENSE)) | N/A | GitHub público | **APROBADO** |
| **`SRC-01` RENIPRESS (SUSALUD / PNDA)** | Datos IPRESS | N/A | **`ODC-By 1.0`** *(atribución obligatoria a SUSALUD/PNDA; excluir `IMAGEN_1..3`)* | Conservación en BD/staging fuera de Git (`backend/var/`) | **APROBADO (datos en staging, `0` publicados)** |
| **IGN `DISTRITOS_LIMITES.zip` (PNDA)** | Polígonos territoriales | N/A | **`ODC-By 1.0` declarada en ficha PNDA** *(pendiente verificación actual y archivo interno)* | No redistribuir copia bruta en Git; carga controlada en `AdministrativeArea` | **BLOQUEADO POR COMPUERTA DE AUTORIZACIÓN** |
| **Base cartográfica `peru.pmtiles` (OSM / Protomaps)** | Mapa base estático | `MapLibre GL JS` + `PMTiles` + `@protomaps/basemaps` (`BSD-3-Clause`) | **OSM `ODbL 1.0`** *(atribución visible `© OpenStreetMap contributors`; sin mezclar con RENIPRESS `ODC-By`)* | Archivo estático compacto **`<25 MiB`** en `Cloudflare Pages` (`HTTP Range`, Paquete 1 US\$0) + vista Lista obligatoria; **prohibido `tile.openstreetmap.org` y `nominatim.openstreetmap.org`** | **APROBADO EN ADR-10 (sin generar ni desplegar aún)** |
| **`QGIS` + `PostGIS`** | Herramientas SIG | `GPL-2.0` (herramienta de escritorio / servidor BD independiente) | N/A | Uso offline local (`QGIS`) y servidor PostgreSQL/Neon (`PostGIS`) sin afectar `Apache-2.0` | **APROBADO** |
| **`GEOMINSA`, `GEOIDEP`/`GeoPerú`, `REUNIS`, `DIGEMID`, `IMAGEN_1..3`** | Fuentes excluidas | N/A | **`NO VERIFICADA` / Derechos reservados** | Prohibida su extracción, copia o integración | **EXCLUIDAS** |

### Evaluación del snapshot local de RENIPRESS (`SRC-01`, recálculo offline `2026-12-09`)

- **Archivo verificado localmente (sin nueva descarga):** `backend/var/staging_artifacts/SRC-01/0ebc091815f7926f_RENIPRESS_30-11-2026.csv` (`20,025,579` bytes, `SHA-256: 0ebc091815f7926f8cc3439d5cd8375a7dd5733ccbe9a0cb74f916288eb9d8be`, excluido de Git: `git check-ignore = True`).
- **Advertencia de frescura:** Corresponde al corte histórico del **`30-11-2026`**; no representa garantía de cobertura ni cambios posteriores en PNDA.
- **Métricas recalculadas directamente sobre el CSV local (`31` columnas, `6` de imágenes excluidas por el conector):**
  - Total: `36,388` filas (`20` sin `NOMBRE`, `0` `COD_IPRESS` duplicados; longitudes máximas: `NOMBRE=124`, `CLASIFICACION=257`, `DIRECCION=149`).
  - `ACTIVO`: **`27,101`** (`9,780` públicas bajo `RENIPRESS_PUBLIC_INSTITUTIONS`, `17,086` privadas, `235` `OTRO`/no mapeadas) en `1,891` `UBIGEO`s distintos; inactivas (`CIERRE TEMPORAL`/`BAJA*`): `9,287`.
  - Calidad espacial sobre `27,101` `ACTIVO`: **`6,967` (`25.71%`) sin coordenadas** (`264` en el conjunto ampliado `RENIPRESS_PUBLIC_INSTITUTIONS`, frente a `193` del subconjunto estricto MINSA/GORE/EsSalud/Sanidad medido en F1), `1` en `(0,0)`, `3` fuera de Perú (`0` candidatas de ejes invertidos), `13` con precisión `<=2` decimales.
  - Clústeres sobre `ACTIVO` en bbox Perú: por coincidencia textual exacta (como implementa hoy `renipress.py`) **`480` clústeres / `2,109` registros** (`103` multi-UBIGEO / `914` registros; `124` mismo-UBIGEO `>=3` / `689` registros); redondeando a `6` decimales **`483` clústeres / `2,123` registros** (`104` multi-UBIGEO / `918` registros; `127` mismo-UBIGEO `>=3` / `701` registros).
  - Direcciones y teléfonos sobre `ACTIVO`: `4` direcciones vacías/placeholder (`S/N`, `-`, etc.), `1,685` direcciones cortas (`<8` caracteres), `794` teléfonos placeholder.
- **Estado de procesamiento en bases SQLite locales (`backend/var/staging_src01_verified.sqlite3`, solo lectura):**
  - En staging (`Evidence`): `36,368` (`13,845` `ValidationIssue`s).
  - Revisados (`Review`): **`0`**.
  - Promovidos a Capa 2 (`Establishment` / `GeographicLocation`): **`0`**.
  - Publicados (`is_publicly_visible = True`): **`0`**.

---

## 11. Estado de la compuerta IGN (`DISTRITOS_LIMITES.zip`)

- **Estado local confirmado:** `IGN_LOCAL_FILES=[]` — **NO descargado, NO procesado ni redistribuido** en cumplimiento estricto de las restricciones del bloque.
- **Fuente oficial documentada ([geospatial-research.md](../research/geospatial-research.md) §4, [f2-design-report.md](../architecture/f2-design-report.md) §4.2):**
  - **Entidad:** Instituto Geográfico Nacional (IGN) vía Plataforma Nacional de Datos Abiertos (PNDA).
  - **Dataset ID:** `6c5c52fd-047d-4ba7-9ac7-3865860118c2` (`limites-departamentales`).
  - **URL oficial:** `https://www.datosabiertos.gob.pe/dataset/limites-departamentales`.
  - **Recursos declarados:** `DEPARTAMENTOS_LIMITES.zip` y `DISTRITOS_LIMITES.zip`.
  - **Versión y licencia documentadas en F1 (`2026-12-02`):** última modificación `2023-08-01`; licencia `ODC-By 1.0` (atribución obligatoria a IGN/PNDA).
- **Condiciones todavía desconocidas / no verificadas (pendientes de descarga autorizada):**
  1. Vigencia actual de la licencia `ODC-By 1.0` y del recurso en PNDA en la fecha de descarga real.
  2. Estructura interna exacta del ZIP (archivos `.shp`/`.dbf`/`.shx`/`.prj`/`.cpg`) y hash `SHA-256`.
  3. CRS real declarado en `.prj` (`EPSG:4326` vs. UTM) y escala/resolución oficial.
  4. Nombre exacto y formato del campo `UBIGEO` de `6` dígitos.
  5. Validez geométrica (`ST_IsValid`) y topología de multipolígonos.
  6. Cobertura real frente a los **`1,891` UBIGEOs `2026`** de RENIPRESS (distritos creados por ley entre agosto de `2023` y `2026`).
- **Validaciones requeridas cuando se autorice:** auditoría reproducible de los `9` criterios definidos en [f2-design-report.md](../architecture/f2-design-report.md) §4.2 en un directorio local fuera de Git, sin comprometer copias brutas al repositorio. Mientras tanto, la estrategia de respaldo determinista permite avanzar en controles de dominio y API dejando las ubicaciones sin corroboración poligonal en `DECLARADA_EN_PERU` (nunca `COINCIDENTE_CON_DISTRITO`).

---

## 12. Riesgos técnicos y legales

1. **Bypass de publicación/curaduría en Django Admin (`ALTA`):** Un administrador puede modificar `Establishment` o `GeographicLocation` sin `Review` ni `AuditEvent`.
2. **Desalineación ORM vs. PostGIS (`ALTA`):** `geom_point` no se puebla automáticamente, lo que impediría consultas `bbox` con índice `GiST` hasta implementar sincronización controlada.
3. **Coordenadas erróneas no detectadas sin IGN (`ALTA`):** Las ~`20` IPRESS activas desviadas `>500 km` de su departamento declarado y las `13` con precisión `<=2` decimales no son detectadas todavía por el motor automático actual.
4. **Riesgo de contaminación `ODbL` (`MEDIA`):** Cualquier intento futuro de geocodificar faltantes con OSM contaminaría el padrón RENIPRESS (`ODC-By`); debe mantenerse prohibición estricta.
5. **Brecha de cobertura urbana y datos obsoletos (`MEDIA`):** `25.71%` de IPRESS activas sin coordenadas (hasta `45.3%` en Callao y `39.4%` en Lima) y corte local con fecha `30-11-2026`; nunca debe prometerse cobertura nacional completa ni frescura en tiempo real.
6. **Abuso/scraping y consultas espaciales costosas en API futura (`MEDIA`):** DRF carece aún de *throttling*, límites de área `bbox` y serializadores de lista blanca.
7. **Mantenimiento heredado no bloqueante (`BAJA`):** Advertencia de deprecación de Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5` en CI, y provisión SQL `REVOKE` de rol DBA reservada a F9.

---

## 13. Pruebas ejecutadas y resultados

Ejecutadas el `2026-12-09` en entorno local Windows (`Python 3.13.3`, `.venv`, `Django 6.1.4`, `DRF 3.18.3`, `pytest 9.2.0`, sin alterar datos ni archivos del repositorio):

| Comando / Categoría | Clasificación | Resultado real |
| :--- | :--- | :--- |
| `manage.py check` (`config.settings.test`) | **Ejecutada y aprobada** | `exit 0` — `System check identified no issues (0 silenced)` |
| `manage.py makemigrations --check --dry-run` | **Ejecutada y aprobada** | `exit 0` — `No changes detected` (`8` migraciones coherentes) |
| `pip check` + revisión `backend/requirements.lock` | **Ejecutada y aprobada** | `exit 0` — `No broken requirements found` (`25` paquetes fijados) |
| `pytest -v` (unit `4`, models `7`, connectors `13`, idempotency `17`, audit `6`) | **Ejecutada y aprobada (SQLite no espacial)** | `exit 0` — **`47 passed, 0 failed`** (`2.12s`, `0 warnings`) |
| `test_postgis_integration.py` (`4` pruebas `@pytest.mark.postgis`) | **Omitida — pendiente de entorno local** *(verificada en CI)* | `4 skipped` en Windows local (`SANVIA_POSTGIS_DATABASE_URL` no definida; **NO simuladas en SQLite**; aprobadas en CI runs `48087729279`, `48377341003` y `48410465283`) |
| `test_live_renipress_*` y `test_live_gobpe_*` (`2` pruebas `@pytest.mark.live_source`) | **Omitida (opt-in red externa)** | `2 skipped` por política de no ejecutar conectores reales sin autorización |
| Pruebas de API de directorio, throttling, permisos de lectura pública, publicación Capa 2 → Capa 3 y `ST_Contains` IGN | **No disponible todavía** | No existen aún (F4 no iniciada) |
| Pruebas fallidas | **Ninguna** | `0 failed` |

---

## 14. Brechas identificadas

1. **Gobernanza y flujo editorial (P0):** Endurecer `EstablishmentAdmin`, `GeographicLocationAdmin`, `AddressAdmin`, `ValidationIssueAdmin` y `ReviewAdmin` para impedir modificaciones sin `Review` ni `AuditEvent`; crear servicio auditado de curaduría geográfica y publicación Capa 2 → Capa 3; exigir `reviewer_user` en `Review.clean()` y `corroboration_source`/`last_verified_at` para `VERIFICADA_MANUALMENTE`.
2. **Integridad espacial en BD y ORM (P0):** Sincronizar `GeographicLocation.geom_point` en PostgreSQL/PostGIS (trigger SQL o servicio en transacción); añadir `CheckConstraint` en BD para `is_publicly_visible` e `is_mappable`; añadir índices B-tree/parciales de directorio y mecanismo explícito de ubicación vigente.
3. **Motor determinista de calidad geográfica (P1):** Redondeo 5–6 dec. y `cluster_id` en detección de clústeres, detección de precisión `<=2` dec., código `SUSPECTED_LAT_LON_SWAP`, cálculo de `distance_to_declared_dept_km` (`>500 km`), regla de rechazo de lote `>5%` fuera de Perú y advertencias para direcciones vacías/placeholder o cortas.
4. **Compuerta territorial IGN (P1):** Descarga e inspección autorizada de `DISTRITOS_LIMITES.zip` (9 criterios) para habilitar `ST_Contains` y promoción a `COINCIDENTE_CON_DISTRITO`.
5. **Re-staging bajo esquema post-`F3-06` (P1):** La BD SQLite local histórica de F3-03 carece de `factual_metadata_json`; cualquier promoción controlada de RENIPRESS en F4 deberá partir de una carga en esquema vigente (`0002` aplicada).
6. **API de lectura pública y seguridad (P1, fase posterior de F4):** Serializadores de lista blanca, queryset obligatorio `public_catalog()`, validación estricta de `bbox`/`q`/`ubigeo`, *throttling* DRF, formato `RFC 7807` y pruebas de autorización/no fuga.

---

## 15. Decisiones pendientes del propietario

Antes de autorizar el inicio de implementación de F4, se requiere decisión expresa del propietario sobre:

1. **Autorización de inicio de F4 y alcance de `F4-02`:** Confirmar si autoriza abrir el primer bloque de implementación de F4 centrado en **endurecimiento del dominio geográfico, flujo editorial/revisión y motor de calidad** (manteniendo aún deshabilitada la API pública).
2. **Compuerta IGN (`DISTRITOS_LIMITES.zip`):** Decidir si autoriza desde ahora la descarga controlada fuera de Git y auditoría técnica de los 9 criterios sobre `DISTRITOS_LIMITES.zip` (`ODC-By 1.0`, PNDA), o si prefiere ejecutar `F4-02` con respaldo determinista (`DECLARADA_EN_PERU` + bounding box departamental) y evaluar IGN en `F4-03`.
3. **Política de mapeabilidad para `DECLARADA_EN_PERU`:** Confirmar si en la futura API pública los registros `DECLARADA_EN_PERU` (únicos, fuera de clústeres y dentro de bounding box/distrito) podrán ser `is_mappable = True` con etiqueta explícita *"Coordenada oficial sin corroborar"* (como prevé [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md) §2.4) o si únicamente se mostrarán pines con `COINCIDENTE_CON_DISTRITO` / `VERIFICADA_MANUALMENTE`.
4. **Actualización de snapshot RENIPRESS:** Decidir si para pruebas de promoción en F4 se reutiliza offline el archivo ya conservado (`RENIPRESS_30-11-2026.csv`) o se autoriza una nueva descarga controlada en vivo desde PNDA.

---

## 16. Criterios de aceptación propuestos para F4

Para poder cerrar F4 en el futuro se proponen los siguientes criterios verificables:

1. **Cero bypass editorial:** Ningún cambio en `editorial_status`, `is_publicly_visible`, `validated_lat`/`validated_lon`, `confidence_state` o `is_mappable` puede ejecutarse desde servicios ni Django Admin sin `Review` humana (responsable + justificación) y `AuditEvent` append-only.
2. **Integridad en base de datos:** `CheckConstraint` en PostgreSQL y `geom_point` sincronizado con índice `GiST` verificados en CI PostgreSQL 17 + PostGIS 3.5.
3. **Cobertura completa de los 10 controles de calidad geográfica:** Todos los controles de la Sección 6 implementados y cubiertos por pruebas unitarias y de integración (con validación poligonal IGN si fue autorizada, o con estado explícito `DECLARADA_EN_PERU` sin auto-corroboración si siguió diferida).
4. **Separación estricta staging → Capa 2 → publicación:** Ningún registro inactivo, no publicado o con estado geográfico dudoso/clúster aparece en `/api/v1/establishments*` ni en `/api/v1/establishments/locations`.
5. **Contratos API v1 verificados y seguros:** Búsqueda por nombre (`FTS spanish` + `unaccent` + `pg_trgm`), filtros `UBIGEO`/sector/categoría, ficha con procedencia/confianza/última verificación, endpoint GeoJSON con `unmapped_matching_count`, *throttling* activo, cero exposición de metadatos internos/auditoría/placeholders y pruebas de seguridad/autorización aprobadas en CI PostGIS.
6. **Alternativa de lista y transparencia cartográfica:** Diseño/contrato listo para vista Lista accesible independiente del mapa, atribución `ODC-By` y `ODbL`, y prohibición verificada de centroides distritales y de `tile.openstreetmap.org`/`nominatim.openstreetmap.org`.

---

## 17. Recomendación del siguiente bloque

- **Bloque recomendado:** **`F4-02 — Endurecimiento del dominio geográfico, flujo auditado de revisión/publicación y motor determinista de calidad espacial`** *(requiere autorización expresa del propietario antes de iniciar)*.
- **Alcance acotado sugerido para `F4-02`:**
  1. Cerrar los bypass de [establishments/admin.py](../../backend/apps/establishments/admin.py) y [validation/admin.py](../../backend/apps/validation/admin.py) y crear el servicio auditado de curaduría geográfica y publicación controlada Capa 2 → Capa 3.
  2. Añadir migración aditiva con índices de directorio, `CheckConstraint`s, indicador de ubicación vigente y sincronización PostGIS de `geom_point` validada en CI.
  3. Completar los controles de calidad faltantes (redondeo clústeres + `cluster_id`, `distance_to_declared_dept_km`, precisión `<=2` dec., `SUSPECTED_LAT_LON_SWAP`, regla `>5%` bbox y direcciones incompletas).
  4. Mantener todavía `public_catalog_enabled: False` hasta que `F4-03` implemente y pruebe los endpoints de solo lectura `/api/v1/establishments*` con throttling y lista blanca de campos (y, si el propietario lo autoriza, ejecutar la auditoría de 9 puntos sobre `DISTRITOS_LIMITES.zip` del IGN en un sub-bloque dedicado).

---

## 18. Addendum — Implementación del bloque `F4-02` (`2026-12-09`)

- **Rama local:** `feat/f4-02-geospatial-hardening` (creada desde `main` @ `6df66b1f08dfb0fd42a411fb04e7df8e1a023b92`, sin `push`, sin PR y sin modificar `main`).
- **Estado de `F4-02`:** **`IMPLEMENTADO, PENDIENTE DE VALIDACIÓN`** *(validación local completa aprobada; falta la ejecución en CI PostgreSQL 17 + PostGIS 3.5 tras autorización de publicación de rama y PR)*.
- **Decisiones del propietario aplicadas estrictamente:**
  1. **IGN diferido a `F4-03`:** cero descargas de `DISTRITOS_LIMITES.zip` y cero `ST_Contains` dependiente de IGN.
  2. **`DECLARADA_EN_PERU` no mapeable:** `GeographicLocation.NON_MAPPABLE_STATES`, `GeographicLocation.clean()`, `ck_geo_mappable_requires_corroborated_state` y el trigger PostGIS `trg_geo_location_sync_geom_point` bloquean cualquier intento de marcar `DECLARADA_EN_PERU` como `is_mappable=True` o poblar `geom_point`.
  3. **RENIPRESS histórico intacto:** cero descargas nuevas; snapshot local `0ebc091815f7926f_RENIPRESS_30-11-2026.csv` intacto y excluido de Git.
  4. **Catálogo público deshabilitado:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` en [settings/base.py](../../backend/config/settings/base.py) y [urls.py](../../backend/config/urls.py); `publish_establishment()` bloqueado con `PublicationDisabledError`.

### Resolución verificada de hallazgos de `F4-01`

| Hallazgo `F4-01` | Resolución implementada en `F4-02` | Evidencia y pruebas |
| :--- | :--- | :--- |
| **1. Bypass en Django Admin** | `StrictlyReadOnlyGovernanceAdmin` ampliado (`inlines=()`, `save_related` → `PermissionDenied`) y aplicado a las `6` clases de [establishments/admin.py](../../backend/apps/establishments/admin.py) y a `ValidationIssueAdmin`/`ReviewAdmin` en [validation/admin.py](../../backend/apps/validation/admin.py); conservada lectura bajo `view_*` | [test_f4_admin_bypass_hardening.py](../../backend/tests/audit/test_f4_admin_bypass_hardening.py) (`9` pruebas aprobadas) |
| **2. Falta flujo editorial Capa 2 → Capa 3** | Implementado `EstablishmentEditorialService` en [establishments/editorial.py](../../backend/apps/establishments/editorial.py): `verify_location_manually`, `hide_location_pin`, `authorize_for_publication` (`APROBACION_LOTE`, `is_publicly_visible=False`), `publish_establishment` (bloqueado por `SANVIA_PUBLIC_CATALOG_ENABLED=False`), `revert_editorial_action` no destructiva y `describe_lifecycle_stage` | [test_f4_editorial_service.py](../../backend/tests/pipeline/test_f4_editorial_service.py) (`4` pruebas aprobadas: atomicidad, idempotencia, revisión obsoleta/rechazada, reversión y `CheckConstraint` DB) |
| **3. Sincronización `geom_point` PostGIS y restricciones DB** | Migración aditiva [0003_geographic_hardening_constraints_and_indexes.py](../../backend/apps/establishments/migrations/0003_geographic_hardening_constraints_and_indexes.py) (`is_current`, `6` índices, `7` constraints DB); trigger único `trg_geo_location_sync_geom_point` (SRID `4326`, `ST_MakePoint(lon, lat)`, limpieza automática a `NULL`), constraints `chk_geo_geom_point_*` e índice parcial `idx_geo_location_mappable_current_gist` en [postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql) | [test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py) (`5` pruebas `@pytest.mark.postgis` listas para validación real en CI PostgreSQL 17 + PostGIS 3.5) |
| **4. Motor determinista de calidad geográfica** | Nuevo módulo [validation/geo_quality.py](../../backend/apps/validation/geo_quality.py) integrado en [schemas.py](../../backend/apps/validation/schemas.py) y [renipress.py](../../backend/apps/ingestion/connectors/renipress.py): precisión `<=2` dec., redondeo 6 dec. + `cluster_id` determinista sin mutar `raw_*`, `SUSPECTED_LAT_LON_SWAP`, distancia `>500 km` por bbox departamental (`0` falsos positivos en `27,101` activos offline), direcciones incompletas y regla de lote `>5%` fuera de Perú | [test_f4_geo_quality_engine.py](../../backend/tests/unit/test_f4_geo_quality_engine.py) (`3` pruebas aprobadas) + regresión F3 intacta |

- **Pruebas locales ejecutadas tras `F4-02`:** `manage.py check` (`0` issues), `makemigrations --check --dry-run` (`No changes detected`), `pip check` (`0` errores, `0` dependencias nuevas) y `pytest` (**`63 passed, 0 failed, 7 skipped, 0 warnings`** — `5` `@pytest.mark.postgis` pendientes de CI real + `2` `@pytest.mark.live_source` opt-in).
- **Reservado a `F4-03`:** (1) validación en CI PostgreSQL 17 + PostGIS 3.5 de la rama `feat/f4-02-geospatial-hardening` al autorizarse su push/PR, (2) compuerta IGN (`DISTRITOS_LIMITES.zip` + auditoría de 9 puntos + `ST_Contains`), y (3) diseño/implementación controlada de la API de solo lectura `/api/v1/establishments*` con *throttling* y lista blanca de campos.

---

## 19. Addendum — Integración PR `#3` y Cierre Verificado `F4-02-CIERRE` (`2026-12-10`)

*(Conservando la cronología del corte `2026-12-09` de la Sección 18)*:

- **Integración verificada en `origin/main`:** [PR `#3`](https://github.com/Blueisazul/salud-publica-platform/pull/3) (`feat/f4-02-geospatial-hardening` → `main`) fue fusionado el `2026-12-10T14:58:13Z` mediante el merge commit `294772a3ef8cd4afb240fc1e4b1d6f588ed3528c` (head `88582b1be414809417d20e22f89ec50932e00b55`, `4` commits, `23` archivos).
- **Ejecuciones CI PostgreSQL `17.5` + PostGIS `3.5` verificadas (API + [`LOGS-F4`](https://blueisazul.github.io/publidoc/d/dfbf9c3a-d074-4613-adf9-41e96820e8df/raw.md)):**
  - Pre-merge (`pull_request` sobre `88582b1`): Run [`48568001696`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48568001696) / Job `149227985178`, `completed / success` (`47 s`, `15/15` pasos `success`).
  - Post-merge (`push` en `main` sobre `294772a`): Run [`48574327731`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731) / Job [`149250619690`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48574327731/job/149250619690), `completed / success` (`50 s`, `15/15` pasos `success`): `PostgreSQL 17.5`, `Python 3.13.18`, `27/27` migraciones `OK` (incl. `establishments.0003`), `postgis_extensions.sql` aplicado, Step 10 (`63 passed, 2 skipped, 5 deselected in 2.87s`) y Step 11 (`5 passed, 65 deselected in 1.88s`, las `5` pruebas `@pytest.mark.postgis` verificadas individualmente `PASSED`).
- **Estado formal de `F4-02` / `F4-02-CIERRE`:** **`COMPLETADA Y VERIFICADA`** — ver informe completo [F4-02-CIERRE-AUDIT.md](./F4-02-CIERRE-AUDIT.md) (promovido desde el corte inicial `PARCIAL` tras auditar el log íntegro `LOGS-F4`).
- **Estado de fase F4 y continuidad:** **F4 permanece `PARCIAL`** y **`F4-03` permanece sin iniciar**, condicionada al respaldo documental autorizado y a la autorización expresa de la compuerta territorial IGN (`DISTRITOS_LIMITES.zip`). Permanecen vigentes `SANVIA_PUBLIC_CATALOG_ENABLED = False` y `DECLARADA_EN_PERU` no mapeable.

---

## 20. Addendum — Auditoría, Integración Territorial IGN y Validación CI (`F4-03`, `2026-12-11` / `2026-12-12`)

- **Informe dedicado:** [F4-03-ign-territorial-audit.md](./F4-03-ign-territorial-audit.md).
- **Compuerta IGN ejecutada bajo autorización expresa:** `DISTRITOS_LIMITES.zip` descargado fuera de Git (`backend/var/staging_artifacts/IGN/`, `18,752,137` B, `SHA-256: 6e305a08b5324f40095f9d77bcdcab3f313e890ca56dda1ff4813ad2564e1842`), licencia **`ODC-By 1.0`** verificada, `EPSG:4326`, `1,891` distritos (`1,890/1,891` = `99.95%` frente a RENIPRESS `30-11-2026`, `1` código legado `160109` en `NO_COVERAGE`), dictamen **`APTA CON LIMITACIONES`**.
- **Integración en `main` y CI post-merge PostgreSQL `17.5` + PostGIS `3.5`:** [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) (`00f2f73e2ebe3d44084a98ca7cbda4dad097c180`, CI post-merge [`48923932662`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48923932662) `success`) y [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) (`d6ffc961c6df5d85617e3626075657578d660455`, CI post-merge [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343) `15/15` pasos `success`: migraciones `0001`–`0004` `OK`, `69 passed, 2 skipped` + **`8/8` `@pytest.mark.postgis` `PASSED`**; y auditoría manual `workflow_dispatch` [`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225): **`1,891/1,891` polígonos reales `ST_IsValid = TRUE`**, `0` solapamientos 2D, importación idempotente `25 DEP → 196 PROV → 1,891 DIST`) fusionados en `main`.
- **Inspección visual QGIS:** Aprobada sin anomalías críticas en **QGIS `3.44.16-Solothurn` LTR + GDAL `3.13.3` + GEOS `3.15.1`** (`1,891/1,891` válidas GEOS, `7` capturas PNG en `EPSG:4326`, confirmando `160109` en `NO_COVERAGE`).
- **Estado de `F4-03`:** **`COMPLETADA Y VERIFICADA` (`2026-12-12`)** (`F4` permanece `PARCIAL`, `SANVIA_PUBLIC_CATALOG_ENABLED = False` y `F4-04` no iniciada).
