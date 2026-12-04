# Informe Integral de Viabilidad — SANVIA (F1-06)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-06` (Consolidación de `INV-01`, `INV-02`, `INV-03`, `INV-04` e `INV-05`)
- **Prioridad:** P1
- **Fecha de consolidación y verificación:** 2026-12-02
- **Estrategia evaluada:** *OSS-first* con presupuesto inicial de **US\$0** (sin instalar ni integrar componentes, sin aprobar decisiones arquitectónicas ni habilitar F2 automáticamente).
- **Entradas consolidadas (verificadas localmente):** [source-inventory.md](./source-inventory.md) (`INV-01`), [legal-research.md](./legal-research.md) (`INV-04`), [oss-evaluation.md](./oss-evaluation.md) (`INV-02`), [geospatial-research.md](./geospatial-research.md) (`INV-03`), [competitive-analysis.md](./competitive-analysis.md) (`INV-05`), [source-samples/renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json), [metadato DCAT XML oficial de RENIPRESS en PNDA](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml) *(copia local `renipress-dcat-metadata.xml` excluida del respaldo público por redistribución pendiente de autorización)*, [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [CHANGELOG.md](../../CHANGELOG.md), [decision-register.md](../decisions/decision-register.md) y [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md).

---

## 1. Resumen ejecutivo y veredicto global

**Veredicto de viabilidad del MVP:** **`VIABLE CON CONDICIONES`**  
**Recomendación sobre la fase F1:** **`F1 SUPERADA CON CONDICIONES`** *(no habilita automáticamente F2 ni cierra formalmente la fase sin reconciliación documental, respaldo Git y autorización expresa del propietario).*

### Síntesis ejecutiva basada en evidencia
1. **Es viable construir un MVP responsable con US\$0 en licencias** apoyado en una arquitectura OSS-first proporcional y dos fuentes verificadas con base suficiente: **RENIPRESS en PNDA (`SRC-01`, `ODC-By`)** para el directorio de establecimientos activos (`27,101` registros) y **metadatos + enlaces oficiales a normas de `Gob.pe/MINSA` (`SRC-04`)** para la biblioteca normativa inicial, junto con el dataset **`limites-departamentales` del IGN en PNDA (`ODC-By`)** para validación territorial (previa comprobación de cobertura 2026).
2. **El presupuesto cero NO significa operación gratuita ni autonomía sin trabajo humano:** Aunque el software candidato (`Django`/`FastAPI`, `PostgreSQL+PostGIS+FTS`, `Vue 3+TS`, `MapLibre/Leaflet+PMTiles`, `HTTPX+Pydantic+pandas+pytest`) tiene coste de licencia **\$0**, SANVIA requiere **esfuerzo humano continuo** para revisión editorial, validación profesional sanitaria del piloto de mordeduras/rabia, verificación de vigencia normativa y auditoría de ubicaciones dudosas (`193` IPRESS públicas activas sin coordenadas + `483` clústeres duplicados).
3. **Qué NO puede construirse ni prometerse en el MVP:** No pueden ingerirse capas de **GEOMINSA/GeoRIS**, **GEOIDEP/GeoPerú** ni **REUNIS** (`© Derechos Reservados 2026`), ni hacerse scraping de **DIGEMID** o de 25 portales regionales, ni redistribuirse PDFs de guías/fotografías `IMAGEN_1..3` sin validación legal previa. Tampoco puede publicarse el piloto de rabia humana sin **verificación normativa consolidada (`NTS N.° 131-MINSA/2017/DGIESP` y modificatorias), revisión profesional sanitaria y descargos validados**, ni prometerse disponibilidad real de vacunas o horarios confirmados en una IPRESS.
4. **Condiciones previas a autorizar F2:** Reconciliación documental y commit/respaldo Git de F0+F1, anonimización de los `2` datos de contacto públicos detectados en `source-inventory.md`, definición del propietario sobre **`DEC-11`** (licencia de SANVIA) y aceptación explícita de los límites del MVP y validaciones externas pendientes.

---

## 2. Verificación inicial, trazabilidad y contradicciones detectadas

### 2.1 Estado real comprobado el `2026-12-02`
- **Repositorio local:** Rama `main` en commit `d48edbf2b52e23c2714cf3e3cc71e8cde8b3f42c` (rastreando `origin/main`). Antes de crear este informe existían `18` archivos en el árbol de trabajo (`1` modificado: `README.md`; `17` sin seguimiento: `9` de F0 + `8` de F1) y `0` commits locales nuevos respecto a `origin/main` (que conserva solo `README.md` de `9` bytes). `docs/research/feasibility-report.md` no existía. `LICENSE` no existe.
- **Contraste con informes históricos externos (`F0-00` a `F1-05`):** Las `9` URLs externas de continuidad respondieron HTTP `200` el `2026-12-02`; su contenido no sustituye los archivos locales, los cuales se comprobaron directamente en disco.
- **Verificación de cifras RENIPRESS (`30-11-2026`):** `36,388` totales, `27,101` activas, `9,287` inactivas (`36,388 - 27,101`) y `6,967` activas sin coordenadas (`25.71%`) están verificadas tanto en [renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json) como en [geospatial-research.md](./geospatial-research.md); los conteos espaciales detallados (`483` clústeres, `2,123` activos en clústeres, `104` multi-UBIGEO, `20` a `>500 km`, `37` en punto por defecto de Lima) proceden de los cálculos reproducibles ejecutados en `F1-04` sobre `scratch/renipress_nov.csv` (aún presente localmente).

### 2.2 Niveles de evidencia utilizados en este informe
- **Evidencia primaria:** Cálculos directos sobre CSVs `ODC-By`, consultas HTTP `200` a normas en `gob.pe`, políticas OSM/Nominatim, registros PyPI/npm y archivos `LICENSE` directos (`2026-12-01` / `2026-12-02`).
- **Evidencia de informe anterior:** Síntesis trazable a `INV-01`–`INV-05` locales.
- **Declaración del proveedor:** Atributos declarados en fichas PNDA sin descarga del contenido interno (ej. ZIPs del IGN).
- **Inferencia / Hipótesis:** Diagnósticos técnicos (ej. origen de pines por defecto en Lima) y escenarios ciudadanos sin pruebas con usuarios reales todavía.
- **Dato no verificado:** Licencias ausentes (`GEOMINSA`, `GEOIDEP`, `Gob.pe` términos, `IMAGEN_1..3`), benchmarks OCR en español y cobertura `2026` interna de `DISTRITOS_LIMITES.zip`.

### 2.3 Contradicciones y desincronizaciones documentales registradas (para reconciliación posterior)
1. **`ROADMAP.md` y documentos raíz desactualizados:** `ROADMAP.md` aún marca `F1` como `No iniciada` y lista 3 entregables genéricos (sin los 6 archivos reales de `docs/research/`); `README.md`, `PROJECT_CONTEXT.md`, `CHANGELOG.md`, `ARCHITECTURE.md` y `decision-register.md` siguen reflejando el cierre de F0. No se modifican en `F1-06` por control de alcance (Sección 10).
2. **Discrepancia *Convocatorias de Trabajo*:** Mencionada en el bloque `F1-05` como incluida en el roadmap, pero ausente (`0` menciones) en `ROADMAP.md` y en todo el repositorio local (`F1-05`).
3. **Discrepancia documental interna en fuentes externas:** (a) Diccionario PDF de RENIPRESS invierte Latitud/Longitud y difiere en encabezados/fechas frente al CSV real; (b) PNDA declara `ODC-By` para RENIPRESS mientras `http://datos.susalud.gob.pe` declara `PDDL`; (c) en PNDA la fecha de metadato puede actualizarse sin actualizar datos reales (comprobado en INS pruebas moleculares).
4. **Higiene previa a publicación en GitHub:** `source-inventory.md` conserva dos datos de contacto públicos que deben anonimizarse antes de hacer `push` público; además, los `19` archivos de F0+F1 carecen de respaldo en commits de Git.

---

## 3. Consolidación integral de investigaciones (`INV-01` a `INV-05`)

### 3.1 Viabilidad de fuentes y datos — `INV-01` y `INV-04`

*Clasificaciones oficiales estrictas: `UTILIZABLE` | `UTILIZABLE CON CONDICIONES` | `SOLO ENLAZABLE` | `REQUIERE AUTORIZACIÓN` | `NO UTILIZABLE CON LA EVIDENCIA ACTUAL` | `PENDIENTE DE VERIFICACIÓN`.*

| Fuente (`INV-01`) | Titular | Información y formato/acceso | Actualización observada | Licencia y restricciones | Calidad / cobertura / privacidad | Clasificación | Uso en MVP y condiciones pendientes |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **RENIPRESS — Ficha activa PNDA (`SRC-01`)** | SUSALUD | Padrón nacional de IPRESS (`31` cols); CSV (`;`, UTF-8 BOM) + XML DCAT directo | Mensual comprobada (`30-04` a `30-11-2026`, `full snapshots`) | **`ODC-By 1.0`** (discrepa con `PDDL` en `SRC-02`; cumplir `ODC-By`). Fotos `IMAGEN_1..3`: licencia `NO VERIFICADA` | Nacional (`36,388` total / `27,101` activos); `0` duplicados ID; `100%` UBIGEO válido; **`25.71%` activos sin coord. + `483` clústeres + dicc. PDF invertido**. Posibles teléfonos de consultorios unipersonales | **`UTILIZABLE CON CONDICIONES`** | **Fuente maestra del directorio.** Condiciones: atribución `ODC-By`, filtrar `ESTADO='ACTIVO'`, corregir mapeo `NORTE=Lat`/`ESTE=Lon`, aplicar `7` estados de confianza y **excluir `IMAGEN_1..3`**. |
| **RENIPRESS — Ficha legada 2021 (`SRC-03`) y Portal SUSALUD (`SRC-02`)** | SUSALUD | `SRC-03`: obsoleta (`2021-11-04`). `SRC-02`: espejo CSV/XLSX solo sobre HTTP (HTTPS timeout) | `2021-11-04` / `2026-11-30` | `ODC-By` (`SRC-03`) / `PDDL` (`SRC-02`, sin TLS) | Obsoleta (`SRC-03`); redundante y sin TLS (`SRC-02`) | **`NO UTILIZABLE CON LA EVIDENCIA ACTUAL`** | **No usar** (`SRC-01` las reemplaza con HTTPS y 8 cortes mensuales). |
| **IGN — Límites en PNDA (`limites-departamentales`)** | IGN | `DEPARTAMENTOS_LIMITES.zip` y `DISTRITOS_LIMITES.zip` (descarga directa PNDA) | Lanz. `2022-03-10` / Mod. `2023-08-01` | **`ODC-By 1.0`** verificada (requiere atribución a IGN) | Nacional; **rezago desde `2023-08-01`**; `.prj` y cobertura de los `1,891` UBIGEOs 2026 `NO VERIFICADA`; sin riesgo de PII | **`PENDIENTE DE VERIFICACIÓN`** *(técnica de cobertura; licencia verificada)* | Candidato P1 para validación punto-en-polígono en F2/F4 tras inspeccionar contenido interno de los ZIP y brechas `2024–2026`. |
| **Gob.pe — MINSA Normas y Publicaciones (`SRC-04`)** | MINSA / PCM | RM, Directivas, NTS, informes y guías; HTML + PDF en `cdn.www.gob.pe` (sin API/RSS) | Continua (`2026`), sin campo estructurado de vigencia/derogación | Términos portal `404` (`NO VERIFICADA`); normas excluidas por **Art. 9.b D.L. 822** (integridad+fuente); guías/informes protegidos; `robots.txt` activo | Nacional; PDFs mixtos (nativos y escaneados); sin PII ciudadana | **`UTILIZABLE CON CONDICIONES`** *(metadatos + enlace)* / **`REQUIERE AUTORIZACIÓN`** *(copia/redistribución PDFs de guías)* | **Biblioteca normativa inicial vía metadatos propios + enlace oficial.** Consulta legal humana pendiente para almacenamiento/OCR interno de PDFs de guías. |
| **PNDA — Vigilancia CDC (`SRC-06`), CENARES (`SRC-09`)** | MINSA / CDC / CENARES | CSV `2000_2025` (dengue, zoonosis, EDA, IRA, malaria) y distribución medicamentos | Mod. `2026-10-21/23` (CDC) / `2026-06-15` (CENARES, rezago) | **`ODC-By 1.0`** verificada individualmente | Nacional; calidad fila-a-fila `NO VERIFICADA`; **riesgo de reidentificación en registros nominales CDC** | **`UTILIZABLE CON CONDICIONES`** *(post-MVP)* | **Posponer tras MVP.** Si se usa, publicar **solo estadísticas agregadas** (nunca filas individuales). |
| **PNDA — SIS (`SRC-10`), SINADEF, INS, SUSALUD camas (`SRC-11`)** | SIS / MINSA / INS / SUSALUD | ZIP/CSV históricos y asistenciales de gran volumen | `2023–2026` (con desacople metadato vs. archivo en INS) | **`ODC-By 1.0`** | Estadísticos; alto riesgo de privacidad si se desagregan; fuera del alcance del MVP | **`NO UTILIZABLE CON LA EVIDENCIA ACTUAL`** *(para MVP)* | No incluir en MVP. |
| **REUNIS (`SRC-08`)** | MINSA (OGTI) | ~20 tableros Power BI embebidos (demografía, vacunas, SISMED, RRHH) | Activo (`2026`) | **`© Derechos Reservados 2026`** (sin licencia abierta) | Agregado estadístico cerrado en Power BI | **`SOLO ENLAZABLE`** *(o **`NO UTILIZABLE`** para extracción)* | Prohibido extraer o redistribuir; enlazar solo como referencia institucional. |
| **GEOMINSA / GeoRIS (`SRC-05`) y GEOIDEP / GeoPerú (`SRC-07`)** | MINSA (DGAIN) / PCM / IGN | ArcGIS REST (`Map,Query,Data`), WMS 1.3.0 (`EPSG:4326`), CSW 2.0.2, ZIPs GeoPerú | Activo (`293` CSMC verificados); frescura vs. RENIPRESS `NO VERIFICADA` | **`NO VERIFICADA`** (acceso REST/WMS público ≠ permiso de descarga/redistribución; `D.S. 069-2011-PCM` no fija licencia abierta única) | Nacional; alto valor complementario (RIS/CSMC/Puertas Entrada) pero enlaces legados en *timeout* | **`REQUIERE AUTORIZACIÓN`** | **No ingestar en F3** hasta consulta/autorización formal a MINSA (DGAIN/OGTI) e IGN/PCM. |
| **CDC PDFs semanales (`SRC-12`) y BVS MINSA (`SRC-13`)** | MINSA / CDC | Boletines PDF semanales (`2026/SE25/*.pdf`) y guías técnicas BVS (`repositorio.minsa` dio *timeout*) | Semanal / continua | **`NO VERIFICADA`** (derechos documentales variables) | Nacional; sin PII | **`SOLO ENLAZABLE`** | Enlazar a los documentos oficiales sin redistribuir copias hasta contar con revisión legal/licencia. |
| **DIGEMID Observatorio (`SRC-14`)** | MINSA / DIGEMID | Precios de medicamentos en farmacias/boticas (`opm-digemid.minsa.gob.pe`) | Continua (`2026`) | **`NO VERIFICADA`**; sin API ni dataset en PNDA; frontera penal **Ley N.° 30096** | Nacional; muy útil al ciudadano pero ya cubierto oficialmente | **`SOLO ENLAZABLE`** | **No raspar ni replicar**; enlazar como servicio complementario oficial. |
| **Portales regionales DIRESA / GERESA / DIRIS (`SRC-15`)** | GORE / MINSA | Normas locales, redes, datasets regionales en PNDA (Arequipa `ODC-By`, San Martín `License Not Specified`) | Muy heterogénea; *timeouts* en varios dominios propios | Heterogénea o **`NO VERIFICADA`** | Sin interfaz uniforme; alto coste de mantenimiento | **`NO UTILIZABLE CON LA EVIDENCIA ACTUAL`** *(automatización)* | Excluir de automatización en MVP; consultar solo manualmente si un piloto regional lo exige. |

---

### 3.2 Viabilidad OSS — Consolidación de `INV-02`, `F1-04` y `F1-05`

*Separación estricta conforme a la Sección 8 (ninguna herramienta ha sido instalada, integrada ni aprobada para F2):*

| Función | Evaluadas (`2026-12-02`) | Recomendadas para evaluación en F2 | Descartadas (con motivo verificado) | Pendientes de pruebas / revisión |
| :--- | :--- | :--- | :--- | :--- |
| **1. Backend y administración** | `Django 6.1.4` + `DRF 3.18.3` (`BSD-3`), `FastAPI 0.165.0` + `SQLAlchemy 2.1.9` + `Alembic 1.20.1` (`MIT`), `Directus 12.7.0` | **Monolito modular `Django + DRF`** (alt. `FastAPI` en ADR `DEC-01`) | **`Directus`** (`Monospace Sustainable Core License 1.0`, no OSI + runtime Node.js extra) | Definición final `Django` vs. `FastAPI` vía ADR `DEC-01` |
| **2. Extracción web** | `HTTPX 0.29.0` (`BSD-3`), `Requests 2.34.2` (`Apache-2.0`), `Beautiful Soup 4.15.0` (`MIT`), `Scrapy 2.20.0` (`BSD-3`) | **`HTTPX` (o `Requests`) + `Beautiful Soup`** (alt. `Scrapy` solo multi-sitio) | — | Pruebas de resiliencia ante cambios HTML de `Gob.pe` |
| **3. Navegación automatizada** | `Playwright 1.65.3` (`Apache-2.0`), `Selenium 4.54.0` (`Apache-2.0`) | *Ninguna en MVP* (alt. excepcional `Playwright` solo si JS legítimo obligatorio) | **`Selenium`** (sin ventaja frente a Playwright; innecesario para `RENIPRESS`/`Gob.pe`) | — |
| **4. Procesamiento documental** | `pypdf 7.2.0` (`BSD-3`), `pdfplumber 0.11.11` (`MIT`), `PyMuPDF 2.2` (`AGPL-3.0`/Com.), `Apache Tika 3.4.0` (`Apache-2.0`), `Docling 2.156.0` (`MIT`), `Paperless-ngx` (`GPL-3.0`) | **`pypdf` + `pdfplumber`** (alt. `Docling` en tablas complejas) | **`PyMuPDF`** (`AGPL-3.0`/comercial incompatible con `DEC-11` permisiva), **`Apache Tika`** (servidor JVM pesado), **`Paperless-ngx`** (`GPL-3.0` + archivo privado) | Benchmark `pypdf` vs. `pdfplumber` vs. `Docling` sobre normas MINSA + **revisión legal de copia PDF (`F1-02`)** |
| **5. OCR** | `Tesseract 5.5.5` + `tessdata` (`Apache-2.0`), `OCRmyPDF 17.14.2` (`MPL-2.0` + dep. `Ghostscript` `AGPL-3.0`), `PaddleOCR 3.7.0` (`Apache-2.0`), `EasyOCR 1.7.2` (`Apache-2.0`) | **`Tesseract 5.5.5`** *(condicionado a benchmark)*; `OCRmyPDF` solo tras revisión legal | **`EasyOCR`** (sin releases desde `2024-09-24` + peso `PyTorch`) | **Benchmark OCR en español pendiente** (`Tesseract` vs. `PaddleOCR`) + **revisión legal de `Ghostscript` `AGPL-3.0`** |
| **6. Validación y calidad** | `Pydantic 2.14.4` (`MIT`), `pandas 3.1.2` (`BSD-3`), `Polars 2.2.0` (`MIT`), `Pandera 0.36.0` (`MIT`), `pytest 9.2.0` (`MIT`) | **`Pydantic` + `pandas` + `pytest`** (+ `Pandera` opcional; `Polars` solo si >1M filas) | — | *Probado en host:* `pandas` (`191.5 ms` / `66.2 MB`), `Pydantic` (`19.9 ms` / 1k filas) |
| **7. Base de datos y geografía** | `PostgreSQL` (`PostgreSQL Lic.`, `psycopg 3.3.9` `LGPL-3.0`), `PostGIS` (`GPL-2.0` servidor), `SQLite 3.49.1` (Dom. Púb.), `QGIS` (`GPL-2.0`, escritorio QA) | **`PostgreSQL + PostGIS`** (prod.), **`SQLite`** (dev/test Windows), **`QGIS`** (solo QA offline, no producción) | Bases distribuidas / servidores SIG completos (`GeoServer`) | Verificar instalación/flujo `PostGIS` en entorno de despliegue Linux vs. dev Windows |
| **8. Búsqueda** | `PostgreSQL FTS` (`spanish`+`unaccent`+`pg_trgm`), `SQLite FTS5`, `Meilisearch 1.59.0` (Core `MIT` + EE), `OpenSearch 3.10.1` (`Apache-2.0`), `Elasticsearch 9.5.7` (`AGPL-3.0`/`SSPL`/`ELv2`) | **`PostgreSQL FTS`** (prod.) + **`SQLite FTS5`** (local; probado `86.7 ms` / `0.27 ms`) | **`Elasticsearch`** (licencia no permisiva + RAM), **`OpenSearch`** (JVM 2–4 GB RAM desproporcionado) | Pruebas de relevancia `pg_trgm` antes de evaluar `Meilisearch` |
| **9. Mapas y cartografía** | `Vue 3.5.46` (`MIT`), `TypeScript 7.0.2` (`Apache-2.0`), `Leaflet 1.9.4` (`BSD-2`), `MapLibre GL JS 6.20.0` (`BSD-3`), `PMTiles` (`BSD-3`), `protomaps-leaflet` (`BSD-3`) | **`Vue 3 + TypeScript` + `MapLibre GL JS` (o `Leaflet`) + `PMTiles` estático Perú** | Servidor de tiles clásico permanente; dependencias comerciales de pago | Comparar WebGL (`MapLibre`) vs. no-WebGL (`Leaflet+protomaps-leaflet`) y tamaño real del `.pmtiles` Perú |
| **10. Versionado y auditoría** | `django-simple-history 3.13.0` (`BSD`), `django-reversion 6.5.2` (`BSD`), `django-fsm-2 4.3.0` (`MIT`), `CKAN` (`AGPL-3.0`) | **`django-simple-history` + `django-fsm-2`** (+ `django-reversion`) | **`CKAN`** (Solr+Redis+PostgreSQL, `AGPL-3.0`, sobredimensionado) | Validar integración con el modelo de trazabilidad de `17` campos en F2 |
| **11. Flujos editoriales y orientación** | `Wagtail 8.1` (`BSD-3`), `XState 5.33.4` (`MIT`), `SurveyJS / survey-core 3.3.0` (`MIT` core, Creator comercial), JSON/YAML declarativo | **Esquema JSON/YAML declarativo propio** (flujos de orientación) + evaluar **`Wagtail 8.1`** vs. `Django Admin` | Motores de decisión clínica (CDSS); editor comercial de `SurveyJS` | Evaluar si `Wagtail` aporta valor neto en MVP frente a `Django Admin` simple |
| **12. Pruebas, orquestación y despliegue** | `pytest 9.2.0`, `Cron`/`Task Scheduler`, `APScheduler 3.11.3` (`MIT`), `Celery 5.7.0` (`BSD-3`), `RQ 3.0.1` (`BSD-2`), `Docker Engine`/`Compose` (`Apache-2.0`), `Podman 6.2.1` (`Apache-2.0`), `Docker Desktop` | **`Cron`/`Task Scheduler` + `pytest` + `venv` nativo en Windows** (`Docker Engine`/`Podman` opcional en Linux) | **`RQ`** (requiere `fork()` POSIX, falla en Windows), **`Celery`** (para MVP), **`Docker Desktop`** (como requisito obligatorio, por licencia comercial) | Confirmar hosting estático/VPS económico o gratuito compatible en F2 (`DEC-04`) |

- **Desarrollo propio estrictamente justificado (`F1-05`):** (1) Pipeline de normalización, detección de cambios y auditoría espacial de RENIPRESS (`7` estados + `17` metadatos); (2) Índice normativo cortés de `Gob.pe` (metadatos + enlaces + vigencia revisada); (3) Esquema declarativo versionado de orientación no clínica revisado por humanos (piloto de rabia).
- **Servicios externos que NO deben utilizarse sin autorización:** `tile.openstreetmap.org` (producción masiva), `nominatim.openstreetmap.org` (geocodificación masiva), `GEOMINSA`/`GEOIDEP` (ingesta/redistribución sin licencia), `REUNIS` (extracción Power BI), `DIGEMID` (scraping) y cualquier API/SaaS de pago.

---

### 3.3 Viabilidad geoespacial — `INV-03`

- **Evidencia cuantitativa confirmada (`RENIPRESS_30-11-2026.csv`):** Sobre `36,388` registros (`27,101` `ACTIVO`, `9,287` `INACTIVO`), **`6,967` activos (`25.71%`) carecen de coordenadas**, **`2,123` activos (`10.55%` de los `20,130` plausibles en Perú) se concentran en `483` clústeres de coordenadas duplicadas exactas** (`104` cruzan `UBIGEO` y `4` cruzan departamentos, destacando `126` en un solo punto de Piura y **`37` de 7 departamentos en el punto por defecto de Lima `-12.046374, -77.042793`**) y **`20` activos se desvían `>500 km` de su departamento declarado** (hasta `983.0 km`). En contraste, la brecha en el sector público activo es manejable manualmente (**solo `193` IPRESS públicas activas sin coordenadas**: `136` GORE + `32` MINSA + `25` EsSalud).
- **Veredicto geoespacial:** Es **viable publicar un directorio geográfico confiable únicamente si** se implementan los `7` estados de confianza de [geospatial-research.md](./geospatial-research.md), se **ocultan como pines puntuales** los registros `SIN_COORDENADAS`, `COORDENADA_INVALIDA`, `FUERA_DE_PERU`, `INCONSISTENCIA_TERRITORIAL` y clústeres multi-UBIGEO, **nunca se presentan centroides distritales como ubicaciones exactas de IPRESS**, se utiliza **`PMTiles` estático de Perú** (o enlaces externos) evitando sobrecargar servidores comunitarios OSM/Nominatim, y se verifica en F2 la cobertura `2026` de `DISTRITOS_LIMITES.zip` del IGN (`ODC-By`, `2023-08-01`).

---

### 3.4 Viabilidad legal y sanitaria — `INV-04`

- **Privacidad (`Ley N.° 29733` y nuevo Reglamento `D.S. N.° 016-2024-JUS`, vigente desde `2025-03-31`):** Viable en el MVP **bajo arquitectura sin cuentas ciudadanas, sin persistencia de consultas personales ni geolocalización ciudadana en servidor**, y con minimización estricta de logs/analítica (evitando tratar datos sensibles de salud y las cargas de notificación de incidentes de 48h sobre datos ciudadanos).
- **Transparencia, PI y delitos informáticos (`TUO Ley 27806` / `D.S. 007-2024-JUS`, `D.L. 822`, `Ley 30096`):** Viable usar `RENIPRESS` (`ODC-By` con atribución estricta, excluyendo `IMAGEN_1..3`) y metadatos + enlaces a normas oficiales de `Gob.pe` (Art. 9.b D.L. 822, respetando `robots.txt` y tasas bajas). **No viable todavía** redistribuir guías narrativas PDF, capas de `GEOMINSA`/`GEOIDEP` ni datos de `REUNIS`/`DIGEMID`.
- **Responsabilidad sanitaria (`Ley 26842`, `CP Art. 290`, `CC Art. 1969`, `NTS N.° 131-MINSA/2017/DGIESP` modificada por `RM N.° 1176-2023-MINSA`):** Viable **solo como orientación informativa no clínica** (cero diagnóstico, cero triaje excluyente, cero prescripción), con revisión profesional sanitaria fechada y descargos visibles.
- **Asuntos que siguen requiriendo asesoría legal humana (no resueltos en F1):** (1) Procesamiento OCR e indexación interna de copias de PDFs estatales bajo `D.L. 822` y uso CLI de `Ghostscript` (`AGPL-3.0`); (2) Vigencia consolidada vía SPIJ de `NTS 131-MINSA/2017` y redacción jurídica de descargos del piloto de rabia (y aplicabilidad de `Ley 29571`); (3) Alcance exacto del `D.S. 016-2024-JUS` según forma jurídica de SANVIA (logs/IP, formularios futuros, consultorios unipersonales); (4) Consultas formales por licencias de `GEOMINSA`, `GEOIDEP`, `IMAGEN_1..3`; (5) Interacción `ODbL` + `ODC-By` ante eventual geocodificación futura; (6) Validación final de **`DEC-11`** y protección del nombre SANVIA.

---

### 3.5 Viabilidad competitiva y funcional — `INV-05`

| Categoría en el ecosistema | Plataformas analizadas (`F1-05`) | Implicación estratégica para SANVIA |
| :--- | :--- | :--- |
| **Fuentes oficiales upstream** | `SUSALUD / RENIPRESS`, `MINSA / Gob.pe`, `PNDA`, `GEOMINSA / GeoRIS`, `GeoPerú / GEOIDEP`, `REUNIS` | Proveedores de datos/normas oficiales; SANVIA agrega claridad, confianza geográfica explícita y trazabilidad sin suplantarlos. |
| **Servicios complementarios (enlazar/derivar)** | **`Línea 113 Salud / Infosalud`** (24/7 con profesionales), **`MINSA Teleatiendo`**, **`EsSalud` (`¿Dónde me atiendo?` / `MiConsulta`)**, **`SIS`**, **`DIGEMID Observatorio de Precios`** | Resuelven mejor la atención clínica, afiliación nominal, citas y precios farmacéuticos → **`NO DESARROLLAR`**; enlazar/derivar prominentemente. |
| **Sustitutos / agregadores de referencia** | Mapas comerciales (Google Maps — datos no oficiales/sin categoría RENIPRESS) y **`Convocatorias de Trabajo`** *(identidad exacta no confirmada en `ROADMAP.md`; candidato analizado: `convocatoriasdetrabajo.com` sin atribuir sus rasgos a homónimos)* | De `convocatoriasdetrabajo.com` se rescata solo el patrón de navegación territorial + enlace directo al PDF oficial; se rechazan anuncios invasivos y falta de control editorial. |
| **Competidores directos en Perú** | *Ninguna plataforma pública verificada combina hoy directorio RENIPRESS con confianza geográfica explícita + biblioteca normativa enlazada + orientación revisada no clínica* | Oportunidad real y diferenciable, pero aún **no implementada** y sin pruebas con usuarios reales. |
| **Referentes internacionales** | **`NHS.uk`** (fechas visibles `last reviewed` / `next review due` en `/conditions/rabies/`), **`Healthdirect Australia`** (NHSD Service Finder), **`CNES / DataSUS`** (Brasil), **`GOV.UK`** | Modelos directos de gobernanza editorial, lenguaje llano, accesibilidad móvil y transparencia de límites. |

---

## 4. Evaluación de viabilidad del MVP por módulo

### A. Directorio sanitario — **`VIABLE CON CONDICIONES`**
- **Qué puede construirse hoy con `RENIPRESS` (`ODC-By`):** Catálogo nacional de `27,101` IPRESS `ACTIVO`, búsqueda textual (`PostgreSQL FTS` / `SQLite FTS5`), filtros por `UBIGEO` (`25` departamentos, `197` provincias, `1,891` distritos), sector (`MINSA`, `GORE`, `EsSalud`, `Privado`, etc.) y categoría, ficha de procedencia con fecha de corte (`30-11-2026`), mapa `PMTiles` con `7` estados de confianza (ocultando pines dudosos) y enlaces de navegación externa advertidos.
- **Qué NO puede prometerse por falta de datos:** Disponibilidad de vacunas/medicamentos, atención de urgencias 24h en tiempo real, especialidades/UPSS detalladas, citas disponibles ni exactitud física de coordenadas sin corroboración (`PENDIENTE_DE_CORROBORACION`).

### B. Biblioteca normativa — **`VIABLE CON CONDICIONES`**
- **Qué puede construirse de forma segura:** Índice estructurado de metadatos factuales propios (número, tipo de norma, entidad, fecha de publicación, etiquetas temáticas), búsqueda textual sobre títulos/resúmenes propios, enlaces directos a `Gob.pe` / `cdn.www.gob.pe`, registro de relaciones normativas (`RM 024-2017` ← modificada por `RM 1176-2023`) y campo de **estado de vigencia verificado manualmente** con fecha de última revisión.
- **Límite clave:** `Gob.pe` no ofrece vigencia estructurada automatizable ni licencia verificada para redistribuir PDFs de guías narrativas; la existencia de un documento nunca garantiza que siga vigente sin revisión humana.

### C. Orientación ciudadana (piloto ante mordeduras de animales / rabia) — **`PENDIENTE DE VALIDACIÓN`** *(viable técnicamente, condicionada a 5 requisitos no negociables)*
- **Frontera absoluta:** Cero diagnóstico, cero prescripción y cero triaje clínico excluyente.
- **Las 5 condiciones obligatorias antes de publicar el piloto:**
  1. Verificación normativa consolidada vigente de `NTS N.° 131-MINSA/2017/DGIESP` y sus modificatorias (`RM N.° 1176-2023-MINSA` y comprobación SPIJ/MINSA de ausencia de cambios posteriores).
  2. Revisión y aprobación fechada por un profesional sanitario habilitado (patrón `NHS.uk`: fecha de revisión y próxima revisión).
  3. Descargos visibles y permanentes validados por asesoría legal humana (independencia frente al MINSA y carácter estrictamente informativo).
  4. Derivación prominente a atención presencial inmediata, emergencias y **Línea 113 Salud**.
  5. Ausencia absoluta de promesas de stock de vacuna antirrábica o atención garantizada en una IPRESS concreta.

### D. Administración y revisión humana — **`VIABLE`**
- Un backoffice proporcional (evaluando en F2 `Django Admin` + `django-simple-history` + `django-fsm-2`, con `Wagtail` como opción editorial) cubre revisión de registros geográficos dudosos, flujos `BORRADOR → EN_REVISION → APROBADO`, historial auditable de cambios, gestión de fuentes/cortes mensuales y bitácora de decisiones editoriales sin añadir servicios adicionales.

---

## 5. Matriz consolidada de viabilidad (12 áreas)

*Estados oficiales: `VIABLE` | `VIABLE CON CONDICIONES` | `NO VIABLE CON LA EVIDENCIA ACTUAL` | `BLOQUEADO` | `PENDIENTE DE VALIDACIÓN`. Sin porcentajes subjetivos.*

| Área | Evidencia disponible | Viabilidad | Condiciones | Riesgos | Decisión recomendada |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **1. Fuentes y licencias** | `INV-01` (`16` fuentes) + `INV-04` (`ODC-By`, `D.L. 822`) | **`VIABLE CON CONDICIONES`** | Usar solo `SRC-01` (`ODC-By`), metadatos `SRC-04` y (tras verificación) IGN `ODC-By`; excluir `IMAGEN_1..3`, `REUNIS`, `DIGEMID`, `GEOMINSA` | Licencias no verificadas; conflicto `ODC-By`/`PDDL` en RENIPRESS | Limitar ingesta MVP a fuentes con base legal clara; gestionar consultas formales en paralelo. |
| **2. Adquisición de información** | XML DCAT RENIPRESS + pruebas `HTTPX`/`Gob.pe` (`INV-01`, `INV-02`) | **`VIABLE`** | Respetar `robots.txt` en `Gob.pe`, tasas bajas y `Ley 30096`; tolerancia a *timeouts* | Cambios HTML en `Gob.pe`; caídas temporales de portales estatales | Evaluar `HTTPX`/`Requests` + `Beautiful Soup` + `Cron`/`Task Scheduler` en ADR `DEC-05`. |
| **3. Procesamiento documental (PDF/OCR)** | `INV-02` (`pypdf`, `pdfplumber`, `Tesseract`, `OCRmyPDF`) + `INV-04` | **`PENDIENTE DE VALIDACIÓN`** | Validación legal de copia/OCR interno (`D.L. 822` + `Ghostscript` `AGPL-3.0`) + benchmark OCR en español | Errores OCR silenciosos en tablas/sellos; riesgo PI si se redistribuyen PDFs | **Posponer OCR masivo tras MVP**; en MVP usar metadatos + enlaces oficiales y evaluar OCR en piloto acotado. |
| **4. Calidad de datos** | Análisis real `30-10` vs. `30-11-2026` + prueba `pandas`/`Pydantic` | **`VIABLE CON CONDICIONES`** | Filtrar `ACTIVO`, limpiar placeholders de teléfono, corregir dicc. PDF invertido y auditar cambios mensuales | `25.52%` inactivos, `18.15%` categoría `0`, horarios texto libre | Construir pipeline de validación determinista (`Pydantic` + `pandas` + `pytest`) en F3. |
| **5. Georreferenciación** | `INV-03` (`483` clústeres, `20` `>500 km`, IGN `ODC-By`, políticas OSM) | **`VIABLE CON CONDICIONES`** | Aplicar `7` estados de confianza, ocultar pines dudosos, verificar cobertura 2026 de IGN `DISTRITOS_LIMITES.zip` y usar `PMTiles` | Falsos pines en urgencias; infracción OSM si se usa `tile`/`Nominatim` público | Evaluar `MapLibre`/`Leaflet` + `PMTiles` y revisión manual de las `193` IPRESS públicas sin coord. |
| **6. Biblioteca normativa** | `INV-01` (`Gob.pe` tipos/filtros) + `INV-04` (Art. 9.b D.L. 822) | **`VIABLE CON CONDICIONES`** | Separar normas oficiales de guías narrativas; revisión humana de vigencia | Presentar normas derogadas como vigentes | Iniciar con metadatos + enlaces oficiales + campo de vigencia revisada manualmente. |
| **7. Orientación sanitaria (piloto rabia)** | `INV-04` (`NTS 131-MINSA`, `CP Art. 290`) + `INV-05` (`NHS.uk`) | **`PENDIENTE DE VALIDACIÓN`** | Las `5` condiciones de Sección 4.C (vigencia SPIJ, revisión profesional sanitaria, descargos legales, derivación a `113`) | Responsabilidad penal/civil; daño vital por desinformación o falsa expectativa de vacuna | **No publicar** hasta completar validación profesional sanitaria y revisión legal de descargos. |
| **8. Backend y administración** | `INV-02` + `INV-05` (`Django 6.1.4` vs `FastAPI`, `simple-history`, `fsm-2`) | **`VIABLE`** | Aprobar ADR `DEC-01` en F2 y mantener monolito modular proporcional | Sobreingeniería si se fragmentan servicios innecesarios | Evaluar monolito modular `Django + DRF` (+ `simple-history` + `fsm-2`) frente a `FastAPI` en F2. |
| **9. Frontend ciudadano** | `INV-02` + `INV-03` + `INV-05` (`Vue 3`, `TS`, `MapLibre`/`Leaflet`) | **`VIABLE`** | Diseño mobile-first, accesible y con avisos claros de confianza/límites | Rendimiento en gama baja (WebGL) y pruebas con usuarios aún pendientes | Evaluar `Vue 3 + TypeScript` + `MapLibre`/`Leaflet` en ADRs `DEC-02` y `DEC-08`. |
| **10. Infraestructura y despliegue (\$0)** | `INV-02` + `INV-03` (host Windows sin Docker; `PMTiles` estático) | **`VIABLE CON CONDICIONES`** | Desarrollo nativo en Windows sin Docker Desktop; hosting Linux gratuito/bajo coste para `PostgreSQL+PostGIS` y archivos estáticos | Límites de tiers gratuitos de hosting (CPU/RAM/hibernación); *software gratis ≠ hosting gratis* | Definir estrategia de despliegue realista en ADR `DEC-04` antes de F3. |
| **11. Seguridad y privacidad** | `INV-04` (`Ley 29733`, `D.S. 016-2024-JUS`, `SECURITY.md`) | **`VIABLE CON CONDICIONES`** | MVP sin cuentas ciudadanas ni almacenamiento de consultas/GPS; anonimizar `2` datos de contacto en `source-inventory.md`; activar protección `main` en GitHub | Exposición en repo público sin protección de rama; fuga IP+ubicación a terceros de mapas | Mantener arquitectura sin PII ciudadana, limpiar `source-inventory.md` y proteger `main`. |
| **12. Sostenibilidad operativa** | `INV-01`–`INV-05` (mantenimiento mensual y revisión editorial) | **`VIABLE CON CONDICIONES`** | Mantener MVP acotado, automatizar ingesta mensual RENIPRESS y asignar capacidad humana de revisión periódica | Abandono de datos/normas (peor que no existir en salud pública) | Acotar alcance inicial al MVP y exigir fechas visibles de caducidad/revisión. |

---

## 6. Propuesta de alcance MVP y análisis realista del presupuesto US\$0

### 6.1 Alcance propuesto en tres grupos

- **`INCLUIR` (MVP proporcional):**
  1. Directorio nacional de IPRESS `ACTIVO` basado en `RENIPRESS` (`SRC-01`, `ODC-By`) con búsqueda, filtros UBIGEO/sector/categoría, ficha con atribución y fecha de corte.
  2. Mapa con `7` estados de confianza geográfica explícitos (ocultando pines dudosos/duplicados multi-UBIGEO y enlaces de navegación externa advertidos) sobre `PMTiles` estático de Perú (o fallback sin tiles externos).
  3. Biblioteca normativa inicial basada en metadatos propios + enlaces directos a `Gob.pe/MINSA` + estado de vigencia revisado manualmente.
  4. Backoffice interno de administración, revisión humana y auditoría de cambios (incluyendo revisión manual prioritaria de las `193` IPRESS públicas sin coordenadas).
  5. Derivación destacada a canales oficiales (`Línea 113 Salud`, emergencias, `EsSalud`, `SIS`, `DIGEMID`).
- **`POSPONER` (segunda ola / tras validaciones o acuerdos):**
  1. **Publicación del piloto de orientación ante mordeduras de animales / rabia:** Posponer su *publicación* hasta completar verificación normativa consolidada (`NTS 131-MINSA/2017`), revisión profesional sanitaria y validación legal de descargos (puede diseñarse estructuralmente en F2).
  2. Procesamiento OCR automatizado de PDFs escaneados (`Tesseract`/`OCRmyPDF`) hasta cerrar revisión legal (`D.L. 822`/`Ghostscript`) y benchmark en español.
  3. Ingesta de capas `GEOMINSA/GeoRIS` (RIS/CSMC) y `GEOIDEP` hasta obtener autorización/licencia verificada.
  4. Enriquecimiento epidemiológico agregado (`SRC-06` CDC `ODC-By`) y abastecimiento `CENARES` (`SRC-09`).
  5. Geocodificación offline de las `6,673` IPRESS privadas sin coordenadas (bajo revisión de `ODbL`) y búsqueda dedicada (`Meilisearch`) solo si `PostgreSQL FTS` resulta insuficiente.
  6. Asistencia inteligente / IA (Fase F8).
- **`NO DESARROLLAR`:**
  1. Diagnóstico médico, prescripción o triaje clínico excluyente.
  2. Telemedicina, gestión de citas médicas o historias clínicas (`Teleatiendo` / `EsSalud`).
  3. Consulta nominal de afiliación por DNI (`SIS` / `EsSalud`) o cuentas ciudadanas en el MVP.
  4. Comparador de precios de medicamentos (`DIGEMID`), extracción de `REUNIS` (`© Derechos Reservados`) ni scraping masivo de 25 portales regionales.
  5. Portal genérico de datos abiertos (`CKAN`), servidor SIG corporativo (`GeoServer`) ni motor `Elasticsearch`/`OpenSearch`.

### 6.2 Desglose honesto del coste real bajo presupuesto inicial de US\$0

| Tipo de coste | Realidad con presupuesto inicial US\$0 | Riesgo / advertencia |
| :--- | :--- | :--- |
| **1. Coste de licencias de software** | **US\$0** (todo el stack recomendado es OSS permisivo/`PostgreSQL`/`GPL-2.0` servidor, evitando `PyMuPDF`, `Directus`, `Docker Desktop` comercial). | `DEC-11` sigue pendiente; no introducir dependencias `AGPL` incompatibles. |
| **2. Coste de infraestructura** | **US\$0 en desarrollo local Windows** (`venv` + `SQLite`/`PostgreSQL` local). Para **despliegue público en producción**, los niveles gratuitos en la nube tienen límites estrictos de RAM/almacenamiento/hibernación para `PostgreSQL+PostGIS` y ancho de banda para `PMTiles`. | **Software gratuito ≠ alojamiento gratuito permanente.** En F2 (`DEC-04`) debe verificarse un esquema de hosting gratuito viable (o micro-presupuesto futuro) y plan de contingencia. |
| **3. Coste de operación** | Bajo si el despliegue es monolito modular sin Redis/Celery/OpenSearch; exige respaldos, renovación TLS y monitoreo de URLs oficiales. | Caídas de portales estatales obligan a operar caché de última versión válida. |
| **4. Coste humano de revisión** | **NO es cero (tiempo humano insustituible):** revisión de `193` IPRESS públicas sin coord., validación periódica de vigencia normativa y revisión profesional sanitaria del piloto de rabia. | Sin compromiso humano real de mantenimiento editorial, el proyecto no es sostenible. |
| **5. Coste de mantenimiento técnico** | Moderado-bajo con monolito modular; mantenimiento mensual de ingesta RENIPRESS, adaptaciones ante cambios HTML en `Gob.pe` y actualizaciones de seguridad. | Evitar sobreingeniería (múltiples servicios) es esencial para mantener este coste manejable. |
| **6. Coste de cumplimiento legal** | **Requiere revisión jurídica humana** (voluntaria/pro-bono o contratada) para descargos sanitarios, `D.S. 016-2024-JUS`, alcance OCR (`D.L. 822`) y consultas a entidades. | No se resuelve con herramientas automatizadas. |

---

## 7. Condiciones para autorizar F2 y veredicto de fase F1

### 7.1 Evaluación de condiciones y bloqueos

- **Condiciones cumplidas en F1 (`6/6` entregables de investigación en disco):**
  - [x] `INV-01` ([source-inventory.md](./source-inventory.md) + muestras RENIPRESS): `COMPLETADA Y VERIFICADA`.
  - [x] `INV-04` ([legal-research.md](./legal-research.md)): `COMPLETADA Y VERIFICADA`.
  - [x] `INV-02` ([oss-evaluation.md](./oss-evaluation.md)): `COMPLETADA Y VERIFICADA`.
  - [x] `INV-03` ([geospatial-research.md](./geospatial-research.md)): `COMPLETADA Y VERIFICADA`.
  - [x] `INV-05` ([competitive-analysis.md](./competitive-analysis.md)): `COMPLETADA Y VERIFICADA`.
  - [x] `F1-06` (`feasibility-report.md`, este documento): completado localmente.
- **Condiciones pendientes antes de cerrar formalmente F1 y autorizar F2:**
  1. **Reconciliación documental y respaldo Git:** Actualizar `ROADMAP.md`, `README.md`, `PROJECT_CONTEXT.md`, `CHANGELOG.md`, `ARCHITECTURE.md` y `docs/decisions/decision-register.md` para reflejar los 6 entregables de F1; **anonimizar los `2` datos de contacto públicos en `source-inventory.md`** antes de cualquier `push` público; y realizar el commit/respaldo del trabajo acumulado (`19` archivos locales sin versionar).
  2. **Decisión del propietario sobre `DEC-11` (Licencia de SANVIA):** Aprobar licencia definitiva (recomendación de `F1-02`: `Apache-2.0`, alt. `AGPL-3.0`/`MIT`) o confirmar expresamente que se resolverá en el primer ADR de F2 antes de publicar código.
  3. **Desambiguación opcional:** Confirmar si `convocatoriasdetrabajo.com` era la plataforma prevista para el caso de referencia *Convocatorias de Trabajo*.
- **Bloqueos críticos que impiden publicar datos/piloto (no bloquean el diseño en F2, pero SÍ bloquean F3/F6/F9):**
  1. Validación normativa consolidada + revisión profesional sanitaria + revisión legal de descargos del **piloto de mordeduras/rabia**.
  2. Confirmación legal sobre almacenamiento/OCR interno de PDFs de `Gob.pe` y `Ghostscript` (`AGPL-3.0`).
  3. Confirmación formal de licencia si se desea incorporar **GEOMINSA/GeoRIS** o **GEOIDEP**.
  4. Inspección técnica en F2 de `DISTRITOS_LIMITES.zip` del **IGN (`ODC-By`, `2023-08-01`)** para medir su cobertura sobre los `1,891` UBIGEOs de `2026`.
- **Decisiones que debe aprobar el propietario:** `DEC-11` (licencia), alcance exacto del MVP (Sección 6.1), orden de reconciliación/commit Git, protección de rama `main` en GitHub, y autorización expresa para abrir F2 (donde se redactarán los ADRs de `DEC-01` a `DEC-14`).
- **Riesgos aceptables (con mitigación):** Brecha de coordenadas en IPRESS privadas (`39.1%` sin pin en mapa, visibles por listado UBIGEO); arranque de desarrollo local en Windows sin Docker; ausencia de OCR masivo en la primera versión.
- **Riesgos NO aceptables:** Publicar el piloto de rabia sin revisión profesional/descargos; mostrar pines de clústeres por defecto (`483` clústeres) o errores `>500 km` como ubicaciones verificadas; recolectar datos personales/sensibles en el MVP; raspar `REUNIS`/`DIGEMID` o redistribuir fotos `IMAGEN_1..3` sin licencia.

### 7.2 Veredicto inequívoco sobre F1

> **Resultado oficial de F1:** **`F1 SUPERADA CON CONDICIONES`**

**Justificación:** La fase de investigación (`INV-01` a `INV-05` + `F1-06`) demostró con evidencia verificable que SANVIA es **viable con condiciones** para un MVP proporcional bajo estrategia OSS-first y presupuesto inicial de US\$0 en licencias, y entregó todos los insumos necesarios para redactar los ADRs de F2. **Sin embargo, F2 NO queda iniciada ni autorizada automáticamente**: antes de abrir F2 debe ejecutarse una **reconciliación documental y de higiene Git de cierre de F1** (incluyendo la anonimización de los `2` datos de contacto en `source-inventory.md`, la actualización de los documentos de seguimiento F0/F1 y el respaldo en Git por el propietario), junto con la autorización expresa del propietario sobre el alcance del MVP y el tratamiento de `DEC-11`.

---

## 8. Trazabilidad de fuentes y referencias principales

| Documento interno / Referencia | Institución / Origen | Fecha de evidencia / consulta | Licencia / Condición | Nivel de evidencia |
| :--- | :--- | :---: | :--- | :--- |
| [docs/research/source-inventory.md](./source-inventory.md) | SANVIA (`INV-01`) — `16` fuentes (`SRC-01`–`SRC-16`) | `2026-12-01` | Variable por fuente (ver Sección 3.1) | Evidencia primaria + informe anterior |
| [docs/research/source-samples/renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json) y [metadato DCAT XML oficial en PNDA](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml) *(copia local excluida del respaldo público)* | SUSALUD / PNDA (`1e0be7ce-...`) | Cortes `30-10` y `30-11-2026` / consultado `2026-12-01` | `ODC-By 1.0` (conjunto de datos PNDA) vs. `PDDL` (`SRC-02`); redistribución XML pendiente de autorización | Evidencia primaria reproducible |
| [docs/research/legal-research.md](./legal-research.md) | SANVIA (`INV-04`) — `33/33` URLs primarias HTTP `200` (`gob.pe`, ODC, OSM, OSI/FSF) | `2026-12-02` | Normativa pública / licencias abiertas | Evidencia primaria (no sustituye asesoría legal) |
| [docs/research/oss-evaluation.md](./oss-evaluation.md) | SANVIA (`INV-02`) — `31` paquetes PyPI, `4` npm, `27` repos GitHub + `3` pruebas locales | `2026-12-02` | Licencias verificadas individualmente | Evidencia primaria + pruebas locales reversibles |
| [docs/research/geospatial-research.md](./geospatial-research.md) | SANVIA (`INV-03`) — análisis espacial RENIPRESS + IGN PNDA (`6c5c52fd-...`, `ODC-By`) + OSM/Nominatim | `2026-12-02` | `ODC-By` (IGN límites) / `ODbL` / `NO VERIFICADA` (`GEOMINSA`/`GEOIDEP`) | Evidencia primaria + cálculos reproducibles |
| [docs/research/competitive-analysis.md](./competitive-analysis.md) | SANVIA (`INV-05`) — `convocatoriasdetrabajo.com`, ecosistema Perú, `NHS.uk`, `Healthdirect AU`, `CNES`, `GOV.UK`, OSS | `2026-12-02` | Mixta (verificaciones HTTP `200` y `LICENSE` directos) | Evidencia primaria + hipótesis ciudadanas |
| [docs/audits/BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md) y [docs/decisions/decision-register.md](../decisions/decision-register.md) | SANVIA (`F0`) | `2026-12-01` | Línea base interna (`DEC-01`–`DEC-14` abiertas) | Evidencia interna verificada |
