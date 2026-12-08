# Inventario y Evaluación de Fuentes Oficiales de Información Sanitaria — Perú (F1-01)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-01: Official Health Data Sources Research`
- **Fecha de verificación directa:** 2026-12-01
- **Tipo:** Investigación técnica, documental y de fuentes (sin implementación de conectores ni funcionalidades).
- **Documentos relacionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [decision-register.md](../decisions/decision-register.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md).

---

## 1. Resumen ejecutivo

Esta investigación identificó, consultó y verificó con evidencia directa las principales fuentes oficiales de información sanitaria del Perú aplicables a **SANVIA**. Todas las afirmaciones técnicas y métricas de calidad publicadas en este documento provienen de consultas HTTP/API/OGC no destructivas y del análisis real de dos versiones completas de **RENIPRESS** (`30-10-2026` y `30-11-2026`). Todo atributo que no pudo comprobarse directamente se marca explícitamente como **`NO VERIFICADA`**.

### Conclusiones clave
1. **Fuente vertebral confirmada para el directorio sanitario (P1):** La ficha activa de **RENIPRESS (SUSALUD)** en la Plataforma Nacional de Datos Abiertos (`1e0be7ce-922c-4a84-a434-619d7d9987f9`) ofrece descargas CSV completas mensuales (`36,388` registros al `30-11-2026`, `0` duplicados por `COD_IPRESS`, `0` errores de formato UBIGEO), bajo licencia **`Open Data Commons Attribution License` (ODC-By)** y con metadatos RDF/DCAT XML legibles por máquina.
2. **Hallazgo crítico en RENIPRESS que evita errores graves en F3/F4:** El archivo oficial `Diccionario de datos RENIPRESS.pdf` presenta **inversión de coordenadas** (describe `LONGITUD_NORTE` como Longitud y `LONGITUD_ESTE` como Latitud) y nombres de columnas distintos a los del CSV real (`NORTE` contiene **Latitud** y `ESTE` contiene **Longitud** en WGS84). Además, existe una **ficha legada obsoleta (2021)** en la misma PNDA y una **discrepancia de licencia** entre PNDA (`ODC-By`) y el portal propio de SUSALUD (`http://datos.susalud.gob.pe`, que declara `PDDL` y opera solo sobre HTTP).
3. **Brecha geográfica en RENIPRESS y complemento oficial verificado:** El `36.25%` de las IPRESS totales (`25.71%` de las `ACTIVO`) carece de coordenadas en RENIPRESS, concentrándose sobre todo en establecimientos privados (`39.1%` sin coordenadas en `ACTIVO`), mientras que los establecimientos públicos de Gobiernos Regionales alcanzan `98.4%` de georreferenciación (`1.6%` faltante). Como complemento geoespacial oficial, se verificaron servicios **ArcGIS REST (`Map,Query,Data`) y WMS 1.3.0 (`EPSG:4326`)** activos en **GEOMINSA (MINSA)** (`geominsa.minsa.gob.pe/geominsaserver/rest/services`), incluyendo capas de Redes Integradas de Salud (RIS), Puertas de Entrada, `293` Centros de Salud Mental Comunitario y `RENIPRESS_PERU`, aunque **sin licencia explícita publicada en los endpoints**.
4. **Normativa institucional (P1 con cautela legal/técnica):** **Gob.pe (MINSA)** (`gob.pe/institucion/minsa/normas-legales` e `/informes-publicaciones`) ofrece URLs estables, filtros por tipo de norma y PDFs descargables en `cdn.www.gob.pe`, pero carece de API pública documentada o RSS activo (`normas-legales.rss` devolvió HTTP `400`). **BVS MINSA** está activa, mientras `repositorio.minsa.gob.pe` presentó timeout durante la prueba.
5. **Fuentes no aptas todavía para automatización directa en F3:** **REUNIS** (mayormente tableros Power BI embebidos con aviso `© Derechos Reservados 2026`), **portales regionales DIRESA/GERESA** (alta heterogeneidad estructural y disponibilidad irregular) y **DIGEMID Observatorio de Precios** (portal web interactivo sin descarga masiva abierta verificada) requieren tratamiento diferenciado o investigación adicional.

---

## 2. Metodología y pruebas no destructivas ejecutadas

Todas las comprobaciones se ejecutaron el **2026-12-01** desde el entorno local mediante Python 3.13 (`urllib.request`, `csv`, `json`), sin evadir autenticación/CAPTCHA, sin scraping intensivo y sin guardar bases masivas en el repositorio:

- Consulta directa de fichas HTML y archivos RDF/DCAT `.xml` en `https://www.datosabiertos.gob.pe`.
- Descarga temporal (en directorio externo `scratch`, fuera del repositorio) y análisis comparativo en Python de `RENIPRESS_30-10-2026.csv` (`19.93 MB`), `RENIPRESS_30-11-2026.csv` (`20.03 MB`), `Diccionario de datos RENIPRESS.pdf` (`70 KB`) y el metadato DCAT XML (`11.6 KB`).
- Inspección de encabezados, rutas, capacidades y `GetCapabilities` en `minsa.gob.pe/reunis/`, `geominsa.minsa.gob.pe`, `idep.minsa.gob.pe`, `geoidep.gob.pe`, `catalogo.geoidep.gob.pe/metadatos`, `datos.susalud.gob.pe`, `gob.pe` (MINSA y `robots.txt`), `bvs.minsa.gob.pe`, `dge.gob.pe`, `opm-digemid.minsa.gob.pe` y una muestra de 17 URLs de DIRESA/GERESA/DIRIS.
- Resúmenes pequeños y metadatos verificados preservados en [docs/research/source-samples/](./source-samples/README.md).

---

## 3. Matriz comparativa consolidada

| `source_id` | Nombre | Institución | Tipo de datos | Formato | Acceso | Frecuencia (declarada / observada) | Licencia | Restricciones | Automatización | Calidad | Cobertura | Prioridad | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `SRC-01` | **RENIPRESS (Ficha activa PNDA)** | SUSALUD | Directorio IPRESS + geo básica | CSV (`;`, UTF-8 BOM), PDF dict, XML DCAT | Directo (PNDA) | Mensual / Mensual comprobada (`30-04` a `30-11-2026`) | **ODC-By** | Atribución requerida; verificar licencia de imágenes HTTP | **Alta** | Evaluada (alta en IDs/UBIGEO; brecha geo en privados y dict inconsistente) | Nacional | **P1** | Verificada |
| `SRC-02` | **RENIPRESS (Portal SUSALUD)** | SUSALUD | Directorio IPRESS (espejo) | CSV, XLSX dict | Directo (HTTP sin TLS) | No declarada / `2026-11-30` (`v9`) | **PDDL** (discrepa con PNDA) | Solo HTTP (HTTPS falla); URL versionada inconsistente | Media | Pendiente (espejo secundario) | Nacional | **P3** | Parcial |
| `SRC-03` | **RENIPRESS (Ficha legada PNDA 2021)** | SUSALUD | Directorio IPRESS (obsoleto) | XML/portal (sin CSV recientes) | Directo (PNDA) | No declarada / Última mod. `2021-11-04` | ODC-By | **Obsoleta** — no usar | Baja | Obsoleta | Nacional | **Descartada** | Verificada |
| `SRC-04` | **Gob.pe — MINSA Normas y Publicaciones** | MINSA / PCM | Normas legales, RM, directivas, informes | HTML + PDF (`cdn.www.gob.pe`) | Portal web (filtros URL) | Continua / Diaria-semanal observada (`2026`) | **NO ESPECIFICADA** (actos públicos; revisar términos portal) | Sin API/RSS oficial; respetar `robots.txt` y *rate limit* | **Media** | Parcial (metadatos básicos; texto en PDF heterogéneo) | Nacional | **P1** | Verificada |
| `SRC-05` | **GEOMINSA / GeoRIS (ArcGIS Server & WMS)** | MINSA (DGAIN / DIPOS) | Capas geográficas RIS, CSMC, Puertas Entrada, RENIPRESS | ArcGIS REST JSON, WMS 1.3.0 (`EPSG:4326`), WebApp | Directo (REST/WMS público) | No declarada / Activo (`293` CSMC verificados) | **NO ESPECIFICADA** | OGC WFS deshabilitado (HTTP 400); licencia de reutilización no declarada | **Media-Alta** *(técnica; bloqueada legalmente hasta confirmar uso)* | Parcial (CRS EPSG:4326 confirmado; frescura por capa no verificada) | Nacional | **P1 / P2** *(complemento geo)* | Parcial |
| `SRC-06` | **PNDA — Vigilancia Epidemiológica CDC (Dengue, Zoonosis, EDA, IRA, Malaria)** | MINSA / CDC Perú | Casos epidemiológicos anonimizados | CSV, XML DCAT, tabla dict HTML | Directo (PNDA) | No declarada / Mod. `2026-10-21` a `23` (archivos `2000_2025`) | **ODC-By** | Atribución; archivos consolidados con rezago respecto al año en curso | **Alta** | Pendiente (muestra CSV no descargada; diccionario embebido verificado) | Nacional | **P2** | Verificada |
| `SRC-07` | **GEOIDEP / GeoPerú / Catálogo CSW** | PCM / IGN / IDEP | Metadatos ISO/CSW, capas temáticas ZIP (salud jul 2025), WMS/WFS nacional | CSW 2.0.2 XML, ZIP (shapefiles), WMS/WFS | Directo / Portal | Variable / Archivos salud `jul-oct 2025` | **NO ESPECIFICADA** en descargas ZIP | URL legada `mapas.geoidep.gob.pe` inactiva (timeout); heterogeneidad de nodos | Media | Parcial (catálogo CSW activo; vigencia desigual) | Nacional | **P2** | Parcial |
| `SRC-08` | **REUNIS (MINSA)** | MINSA (OGTI) | Indicadores demográficos, vacunación, RRHH, medicamentos, gestión | Power BI embebido, HTML, PDFs CDC, Drive oxígeno | Portal web | Variable / Activo (`2026`) | **`© Derechos Reservados 2026`** (sin licencia abierta) | Datos mayormente encerrados en Power BI; sin permiso explícito de extracción masiva | **Baja** | Pendiente (agregado estadístico) | Nacional | **P3** | Verificada |
| `SRC-09` | **PNDA — CENARES (Distribución de medicamentos)** | MINSA / CENARES | Seguimiento de distribución de medicamentos | CSV, XLSX dict, XML DCAT | Directo (PNDA) | Mensual / Mod. `2026-06-15` (rezago >5 meses) | **ODC-By** | Atribución; rezago en actualización respecto a frecuencia declarada | Media | Pendiente | Nacional | **P2** | Verificada |
| `SRC-10` | **PNDA — SIS (Atenciones asegurados) y SINADEF / Nacidos Vivos** | SIS / MINSA | Estadísticas de atenciones, defunciones, nacimientos | ZIP/CSV, XLSX, PDF dict | Directo (PNDA) | Semestral / Trimestral / No declarada (`2025–2026`) | **ODC-By** | Uso estrictamente estadístico; cuidado extremo con privacidad/reidentificación | Media | Pendiente (volúmenes grandes) | Nacional | **P3** | Verificada |
| `SRC-11` | **PNDA — SUSALUD (Camas diarias / Oxígeno / Sector privado)** | SUSALUD | Capacidad hospitalaria histórica, oxígeno, atenciones privadas | CSV/XLSX/PDF | Directo (PNDA) | No declarada / Metadato mod. `2026-09-15` | **ODC-By** | Verificar si contenido es histórico (COVID) o actualizado | Media | Pendiente | Nacional | **P3** | Parcial |
| `SRC-12` | **CDC Perú — Salas Situacionales Semanales** | MINSA / CDC Perú | Boletines y salas epidemiológicas (dengue, rabia, leptospirosis, etc.) | PDF semanal (`2026/SE25/*.pdf`), tableros HTML | Directo / Portal | Semanal / Confirmado `2026/SE25` | **NO ESPECIFICADA** | Requiere extracción PDF; patrón de URL por semana epidemiológica | Media | Pendiente | Nacional | **P2** | Parcial |
| `SRC-13` | **BVS MINSA y Repositorio MINSA** | MINSA | Guías de práctica clínica, documentos técnicos, normativa histórica | HTML / PDF | Portal web | Continua / BVS activa; `repositorio.minsa.gob.pe` en timeout | **NO ESPECIFICADA** (varía por documento) | Inestabilidad del Repositorio MINSA (timeout); derechos documentales variables | Baja | Pendiente | Nacional | **P2** | Parcial |
| `SRC-14` | **DIGEMID — Observatorio de Precios (OPPF)** | MINSA / DIGEMID | Precios de medicamentos y farmacias/boticas autorizadas | Web interactiva (`opm-digemid.minsa.gob.pe`) | Portal web | Continua / Activo (`2026`) | **NO ESPECIFICADA** | Sin API abierta ni descarga masiva verificada en PNDA; posible protección anti-scraping | **Baja / NO VERIFICADA** | Pendiente | Nacional | **P3** *(investigación posterior)* | Parcial |
| `SRC-15` | **DIRESA / GERESA / DIRIS (Muestra regional)** | Gobiernos Regionales / MINSA (DIRIS) | Normas regionales, redes de salud, directorios locales, datasets regionales | HTML (Gob.pe o propio), PDF, CSV regional en PNDA | Heterogéneo | Muy variable | Heterogénea (`ODC-By`, `License Not Specified` o sin declarar) | Sin interfaz uniforme; timeouts en portales propios; licencias inconsistentes | **Baja** | Baja estandarización | Regional / Local | **P3** | Verificada *(heterogeneidad)* |
| `SRC-16` | **IDEP Salud (portal legado `idep.minsa.gob.pe`)** | MINSA | Enlaces a visores antiguos (`geo.minsa`, `appsalud`) | HTML/ASPX (`IE=EmulateIE9`) | Portal web | No declarada / Aparentemente legado | **NO ESPECIFICADA** | Reemplazado operativamente por GEOMINSA/GeoRIS | Baja | Obsoleta / legada | Nacional | **Descartada** | Verificada |

**Justificación de prioridades:**
- **P1 (`SRC-01`, `SRC-04`, y `SRC-05` condicionado a verificación de licencia):** Cubren los dos pilares inmediatos de SANVIA (directorio nacional de establecimientos sanitarios + biblioteca normativa oficial) con alta autoridad institucional, cobertura nacional y viabilidad técnica verificada.
- **P2 (`SRC-06`, `SRC-07`, `SRC-09`, `SRC-12`, `SRC-13`):** Enriquecen SANVIA con vigilancia epidemiológica oficial (`ODC-By`), cartografía territorial/estándares CSW, abastecimiento CENARES y guías técnicas de BVS MINSA, pero son secundarios frente al núcleo inicial de F3/F4/F5.
- **P3 (`SRC-02`, `SRC-08`, `SRC-10`, `SRC-11`, `SRC-14`, `SRC-15`):** Fuentes predominantemente estadísticas, con barreras de licencia/acceso (Power BI en REUNIS, portal cerrado en DIGEMID) o extrema heterogeneidad regional (DIRESA/GERESA).

---

## 4. Investigaciones prioritarias y evaluación detallada por fuente

### 4.1 `INV-01-A` — SUSALUD / RENIPRESS (`SRC-01`, `SRC-02`, `SRC-03`)

#### Identificación
- **Nombre oficial:** *Registro Nacional de Entidades Prestadoras de Servicios de Salud - RENIPRESS* (ficha activa PNDA).
- **Institución responsable:** Superintendencia Nacional de Salud (SUSALUD).
- **URLs oficiales verificadas:**
  - Ficha activa PNDA: `https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress` (ID: `1e0be7ce-922c-4a84-a434-619d7d9987f9`)
  - Metadato DCAT XML: `https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml`
  - Diccionario PDF: `https://www.datosabiertos.gob.pe/sites/default/files/Diccionario%20de%20datos%20RENIPRESS.pdf`
  - Espejo propio SUSALUD (HTTP): `http://datos.susalud.gob.pe/dataset/registro-nacional-de-ipress-renipress` (ID: `193787f7-369c-44d6-87b2-155ecf5ca623`; **HTTPS agotó tiempo de espera**)
  - Ficha legada PNDA (**obsoleta, no usar**): `https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-ipress-renipress-superintendencia-nacional-de-salud-susalud` (ID: `6a7b4b5a-edf1-43c6-84dd-1e4fe0294de4`, última modificación `2021-11-04`).
- **Responsable de publicación identificado:** SUSALUD (correo de contacto institucional nominal registrado en la ficha pública PNDA; omitido en este repositorio por minimización de datos).

#### Contenido
- **Tipos de información:** Padrón oficial nacional de establecimientos de salud (IPRESS) públicos, privados y mixtos autorizados en el Perú.
- **Campos reales comprobados en el CSV (`31` columnas):** `INSTITUCION`, `COD_IPRESS`, `NOMBRE`, `CLASIFICACION`, `TIPO_ESTABLECIMIENTO`, `DEPARTAMENTO`, `PROVINCIA`, `DISTRITO`, `UBIGEO`, `DIRECCION`, `CO_DISA`, `COD_RED`, `COD_MICRORRED`, `DISA`, `RED`, `MICRORED`, `COD_UE`, `UNIDAD_EJECUTORA`, `CATEGORIA`, `TELEFONO`, `HORARIO`, `INICIO_ACTIVIDAD`, `ESTADO`, `NORTE`, `ESTE`, `IMAGEN_1`, `FE_ACT_IMAGEN_1`, `IMAGEN_2`, `FE_ACT_IMAGEN_2`, `IMAGEN_3`, `FE_ACT_IMAGEN_3`.
- **Cobertura territorial e institucional:** Nacional (`1,891` códigos UBIGEO distintos en las 25 regiones/departamentos + Callao). En `30-11-2026` (`36,388` registros): `PRIVADO` (`25,470`), `GOBIERNO REGIONAL` (`8,898`), `MINSA` (`580`), `ESSALUD` (`496`), `OTRO` (`260`), `SANIDAD DEL EJERCITO` (`203`), `SANIDAD PNP` (`167`), `SANIDAD MARINA` (`91`), `MUNICIPALIDAD PROVINCIAL` (`71`), `INPE` (`61`), `MUNICIPALIDAD DISTRITAL` (`53`), `SANIDAD FAP` (`38`).
- **Identificador único:** `COD_IPRESS` (cadena de 8 dígitos con ceros a la izquierda, ej. `00002806`).
- **Campos ausentes de valor ciudadano (identificados):** No incluye cartera detallada de servicios/UPSS, especialidades médicas, disponibilidad de emergencia 24h estructurada, correo electrónico ni sitio web institucional.

#### Acceso y automatización
- **Formatos comprobados:** Descarga directa CSV (`utf-8-sig`, separador `;`, ~`20 MB` por corte mensual), PDF (diccionario) y XML RDF/DCAT (lista estructurada de todas las distribuciones con `downloadURL`, `byteSize`, `issued`, `modified`).
- **API:** PNDA opera sobre DKAN; `package_search` devolvió `404` y `data.json` agotó timeout, pero **la ficha `.xml` DCAT respondió HTTP `200` en <1s** y expone las URLs directas de todos los CSV mensuales. No se encontró API REST oficial documentada en tiempo real de RENIPRESS (`app20.susalud.gob.pe:8080/registro-web-ipress/` devolvió `404`).
- **Autenticación / protección:** Ninguna para la descarga PNDA; sin CAPTCHA ni límites visibles en consultas puntuales.
- **Detección de cambios y reprocesamiento:** **Alta viabilidad.** Consultando el `.xml` DCAT (o `dct:modified` / `Last-Modified` HTTP) se detecta cada nuevo corte mensual y se descarga el snapshot completo de forma reproducible.

#### Actualización
- **Frecuencia declarada:** `Monthly` (`R/P1M` en DCAT XML).
- **Historial real observado en la ficha activa:** 8 cortes mensuales completos consecutivos desde `RENIPRESS_30-04-2026.csv` hasta `RENIPRESS_30-11-2026.csv` (`2026-11-30T10:21:02-05:00`), publicados consistentemente el último día hábil de cada mes.
- **Tipo de actualización comprobado:** **Archivos completos (*full snapshots*)**, no incrementales (`36,246` filas en octubre vs. `36,388` filas en noviembre).

#### Reutilización y licencia
- **Datos en PNDA:** **`Open Data Commons Attribution License` (ODC-By)** — permite copiar, distribuir, modificar, almacenar y publicar datos derivados (incluyendo uso comercial) con **atribución obligatoria** a SUSALUD / RENIPRESS.
- **Discrepancia detectada:** En el portal propio `http://datos.susalud.gob.pe`, el mismo dataset declara **`Open Data Commons Public Domain Dedication and Licence (PDDL)`**. Por prudencia legal, SANVIA debe asumir al menos los requisitos de **ODC-By** (atribución explícita).
- **Imágenes (`IMAGEN_1`..`3`):** Las URLs apuntan a `http://app20.susalud.gob.pe:8080/registro-renipress-webapp/ipress.htm?action=downloadFile&...` (se comprobó HTTP `200` devolviendo una imagen PNG de `1.75 MB`). **No existe licencia explícita confirmada sobre las fotografías** ni garantía de estabilidad de ese servidor HTTP en puerto 8080; no deben redistribuirse masivamente sin validar derechos y uso técnico.
- **Diccionario PDF:** Alojado en PNDA bajo la misma ficha, sin cláusula de licencia independiente dentro del PDF.

#### Análisis comparativo real de calidad (`RENIPRESS_30-10-2026.csv` vs. `RENIPRESS_30-11-2026.csv`)

Resumen reproducible (guardado también en [renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json)):

| Métrica comprobada | `30-10-2026` | `30-11-2026` | Observación técnica |
| :--- | :---: | :---: | :--- |
| Filas totales | `36,246` | `36,388` | **+142 registros añadidos**, **`0` eliminados** (las bajas cambian de `ESTADO`, no se borran) |
| Columnas / esquema | `31` | `31` | **Sin cambios de estructura** entre ambas versiones |
| Duplicados por `COD_IPRESS` | `0` | `0` | `0` IDs vacíos; clave primaria íntegra |
| Registros comunes modificados | — | `317` | Cambios top: `ESTADO` (`104`), `TELEFONO` (`95`), `HORARIO` (`77`), `DISA`/`CO_DISA` (`75`), `NOMBRE` (`55`), `CATEGORIA` (`32`), `ESTE`/`NORTE` (`24`/`23`), `DIRECCION` (`4`) |
| Estado `ACTIVO` | — | `27,101` (`74.48%`) | **`9,287` (`25.52%`) NO están activos** (`CIERRE TEMPORAL DE OFICIO`: `4,431`; `BAJA DEFINITIVA`: `3,508`; `BAJA PROVISIONAL`: `974`; `BAJA DEFINITIVA DE OFICIO`: `203`; `BAJA PROVISIONAL DE OFICIO`: `144`; `CIERRE TEMPORAL DE PARTE`: `27`) |
| Coordenadas ausentes (totales) | — | `13,192` (`36.25%`) | En `ACTIVO`: **`6,967` (`25.71%`)** sin coordenadas |
| Coordenadas ausentes en `ACTIVO` por sector | — | Ver detalle abajo | **GORE: `1.6%` (`136/8,404`)**, **MINSA: `6.2%` (`32/516`)**, **EsSalud: `6.1%` (`25/409`)**, **PRIVADO: `39.1%` (`6,673/17,086`)** |
| Coordenadas válidas en bbox Perú (WGS84) | — | `23,189` (`63.73%`) | Comprobado con `NORTE` = Latitud `[-18.5, 0.1]` y `ESTE` = Longitud `[-81.5, -68.5]` |
| Coordenadas sospechosas / inválidas | — | `7` (`0.02%`) | `2` en `(0, 0)` y `5` corruptas cerca de cero (ej. `00011650`: `-6e-08, -7.8e-07`) |
| Consistencia de `UBIGEO` | — | **100% consistente** | `0` vacíos, `0` fuera de 6 dígitos, `0` prefijos fuera de `01`–`25`, `0` inconsistencias `(Dep, Prov, Dist)` en `1,891` UBIGEOs |
| `CATEGORIA = '0'` (sin categoría) | — | `8,610` (`23.66%`) | En `ACTIVO`: `4,919` (`18.15%`) |
| `TELEFONO` vacío / placeholder (`ACTIVO`) | — | `70` vacíos / `713` placeholders (`2.63%`) | Incluye `NO TIENE` (`389`), `ACTUALIZAR` (`122`), `0` (`117`), `S/N` (`70`), `000-000000` (`54`) y teléfonos repetidos (p. ej., un mismo número móvil `[ANONIMIZADO]` repetido en `97` registros) |
| `HORARIO` no estandarizado | — | `1` vacío (`0.00%`) | Texto libre heterogéneo (`8:00 - 20:00`, `08:00 - 20:00`, `7.00 -19:00 `, `24 HORAS`) |
| Campos de red/UE vacíos (totales) | — | `23.5%`–`74.2%` | Esperable en IPRESS privadas (no pertenecen a DISA/Red/UE pública) |

**Inconsistencias críticas comprobadas entre `Diccionario de datos RENIPRESS.pdf` y el CSV real:**
1. **Inversión de Latitud/Longitud:** El diccionario PDF indica `LONGITUD_NORTE = Longitud` y `LONGITUD_ESTE = Latitud`; en el CSV real las columnas son `NORTE` (**Latitud**) y `ESTE` (**Longitud**).
2. **Nombres de columnas distintos:** El diccionario lista `CODIGO_IPRESS`, `CODIGO_DISA`, `NOMBRE_DISA`, `CATEGORIA_IPRESS`, `TELEFONO_IPRESS`, `HORARIO_ATENCION`, `IMAGEN_IPRESS`, etc.; el CSV real usa `COD_IPRESS`, `CO_DISA`, `DISA`, `CATEGORIA`, `TELEFONO`, `HORARIO`, `IMAGEN_1`.
3. **Tipos y formatos inexactos en el diccionario:** Describe `NOMBRE` como *"compuesto por 8 dígitos / Numérico"* (error de copia desde `CODIGO_IPRESS`), `NOMBRE_MICRORED` como `Numérico`, e `INICIO_ACTIVIDAD` como `ddmmaaaa` (en el CSV real viene como `YYYY-MM-DD HH:MM:SS`, ej. `1995-01-01 00:00:00`). Además, `CO_DISA`, `COD_RED`, `COD_MICRORRED` y `COD_UE` vienen serializados como flotantes con `.0` (`25.0`, `879.0`).

---

### 4.2 `INV-01-B` — MINSA / REUNIS (`SRC-08`)

- **Identificación:** Repositorio Único Nacional de Información en Salud (REUNIS), creado por RM N.° 350-2015-MINSA (actualizado en marco RM N.° 142-2024-MINSA y RM N.° 447-2024-MINSA). Responsable: MINSA (OGTI). URL: `https://www.minsa.gob.pe/reunis/`.
- **Secciones verificadas en el portal:**
  1. **Información Demográfica (`?op=1`):** Mortalidad y tasas ajustadas, Poblaciones Priorizadas, Natalidad (Tablero CNV), Padrón Nominal, Población Total Estimada 2026 y Población Asignada por EESS MINSA 2025, enlace a INEI Censo 2017 Redatam.
  2. **Estrategias de Salud Pública (`?op=2`):** Vacunación (Fiebre Amarilla, SVA 2026, Dengue, VPH 2026, COVID-19), Tuberculosis (enlace externo `tuberculosis.minsa.gob.pe`), tamizaje VIH, y enlaces directos a 14 PDFs semanales del CDC Perú (`2026/SE25/*.pdf`).
  3. **Prestaciones en Salud (`?op=3`):** Medicamentos/SISMED (disponibilidad por EESS y jurisdicción, monitoreo antimicrobianos — en Power BI), enlace *"Datos Abiertos"* hacia `https://drive.minsa.gob.pe/s/XfkSpp7aQYNTBWc` (`OXIGENO_DATOS_ABIERTOS`), DIGTEL, Recursos Humanos (disponibilidad y densidad — en Power BI) y enlace al visor **GeoRIS** (`geominsa.minsa.gob.pe`).
  4. **Información Administrativa (`?op=4`):** Tablero SECCOR y gestión sectorial.
- **Acceso y automatización:** Se identificaron al menos **20 tableros embebidos en Microsoft Power BI** (`app.powerbi.com/view?r=...`). No existe API pública documentada ni descarga masiva CSV/JSON uniforme desde REUNIS (automatización **Baja**).
- **Licencia y restricciones:** El pie de página declara explícitamente **`Ministerio de Salud del Perú © Derechos Reservados 2026`**, sin licencia abierta de reutilización.
- **Utilidad para SANVIA:**
  - *Exclusivamente estadísticos (baja prioridad F3):* Mortalidad, natalidad, población estimada, densidad de RRHH, tableros agregados de estrategias.
  - *Potencial enriquecimiento futuro (solo si se obtiene fuente abierta equivalente en PNDA o autorización):* Disponibilidad de medicamentos por EESS (SISMED) y población asignada por establecimiento.

---

### 4.3 `INV-01-C` — IDEP Salud, GEOMINSA y GEOIDEP (`SRC-05`, `SRC-07`, `SRC-16`)

#### 1. IDEP Salud legado vs. GEOMINSA / GeoRIS (MINSA)
- **Portal legado (`https://idep.minsa.gob.pe/` — `SRC-16`):** Responde HTTP `200`, pero utiliza marcado ASPX antiguo (`IE=EmulateIE9`) con enlaces a aplicaciones históricas (`geo.minsa.gob.pe`, `appsalud.minsa.gob.pe`, `esn.minsa.gob.pe`). Se clasifica como legado/descartado.
- **Plataforma activa GEOMINSA / GeoRIS (`https://geominsa.minsa.gob.pe/` — `SRC-05`):**
  - Portal ArcGIS Enterprise activo (`geominsaportal/home/`) con API REST pública en `https://geominsa.minsa.gob.pe/geominsaserver/rest/services?f=json` y `497` *Feature Services* públicos en la búsqueda del portal.
  - **Carpetas verificadas:** `WMS_PUBLIC` (`16` servicios `MapServer`), `SRV_DGAIN_DIPOS` (`12` servicios `MapServer`), `SRV_APP_DGAIN_DIPOS`, `Hosted`.
  - **Capas clave verificadas que complementan RENIPRESS:**
    - `SRV_DGAIN_DIPOS/SRV_DIPOS_GeoRIS_RENIPRESSPeru/MapServer` (`RENIPRESS_PERU`, `EPSG:4326`, capacidades `Map,Query,Data`).
    - `SRV_DGAIN_DIPOS/SRV_DIPOS_GeoRIS_RISNacional/MapServer` (`8` capas: `RENIPRESS_TOTAL`, `P_ENT_TOTAL` [Puerta de Entrada], `P_REF_TOTAL`, `P_VIN_TOTAL`, `P_AREA_TOTAL`, `CS_MENTAL_COMUNITARIO`, `CCPP_TOTAL`, `SECTOR_TOTAL`).
    - `WMS_PUBLIC/SRV_GeoRIS_ES_MINSA_GORE_CSMC/MapServer` (Centros de Salud Mental Comunitario — consulta REST `returnCountOnly=true` verificó **`293` entidades** en `EPSG:4326`).
    - `WMS_PUBLIC/SRV_GeoRIS_ES_MINSA_GORE_HP/MapServer` (Hogares Protegidos), `SRV_GeoRIS_ES_MINSA_GORE_I/II/III`, `SRV_GeoRIS_ESSALUD`, `SRV_GeoRIS_PNP/EP/FAP/MGP/INPE`, `SRV_DIPOS_GeoRIS_Ambulancias`, `SRV_DIPOS_GeoRIS_Telemedicina` (`DITEL`), `SRV_DIPOS_GeoRIS_SeguridadHospitalaria`.
  - **Distinción visualización vs. descarga de entidades (comprobada):**
    - **Visualización (WMS):** `.../WMS_PUBLIC/SRV_GeoRIS_ES_MINSA_GORE_CSMC/MapServer/WMSServer?service=WMS&request=GetCapabilities` devolvió HTTP `200` (`WMS_Capabilities 1.3.0`, `EPSG:4326`).
    - **Descarga OGC WFS:** `.../WFSServer?service=WFS&request=GetCapabilities` devolvió **HTTP `400 Bad Request`** (WFS no habilitado en ese servicio).
    - **Consulta/descarga vectorial estructurada:** Disponible técnicamente mediante **ArcGIS REST `MapServer/<layer>/query?f=json`** (capacidades `Map,Query,Data` verificadas).
  - **Licencia y frescura:** **NO ESPECIFICADA** en el servicio REST ni en el portal; la frecuencia de sincronización de `RENIPRESS_PERU` en GEOMINSA frente al CSV mensual de SUSALUD es **NO VERIFICADA**. Requiere validación de términos antes de ingesta productiva.

#### 2. GEOIDEP / Catálogo Nacional de Metadatos / GeoPerú (`SRC-07`)
- **Portal oficial:** `https://www.geoidep.gob.pe/` (PCM / IGN — marco DS N.° 069-2011-PCM).
- **Rutas actuales verificadas:** `/catalogo-nacional-de-servicios-web/servicio-de-visualizacion-wms` (`4,358` URLs OGC y `53` URLs relacionadas con salud), `/servicio-de-descarga-wfs` (`2,565` URLs OGC, `0` específicas de salud detectadas por filtro nominal), `/servicios_rest_arcgis_mapserver` (`400` URLs), `/visores-de-mapas` (referencia `http://mapa.susalud.gob.pe/`, el cual dio **timeout**).
- **URL legada no operativa:** `http://mapas.geoidep.gob.pe/geoidep/services/Infraestructura_de_Salud/MapServer/WMSServer` (y `WFSServer`) dieron **timeout**; `https://www.geoidep.gob.pe/servicios` devolvió **404**.
- **Catálogo de metadatos CSW verificado:** `https://catalogo.geoidep.gob.pe/metadatos/srv/spa/csw?service=CSW&version=2.0.2&request=GetCapabilities` respondió HTTP `200` (GeoNetwork CSW 2.0.2).
- **Descargas temáticas de GeoPerú descubiertas en GEOIDEP:** Archivos `.zip` directos en `https://descargas.geoperu.gob.pe/` incluyendo `20250730114336___Hospitales_jul25.zip`, `Centros_salud_jul25.zip`, `Puestos_salud_jul25.zip`, `Medicos_Distrito_Julio_2025.zip`, `Afiliados_plan_salud_oct2025.zip`. **Licencia y diccionario interno de los ZIP: NO VERIFICADA** (sin descarga de los ZIP en esta fase; útiles como respaldo territorial secundario, no como maestro frente a RENIPRESS mensual).

---

### 4.4 `INV-01-D` — PNDA y catálogo MINSA / Sector Salud (`SRC-06`, `SRC-09`, `SRC-10`, `SRC-11`)

Evaluación individual de conjuntos verificados directamente en `https://www.datosabiertos.gob.pe` (todos los conjuntos inspeccionados exponen metadatos `.xml` DCAT y nivel `Public`):

| Categoría temática | Conjunto verificado (URL `/dataset/...`) | Publicador | Última mod. (metadato) | Frecuencia declarada | Formatos | Licencia declarada | Observación clave |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| Establecimientos | `registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress` | SUSALUD | `2026-11-30` | Monthly | CSV, PDF dict | **ODC-By** | Fuente maestra P1 (ver `INV-01-A`) |
| Vigilancia epidemiológica | `vigilancia-epidemiológica-de-dengue` (`2c3b2955-...`) | MINSA (CDC) | `2026-10-21` | No declarada | CSV (`2000_2025`) | **ODC-By** | Diccionario en HTML; estándar UBIGEO INEI y CIE-10 |
| Zoonosis | `vigilancia-epidemiológica-de-las-zoonosis` (`d0df1120-...`) | MINSA (CDC) | `2026-10-23` | No declarada | CSV (`2000_2025`) | **ODC-By** | Incluye `localidad`, `ubigeo`, `CIE-10`, `tipo_dx` |
| Vigilancia EDA / IRA / Malaria | `vigilancia-epidemiológica-de-...` (EDA, IRA, Malaria) | MINSA (CDC) | `2026-10-21` | No declarada | CSV | **ODC-By** | Misma estructura CDC Perú; cobertura hasta 2025 en nombre de archivo |
| Medicamentos | `seguimiento-de-distribución-de-medicamentos-del-centro-nacional-de-abastecimiento-en-0` | CENARES | `2026-06-15` | Monthly | CSV, XLSX dict | **ODC-By** | **Rezago:** declara `Monthly` pero sin actualización desde jun 2026 |
| Vacunación | `catálogo-de-fabricante-de-vacunas` (`f856dcaf-...`) | MINSA (OGTI) | `2026-09-15` | Daily | XLSX dict / CSV | **ODC-By** | Catálogo auxiliar legado COVID; no cubre esquema regular completo |
| Vacunación / CRED (regional) | `niñas-y-niños-menores-de-12-meses-...-cred-vacunas` | GORE Junín | `2025-08-06` | Monthly | CSV/XLSX | **ODC-By** | Solo cobertura regional (Junín); desactualizado |
| Servicios sanitarios | `datos-de-atenciones-realizadas-los-asegurados-sis` (`0deb202c-...`) | SIS | `2026-06-09` | No declarada | ZIP semestral (`2017–2025`), PDF dict | **ODC-By** | Gran volumen estadístico; uso analítico |
| Capacidad hospitalaria | `data-histórica-del-registro-de-camas-diarias-disponibles-y-ocupadas` / `disponibilidad-y-consumo-diario-de-oxígeno-medicinal...` | SUSALUD | `2026-09-15` | No declarada | CSV/XLSX/PDF | **ODC-By** | Verificar vigencia real del contenido vs. fecha de modificación de metadato |
| Demografía / Vitales | `información-de-fallecidos-...-sinadef-ministerio` / `registros-de-nacidos-vivos-en-el-perú-2015–2025` | MINSA | `2026-09-15` / `2025-12-12` | No decl. / Quarterly | CSV, XLSX dict | **ODC-By** | Estadísticos; alto cuidado ético/privacidad |
| Laboratorio COVID | `pruebas-moleculares-para-covid-19-instituto-nacional-de-salud` | INS | `2026-09-15` | No declarada | ZIP/RAR en `datos.ins.gob.pe` y PNDA | **ODC-By** | **Prueba clara de desacople fecha metadato vs. contenido:** metadato mod. `2026-09-15`, pero archivos ZIP más recientes son de `2023` |
| Establecimientos (regionales) | `...renipress...región-arequipa` / `establecimientos-de-salud-de-la-región-san-martín` | GORE Arequipa / GORE San Martín | `2026-06-30` / `2026-11-10` | No declarada | CSV, XLSX dict | **ODC-By** vs. **`License Not Specified`** | Confirma heterogeneidad de licencias dentro de la misma PNDA |

**Vacíos críticos detectados en PNDA:** Las búsquedas de `INFORHUS`, `SERUMS`, `establecimientos farmaceuticos` y `DIGEMID` no arrojaron catálogos nacionales abiertos de recursos humanos en salud ni del Observatorio de Precios de Medicamentos en PNDA (`0`–`1` resultados no relacionados). La información de RRHH y esquema regular de vacunación se concentra hoy en tableros Power BI de REUNIS.

---

### 4.5 `INV-01-E` — Gob.pe y documentación institucional (`SRC-04`, `SRC-13`)

- **Identificación:** Plataforma Digital Única del Estado Peruano — sede institucional del Ministerio de Salud (`https://www.gob.pe/minsa`), administrada por la Secretaría de Gobierno y Transformación Digital (PCM) con publicación a cargo del MINSA.
- **Secciones verificadas (HTTP `200`):**
  - Normas y documentos legales: `https://www.gob.pe/institucion/minsa/normas-legales`
  - Informes y publicaciones (guías técnicas, normas técnicas, manuales, documentos técnicos): `https://www.gob.pe/institucion/minsa/informes-publicaciones`
  - Colecciones temáticas: `https://www.gob.pe/institucion/minsa/colecciones`
  - Complemento científico-técnico: `https://bvs.minsa.gob.pe/` (HTTP `200`); `https://repositorio.minsa.gob.pe/` presentó **timeout** durante la verificación.
- **Identificación documental y taxonomía observada:**
  - Las URLs siguen el patrón canónico estable `/institucion/minsa/normas-legales/<id_numerico>-<numero>-<anio>-<sigla>` (ej. `7625105-035-2026-minsa`, `194604-350-2015-minsa`).
  - Se verificaron **24+ tipos filtrables** vía parámetro `filter[type]`, incluyendo `[20] Resolución Ministerial`, `[28] Directiva`, `[9] Decreto Supremo`, `[26] Resolución Directoral`, `[21] Resolución Viceministerial`, `[7] Ley`, `[8] Decreto Legislativo`.
  - Filtros de URL verificados: `filter[start_date]`, `filter[end_date]`, `filter[type]`, `filter[terms]`, `filter[order]`, `filter[per_page]`.
- **Formatos y archivos adjuntos:** Fichas HTML con enlaces directos a archivos PDF oficiales alojados en `https://cdn.www.gob.pe/uploads/document/file/<id>/<archivo>.pdf?v=<timestamp>`. Se observaron tanto PDFs nativos como escaneos históricos (ej. `LEY_Nº_8124.pdf` con previsualización JPG) — confirmando la necesidad futura de pipeline OCR (`DEC-06`) en F3/F5.
- **Versiones y detección de cambios:** Cada norma posee ID numérico único y fecha de publicación en la ficha, y los PDFs incluyen parámetro `?v=<epoch>`. Sin embargo, **Gob.pe no expone control estructurado de vigencia/derogación** (una RM derogada sigue listada salvo nota manual o norma posterior que la derogue) — esto es un límite crítico para F5.
- **Automatización y restricciones técnicas:**
  - `https://www.gob.pe/institucion/minsa/normas-legales.rss` devolvió **HTTP `400`** (sin RSS oficial verificado). No se verificó una API pública documentada de Gob.pe (`NO VERIFICADA`).
  - `https://www.gob.pe/robots.txt` está activo y prohíbe `/admin/`, `/*?sheet=`, `/*&sheet=` (además de bloquear ciertos rastreadores comerciales e imponer `Crawl-delay: 5` a bots de IA). La extracción automatizada en F3 debe ser **cortés, paginada por rango de fechas (`start_date`/`end_date`), respetando estrictamente `robots.txt` y tasas bajas de petición**.
- **Licencia / reutilización:** Las URLs probadas para términos (`gob.pe/terminos` y `gob.pe/terminos-y-condiciones`) devolvieron `404` (`NO VERIFICADA`). Si bien las normas legales oficiales peruanas son dispositivos públicos de difusión obligatoria, las condiciones de reutilización de informes/guías técnicas y de copia masiva desde el portal **requieren revisión legal formal** antes de redistribuir PDFs completos (alternativa conservadora: indexar metadatos + resumen verificable + enlace oficial al PDF en `gob.pe`).

---

### 4.6 `INV-01-F` — DIRESA, GERESA y DIRIS (Muestra regional — `SRC-15`)

Se inspeccionó una muestra de **17 URLs regionales y metropolitanas** (Lima Metropolitana, Lima Región, Cusco, Arequipa, La Libertad, Piura, Loreto, Cajamarca, Puno, Junín, San Martín, Lambayeque y Callao), comprobando **alta heterogeneidad estructural, técnica y de licenciamiento**:

| Patrón institucional observado | Entidades verificadas (evidencia HTTP) | Contenido observado | Limitaciones para automatización |
| :--- | :--- | :--- | :--- |
| **A. Estandarizadas en Gob.pe (DIRIS Lima)** | `gob.pe/dirislimacentro`, `dirislimanorte`, `dirislimasur`, `dirislimaeste` (4/4 HTTP `200`) | Normas legales, informes, noticias, menciones a redes/establecimientos | Sin API, sin descarga estructurada de horarios/cartera ni servicios OGC |
| **B. Estandarizadas en Gob.pe (`region*-diresa/geresa`)** | Piura (`regionpiura-diresa`, redirección desde `diresapiura.gob.pe`), Cusco (`regioncusco-geresa`), Loreto (`regionloreto-geresa` → `regionloreto-diresa`), Cajamarca (`regioncajamarca-diresa`), Lima Región (`regionlima-diresa`), Junín (`regionjunin-diresa`), San Martín (`regionsanmartin-diresa`), Lambayeque (`regionlambayeque-geresa`), Callao (`regioncallao-diresa`) — todos HTTP `200` | Todos tienen `/normas-legales` e `/informes-publicaciones`; contenido de directorios no estructurado | Slugs no uniformes (`regionarequipa-geresa`, `regionlalibertad-geresa` y `regionpuno-diresa` devolvieron **HTTP `404`**) |
| **C. Portales propios independientes** | `diresacusco.gob.pe` (HTTP `200`), `diresalalibertad.gob.pe` (HTTP `200`, con enlaces geo y datos abiertos); `saludarequipa.gob.pe` y `geresaloreto.gob.pe` (**timeout**) | Estructura, CMS y menús completamente distintos por región | Disponibilidad irregular y alto costo de mantenimiento por región |
| **D. Conjuntos regionales en PNDA** | GORE Arequipa (`renipress-arequipa-2026_0.csv`, `ODC-By`), GORE San Martín (`Establecimientos_Salud_San_Martin.csv`, **`License Not Specified`**), GORE Junín (CRED/vacunas, `ODC-By`), GORE Tacna (varios datasets) | Esquemas locales no estandarizados con la ficha nacional | Licencias heterogéneas y riesgo de duplicidad/desfase frente a RENIPRESS nacional |

**Conclusión para SANVIA:** No construir conectores por DIRESA/GERESA en F3. Utilizar **RENIPRESS nacional (`SRC-01`)** y **Gob.pe MINSA (`SRC-04`)** como columna vertebral nacional, incorporando fuentes regionales solo de forma selectiva en fases posteriores o para pilotos regionales específicos.

---

### 4.7 Otras fuentes oficiales evaluadas (`SRC-12`, `SRC-14`, INEI/IGN)

1. **CDC Perú (`https://www.dge.gob.pe/portalnuevo/` — `SRC-12`):** Portal activo (HTTP `200`). Publica **Salas Situacionales Semanales** en PDF bajo rutas predecibles (`https://www.dge.gob.pe/portal/docs/vigilancia/sala/2026/SE25/<enfermedad>.pdf` — verificadas 14 enfermedades como dengue, rabia, leptospirosis, loxoscelismo, ofidismo, malaria, peste, zika) y alimenta los CSV históricos `ODC-By` en PNDA (`SRC-06`). Licencia de los PDFs semanales: `NO VERIFICADA`.
2. **DIGEMID — Observatorio Peruano de Productos Farmacéuticos (`https://opm-digemid.minsa.gob.pe/` — `SRC-14`):** Portal activo (HTTP `200`) de altísimo valor ciudadano (precios y disponibilidad de medicamentos genéricos y de marca por farmacia/botica). Sin embargo, **no se encontró API pública documentada ni descarga masiva en PNDA**. No debe rasparse sin verificación de términos de uso y autorización expresa; se propone para investigación dedicada posterior.
3. **Referencia territorial oficial (INEI / IGN vía GEOIDEP):** El código **UBIGEO** de 6 dígitos (estándar INEI) es el identificador territorial común verificado en RENIPRESS (`1,891` códigos) y en los datasets epidemiológicos de MINSA/CDC. Los límites político-administrativos oficiales (departamentos, provincias, distritos) deben incorporarse desde fuentes oficiales INEI/IGN/GEOIDEP previa verificación de licencia en F1-02/F2.

---

## 5. Hallazgos técnicos críticos y riesgos

### Hallazgos técnicos
1. **Diccionario PDF de RENIPRESS defectuoso:** Invierte Latitud y Longitud, difiere en nombres de columnas y formatos de fecha respecto al CSV real. Toda ingesta en F3 deberá validarse contra el esquema real del CSV y pruebas de bounding box de Perú, nunca solo contra el PDF.
2. **Trampa de duplicidad histórica en PNDA:** Coexisten fichas obsoletas (`2021`) y activas (`2026`) para RENIPRESS; además, la fecha `Fecha modificada` de un dataset en PNDA puede reflejar cambios de metadatos y **no** actualización de los archivos internos (comprobado en INS pruebas moleculares: metadato `2026-09-15` con archivos de `2023`).
3. **Brecha de georreferenciación en IPRESS privadas:** El `39.1%` de las IPRESS privadas `ACTIVO` no tiene coordenadas en RENIPRESS, frente a solo `1.6%` en Gobiernos Regionales y `6.1%–6.2%` en EsSalud/MINSA.
4. **Protocolo inseguro en infraestructura heredada de SUSALUD:** `datos.susalud.gob.pe` y las fotos `app20.susalud.gob.pe:8080` operan sobre HTTP sin TLS (`HTTPS` falla).
5. **Ausencia de vigencia normativa estructurada en Gob.pe:** Las resoluciones ministeriales y normas técnicas no exponen un campo confiable de *"vigente / derogada"*, lo que representa un riesgo sanitario y legal en F5.

### Riesgos identificados

| Categoría | Riesgo | Impacto | Mitigación recomendada |
| :--- | :--- | :---: | :--- |
| **Legal / Licencias** | Fuentes clave sin licencia abierta declarada (`GEOMINSA`, `Gob.pe`, `CDC PDFs`, `GORE San Martín`) o con aviso `© Derechos Reservados` (`REUNIS`), además de conflicto `ODC-By` vs. `PDDL` en RENIPRESS. | Alto | Adoptar atribución ODC-By estricta para RENIPRESS/PNDA; **no ingerir masivamente ni redistribuir** capas de GEOMINSA, PDFs de Gob.pe/CDC o datos de REUNIS sin validar condiciones legales en F1/F2 (en Gob.pe evaluar indexación de metadatos + enlace oficial). |
| **Georreferenciación** | `25.71%` de IPRESS activas sin coordenadas, `7` coordenadas inválidas/corruptas y riesgo de inversión lat/lon si se sigue el diccionario PDF. | Crítico | Validar cada par `(NORTE, ESTE)` contra el polígono del Perú y su `UBIGEO`; marcar explícitamente establecimientos sin ubicación verificada; priorizar sector público (`98.4%` en GORE) y evaluar GEOMINSA como complemento tras validación legal. |
| **Calidad de datos** | `25.52%` de registros RENIPRESS están cerrados o de baja; `18.15%` de activos figuran con `CATEGORIA = '0'`; teléfonos con placeholders (`2.63%`) y horarios en texto libre. | Alto | Filtrar por `ESTADO = 'ACTIVO'` para la vista ciudadana (conservando historial interno); limpiar placeholders en F3; no mostrar teléfonos/horarios no validados como confirmados. |
| **Disponibilidad / Estabilidad** | Timeouts observados en `repositorio.minsa.gob.pe`, `mapas.geoidep.gob.pe`, `mapa.susalud.gob.pe`, `saludarequipa.gob.pe` y `geresaloreto.gob.pe`. | Medio-Alto | Diseñar F3 con tolerancia a fallos, caché verificable de última versión válida y alertas ante cambios de URL o caídas (sin borrar datos validados previos). |
| **Privacidad** | Datasets nominales anonimizados (SINADEF, vigilancia epidemiológica, SIS) conllevan riesgo de reidentificación en distritos pequeños si se exponen a nivel registro. | Crítico | No exponer registros individuales de pacientes en SANVIA; si se usan en el futuro, agregar únicamente a nivel estadístico seguro. |

---

## 6. Recomendación de selección de fuentes por etapa

### 1. Fuentes prioritarias recomendadas para iniciar F3
1. **`SRC-01` — RENIPRESS (Ficha activa PNDA, SUSALUD):** Fuente maestra del directorio sanitario nacional (`ODC-By`, CSV mensual completo, `0` duplicados, `100%` UBIGEO válido, metadato DCAT XML automatizable).
2. **`SRC-04` — Gob.pe MINSA (`normas-legales` e `informes-publicaciones`):** Fuente principal para la biblioteca normativa oficial (sujeta a definir en F2 si se almacenan solo metadatos + enlaces a `cdn.www.gob.pe` o copias locales para OCR/búsqueda tras revisión de términos).

### 2. Fuentes complementarias recomendadas (F3 segunda ola / F4–F5)
3. **`SRC-06` — PNDA Vigilancia Epidemiológica MINSA/CDC (`ODC-By`):** Dengue, zoonosis, EDA, IRA y malaria (enriquecimiento territorial de contexto sanitario).
4. **`SRC-09` — PNDA CENARES (`ODC-By`):** Seguimiento de distribución de medicamentos (verificando antes su regularidad de actualización).
5. **`SRC-13` — BVS MINSA:** Complemento para guías de práctica clínica y documentos técnicos.

### 3. Fuentes que requieren autorización o investigación adicional antes de F3
- **`SRC-05` — GEOMINSA / GeoRIS (ArcGIS REST y WMS):** Altísimo valor técnico para F4 (RIS, Puertas de Entrada, `293` CSMC, Hogares Protegidos), pero **sin licencia abierta explícita** y sin verificación de frescura respecto a RENIPRESS.
- **`SRC-07` — GEOIDEP / GeoPerú / INEI-IGN:** Necesario investigar la licencia y versión exacta de los polígonos oficiales de límites políticos (departamentos, provincias, distritos) para validar georreferenciación por UBIGEO.
- **`SRC-14` — DIGEMID Observatorio de Precios (OPPF):** Gran impacto ciudadano, pero requiere consultar si existe canal abierto, convenio o descarga oficial autorizada (no hacer scraping sin autorización).
- **`SRC-12` — CDC Perú PDFs semanales:** Evaluar permisos de reutilización y viabilidad de extracción/OCR.

### 4. Fuentes que NO deben utilizarse todavía (o descartadas)
- **`SRC-03` — RENIPRESS ficha legada 2021 en PNDA** (obsoleta).
- **`SRC-16` — IDEP Salud legado (`idep.minsa.gob.pe`)** (obsoleto).
- **`SRC-08` — REUNIS (tableros Power BI)** (sin licencia abierta — `© Derechos Reservados 2026` — y baja automatización).
- **`SRC-15` — Scraping masivo de portales DIRESA/GERESA** (heterogeneidad extrema, inestabilidad y licencias ausentes).
- **`SRC-10` / `SRC-11` — Datasets nominales o históricos (SIS, SINADEF, INS COVID, camas históricas)** (fuera del alcance prioritario del MVP).

---

## 7. Limitaciones de la investigación y elementos `NO VERIFICADA`

1. **Términos de uso de portales:** Las rutas estándar de términos de uso de `gob.pe` devolvieron `404`; la licencia de reutilización de **GEOMINSA**, **GEOIDEP/GeoPerú ZIPs**, **CDC PDFs**, **BVS MINSA** y **DIGEMID** permanece **`NO VERIFICADA`** y requiere validación documental o consulta institucional en F1/F2.
2. **Muestras CSV no descargadas fuera de RENIPRESS:** En cumplimiento de la restricción de no descargar grandes volúmenes innecesarios, las métricas empíricas de calidad se calcularon únicamente sobre las dos versiones completas de **RENIPRESS** (`30-10-2026` y `30-11-2026`). La calidad interna fila-por-fila de los CSV de vigilancia epidemiológica (`SRC-06`), CENARES (`SRC-09`) y SIS (`SRC-10`) queda **`NO VERIFICADA`** (pendiente de muestreo cuando se prioricen).
3. **Servicios inalcanzables en la fecha de inspección (`2026-12-01`):** `https://datos.susalud.gob.pe/` (HTTPS), `https://repositorio.minsa.gob.pe/`, `http://mapas.geoidep.gob.pe/...`, `http://mapa.susalud.gob.pe/`, `https://www.saludarequipa.gob.pe/` y `https://geresaloreto.gob.pe/` presentaron *timeout* o error de conexión; su disponibilidad en otras fechas es **`NO VERIFICADA`**.
4. **Cruce espacial RENIPRESS vs. polígonos distritales INEI:** En este bloque se validó el *bounding box* nacional del Perú y la integridad sintáctica de los `1,891` códigos UBIGEO, pero la verificación punto-en-polígono por distrito queda pendiente de contar con las capas oficiales de límites distritales (F1-02 / F4).
5. **Interpretación normativa:** Queda explícitamente fuera del alcance de `F1-01`.

---

## 8. Evidencias y muestras en el repositorio

Para evitar almacenar archivos masivos o copias externas sin autorización explícita de redistribución en Git, las copias completas de ~20 MB de RENIPRESS se analizaron en un directorio temporal externo (`scratch`) y **no** se incluyen en el repositorio. En [docs/research/source-samples/](./source-samples/README.md) se conserva el resumen reproducible propio, mientras el metadato XML oficial se enlaza directamente a su origen:
- [Metadato oficial RDF/DCAT XML de RENIPRESS en PNDA](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml) — Fuente oficial consultada el `2026-12-01` (`11.6 KB`; la copia local `renipress-dcat-metadata.xml` se conserva fuera del respaldo público en Git por estar excluida en `.gitignore` y pendiente de confirmación de licencia de redistribución, manteniendo la atribución `ODC-By` sobre el conjunto de datos RENIPRESS de SUSALUD).
- [docs/research/source-samples/renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json) — Resumen estructurado del análisis comparativo real entre `RENIPRESS_30-10-2026.csv` y `RENIPRESS_30-11-2026.csv`.

---

## 9. Addendum operativo `F3-03` — Reverificación en vivo de `SRC-01` (`2026-12-07`)

*(Este addendum preserva íntegro el informe histórico `F1-01` de las secciones 1–8 y registra la verificación en vivo previa a la primera adquisición controlada en staging.)*

- **Disponibilidad y licencia confirmadas (`2026-12-07`):** Ficha activa PNDA (`1e0be7ce-922c-4a84-a434-619d7d9987f9`), metadato DCAT XML (`HTTP 200`, `11,638` bytes), `robots.txt` (`HTTP 200`, `User-agent: *`, `Crawl-delay: 10`, rutas de descarga permitidas) y declaración explícita **`Open Data Commons Attribution License` (`ODC-By`)** (`http://opendefinition.org/licenses/odc-by/`).
- **Corte vigente adquirido en staging local aislado (`backend/var/`, excluido de Git):** `RENIPRESS_30-11-2026.csv` (`20,025,579` bytes, `ETag: "6b0d9411-13190eb"`, `Last-Modified: Mon, 30 Nov 2026 15:19:45 GMT`, `SHA-256: 0ebc091815f7926f8cc3439d5cd8375a7dd5733ccbe9a0cb74f916288eb9d8be`).
- **Hallazgos adicionales verificados en el CSV real:**
  - `20` filas oficiales presentan `NOMBRE` vacío (`""`) y quedan registradas como `SCHEMA_VALIDATION_ERROR` en staging sin invención de valores.
  - La IPRESS activa `00028363` presenta `CLASIFICACION` de `257` caracteres (referencia para ajuste en F4).
  - El WAF de PNDA (`CloudWAF`) responde `HTTP 418` a `User-Agent` con `(+https://...)` o `Python-urllib`; el token honesto `SANVIA/0.1` opera limpiamente con `HTTP 200` y `HTTP 304 Not Modified`.
- **Documentación del conector y trazabilidad:** [docs/architecture/connector-src01-renipress.md](../architecture/connector-src01-renipress.md) *(respaldado y validado en CI en commit `24cca7a7a66f55b4d20674bf78ea38951f96603d`, run [`47934767254`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/47934767254))*.

---

## 10. Addendum operativo `F3-04` — Evaluación y verificación en vivo de `SRC-04` Gob.pe / MINSA (`2026-12-07`)

*(Este addendum preserva íntegras las secciones históricas 1–9 y registra la verificación en vivo previa a la integración controlada de `SRC-04`.)*

- **`https://www.gob.pe/robots.txt` (`HTTP 200`):** Prohíbe expresamente `Disallow: /admin/`, `Disallow: /*?sheet=` y `Disallow: /*&sheet=` para todos los `User-agent: *`. Dado que la paginación del portal emplea `?sheet=N`/`&sheet=N`, toda consulta automatizada de SANVIA queda restringida a **primera página con filtros de fecha/tipo y sin parámetro `sheet=`**, respetando un retardo mínimo `>= 5 s`.
- **Recursos evaluados y decisión (`2026-12-07`):**
  - `/institucion/minsa/normas-legales` (página 1): **ACEPTADO exclusivamente en modo `METADATA_AND_LINK`** (`Art. 9 inc. b y d D.L. N.° 822`, `redistribution_allowed=False`, `Evidence.raw_payload_json=None`, sin descarga ni redistribución de PDFs de `cdn.www.gob.pe` y sin inferir vigencia jurídica).
  - `/institucion/minsa/informes-publicaciones` y `/institucion/minsa/colecciones`: **DESCARTADOS / DIFERIDOS** por mezclar actos normativos con publicaciones narrativas/guías editoriales potencialmente protegidas bajo `D.L. N.° 822`.
  - Descarga masiva de PDFs (`cdn.www.gob.pe`) y paginación `?sheet=`: **DESCARTADOS** (ambigüedad de derechos de autor en PDFs / prohibición expresa en `robots.txt`).
- **Documentación y trazabilidad del conector:** [docs/architecture/connector-src04-gobpe-minsa.md](../architecture/connector-src04-gobpe-minsa.md).
