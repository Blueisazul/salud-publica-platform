# Auditoría e Integración Territorial IGN — `F4-03`

- **Proyecto:** SANVIA ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform))
- **Fase:** F4 — Directorio geográfico nacional
- **Bloque:** `F4-03` / `F4-03-CIERRE-INTEGRACION` — Auditoría de los 9 criterios e integración territorial IGN (`DISTRITOS_LIMITES.zip`)
- **Fecha de ejecución:** `2026-12-11` *(cierre verificado `2026-12-12 UTC`: PR `#4` y PR `#5` fusionados en `main`, CI post-merge `48924357343`, validación PostGIS `1,891/1,891` en run `48922136225` e inspección visual en QGIS `3.44.16-Solothurn` LTR)*
- **Integración en `main`:** [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) (`00f2f73e2ebe3d44084a98ca7cbda4dad097c180`) y [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) (`d6ffc961c6df5d85617e3626075657578d660455`, padres `00f2f73` y `aa5f7bd`; respaldo documental de cierre en rama `docs/f4-03-closure-evidence`)
- **Estado de `F4-03`:** **`COMPLETADA Y VERIFICADA`** *(todos los criterios de cierre verificados: PR `#4` y PR `#5` integrados en `main`, CI post-merge [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343) `15/15` pasos `success` con `69 passed, 2 skipped` + `8/8` `@pytest.mark.postgis` `PASSED`, validación real en PostgreSQL `17.5` + PostGIS `3.5` de los `1,891/1,891` polígonos completos [`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225), inspección visual offline aprobada en QGIS `3.44.16-Solothurn` LTR + GDAL `3.13.3` sobre `7` capturas en `EPSG:4326` y auditoría de gobernanza sin hallazgos)*
- **Dictamen de idoneidad de la fuente IGN:** **`APTA CON LIMITACIONES`**
- **Estado de fase F4:** **`PARCIAL`** *(catálogo público deshabilitado: `SANVIA_PUBLIC_CATALOG_ENABLED = False`; cero publicación ciudadana)*

---

## 1. Identificación de la fuente

- **Institución publicadora:** Instituto Geográfico Nacional del Perú (IGN).
- **Plataforma oficial:** Plataforma Nacional de Datos Abiertos (PNDA).
- **Dataset:** `Limites Departamentales` (`limites-departamentales`).
- **Dataset ID:** `6c5c52fd-047d-4ba7-9ac7-3865860118c2`.
- **URL oficial del dataset:** https://www.datosabiertos.gob.pe/dataset/limites-departamentales
- **Metadato DCAT XML oficial:** https://www.datosabiertos.gob.pe/dataset/limites-departamentales.xml
- **Recurso objetivo:** `Limites Distritales` (`DISTRITOS_LIMITES.zip`, Resource ID `a43e17c8-fa37-463d-aa7e-2ce2a272491b`).
- **Descripción declarada en PNDA:** *"En este dataset se encontrarán los límites referenciales del Perú a la escala 1: 100 000"*.

## 2. Procedencia e integridad (Criterio 1)

Descarga controlada ejecutada el `2026-12-11T20:54:34Z` mediante `PoliteHttpClient` (`User-Agent: SANVIA/0.1`, `require_https=True`, `respect_robots_txt=True`, dominio estricto `www.datosabiertos.gob.pe`), almacenada exclusivamente fuera del repositorio Git en `backend/var/staging_artifacts/IGN/DISTRITOS_LIMITES.zip` (`git check-ignore`: excluida por `.gitignore:85:backend/var/`):

| Campo de procedencia | Valor verificado |
| :--- | :--- |
| URL original y final | `https://www.datosabiertos.gob.pe/sites/default/files/DISTRITOS_LIMITES.zip` (sin redirecciones fuera de dominio) |
| HTTP Status / Content-Type | `200 OK` / `application/zip` |
| Fecha/hora descarga (UTC) | `2026-12-11T20:54:34.779230+00:00` |
| Tamaño real vs. declarado DCAT | **`18,752,137` bytes** == `18,752,137` bytes (`dcat:byteSize`) — coincidencia exacta |
| `ETag` HTTP | `"685ad474-11e2289"` |
| `Last-Modified` HTTP | `Tue, 24 Jun 2025 16:38:12 GMT` (`dct:modified` del recurso: `2025-06-24T11:38:26-05:00`; del dataset: `2023-08-01T10:07:06-05:00`) |
| `SHA-256` del ZIP | `6e305a08b5324f40095f9d77bcdcab3f313e890ca56dda1ff4813ad2564e1842` |
| Ficha reproducible local | `backend/var/staging_artifacts/IGN/DISTRITOS_LIMITES.provenance.json` (fuera de Git) |

## 3. Licencia y atribución (Criterio 7)

- **Licencia verificada en ficha actual de PNDA (`2026-12-11`):** `Open Data Commons Attribution License` (`http://opendefinition.org/licenses/odc-by/`).
- **Texto canónico verificado (`HTTP 200`):** [Open Data Commons Attribution License (ODC-By) v1.0](https://opendatacommons.org/licenses/by/1-0/).
- **Separación legal explícita:**
  1. **Software SANVIA:** `Apache-2.0` ([LICENSE](../../LICENSE)) — independiente de los datos territoriales.
  2. **Base de datos territorial IGN:** `ODC-By 1.0` — permite compartir, modificar y crear bases derivadas u obras producidas bajo obligación de atribución visible y conservación de avisos de licencia.
  3. **Contenidos individuales / fuente interna:** El atributo `FUENTE` del `.dbf` declara `'INEI'` en el `100%` (`1,891`) de filas y el linaje XML declara `LÍMTES REFERENCIALES\PERU_DISTRITOS_2022`; ODC-By 1.0 cubre derechos de base de datos, no otorga validez legal catastral ni derechos ajenos no contemplados.
  4. **Separación de conjuntos:** Límites IGN (`ODC-By 1.0`) se mantienen estrictamente separados de RENIPRESS (`ODC-By 1.0`, SUSALUD/PNDA) y de datos OSM (`ODbL 1.0`, prohibida geocodificación OSM y `tile.openstreetmap.org`/`nominatim.openstreetmap.org`).

### Ficha de atribución reutilizable (para documentación técnica y futura UI — sin habilitar publicación)

> **Límites distritales referenciales (escala 1:100 000):** Instituto Geográfico Nacional del Perú (IGN) vía Plataforma Nacional de Datos Abiertos (PNDA), dataset *Limites Departamentales* (`6c5c52fd-047d-4ba7-9ac7-3865860118c2`, recurso `DISTRITOS_LIMITES.zip`, modificación `2025-06-24`, fuente referencial interna INEI), bajo licencia **Open Data Commons Attribution License (ODC-By 1.0)** (https://opendatacommons.org/licenses/by/1-0/). Los límites son referenciales y no sustituyen demarcación territorial legal vinculante.

## 4. Hash

- **SHA-256 `DISTRITOS_LIMITES.zip`:** `6e305a08b5324f40095f9d77bcdcab3f313e890ca56dda1ff4813ad2564e1842`.
- **SHA-256 DCAT XML (`limites-departamentales.xml`, corte `2026-12-11`):** `1f9e106fe18c0a48b032f687d37889c470dfb7853e9490b62938719b06e2ee29`.

## 5. Estructura interna (Criterio 2)

Inspección directa sin extraer al repositorio (`import_ign_territorial_limits --audit-only`):

| Archivo interno | Tamaño sin comprimir | Fecha interna ZIP | Rol |
| :--- | ---: | :--- | :--- |
| `DISTRITOS.shp` | `27,381,164` B | `2024-03-14 09:27:28` | Geometrías ESRI Polygon (`shape_type=5`, `1,891` entidades) |
| `DISTRITOS.dbf` | `516,597` B | `2024-03-14 09:27:28` | Atributos dBASE III (`1,891` filas, `0` borradas, fecha cabecera `2024-03-14`) |
| `DISTRITOS.shx` | `15,228` B | `2024-03-14 09:27:28` | Índice espacial (`1,891` registros — coincide `100%` con `.shp` y `.dbf`) |
| `DISTRITOS.prj` | `145` B | `2023-02-08 15:35:28` | Definición CRS WKT |
| `DISTRITOS.CPG` | `5` B | `2024-03-14 09:27:28` | Codificación declarada: **`UTF-8`** |
| `DISTRITOS.sbn` / `.sbx` | `17,948` / `956` B | `2023-02-08 15:35:28` | Índices espaciales propietarios Esri |
| `DISTRITOS.shp.xml` | `2,998` B | `2024-03-14 09:27:28` | Linaje ArcGIS (`LÍMTES REFERENCIALES\PERU_DISTRITOS_2022`) |

Capas: `1` (`DISTRITOS`). Archivos faltantes o inconsistencias de conteo: **`0`**.

## 6. CRS y resolución (Criterio 3)

- **Texto verbatim de `DISTRITOS.prj`:**
  ```text
  GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137.0,298.257223563]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]
  ```
- **CRS identificado:** **WGS 84 Geográfico (`EPSG:4326`)**, datum `D_WGS_1984`, unidades en grados decimales (`Degree`).
- **Extensión espacial verificada (`.shp`):** Longitud `X ∈ [-81.328230, -68.652279]`, Latitud `Y ∈ [-18.350928, -0.038606]` — `100%` coherente con el territorio peruano (`[-81.5, -68.5]`, `[-18.5, 0.1]`).
- **Escala y limitación cartográfica:** `1:100,000` (referencial; tolerancia visual/cartográfica típica del orden de decenas de metros en borde de polígono).

## 7. Esquema de atributos `.dbf`

`10` columnas verificadas: `OBJECTID_1` (`N`, 10), `UBIGEO` (`C`, 6), `CODDEP` (`C`, 2), `DEPARTAMEN` (`C`, 50), `CODPROV` (`C`, 2), `PROVINCIA` (`C`, 50), `CODDIST` (`C`, 2), `DISTRITO` (`C`, 50), `CAPITAL` (`C`, 50), `FUENTE` (`C`, 50 — `1,891/1,891` igual a `'INEI'`).

## 8. UBIGEO (Criterio 4)

- **Total de registros:** `1,891` (`25` departamentos, `196` provincias, `1,891` distritos).
- **Códigos válidos de `6` dígitos (`^\d{6}$`):** **`1,891 / 1,891` (`100%`)**.
- **Nulos / malformados / duplicados:** **`0` / `0` / `0`**.
- **Códigos con cero inicial (`01xxxx`–`09xxxx`):** **`920`** — preservados estrictamente como texto (`CharField` en `AdministrativeArea.ubigeo_code`, sin conversión a entero).
- **Consistencia interna `CODDEP + CODPROV + CODDIST == UBIGEO`:** **`0` discrepancias**.

## 9. Calidad geométrica (Criterio 5)

Resultados de inspección estructural pre-PostGIS sobre las `1,891` geometrías (`1,903` partes, `1,704,695` vértices):

- **Geometrías nulas / vacías / fuera de Perú:** `0` / `0` / `0`.
- **Anillos degenerados (`<4` vértices) / abiertos / área cero:** `0` / `0` / `0`.
- **Geometrías duplicadas exactas:** `0`.
- **Multipolígonos multi-isla (`>1` anillo exterior):** `8` entidades (requiere almacenamiento en `MultiPolygon` vía `ST_Multi`).
- **Polígonos con huecos (anillos interiores):** `2` huecos (anidados correctamente dentro de su anillo exterior contenedor).
- **Validación topológica completa en PostgreSQL `17.5` + PostGIS `3.5` real (`2026-12-12 UTC`, Run [`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225) / Job `150463672699`, `validate_ign_territorial_postgis`, `silent_make_valid_used: false`):**
  - **Entidades cargadas y evaluadas:** **`1,891 / 1,891`** (`1,704,695` vértices totales, reporte por entidad de `1,891` líneas en artefacto CI `ign-1891-postgis-validation-artifacts` / copia local excluida de Git en `backend/var/staging_artifacts/IGN/postgis_validation_48922136225/`).
  - **`ST_IsValid = TRUE`:** **`1,891 / 1,891` (`100.00%`)** — **`0` geometrías inválidas** (sin usar `ST_MakeValid`).
  - **Nulas / Vacías / SRID distinto de `4326` / Fuera de bbox Perú / Duplicadas:** **`0` / `0` / `0` / `0` / `0`**.
  - **Superposiciones areales 2D (`ST_Relate(a.geom, b.geom, '2********')`):** **`0` pares totales (`0` > `100 m²`)**.
  - **Importación real e idempotencia (`IgnTerritorialImportService`):** 1.ª ejecución `1,891 created, 0 rejected`; 2.ª ejecución `0 created, 0 updated, 1,891 unchanged` (`idempotent_ok: true`); jerarquía **`25 DEP → 196 PROV → 1,891 DIST`** (`0` huérfanos); `160109` ausente (`NO_COVERAGE` preservada).

## 10. Cobertura frente a RENIPRESS (Criterio 6)

Comparación reproducible contra el snapshot histórico local `RENIPRESS_30-11-2026.csv` (sin descarga live nueva):

| Métrica de cobertura (`30-11-2026`) | Valor | Observación |
| :--- | :---: | :--- |
| UBIGEOs válidos en IGN (`DISTRITOS_LIMITES.zip`) | `1,891` | `25` DEP / `196` PROV / `1,891` DIST |
| UBIGEOs en RENIPRESS (`ALL` y `ACTIVO`) | `1,891` | Misma cardinalidad, `1` código distinto por lado |
| **Coincidencia exacta (`IGN ∩ RENIPRESS`)** | **`1,890 / 1,891` (`99.95%`)** | Habilita corroboración espacial directa sobre `99.95%` de distritos con IPRESS |
| **UBIGEO en RENIPRESS ausente en IGN (`1`)** | **`160109`** (`LORETO / MAYNAS / PUTUMAYO`, `2` IPRESS activas con coords.: `00031444`, `00037475`) | **Código heredado previo a la Ley N.° 30186 (2014)** que creó la provincia de Putumayo (`1608`); IGN contiene los `4` distritos actuales (`160801`–`160804`) y RENIPRESS ya usa `1608*` en `26` filas. Queda explícitamente en `NO_COVERAGE` sin remapeo silencioso. |
| **UBIGEO en IGN ausente en RENIPRESS (`1`)** | **`151026`** (`LIMA / YAUYOS / SAN JOAQUIN`) | Distrito sin IPRESS registradas en el corte `30-11-2026`. |
| Diferencias ortográficas de nombre en UBIGEOs coincidentes | `30` | Tildes, guiones o abreviaturas (`UBIGEO` es la clave autoritativa, nunca el texto). |

## 11. Resumen de auditoría de los nueve criterios

| # | Criterio (`f2-design-report.md` §4.2) | Estado | Evidencia clave |
| :-: | :--- | :---: | :--- |
| 1 | Procedencia e integridad | **APROBADO** | HTTP `200`, `18,752,137` B exactos vs. DCAT, SHA-256 registrado, fuera de Git |
| 2 | Estructura interna | **APROBADO** | `8` archivos completos (`.shp`/`.shx`/`.dbf`/`.prj`/`.CPG`), `UTF-8`, `1,891` registros consistentes |
| 3 | CRS y resolución | **APROBADO** | `EPSG:4326` (`GCS_WGS_1984`) verificado en `.prj`; escala referencial `1:100,000` |
| 4 | UBIGEO | **APROBADO** | `1,891/1,891` de `6` dígitos, `920` con cero inicial, `0` nulos/duplicados/malformados |
| 5 | Validez geométrica | **APROBADO** | **`1,891/1,891` (`100%`) `ST_IsValid = TRUE` en PostgreSQL `17.5` + PostGIS `3.5`** ([`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225)), `0` nulas/vacías/inválidas/duplicadas/solapamientos 2D, `silent_make_valid_used: false` |
| 6 | Cobertura vs. RENIPRESS `2026` | **APROBADO CON LIMITACIÓN** | `1,890/1,891` (`99.95%`); `1` código legado `160109` (`2` IPRESS) manejado como `NO_COVERAGE` |
| 7 | Licencia y atribución | **APROBADO** | `ODC-By 1.0` verificada en PNDA y Open Data Commons; atribución IGN/PNDA/INEI preparada |
| 8 | Carga de prueba PostGIS / QGIS | **APROBADO** | **`8/8` `@pytest.mark.postgis` `PASSED` en post-merge `main`** ([`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343)) + **carga real e idempotencia `1,891/1,891` en PostGIS `3.5`** ([`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225)) + **inspección visual aprobada en QGIS `3.44.16-Solothurn` LTR / GDAL `3.13.3`** (`7` capturas en `EPSG:4326`, `0` anomalías críticas) |
| 9 | Dictamen de idoneidad | **EMITIDO** | **`APTA CON LIMITACIONES`** |

## 12. Dictamen de idoneidad (Criterio 9)

- **Clasificación:** **`APTA CON LIMITACIONES`**.
- **Alcance habilitado de corroboración espacial:** Habilita `ST_Contains` / `ST_Covers` en PostgreSQL 17 + PostGIS 3.5 para los **`1,890` UBIGEOs con cobertura poligonal válida** (`99.95%` de los distritos activos en RENIPRESS `30-11-2026`). El UBIGEO heredado `160109` (y cualquier distrito futuro sin polígono) se conserva en `NO_COVERAGE` / `DECLARADA_EN_PERU` sin inventar geometrías ni asignar centroides.

## 13. Arquitectura de integración

Reutiliza estrictamente las `17` entidades aprobadas (`ADR-06`) y **cero dependencias Python nuevas** (`requirements.lock` intacto):

1. [backend/apps/establishments/ign_shapefile.py](../../backend/apps/establishments/ign_shapefile.py): lector puro stdlib de ZIP Shapefile (`.shp`/`.shx`/`.dbf`/`.prj`/`.cpg`), detección explícita de CRS (`EPSG:4326`, `32717`–`32719`), construcción `MULTIPOLYGON` con anidamiento de huecos y detección de anomalías estructurales.
2. [backend/apps/establishments/territorial.py](../../backend/apps/establishments/territorial.py):
   - `IgnTerritorialImportService`: exige PostgreSQL + PostGIS reales (`PostgisRequiredError` en SQLite), valida licencia `ODC-By 1.0` y SHA-256, aplica transformación CRS explícita (`ST_Transform` solo si `source_srid != 4326`), rechaza `ST_IsValid=False` / vacías / duplicadas / SRID incorrecto, persiste jerarquía `DEP → PROV → DIST` en `AdministrativeArea` con idempotencia por `geometry_sha256`, vincula `Address.administrative_area` y registra `AuditEvent` (`TERRITORIAL_IMPORT`).
   - `PostgisSpatialCorroborationService`: exige PostgreSQL + PostGIS reales, verifica `ST_SRID = 4326`, diferencia explícitamente `ST_Contains` (`MATCH`, interior estricto) vs. `ST_Covers` (`BOUNDARY_MATCH`, punto exacto sobre el borde), detecta `MISMATCH_OTHER_DISTRICT`, `MISMATCH_OUTSIDE_ALL` y `NO_COVERAGE`, abre `ValidationIssue` `CRITICA` en discrepancias, emite `AuditEvent` (`SPATIAL_CORROBORATION`), **no altera `raw_norte_lat`/`raw_este_lon`**, **no cambia `Establishment.editorial_status` ni `is_publicly_visible`**, **no activa `is_mappable=True` automáticamente** y **no degrada `VERIFICADA_MANUALMENTE`**.
3. [backend/apps/establishments/postgis_extensions.sql](../../backend/apps/establishments/postgis_extensions.sql): añade constraint espacial idempotente `chk_admin_area_geom_srid_4326` (`ST_SRID = 4326 AND ST_IsValid AND NOT ST_IsEmpty`).
4. Comandos CLI reproducibles: [import_ign_territorial_limits.py](../../backend/apps/establishments/management/commands/import_ign_territorial_limits.py) y [corroborate_establishments_spatial.py](../../backend/apps/establishments/management/commands/corroborate_establishments_spatial.py).
5. [backend/apps/establishments/admin.py](../../backend/apps/establishments/admin.py): expone los campos de procedencia y corroboración manteniendo `StrictlyReadOnlyGovernanceAdmin`.

## 14. Migraciones y resolución de discrepancia histórica (`0004`)

- **Migración aditiva reversible:** [backend/apps/establishments/migrations/0004_territorial_provenance_and_corroboration.py](../../backend/apps/establishments/migrations/0004_territorial_provenance_and_corroboration.py) (`+11` campos aditivos en `AdministrativeArea` y `GeographicLocation` + `2` índices `idx_admin_area_level_valid` e `idx_geo_corroboration_res`; `0` columnas eliminadas; depende de `establishments.0003` e `ingestion.0002`, verificado por `test_migration_0004_is_strictly_additive_and_depends_on_0003`).
- **Discrepancia histórica investigada y resuelta:** En la ejecución inicial de `F4-03`, la prueba temporal en Windows terminó con `exit 1` tras imprimir `MIGRATION_0004_REVERSIBLE_OK` debido exclusivamente a `PermissionError: [WinError 32]` al eliminar `mig_test.sqlite3` sin cerrar previamente las conexiones Django (`connections.close_all()`). Al cerrar las conexiones en `finally:`, la prueba local de reversibilidad `0003 → 0004 → 0003 → 0004` finalizó con `exit 0` (`SQLITE_LOCAL_MIGRATION_0003_0004_0003_0004_OK`).
- **Validación real PostgreSQL 17 + PostGIS 3.5 (sin simular en SQLite):** Dado que SQLite no valida la reversibilidad de operaciones PostGIS y el host Windows carece de Docker/PostgreSQL local (`docker`/`psql` no instalados), se incorporó la prueba real `test_postgis_migration_0004_forward_reverse_and_reapply` en [test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py), que ejecuta el ciclo completo `0003 + postgis_extensions.sql → 0004 → 0003 → 0004` sobre una base PostgreSQL 17 + PostGIS 3.5 desechable en GitHub Actions CI.

## 15. Pruebas implementadas

- **Unitarias y de gobernanza (offline + CI Step 10):** [backend/tests/unit/test_f4_ign_territorial.py](../../backend/tests/unit/test_f4_ign_territorial.py) (`5` pruebas sobre Shapefile ZIP 100% sintético, detección `.prj`/CRS, ceros iniciales, multipolígonos con hueco, anomalías estructurales, CLI `--audit-only`, rechazo explícito de SQLite con `PostgisRequiredError` y verificación aditiva de `0004`).
- **Integración real PostgreSQL 17 + PostGIS 3.5 (CI Step 11):** `3` pruebas nuevas en [backend/tests/integration_postgis/test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py) (elevando el bloque PostGIS de `5` a **`8`** pruebas):
  - `test_postgis_ign_territorial_import_idempotency_crs_and_validity`
  - `test_postgis_spatial_corroboration_contains_covers_mismatch_and_no_coverage`
  - `test_postgis_migration_0004_forward_reverse_and_reapply`

## 16. Resultados de validación

- **Local Windows (`Python 3.13.3`, `Django 6.1.4`, `pytest 9.2.0`, sin Docker ni PostgreSQL local):**
  - `manage.py check`: `0 issues` (`exit 0`).
  - `manage.py makemigrations --check --dry-run`: `No changes detected` (`exit 0`).
  - Reversibilidad local SQLite (`0003 → 0004 → 0003 → 0004` con `connections.close_all()`): `SQLITE_LOCAL_MIGRATION_0003_0004_0003_0004_OK` (`exit 0`; no sustituye PostGIS).
  - `pip check`: `No broken requirements found` (`0` dependencias nuevas).
  - `pytest -v -rs`: **`68 passed, 0 failed, 10 skipped in 3.07s`** (`0 warnings`; omitidas en local: `8` `@pytest.mark.postgis` + `2` `@pytest.mark.live_source`).
  - CLI `--audit-only` sobre `DISTRITOS_LIMITES.zip` real: `exit 0` (`1,891` entidades, `issues: []`).
- **CI PostgreSQL 17.5 + PostGIS 3.5 (`GitHub Actions`, `.github/workflows/backend-postgis-ci.yml`, `SANVIA_REQUIRE_POSTGIS=1`):**
  - **PR documental `#4`** ([`docs/f4-02-closure-evidence` → `main`](https://github.com/Blueisazul/salud-publica-platform/pull/4), commit `b6a72808d7d0fd54c034245972f41414b270b3de`, **abierto, sin fusionar**): Run [`48913746727`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48913746727) (`job 150435410647`, `completed / success`, `46 s`): `PostgreSQL 17.5`, `manage.py check` (`0 issues`), `makemigrations --check` (`No changes detected`), migraciones `0001`–`0003` `OK`, `63 passed, 2 skipped, 5 deselected` y `5/5` pruebas PostGIS `PASSED`.
  - **Primera ejecución CI de PR `#5`** ([`feat/f4-03-ign-territorial-integration` → `main`](https://github.com/Blueisazul/salud-publica-platform/pull/5), commit `92696b4`): Run [`48914094240`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48914094240) (`job 150436583660`, `completed / failure`, `48 s`): aprobó migraciones `0001`–`0004`, `postgis_extensions.sql`, `68 passed, 2 skipped` y `5/8` PostGIS (incluida reversibilidad `0004`), y detectó **2 defectos reales** en `3/8` PostGIS: (1) `before_json`/`after_json` en lugar de `diff_before_json`/`diff_after_json` en [territorial.py](../../backend/apps/establishments/territorial.py), y (2) `INSERT` SQL crudo anterior a `0004` sin las columnas `NOT NULL` de procedencia en [test_postgis_integration.py](../../backend/tests/integration_postgis/test_postgis_integration.py). Ambos se corrigieron en el commit `7a60350a5fd91faebd19082301600cbe4a0b0ca3`.
  - **Ejecución CI validada de PR `#5`** (commit `7a60350a5fd91faebd19082301600cbe4a0b0ca3`, **abierto, sin fusionar**): Run [`48914502958`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48914502958) (`job 150437962407`, `completed / success`, `53 s`, `PostgreSQL 17.5` + `PostGIS 3.5` + `Python 3.13.18` + `pytest 9.2.0`):
    - `manage.py check`: `System check identified no issues (0 silenced).`
    - `manage.py makemigrations --check --dry-run`: `No changes detected`.
    - Migraciones: `establishments.0001_initial`, `0002`, `0003` y **`0004_territorial_provenance_and_corroboration`** aplicadas `OK`; `postgis_extensions.sql` ejecutado sin errores.
    - Suite general (`-m "not postgis"`): **`68 passed, 2 skipped, 8 deselected in 2.12s`** (`0 failed`; `2` skips corresponden a pruebas opt-in `live_source` SRC-01 y SRC-04).
    - Suite PostGIS real (`-m postgis`, `SANVIA_REQUIRE_POSTGIS=1`): **`8 passed, 70 deselected in 8.11s`** (`0 failed`, `0 skipped`):
      1. `test_postgis_extensions_spatial_types_gist_and_st_contains` — **`PASSED`**
      2. `test_postgresql_fts_unaccent_and_pg_trgm_spanish_search` — **`PASSED`**
      3. `test_postgresql_ddl_indexes_and_audit_event_db_immutability` — **`PASSED`**
      4. `test_django_orm_and_staging_pipeline_against_real_postgresql` — **`PASSED`**
      5. `test_postgis_geom_point_sync_trigger_srid_constraints_and_invalidation` — **`PASSED`**
      6. `test_postgis_ign_territorial_import_idempotency_crs_and_validity` — **`PASSED`**
      7. `test_postgis_spatial_corroboration_contains_covers_mismatch_and_no_coverage` — **`PASSED`**
      8. `test_postgis_migration_0004_forward_reverse_and_reapply` — **`PASSED`**
    - Errores SQL negativos esperados confirmados en el log del servidor PostgreSQL (`audit_auditevent` `UPDATE`/`DELETE`, `geom_point` `DECLARADA_EN_PERU` y `(0, 0)`, SRID `3857 != 4326`).
  - **Ejecuciones CI posteriores de PR `#5` y validación real de los `1,891` polígonos (`2026-12-12 UTC`):**
    - Commit `78a511e` (Run [`48914979217`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48914979217), Job `150439578480`) y commit `e785a00` (Run [`48917408782`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48917408782), Job `150447762791`): `15/15` pasos `success`, `68 passed, 2 skipped` + `8/8` `@pytest.mark.postgis` `PASSED`.
    - Commit `15262f1` — incorporación de [validate_ign_territorial_postgis.py](../../backend/apps/establishments/management/commands/validate_ign_territorial_postgis.py) y job manual `workflow_dispatch` en [.github/workflows/backend-postgis-ci.yml](../../.github/workflows/backend-postgis-ci.yml) (nunca ejecutado en `pull_request` ni `push`):
      - **PR `#5` (`pull_request`, Run [`48922140574`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922140574), Job `150463681518`, `49 s`):** `15/15` pasos `success`, **`69 passed, 2 skipped, 8 deselected`** + **`8/8` `@pytest.mark.postgis` `PASSED`** (`0 failed`, `0 skipped`); job manual correctamente `skipped` en `pull_request`.
      - **Auditoría completa de los `1,891` polígonos reales (`workflow_dispatch`, Run [`48922136225`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48922136225), Job `150463672699`, `12/12` pasos `success`, `PostgreSQL 17.5` + `PostGIS 3.5 USE_GEOS=1 USE_PROJ=1`):** descarga controlada vía `PoliteHttpClient` (`HTTP 200`, `18,752,137` B, `SHA-256: 6e305a08...`), **`1,891/1,891` `ST_IsValid = TRUE`** (`silent_make_valid_used: false`), `0` nulas/vacías/inválidas/duplicadas/fuera de Perú, **`0` solapamientos areales 2D**, importación real `1,891 created` + 2.ª corrida idempotente `1,891 unchanged` (`25 DEP → 196 PROV → 1,891 DIST`, `0` huérfanos, `160109` en `NO_COVERAGE`), y artefacto descargable `ign-1891-postgis-validation-artifacts` (`ign_1891_postgis_report.json`, `ign_1891_entities.jsonl` con `1,891` registros y `ign_1891_anomalies.geojson` vacío `0` anomalías).
    - **Integración en `main` y CI post-merge (`2026-12-12 UTC`):**
      - [PR `#4`](https://github.com/Blueisazul/salud-publica-platform/pull/4) fusionado en `main` (`00f2f73e2ebe3d44084a98ca7cbda4dad097c180`, CI post-merge [`48923932662`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48923932662) `success`).
      - [PR `#5`](https://github.com/Blueisazul/salud-publica-platform/pull/5) fusionado en `main` (`d6ffc961c6df5d85617e3626075657578d660455`, padres `00f2f73` y `aa5f7bd`), con **CI post-merge `push` sobre `main`** en Run [`48924357343`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48924357343) (Job `150471090345`, `15/15` pasos `success`, PostgreSQL `17.5` + PostGIS `3.5`): `manage.py check` (`0 issues`), `makemigrations --check --dry-run` (`No changes detected`), migraciones `0001`–`0004` `OK`, `postgis_extensions.sql` `OK`, **`69 passed, 2 skipped, 8 deselected in 2.30s`** y **`8/8` pruebas `@pytest.mark.postgis` `PASSED` (`8 passed, 71 deselected in 8.09s`)**; job manual `validate-ign-1891-postgis` correctamente `skipped` en `push`.
- **Inspección visual ejecutada en QGIS `3.44.16-Solothurn` LTR (`2026-12-12 UTC` — `APROBADA SIN ANOMALÍAS CRÍTICAS`):**
  - **Herramientas instaladas en espacio de usuario (`%LOCALAPPDATA%\sanvia-osgeo4w`, instalador oficial OSGeo4W v2 firmado por *The Open Source Geospatial Foundation*, modo seguro `-S` sin privilegios elevados, reversible):** **QGIS `3.44.16-Solothurn`**, **GDAL/OGR `3.13.3`**, **PROJ `9.8.1`**, **GEOS `3.15.1-CAPI-1.21.2`**.
  - **Proyecto y capas cargadas en `EPSG:4326`** (`backend/var/staging_artifacts/IGN/qgis_inspection/sanvia_ign_f403_inspection.qgz`, excluido de Git):
    1. `IGN_DISTRITOS_1891` (`1,891` entidades, `EPSG:4326`, categorizado por `CODDEP`, verificación nativa GEOS QGIS: **`1,891/1,891` válidas, `0` inválidas**).
    2. `IGN_ANOMALIES_POSTGIS` (`0` entidades, `SHA-256: 7d09e532...`).
    3. `RENIPRESS_ACTIVO_30_11_2026` (`20,130` IPRESS activas con coordenadas dentro de Perú, `X=ESTE`, `Y=NORTE`, `EPSG:4326`).
    4. `RENIPRESS_LEGACY_160109_NO_COVERAGE` (`2` IPRESS activas con UBIGEO legado `160109`: `00031444` y `00037475`).
  - **Checklist de revisión visual sobre `7` capturas PNG renderizadas con `QgsMapRendererParallelJob`** (`backend/var/staging_artifacts/IGN/qgis_inspection/captures/`, fuera de Git):
    - `01_peru_nacional_1891_distritos.png` (`SHA-256: 42e70b69...`) y `02_peru_nacional_con_renipress.png` (`1814c007...`): cobertura territorial nacional completa (`25` departamentos), continuidad de límites, cero polígonos desplazados ni deformaciones y alineación espacial sin desfase CRS frente a RENIPRESS.
    - `03_zoom_loreto_putumayo_160109.png` (`2d3d690a...`): los `4` distritos vigentes de Putumayo (`160801`–`160804`) están completos; las `2` IPRESS con UBIGEO legado `160109` se ubican en zonas distintas (`00037475` en el límite norte de `160803 TENIENTE MANUEL CLAVERO` y `00031444` al sur en `160101 IQUITOS` / `160108 PUNCHANA`), **corroborando visualmente** que `160109` debe permanecer en `NO_COVERAGE` sin remapeo silencioso.
    - `04_zoom_poligono_con_hueco.png` (`f1db6fa7...`): el hueco interior en `040119 SAN JUAN DE TARUCANI` (Arequipa) corresponde al cuerpo de agua natural **Laguna Salinas** (no es un defecto geométrico ni distrito ausente).
    - `05_zoom_lima_callao_fronteras.png` (`b6e1942f...`): límites nítidos y continuos entre Callao (`070101`–`070107`) y Lima (`1501*`), con alta coincidencia de densidad urbana RENIPRESS (1 punto marino aislado frente a La Punta/Isla San Lorenzo queda correctamente expuesto para revisión por PostGIS).
    - `06_zoom_segundo_poligono_con_hueco.png` (`b64a2811...`): el hueco interior en `200601 SULLANA` (Piura) encaja exactamente con el distrito enclave `200602 BELLAVISTA` sin brechas ni solapamientos.
    - `07_zoom_puno_titicaca_multi_islas.png` (`4787dc9d...`): verificados los `6` distritos multi-isla de Puno (`210102` Acora, `210103` Amantaní, `210106` Chucuito, `210107` Coata, `210112` Platería, `211307` Unicachi; más `150124` Pucusana y `150138` Santa María del Mar en Lima), con islas del Lago Titicaca e IPRESS correctamente posicionadas.
  - **Hashes SHA-256 de artefactos inspeccionados (fuera de Git):** `DISTRITOS_LIMITES.zip` (`6e305a08...`), `ign_1891_postgis_report.json` (`0c346ea0...`), `ign_1891_entities.jsonl` (`6ea2bcb9...`), `ign_1891_anomalies.geojson` (`7d09e532...`).

## 17. Limitaciones

1. Escala `1:100,000` referencial (bordes aproximados y exclusión de islotes costeros pequeños; mitigado diferenciando `MATCH` vs. `BOUNDARY_MATCH`).
2. `1` UBIGEO legado en RENIPRESS (`160109`, `2` IPRESS activas ubicadas en zonas distintas según inspección QGIS) sin polígono directo (`NO_COVERAGE` sin remapeo silencioso).
3. Advertencia no bloqueante heredada en GitHub Actions sobre deprecación de Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5`.
4. `SANVIA_PUBLIC_CATALOG_ENABLED = False` permanece deshabilitado; cero publicación ciudadana ni endpoints públicos.

## 18. Riesgos

- **Cambios distritales futuros (`2025+`):** nuevas leyes de creación distrital requerirán actualizar el corte IGN o mantener distritos nuevos en `NO_COVERAGE` sin inventar geometrías.
- **Confusión entre corroboración espacial y aprobación editorial:** mitigado manteniendo `is_mappable=False`, `editorial_status` intacto y `SANVIA_PUBLIC_CATALOG_ENABLED = False`.
- **Contaminación de licencias (`ODC-By` vs. `ODbL`):** mitigado prohibiendo geocodificación OSM y conservando procedencia/atribución separada por entidad.

## 19. Decisiones tomadas dentro del alcance autorizado

1. Implementar lector puro stdlib de Shapefile ZIP en lugar de añadir `pyshp`/`geopandas`/`GDAL` (OSS-first, cero dependencias nuevas, compatibilidad total Windows + Linux CI).
2. Reutilizar `AdministrativeArea` y `GeographicLocation` mediante migración aditiva `0004` conservando exactamente las `17` entidades aprobadas en `ADR-06`.
3. Evaluar simultáneamente `ST_Contains` y `ST_Covers` para distinguir puntos interiores (`MATCH`) de puntos exactos sobre el borde (`BOUNDARY_MATCH`) sin cambiar silenciosamente el criterio aprobado.
4. No habilitar `is_mappable=True` ni publicación ciudadana tras corroboración espacial automática.

## 20. Siguiente acción recomendada

1. Revisar y fusionar el PR documental de cierre `docs/f4-03-closure-evidence` → `main` para conservar esta evidencia consolidada en la rama principal.
2. Con `F4-03` **`COMPLETADA Y VERIFICADA`**, evaluar y autorizar el inicio del bloque **`F4-04`** (diseño e implementación controlada de la API de consulta de solo lectura `/api/v1/establishments*` con lista blanca de campos, *throttling*, validadores `bbox`/`ubigeo` y pruebas de seguridad, manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False` hasta aprobación expresa de publicación).
