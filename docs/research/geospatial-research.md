# Investigación Geoespacial Integral — SANVIA (F1-04 / INV-03)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-04` (Tarea del roadmap: `INV-03 — Evaluación geoespacial integral`)
- **Prioridad:** P1
- **Fecha de verificación y cálculos:** 2026-12-02
- **Alcance:** Investigación empírica, normativa y técnica geoespacial para el directorio sanitario de SANVIA. **No incluye instalación de dependencias, implementación de mapas/geocodificación, cambios de modelo de datos ni aprobación definitiva de tecnologías (corresponde a F2).**
- **Documentos base inspeccionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [decision-register.md](../decisions/decision-register.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [source-inventory.md](./source-inventory.md), [legal-research.md](./legal-research.md) y [oss-evaluation.md](./oss-evaluation.md).

---

## 1. Resumen ejecutivo

Esta evaluación responde con evidencia reproducible a las siete preguntas críticas de diseño geoespacial para SANVIA, integrando el análisis empírico completo de dos snapshots de **RENIPRESS** (`30-10-2026` y `30-11-2026`), la verificación directa de fuentes territoriales oficiales peruanas, las políticas vigentes de **OpenStreetMap / Nominatim** y la evaluación de herramientas OSS (`PostGIS`, `Leaflet`, `MapLibre GL JS`, `PMTiles` y `QGIS`).

### Hallazgos decisivos
1. **Confirmación empírica independiente del orden de ejes en RENIPRESS (`VERIFICADO`):** Al contrastar cinco hospitales públicos emblemáticos desde Tumbes (`-3.57°`) hasta Tacna (`-18.02°`) y de Tumbes (`-80.42°`) a Loreto (`-73.25°`), se **demuestra empíricamente** que en el CSV real **`NORTE` = Latitud** y **`ESTE` = Longitud**, confirmando que el `Diccionario de datos RENIPRESS.pdf` invierte ambas definiciones. Además, el CRS (`EPSG:4326`) **no está declarado en el CSV ni en el PDF de SUSALUD**, aunque es empíricamente compatible con grados decimales WGS84 y coincide con `wkid: 4326` declarado en `GEOMINSA`.
2. **Problemas graves de calidad espacial en RENIPRESS más allá de los faltantes (`VERIFICADO`):** Entre las **`27,101` IPRESS `ACTIVO`** (`30-11-2026`), **`6,967` (`25.71%`) carecen de coordenadas** (con brecha urbana/privada severa: Callao `54.7%`, Tacna `59.8%`, Lima `60.6%` frente a Pasco `98.2%` y Ayacucho `97.6%`), pero además **`2,123` registros activos (`10.55%` de los georreferenciados) comparten coordenadas duplicadas exactas en `483` clústeres**: `104` clústeres cruzan múltiples `UBIGEO`, `4` cruzan departamentos (incluyendo **`37` IPRESS activas de 7 departamentos apiladas en el punto por defecto de Lima `-12.046374, -77.042793`** y **`126` en un solo punto de Piura**), y al menos **`20` establecimientos activos están ubicados a más de `500 km` de su departamento declarado** (ej. Los Olivos/Lima apuntando a Tacna a `983.0 km`). **Estar dentro del territorio peruano nunca equivale a ubicación verificada.**
3. **Fuente oficial de polígonos administrativos con licencia abierta identificada (`VERIFICADO`):** Se localizó en la Plataforma Nacional de Datos Abiertos el dataset **`limites-departamentales`** del **Instituto Geográfico Nacional (IGN)** (`6c5c52fd-047d-4ba7-9ac7-3865860118c2`), bajo licencia **`Open Data Commons Attribution License` (`ODC-By`)**, que incluye tanto `DEPARTAMENTOS_LIMITES.zip` como **`DISTRITOS_LIMITES.zip`** (última modificación `2023-08-01`). Requiere verificación futura en F2/F4 contra los `1,891` UBIGEOs actuales de RENIPRESS para detectar distritos creados después de agosto de 2023. En contraste, **GEOMINSA**, **GEOIDEP/GeoPerú ZIPs** y otros recursos del **IGN/INEI** carecen de licencia abierta verificada (`NO VERIFICADA`).
4. **Cartografía proporcional al MVP con presupuesto cero:** Los servidores comunitarios de **OpenStreetMap** (`tile.openstreetmap.org` y `nominatim.openstreetmap.org`) **prohíben uso masivo, scraping y geocodificación en lote**. Para el MVP se recomienda provisionalmente evaluar **`MapLibre GL JS` + `PMTiles` estático de Perú** (alojamiento de un único archivo estático sin servidor de tiles y sin dependencia de cuotas gratuitas cambiantes) o **`Leaflet` + tiles compatibles** con atribución `ODbL`, complementados con **enlaces externos de navegación etiquetados** y **sin geocodificación masiva automática** en la primera versión.
5. **PostGIS en el MVP:** `PostgreSQL + PostGIS` es la opción objetivo para validación punto-en-polígono y consultas por radio en producción (F4), pero **no es bloqueante para iniciar desarrollo local en Windows** (donde `SQLite` o `PostgreSQL` sin PostGIS + validación offline con Python/`QGIS` permiten avanzar con fricción cero).

---

## 2. Alcance, continuidad y metodología

- **Verificación de continuidad (`2026-12-02`):** Se comprobó el estado del repositorio local (`main` @ `d48edbf`, sin sincronizar Git ni modificar archivos existentes) y la inexistencia previa de `docs/research/geospatial-research.md`. Se reutilizaron los hallazgos documentados de [source-inventory.md](./source-inventory.md), [legal-research.md](./legal-research.md) y [oss-evaluation.md](./oss-evaluation.md) sin duplicar investigaciones previas.
- **Cálculos reproducibles:** Se ejecutaron scripts Python de solo lectura sobre los snapshots autorizados `ODC-By` `RENIPRESS_30-10-2026.csv` (`36,246` filas) y `RENIPRESS_30-11-2026.csv` (`36,388` filas) ubicados en el directorio temporal externo `scratch` (fuera del repositorio Git), aplicando denominadores explícitos y separando estrictamente `TOTAL`, `ACTIVO` e `INACTIVO`.
- **Niveles epistemológicos aplicados en este documento:**
  - *Evidencia verificada:* Cifras calculadas directamente sobre los CSV, respuestas HTTP `200`, políticas oficiales y archivos `LICENSE`/`COPYING` consultados el `2026-12-02`.
  - *Declarado por el proveedor:* Atributos indicados en fichas PNDA o documentación sin inspección directa de los archivos internos (ej. contenido de los ZIP del IGN).
  - *Inferencia técnica / Juicio profesional:* Diagnóstico de causas (ej. punto por defecto de formulario SUSALUD) y recomendaciones provisionales para F2.
  - *Incertidumbre pendiente:* Aspectos marcados `NO VERIFICADA` o sujetos a validación jurídica/F2.

---

## 3. Calidad geográfica de RENIPRESS (`INV-03`)

### 3.1 Estructura, orden de ejes y sistema de referencia (CRS)

#### Comprobación empírica independiente del orden de ejes (`Evidencia verificada`)
En `INV-01` se advirtió que el `Diccionario de datos RENIPRESS.pdf` define `LONGITUD_NORTE = Longitud` y `LONGITUD_ESTE = Latitud`. Para comprobar el significado real de las columnas `NORTE` y `ESTE` en `RENIPRESS_30-11-2026.csv` sin asumirlo, se inspeccionaron cinco establecimientos públicos de referencia distribuidos de norte a sur y de oeste a este en el Perú:

| `COD_IPRESS` | Establecimiento (`ACTIVO`) | Departamento | `UBIGEO` | `NORTE` (CSV) | `ESTE` (CSV) | Verificación geográfica |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `00017077` | Hospital Regional José Alfredo Mendoza Olavarría (JAMO) | TUMBES | `240101` | `-3.57343253` | `-80.41947365` | Extremo norte-oeste del Perú (~3.57° S, 80.42° O) |
| `00025449` | Centro Hemodador Regional de Loreto | LORETO | `160101` | `-3.7561674` | `-73.2488658` | Extremo norte-este amazónico (~3.76° S, 73.25° O) |
| `00006207` | Hospital Nacional Arzobispo Loayza | LIMA | `150101` | `-12.0498454` | `-77.0425597` | Costa central (~12.05° S, 77.04° O) |
| `00004078` | Dos de Mayo | HUANCAVELICA | `090703` | `-12.39174949` | `-74.930706` | Sierra centro-sur (~12.39° S, 74.93° O) |
| `00002864` | Hospital Hipólito Unanue de Tacna | TACNA | `230101` | `-18.01515983` | `-70.25524329` | Extremo sur (~18.02° S, 70.26° O) |

**Conclusión empírica (`VERIFICADO`):** `NORTE` recorre de `-3.57` (Tumbes) a `-18.02` (Tacna) → **es Latitud (Sur negativa)**. `ESTE` recorre de `-80.42` (Tumbes) a `-69.01` (Madre de Dios) → **es Longitud (Oeste negativa)**. La inversión en el diccionario PDF oficial queda probada con evidencia independiente.

#### Sistema de Referencia de Coordenadas (CRS)
- **Declaración documental en SUSALUD (`NO VERIFICADA`):** Ni `RENIPRESS_30-11-2026.csv`, ni `Diccionario de datos RENIPRESS.pdf`, ni el metadato DCAT XML declaran explícitamente `EPSG:4326` o `WGS84`.
- **Evidencia empírica e indirecta (`PARCIALMENTE VERIFICADO`):** Los valores se expresan en grados decimales negativos compatibles con **WGS84 (`EPSG:4326`)**, y el servicio oficial derivado `SRV_DIPOS_GeoRIS_RENIPRESSPeru/MapServer` en GEOMINSA (verificado en `F1-01`) declara explícitamente `spatialReference: {"wkid": 4326, "latestWkid": 4326}`. No obstante, para rigor técnico, el CRS de la fuente primaria SUSALUD debe documentarse como *inferido WGS84 (`EPSG:4326`), no declarado en origen*, evitando afirmar certificación documental inexistente.

#### Distinción obligatoria de cinco niveles de validez espacial
1. **Coordenada sintácticamente válida:** Ambos campos (`NORTE`, `ESTE`) son numéricos parseables y no son `(0, 0)`.
2. **Coordenada geográficamente plausible:** Cae dentro del *bounding box* envolvente del Perú (`Lat ∈ [-18.5, 0.1]`, `Lon ∈ [-81.5, -68.5]`).
3. **Coordenada compatible con el territorio declarado:** Cae dentro del polígono oficial correspondiente al `UBIGEO` (distrito/provincia/departamento) declarado en el registro.
4. **Ubicación corroborada por fuente independiente:** Contrasta con una segunda fuente autorizada (p. ej. polígono oficial + dirección normalizada, verificación en campo o registro geográfico independiente).
5. **Ubicación validada para publicación:** Superó las reglas automáticas y (cuando aplique) revisión humana bajo la política `DEC-12`, con estado de confianza explícito visible para el ciudadano.

---

### 3.2 Análisis estadístico reproducible (`RENIPRESS_30-11-2026.csv` y diff vs. `30-10-2026`)

**Reglas de cálculo:** Se utilizó `ESTADO == 'ACTIVO'` para separar establecimientos activos (`N = 27,101`) de inactivos (`N = 9,287`, que agrupa cierres temporales y bajas provisionales/definitivas). *Bounding box* Perú aplicado: `NORTE ∈ [-18.5, 0.1]` y `ESTE ∈ [-81.5, -68.5]`. Los clústeres de coordenadas duplicadas se calcularon agrupando pares exactos `(round(lat, 6), round(lon, 6))` dentro del subconjunto en bbox Perú.

| Métrica | **TOTAL (`N = 36,388`)** | **`ACTIVO` (`N = 27,101`)** | **`INACTIVO` (`N = 9,287`)** | Denominador y observación |
| :--- | :---: | :---: | :---: | :--- |
| **Coordenadas completas (ambas presentes)** | `23,196` (`63.75%`) | `20,134` (`74.29%`) | `3,062` (`32.97%`) | Sobre `N` de cada subconjunto |
| **Sin coordenadas (ambas vacías)** | `13,192` (`36.25%`) | **`6,967` (`25.71%`)** | `6,225` (`67.03%`) | Sobre `N` de cada subconjunto |
| **Coordenadas parciales (solo 1 de 2)** | `0` (`0.00%`) | `0` (`0.00%`) | `0` (`0.00%`) | Nunca aparece solo latitud o solo longitud |
| **No numéricas** | `0` | `0` | `0` | Todos los valores presentes parsean como `float` |
| **Coordenadas cero `(0, 0)`** | `2` (`0.01%`) | `1` (`0.004%`) | `1` (`0.01%`) | Valor por defecto inválido |
| **Fuera de bbox Perú (excl. `0,0`)** | `5` (`0.01%`) | `3` (`0.01%`) | `2` (`0.02%`) | Valores corruptos ~`10^-7` (ej. `00011650`: `-6e-08, -7.8e-07`) |
| **Plausibles dentro de bbox Perú** | `23,189` (`63.73%`) | **`20,130` (`74.28%`)** | `3,059` (`32.94%`) | Base de análisis de precisión y duplicados |
| **Precisión `>=5` decimales (~`<=1.1 m`)** | `22,931` (`98.89%`) | `19,888` (`98.80%`) | `3,043` (`99.48%`) | Denominador: registros en bbox Perú |
| **Precisión `3–4` decimales (~`11–110 m`)** | `244` (`1.05%`) | `229` (`1.14%`) | `15` (`0.49%`) | Precisión media/baja |
| **Precisión `<=2` decimales (`>1 km`)** | `14` (`0.06%`) | `13` (`0.06%`) | `1` (`0.03%`) | Precisión insuficiente para ubicación puntual |
| **Coordenadas duplicadas (exactas a 6 dec.)** | `643` clústeres / `2,848` reg. (`12.28%`) | **`483` clústeres / `2,123` reg. (`10.55%`)** | `106` clústeres / `396` reg. (`12.95%`) | Denominador: registros en bbox Perú de cada subconjunto |
| **Clústeres duplicados que cruzan `>1 UBIGEO`** | `128` clústeres | **`104` clústeres** | `18` clústeres | Fuerte indicador de uso de centroides o pines por defecto |
| **Clústeres duplicados que cruzan `>1 DEPARTAMENTO`** | `4` clústeres | **`4` clústeres** | `1` clúster | Error territorial inequívoco en al menos parte del clúster |

#### Cobertura geográfica de establecimientos `ACTIVO` por departamento (`N = 27,101`, ordenado por total)

| Departamento | `ACTIVO` | Con coord. en Perú | Cobertura | Sin coord. / inv. | Departamento | `ACTIVO` | Con coord. en Perú | Cobertura | Sin coord. / inv. |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| **LIMA** | `9,892` | `5,995` | **`60.6%`** | `3,897` | **LAMBAYEQUE** | `685` | `486` | `70.9%` | `199` |
| **CAJAMARCA** | `1,498` | `1,378` | `92.0%` | `120` | **APURÍMAC** | `676` | `623` | `92.2%` | `53` |
| **PIURA** | `1,493` | `1,152` | `77.2%` | `341` | **ÁNCASH** | `620` | `535` | `86.3%` | `85` |
| **AREQUIPA** | `1,297` | `858` | `66.2%` | `439` | **ICA** | `538` | `392` | `72.9%` | `146` |
| **CUSCO** | `1,202` | `871` | `72.5%` | `331` | **TACNA** | `503` | `301` | **`59.8%`** | `202` |
| **JUNÍN** | `1,122` | `899` | `80.1%` | `223` | **HUANCAVELICA** | `497` | `474` | `95.4%` | `23` |
| **CALLAO** | `886` | `485` | **`54.7%`** | `401` | **HUÁNUCO** | `483` | `468` | `96.9%` | `15` |
| **LORETO** | `848` | `750` | `88.4%` | `98` | **UCAYALI** | `330` | `311` | `94.2%` | `19` |
| **LA LIBERTAD** | `785` | `632` | `80.5%` | `153` | **PASCO** | `327` | `321` | `98.2%` | `6` |
| **SAN MARTÍN** | `779` | `721` | `92.6%` | `58` | **MADRE DE DIOS** | `256` | `232` | `90.6%` | `24` |
| **PUNO** | `737` | `662` | `89.8%` | `75` | **MOQUEGUA** | `139` | `131` | `94.2%` | `8` |
| **AYACUCHO** | `699` | `682` | `97.6%` | `17` | **TUMBES** | `118` | `110` | `93.2%` | `8` |
| **AMAZONAS** | `691` | `661` | `95.7%` | `30` | **TOTAL NACIONAL** | **`27,101`** | **`20,130`** | **`74.28%`** | **`6,971`** |

- **Cobertura provincial y distrital (`ACTIVO`):** `197` provincias/Callao tienen establecimientos activos y **`0` provincias quedan con 0% georreferenciado**. De **`1,891` distritos (`UBIGEO`)** con IPRESS activas, **`1,541` (`81.49%`)** tienen el 100% georreferenciado y solo **`6` distritos (`0.32%`)** tienen `0%` georreferenciado: `021704` (Huayllapampa, Áncash, `1`), `040602` (Andaray, Arequipa, `1`), `040604` (Chichas, Arequipa, `3`), `040605` (Iray, Arequipa, `1`), `040608` (Yanaquihua, Arequipa, `2`) y `150504` (Cerro Azul, Cañete, Lima, `3`).
- **Evolución entre snapshots (`30-10-2026` → `30-11-2026`):** De `142` IPRESS añadidas, `120` ingresaron con coordenadas y `22` sin ellas; entre las `36,246` comunes, `24` modificaron coordenadas (`9` ganaron coordenadas antes vacías, `0` perdieron coordenadas) y `0` cambiaron de `UBIGEO`.

---

### 3.3 Correspondencia territorial e inconsistencias detectadas (`Evidencia verificada`)

Aunque la relación sintáctica `UBIGEO ↔ Departamento/Provincia/Distrito` es 100% consistente (`0` conflictos en `1,891` códigos), el cruce espacial entre coordenadas y territorio declarado revela **tres patrones de error grave**:

1. **Pines por defecto o centroides urbanos asignados masivamente:**
   - `(-5.178288, -80.654888)` (Piura): **`126` IPRESS `ACTIVO`** repartidas en `5` distritos distintos (`CASTILLA`, `MORROPON`, `PIURA`, `SECHURA`, `VEINTISEIS DE OCTUBRE`).
   - `(-13.53195, -71.967463)` (Cusco): **`69` IPRESS `ACTIVO`** repartidas en `9` distritos (incluyendo `MACHUPICCHU` y `SANTA ANA`).
   - **`(-12.046374, -77.042793)` (centro de Lima):** **`37` IPRESS `ACTIVO`** pertenecientes a **`7` departamentos diferentes** (`Áncash`, `Cajamarca`, `Cusco`, `Ica`, `Junín`, `Lima`, `Loreto`) y `23` distritos (ej. `00011828` en San Sebastián/Cusco, `00008170` en Huancayo/Junín y `00038472` en Belén/Loreto).
   - `(-13.163874, -74.223564)` (Ayacucho): **`34` IPRESS `ACTIVO`** en `6` distritos; `(-7.161746, -78.512786)` (Cajamarca): `40` IPRESS `ACTIVO`.
2. **Inconsistencias interdepartamentales extremas (`>500 km` de la mediana departamental):** Se detectaron **`20` establecimientos `ACTIVO`** cuya coordenada apunta a otro departamento a más de `500 km` de distancia — por ejemplo:
   - `00038723` (`LIMA / LOS OLIVOS`) → `(-18.02662, -70.24798)` (**Tacna, `983.0 km`**).
   - `00038472` (`LORETO / BELEN`) → `(-12.04637, -77.04279)` (**Lima, `969.4 km`**).
   - `00028678` (`PIURA / PARIÑAS`) y `00028952` (`MADRE DE DIOS / TAMBOPATA`) y `00037824` (`PUNO / JULIACA`) → **Lima (`849–861 km`)**.
   - `00027179` (`LIMA / MIRAFLORES`) → `(-16.40242, -71.51511)` (**Arequipa, `763.9 km`**).
3. **Regla de gobernanza:** **Nunca corregir automáticamente los datos de origen.** Los registros anómalos deben conservar sus valores crudos, ser marcados por reglas deterministas (bounding box + punto-en-polígono por `UBIGEO` + detección de clústeres `>N` IPRESS o multi-UBIGEO) y pasar a cola de revisión sin mostrarse como pines confirmados en el mapa ciudadano.

---

### 3.4 Clasificación reproducible de confianza geográfica

| Estado de confianza | Criterio objetivo reproducible | Comportamiento recomendado en UI ciudadana |
| :--- | :--- | :--- |
| **`SIN_COORDENADAS`** | `NORTE` o `ESTE` vacío/nulo. | Mostrar en listado por `UBIGEO` y dirección; **no dibujar pin puntual**. |
| **`COORDENADA_INVALIDA`** | Valor no numérico, `(0, 0)` o precisión `<=2` decimales (`>1 km`). | Tratar como no mapeable; registrar en cola de calidad. |
| **`FUERA_DE_PERU`** | Coordenada numérica fuera del *bounding box* envolvente del Perú (`Lat ∉ [-18.5, 0.1]` o `Lon ∉ [-81.5, -68.5]`). | Excluir del mapa; alertar en auditoría. |
| **`INCONSISTENCIA_TERRITORIAL`** | Dentro de Perú, pero fuera del polígono oficial de su `UBIGEO` declarado (con tolerancia fronteriza p. ej. `500 m`) o en clúster interdepartamental. | **No dibujar como pin validado**; mostrar dirección/distrito con aviso de ubicación en revisión. |
| **`COORDENADA_DUPLICADA`** | Comparte par exacto `(lat, lon)` (6 dec.) con otra IPRESS distinta en **distinta dirección o distinto `UBIGEO`**, o integra un clúster `>=5` IPRESS (sospecha de centroide). *(Nota: dos consultorios en el mismo edificio/dirección deben distinguirse por dirección).* | Mostrar con etiqueta explícita de *"ubicación aproximada / compartida (en revisión)"* o excluir de pin exacto si cruza UBIGEO. |
| **`PENDIENTE_DE_CORROBORACION`** | Sintácticamente válida (`>=4` dec.), única (o misma dirección exacta), y cae dentro del polígono oficial de su `UBIGEO`, pero **solo proviene de RENIPRESS sin verificación independiente**. | Mostrar en mapa con aviso claro de procedencia (*"Ubicación referencial según RENIPRESS [fecha]"*). |
| **`VALIDADA_CON_FUENTE_INDEPENDIENTE`** | Cumple el nivel anterior **y** fue corroborada mediante una fuente independiente autorizada o validación humana registrada (especialmente centros públicos prioritarios del piloto de rabia). | Mostrar en mapa como *"Ubicación verificada"* con fecha y fuente de corroboración. |

---

## 4. Fuentes oficiales peruanas de información geográfica

*Consultas directas ejecutadas el **2026-12-02** (sin descargar ni redistribuir archivos con licencia no verificada).*

| Campo | **IGN — Límites en PNDA** *(Hallazgo clave)* | **INEI — UBIGEO y Cartografía Censal** | **IDEP / GeoIDEP / GeoPerú** | **GEOMINSA / GeoRIS** | **IGN / PCM-SDOT (Portales propios)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Institución** | Instituto Geográfico Nacional (IGN) | Instituto Nacional de Estadística e Informática (INEI) | PCM / IGN (Secretaría de Gobierno Digital / IDEP) | MINSA (DGAIN / DIPOS) | IGN y PCM (SDOT) |
| **2. Recurso** | `limites-departamentales` (`DEPARTAMENTOS_LIMITES.zip` y `DISTRITOS_LIMITES.zip`) | Estándar de códigos `UBIGEO` (6 dígitos) y límites censales referenciales | Catálogo CSW (`catalogo.geoidep.gob.pe`) y descargas ZIP (`descargas.geoperu.gob.pe`) | `SRV_DIPOS_GeoRIS_RENIPRESSPeru`, `RISNacional`, `WMS_PUBLIC` (16 servicios) | Cartografía base nacional / demarcación territorial (`cuadros-de-empalme-1-100-00` en PNDA) |
| **3. URL oficial** | [datosabiertos.gob.pe/dataset/limites-departamentales](https://www.datosabiertos.gob.pe/dataset/limites-departamentales) | [gob.pe/inei](https://www.gob.pe/inei) | [geoidep.gob.pe](https://www.geoidep.gob.pe/) / [idep.gob.pe](https://www.idep.gob.pe/) / [visor.geoperu.gob.pe](https://visor.geoperu.gob.pe/) | `https://geominsa.minsa.gob.pe/geominsaserver/rest/services` | [gob.pe/ign](https://www.gob.pe/ign) / [cuadros-de-empalme-1-100-00](https://www.datosabiertos.gob.pe/dataset/cuadros-de-empalme-1-100-00) |
| **4. Formato** | ZIP (presumiblemente Shapefile — contenido interno no descargado en F1-04) | Tablas/PDF/web; sin shapefile nacional unificado hallado en PNDA | CSW 2.0.2 XML, WMS/WFS de nodos, ZIP en GeoPerú | ArcGIS REST JSON (`Map,Query,Data`) y WMS 1.3.0 (WFS devolvió `400`) | ZIP / Web / Servicios institucionales |
| **5. Cobertura** | Nacional (departamentos y distritos) | Nacional (`1,891` distritos comprobados en RENIPRESS) | Nacional (multisectorial) | Nacional (establecimientos, RIS, `293` CSMC) | Nacional |
| **6. Escala / resolución** | `NO VERIFICADA` (requiere inspeccionar metadato interno en F2) | Referencial censal (no define límites legales vinculantes) | Variable por nodo | Puntual + áreas sanitarias RIS | Oficial (`1:100,000` en empalmes; escala de límites oficial según ley) |
| **7. Sistema de coordenadas** | `NO VERIFICADA` (a inspeccionar en `.prj` del ZIP tras autorización) | `NO VERIFICADA` | Variable por servicio | **`EPSG:4326`** verificado en JSON/WMS | `NO VERIFICADA` |
| **8. Fecha pub. / act.** | Lanzamiento `2022-03-10` / Mod. **`2023-08-01`** | Continua (creación de distritos por ley) | Variable (ZIPs salud `jul–oct 2025` vistos en `F1-01`) | Activo (`2026`), fecha de sincronización `NO VERIFICADA` | `cuadros-de-empalme`: mod. `2024-07-12` |
| **9. Frecuencia** | No declarada (sin cambios desde `2023-08-01`) | Por ley de creación distrital / censos | Variable | No declarada | No declarada |
| **10. Licencia explícita** | **`ODC-By 1.0`** *(verificada en ficha PNDA `6c5c52fd-...`)* | **`NO VERIFICADA`** | **`NO VERIFICADA`** (`D.S. 069-2011-PCM` no fija licencia abierta única) | **`NO VERIFICADA`** | **`License Not Specified`** (en `cuadros-de-empalme`) / `NO VERIFICADA` |
| **11. Atribución** | **Obligatoria** (IGN / PNDA + `ODC-By`) | Obligatoria si se autoriza | Según entidad productora | Según MINSA si se autoriza | Según IGN/PCM |
| **12. Restr. extracción** | Descarga directa pública | Sin API abierta verificada | CSW público; URL legada `mapas.geoidep.gob.pe` dio *timeout* | Sin términos explícitos de descarga masiva REST | Variable |
| **13. Almacenamiento** | **Permitido (`ODC-By`)** | `NO VERIFICADA` | `NO VERIFICADA` | **`NO VERIFICADA`** (no almacenar aún) | `NO VERIFICADA` |
| **14. Transformación** | **Permitida (`ODC-By`)** | `NO VERIFICADA` | `NO VERIFICADA` | `NO VERIFICADA` | `NO VERIFICADA` |
| **15. Redistribución** | **Permitida (`ODC-By`, con atribución)** | `NO VERIFICADA` | `NO VERIFICADA` | **`NO VERIFICADA`** (prohibido asumir permiso) | `NO VERIFICADA` |
| **16. Calidad / límites** | **Rezago desde `2023-08-01`:** puede omitir distritos creados en `2024–2026` y no lista `PROVINCIAS_LIMITES.zip` aparte (derivables disolviendo distritos) | Límites censales son referenciales, no demarcación legal definitiva | Heterogeneidad y enlaces caídos | Gran valor complementario (RIS/CSMC), pero frescura vs. RENIPRESS `NO VERIFICADA` | Diferenciar límites referenciales vs. saneados por PCM-SDOT |
| **17. Uso en SANVIA** | **Candidato P1 para validación punto-en-polígono por UBIGEO en F2/F4** (previa inspección de cobertura 2026 y `.prj`) | Referencia de catálogo UBIGEO; consultar publicación abierta actualizada | Solo descubrimiento de metadatos vía CSW hasta verificar licencias | **No ingestar en F3** hasta consulta/autorización formal a MINSA (DGAIN/OGTI) | Solicitar confirmación oficial si se requieren límites saneados posteriores a `2023` |
| **18. Evidencia y fecha** | Ficha PNDA consultada HTTP `200` el `2026-12-02` | `gob.pe/inei` y búsqueda PNDA `2026-12-02` | `geoidep.gob.pe`, `idep.gob.pe`, `visor.geoperu.gob.pe` (`2026-12-02`) y CSW (`2026-12-01`) | `geominsa.minsa.gob.pe` (`2026-12-01`) y análisis `F1-02` | `gob.pe/ign` y ficha PNDA `2026-12-02` |

---

## 5. OpenStreetMap y alternativas cartográficas

Respetando [docs/research/legal-research.md](./legal-research.md), deben mantenerse estrictamente separadas nueve piezas: (1) **datos geográficos OSM**, (2) **licencia `ODbL 1.0`**, (3) **atribución** (`© OpenStreetMap contributors`), (4) **bases derivadas vs. obras producidas** (*Share-Alike* si se mezcla OSM con RENIPRESS en una base derivada, frente a *Collective Database* / *Produced Work* si se mantienen separados), (5) **servidores comunitarios de tiles**, (6) **proveedores comerciales/freemium de tiles**, (7) **geocodificación**, (8) **Nominatim público** y (9) **servicios de enrutamiento** (no usar servidores comunitarios de OSRM/OSM para producción; derivar enrutamiento a enlaces externos).

### 5.1 Política oficial de Tiles de OpenStreetMap (`VERIFICADO` al `2026-12-02`)
Consultada directamente en [operations.osmfoundation.org/policies/tiles/](https://operations.osmfoundation.org/policies/tiles/):
- **Uso en apps públicas:** Los servidores `tile.openstreetmap.org` son infraestructura donada para los mapeadores de OSM; **prohíben el uso intensivo (*heavy use*), la descarga masiva (*bulk downloading* / scraping) y el precargado offline**.
- **Identificación y atribución:** Exigen `User-Agent` o `Referer` identificable (prohibido falsificar encabezados o usar defaults genéricos de librerías) y atribución clara de `© OpenStreetMap contributors`.
- **Caché:** Exigen respetar estrictamente las cabeceras HTTP de caché (no re-descargar ni hacer *scraping* de tiles).
- **Conclusión para SANVIA:** **No diseñar el directorio público de SANVIA dependiendo de `tile.openstreetmap.org` como infraestructura de producción.**

### 5.2 Política oficial de Nominatim público y geocodificación (`VERIFICADO` al `2026-12-02`)
Consultada directamente en [operations.osmfoundation.org/policies/nominatim/](https://operations.osmfoundation.org/policies/nominatim/):
- **Límite estricto:** Máximo absoluto de **`1` solicitud por segundo (`1 req/s`)**, prohibición de uso intensivo, prohibición de **geocodificación masiva (*Bulk Geocoding*)** y prohibición de scraping o autocompletado en cada pulsación de tecla.
- **Identificación y caché:** Exige `User-Agent` o `Referer` válido que identifique la aplicación y **cachear resultados** (pero nunca como excusa para geocodificar en lote `6,967` establecimientos de RENIPRESS).
- **Alternativas autohospedadas OSS evaluadas:**
  - `Nominatim` (self-hosted, `GPL-2.0`) — requiere PostgreSQL + ~10–30 GB disco y 4–8+ GB RAM solo para Perú/Sudamérica (alto coste operativo para MVP en Windows).
  - `Photon` (`komoot/photon`, **`Apache-2.0`** verificado) — sobre OpenSearch/Elasticsearch JVM (2–4+ GB RAM).
  - `Pelias` (`pelias/pelias`, **`MIT`** verificado) — arquitectura multimicroservicio sobre Elasticsearch (excesivo para MVP).
- **Conclusión para SANVIA:** **Prohibido geocodificar el `25.71%` faltante de RENIPRESS contra Nominatim público.** Cualquier geocodificación basada en OSM deberá ejecutarse **offline** en una instancia local/temporal controlada o evaluarse solo en etapas posteriores (Sección 7).

### 5.3 Comparativa de alternativas cartográficas (presupuesto inicial cero)

| Alternativa | Licencia | Coste real | Infraestructura | Complejidad | Rendimiento | Dep. de terceros | Windows | Adecuación MVP | Redistribución |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **MapLibre GL JS + `PMTiles` estático de Perú** | `BSD-3-Clause` + `BSD-3-Clause` + datos `ODbL` | **\$0** *(archivo estático en CDN/hosting estático)* | Solo hosting HTTP con soporte *Range requests* (sin servidor de tiles) | Media | Muy alto (vectorial) | **Mínima** (autogestionado; extracto periódico OSM) | Alta | **Muy alta** *(candidato estratégico)* | Atribución `ODbL` (mapa = *Produced Work*) |
| **Leaflet + `protomaps-leaflet` (`PMTiles`)** | `BSD-2-Clause` + `BSD-3-Clause` + `ODbL` | **\$0** | Igual que arriba (archivo estático) | Baja-Media | Alto (sin WebGL obligatorio) | **Mínima** | Muy alta | **Alta** | Atribución `ODbL` |
| **Leaflet / MapLibre + OpenFreeMap** *(referencia comparativa)* | MIT (stack) + `ODbL` (datos) | **\$0** *(actualmente gratuito sin API key; **no garantizado indefinidamente**)* | Nula (externo) | Muy baja | Alto | **Alta** (servicio comunitario externo) | Muy alta | Alta solo si hay *fallback* a `PMTiles` | Atribución `ODbL` |
| **Leaflet + proveedor comercial con tier gratuito** *(MapTiler/Stadia/CARTO — solo referencia)* | Propietario (servicio) + `ODbL` | \$0 bajo cuotas mensuales estrictas; **pago si supera cuota** | Nula (requiere API key) | Baja | Muy alto | **Muy alta** (riesgo de cambio de precios/bloqueo) | Muy alta | Baja como dependencia única | Sujeto a ToS del proveedor |
| **Servidor de tiles propio clásico (TileServer GL / Martin / osm2pgsql)** | OSS (`MIT`/`BSD`/`GPL`) + `ODbL` | Coste de VPS/RAM constante | Servidor dedicado siempre encendido | **Alta** | Alto | Baja | Baja | **Baja** (desproporcionado para MVP) | Atribución `ODbL` |
| **Mapa básico / fichas territoriales + enlaces externos** (ej. abrir en OSM / Google Maps) | Sin tiles propios | **\$0** | Nula | **Mínima** | Inmediato | Nula para visualización | Total | **Muy alta como fallback / fase 0 del directorio** | Sin redistribución cartográfica |

---

## 6. Evaluación OSS: PostGIS, Leaflet, MapLibre GL JS y QGIS

*Evaluación sin instalación ni integración (complementa [oss-evaluation.md](./oss-evaluation.md)).*

### 6.1 PostGIS
- **Licencia:** `GPL-2.0` (`GPL-2.0-or-later`, verificada en `postgis/postgis`). Al operar dentro del servidor PostgreSQL consultado vía SQL, no obliga a licenciar el código web de SANVIA bajo GPL.
- **Capacidades necesarias para SANVIA:** `ST_Contains` / `ST_DWithin` (validación punto-en-polígono contra `DISTRITOS_LIMITES.zip` del IGN y búsqueda de establecimientos cercanos por radio), índices espaciales GiST y manejo nativo de `EPSG:4326` / `geography`.
- **Operación en Windows y necesidad en el MVP:** En Linux es estándar (`apt`/contenedor); en Windows requiere instalador Stack Builder de PostgreSQL o WSL2/Podman. **No es imprescindible para el día 1 de desarrollo local** (pueden usarse `SQLite` o `PostgreSQL` sin PostGIS + fórmula Haversine y validación offline en Python para pruebas), pero **sí es altamente recomendable para el despliegue productivo de F4** (consultas por radio y validación territorial automatizada).

### 6.2 Leaflet (`1.9.4`, `2023-05-18`)
- **Licencia y madurez:** `BSD-2-Clause` (verificada). Ultra maduro, liviano (`~42 KB`), **no requiere WebGL** (ventaja crítica para teléfonos antiguos o conexiones rurales en el Perú), integración madura con `Vue 3 + TypeScript`.
- **Limitaciones:** Para miles de marcadores simultáneos exige clustering (`leaflet.markercluster`) o carga por *bounding box*/UBIGEO; depende de un proveedor de tiles raster (o plugin `protomaps-leaflet` para `PMTiles`); cadencia de lanzamientos muy baja (`1.9.4` desde mayo 2023).

### 6.3 MapLibre GL JS (`6.20.0`, `2026-11-27`)
- **Licencia y madurez:** `BSD-3-Clause` (verificada). Muy activo y mantenido, excelente soporte nativo para **tiles vectoriales y `PMTiles`** (archivo único de Perú sin servidor de tiles), renderizado fluido de `20,000+` puntos vía WebGL y buena integración con `Vue 3 + TypeScript`.
- **Limitaciones:** Exige soporte WebGL en el navegador (menor tolerancia en dispositivos muy antiguos que Leaflet) y mayor complejidad inicial de estilos vectoriales.

### 6.4 QGIS (`COPYING`: `GPL-2.0`, herramienta de escritorio)
- **Distinción obligatoria:** **QGIS NO es un componente de ejecución del producto SANVIA**, sino una **herramienta offline de escritorio para análisis, auditoría y control de calidad (QA)**.
- **Utilidad concreta para SANVIA:** Inspeccionar visualmente los `20` establecimientos `>500 km`, los `483` clústeres duplicados, la integridad de `DISTRITOS_LIMITES.zip` del IGN frente a los `1,891` UBIGEOs de RENIPRESS y auditar muestras del piloto de rabia humana antes de publicar, **sin introducir un servidor SIG (GeoServer/QGIS Server) en producción**.

---

## 7. Estrategia de geocodificación por etapas

### Comparativa de estrategias para los `6,967` activos sin coordenadas (`25.71%`) y `2,123` duplicados

| Estrategia | Fuente | Licencia | Precisión esperada | Coste | Escalabilidad | Falsos positivos | Reproducibilidad | Revisión humana |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Mantener sin ubicación cartográfica** | RENIPRESS (`UBIGEO` + dirección) | `ODC-By` | Exacta a nivel distrito/dirección textual (sin pin) | **\$0** | Total | **Cero** | Total | Nula |
| **2. Coordenadas de fuente oficial independiente** | GEOMINSA (`SRC-05`) / GeoPerú (`SRC-07`) | **`NO VERIFICADA`** | Alta (si fuente está actualizada) | \$0 | Alta | Baja-Media | Alta | Baja (requiere permiso legal previo) |
| **3. Nomenclátor territorial autorizado (centroide distrital)** | IGN `DISTRITOS_LIMITES.zip` | **`ODC-By`** | **Aproximada (solo nivel distrito, km)** | **\$0** | Total | **Alto si se confunde con dirección real** | Total | Baja (**prohibido presentarlo como pin del establecimiento**) |
| **4. Geocodificación por dirección (OSM/offline)** | Nominatim/Photon autohospedado sobre OSM Perú | `ODbL` *(cuidado Share-Alike)* | Media en urbano, **baja en rural** (direcciones peruanas sin numeración: *"Carretera Km 80"*, *"Mz B Lt 4"*) | Bajo (compute local) | Media | **Alto** | Media | **Alta** (obligatoria en centros críticos) |
| **5. Revisión manual asistida** | Verificación humana con mapa + fuentes oficiales | Propia / trazable | **Muy alta** | Tiempo humano | Baja (priorizada) | **Muy bajo** | Alta (con bitácora) | **100% humana** |
| **6. Enlace externo de navegación sin validar** | Enlace a búsqueda de dirección/nombre en OSM o app externa | N/A | Dependiente de app externa | **\$0** | Total | Medio (delegado con aviso) | Alta | Nula |

### Estrategia escalonada recomendada (cero falsos pines)
- **Etapa 1 (MVP — Directorio inicial y piloto de rabia):**
  1. Usar exclusivamente las coordenadas de **RENIPRESS (`SRC-01`)** que superen validación automática (`PENDIENTE_DE_CORROBORACION`), mostrando **aviso de origen**.
  2. Los registros `SIN_COORDENADAS`, `COORDENADA_INVALIDA`, `FUERA_DE_PERU` e `INCONSISTENCIA_TERRITORIAL` se **mantienen sin pin puntual** en el mapa (aparecen siempre en el listado por `UBIGEO` y dirección, con botón opcional de *"Buscar dirección en mapa externo"* debidamente advertido).
  3. **Revisión manual asistida prioritaria (Etapa 1B):** Enfocarse exclusivamente en los **establecimientos públicos prioritarios** que carecen de coordenadas (`136` GORE + `32` MINSA + `25` EsSalud = **solo `193` IPRESS públicas activas** en todo el Perú, más los centros de atención antirrábica del piloto) para elevarlos a `VALIDADA_CON_FUENTE_INDEPENDIENTE`.
- **Etapa 2 (Validación territorial automatizada):** Cruzar RENIPRESS con `DISTRITOS_LIMITES.zip` del IGN (`ODC-By`) tras validar su cobertura de los `1,891` UBIGEOs. Si alguna vista agregada usa centroides distritales (ej. mapa coroplético o zoom inicial del distrito), **etiquetarlos explícitamente como referencia territorial distrital y nunca como ubicación del establecimiento**.
- **Etapa 3 (Post-MVP):** Solo si se requiere cubrir las `6,673` IPRESS privadas sin coordenadas, evaluar autorización escrita de `GEOMINSA` o geocodificación offline controlada bajo revisión legal de `ODbL`.

---

## 8. Modelo conceptual de trazabilidad geográfica (insumo para F2)

*Propuesta conceptual para `DEC-10` y `DEC-13` (sin migraciones ni esquema SQL definitivo):*

Toda ubicación geográfica gestionada por SANVIA debería conservar los `17` metadatos mínimos siguientes:
1. **`cod_ipress`:** Identificador único RENIPRESS (8 dígitos).
2. **`source_id` / fuente original:** Ej. `SRC-01` (SUSALUD / RENIPRESS PNDA).
3. **`source_resource_url`:** URL exacta del CSV o recurso origen.
4. **`captured_at`:** Fecha y hora UTC de descarga/captura.
5. **`source_published_at`:** Fecha de publicación declarada en el origen (ej. `2026-11-30`).
6. **`dataset_version`:** Identificador del corte (ej. `RENIPRESS_30-11-2026`).
7. **`source_file_sha256`:** Hash criptográfico SHA-256 del archivo CSV origen.
8. **`acquisition_method`:** Método (`official_csv_ingest`, `manual_verification`, `official_layer_crosswalk`, etc.).
9. **`crs_code`:** Sistema de referencia (`EPSG:4326` con nota `inferred_from_source` o `declared`).
10. **`raw_norte` / `raw_este`:** Valores textuales originales tal como vinieron en la fuente (sin sobrescribir).
11. **`normalized_lat` / `normalized_lon`:** Coordenadas normalizadas en WGS84 tras aplicar mapeo `NORTE→lat`, `ESTE→lon` (o `null` si inválidas).
12. **`transformation_applied`:** Registro explícito de la regla aplicada (ej. `swap_corrected_per_inv03_empirical_mapping`).
13. **`corroboration_source`:** Fuente independiente usada para validar (polígono IGN `UBIGEO`, verificación manual, etc., o `null`).
14. **`validated_at`:** Fecha de última validación automática o humana.
15. **`validated_by`:** Proceso automatizado (versión de regla) o rol/proceso de revisión humana.
16. **`geo_confidence_status`:** Uno de los `7` estados reproducibles definidos en la Sección 3.4.
17. **`change_history`:** Registro inmutable de cambios entre cortes mensuales (coordenadas previas, fecha de detección y motivo).

---

## 9. Privacidad y seguridad geoespacial

Conforme a la **Ley N.° 29733** y su nuevo Reglamento **D.S. N.° 016-2024-JUS** ([legal-research.md](./legal-research.md)):
1. **No almacenar geolocalización precisa del ciudadano en servidor:** En el contexto sanitario (p. ej. una persona buscando atención por mordedura o salud mental), la ubicación exacta del usuario puede revelar información sensible. El MVP debe priorizar **selección manual por departamento/provincia/distrito (`UBIGEO`)** y, si el usuario activa GPS del navegador, **ejecutar el cálculo de cercanía del lado del cliente o enviar únicamente coordenadas redondeadas/efímeras sin registrar en logs ni bases de datos**.
2. **Riesgo de terceros recibiendo ubicación del ciudadano:** Si la aplicación consume tiles o geocodificación desde proveedores externos (Google, MapTiler, OpenFreeMap, Nominatim), las peticiones HTTP del navegador revelan la **IP del ciudadano y el área exacta que consulta** al proveedor tercero. Alojar un archivo **`PMTiles` estático de Perú en infraestructura controlada por SANVIA** (sin cookies ni rastreadores) minimiza drásticamente esta fuga de metadatos hacia terceros.
3. **Protección de credenciales y abuso de endpoints:** Evitar proveedores que exijan API keys expuestas en el frontend; aplicar *rate limiting* y paginación en los endpoints propios de SANVIA para prevenir extracción abusiva o denegación de servicio.
4. **Cero seguimiento de usuarios:** Prohibido registrar historial de búsquedas geográficas asociadas a cookies, sesiones persistentes o perfiles.

---

## 10. Matrices comparativas (escala 1–5)

*Escala: `5` = Óptimo para SANVIA (MVP presupuesto cero), `4` = Bueno, `3` = Aceptable con reservas, `2` = Limitado, `1` = Inadecuado. Las puntuaciones reflejan evidencia verificada + juicio técnico, no una decisión automática.*

### Matriz A — Alternativas cartográficas

| Alternativa | Lic./Legal | Coste \$0 | Complejidad | Rendimiento | Independencia | Privacidad | Windows | MVP | Prom. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **MapLibre GL JS + `PMTiles` estático Perú** | 5 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | **4.9** |
| **Leaflet + `protomaps-leaflet` (`PMTiles`)** | 5 | 5 | 4 | 4 | 5 | 5 | 5 | 5 | **4.8** |
| **Mapa básico / listado UBIGEO + enlaces externos** | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 4 | **4.8** |
| **Leaflet + tiles de proveedor externo (ej. OpenFreeMap / tier gratis)** | 4 | 4* | 5 | 4 | 2 | 2 | 5 | 4 | **3.8** |
| **Cartografía autohospedada clásica (servidor tiles + BD OSM)** | 5 | 2 | 1 | 5 | 5 | 5 | 2 | 1 | **3.3** |

*\*Riesgo de cambios de cuota o gratuidad en proveedores externos.*

### Matriz B — Almacenamiento y consulta espacial

| Alternativa | Capacidad espacial | Complejidad | Windows | Coste \$0 | Adecuación MVP | Escala F4+ | Prom. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PostgreSQL + PostGIS** | 5 | 4 | 3 | 5 | 4 | 5 | **4.3** |
| **PostgreSQL sin PostGIS** *(Haversine + filtros UBIGEO)* | 3 | 5 | 4 | 5 | 5 | 3 | **4.2** |
| **SQLite** *(desarrollo local / pruebas)* | 2 | 5 | 5 | 5 | 4 | 2 | **3.8** |
| **Procesamiento geográfico offline (Python + QGIS)** *(complemento QA)* | 5 | 4 | 5 | 5 | 5 | 4 | **4.7** |

**Compromisos clave:** `MapLibre + PMTiles` ofrece la mejor independencia, coste cero y privacidad (cero fugas a terceros), a cambio de exigir WebGL y generar/actualizar periódicamente el extracto `.pmtiles` de Perú; `Leaflet + protomaps-leaflet` elimina la exigencia WebGL manteniendo la arquitectura estática `PMTiles`. En BD, `PostgreSQL + PostGIS` es superior para F4, pero combinar `PostgreSQL` (o `SQLite` en dev) + validación offline con Python/`QGIS` permite arrancar el MVP sin bloquear el entorno Windows.

---

## 11. Recomendación técnica provisional para SANVIA (insumo para F2)

*Ninguna tecnología queda aprobada en este bloque; todas requieren ADR formal en F2.*

1. **Qué utilizar para el primer directorio:** `RENIPRESS` (`SRC-01`, `ODC-By`) filtrado a `ESTADO = 'ACTIVO'` (`27,101` registros) con mapeo `NORTE → Latitud`, `ESTE → Longitud` y trazabilidad de los `17` metadatos; listado territorial completo por `UBIGEO` (`1,891` distritos) + mapa interactivo solo para pines que superen validación básica.
2. **Cómo representar registros sin coordenadas (y anómalos):** Mantenerlos visibles en búsqueda y filtros por Departamento/Provincia/Distrito con dirección oficial y etiqueta `SIN_COORDENADAS` (o `INCONSISTENCIA_TERRITORIAL`), **sin pin puntual en el mapa** y con opción de enlace externo advertido; nunca fingir ubicación exacta ni usar centroides distritales como coordenadas del establecimiento.
3. **Cómo validar coordenadas existentes:** Pipeline determinista en 4 pasos: (a) parseo y descarte de `(0,0)` / baja precisión, (b) filtro *bounding box* Perú, (c) cruce punto-en-polígono contra `DISTRITOS_LIMITES.zip` del IGN (`ODC-By`), y (d) detección automática de clústeres duplicados multi-UBIGEO/interdepartamentales (`483` clústeres hallados) + auditoría visual offline en **QGIS** para los `193` establecimientos públicos sin coordenadas y centros del piloto de rabia.
4. **Qué fuente territorial investigar/solicitar formalmente:** Inspeccionar primero en F2 los archivos `DEPARTAMENTOS_LIMITES.zip` y `DISTRITOS_LIMITES.zip` del **IGN en PNDA (`ODC-By`, `2023-08-01`)** para medir cuántos de los `1,891` UBIGEOs actuales cubre; en paralelo, consultar formalmente al **MINSA (DGAIN/OGTI)** sobre licencia de reutilización de **GEOMINSA/GeoRIS** (`SRC-05`) y al **INEI/IGN** por límites actualizados `2024–2026`.
5. **Qué estrategia cartográfica evita depender de servicios públicos no diseñados para producción:** Evaluar en F2 **`PMTiles` estático de Perú** (servido desde el propio hosting estático con `MapLibre GL JS` o `Leaflet + protomaps-leaflet`), evitando `tile.openstreetmap.org`, `Nominatim` público y cuotas comerciales variables.
6. **¿Es necesario PostGIS desde el primer despliegue?:** **No es estrictamente obligatorio para el primer prototipo/desarrollo local en Windows** (basta `PostgreSQL`/`SQLite` + cálculo Haversine + validación punto-en-polígono offline en ingesta), pero **sí se recomienda adoptarlo como objetivo en F2/F4** al desplegar en Linux para consultas espaciales nativas y auditoría integrada.
7. **Qué herramientas reservar para F2:** Instalación de `PostGIS`, selección final `MapLibre GL JS` vs. `Leaflet`, generación/prueba del archivo `PMTiles` de Perú e inspección técnica de `DISTRITOS_LIMITES.zip`.
8. **Qué decisiones deben convertirse en ADR en F2:** `DEC-03` (PostgreSQL + PostGIS), `DEC-07` (estrategia de georreferenciación y estados de confianza), `DEC-08` (MapLibre/Leaflet + PMTiles), `DEC-10` (modelo de trazabilidad geográfica de 17 campos), `DEC-12` (reglas de publicación de pines y revisión humana) y `DEC-13` (conservación de snapshots y hashes).
9. **Qué incertidumbres impiden decidir definitivamente hoy:** (a) Cobertura exacta de `DISTRITOS_LIMITES.zip` (`2023-08-01`) frente a los `1,891` UBIGEOs de `2026` y su `.prj` interno; (b) respuesta legal sobre reutilización de `GEOMINSA/GeoRIS`; (c) confirmación legal sobre la interacción `ODbL` + `ODC-By` si en etapas futuras se geocodifican direcciones con OSM.

---

## 12. Referencias oficiales y fecha de consulta (`2026-12-02`)

1. **IGN — Límites Departamentales y Distritales (PNDA, `ODC-By`):** https://www.datosabiertos.gob.pe/dataset/limites-departamentales (consultado `2026-12-02`, HTTP `200`).
2. **IGN — Cuadros de Empalme 1:100,000 (PNDA, `License Not Specified`):** https://www.datosabiertos.gob.pe/dataset/cuadros-de-empalme-1-100-00 (consultado `2026-12-02`, HTTP `200`).
3. **INEI (Gob.pe):** https://www.gob.pe/inei (consultado `2026-12-02`, HTTP `200`).
4. **IGN (Gob.pe):** https://www.gob.pe/ign (consultado `2026-12-02`, HTTP `200`).
5. **IDEP / GEOIDEP / GeoPerú:** https://www.idep.gob.pe/ | https://www.geoidep.gob.pe/ | https://visor.geoperu.gob.pe/ (consultados `2026-12-02`, HTTP `200`).
6. **OSM Tile Usage Policy (OSMF):** https://operations.osmfoundation.org/policies/tiles/ (consultado `2026-12-02`, HTTP `200`).
7. **OSM Nominatim Usage Policy (OSMF):** https://operations.osmfoundation.org/policies/nominatim/ (consultado `2026-12-02`, HTTP `200`).
8. **PMTiles (`BSD-3-Clause`) y `protomaps-leaflet` (`BSD-3-Clause`):** https://raw.githubusercontent.com/protomaps/PMTiles/main/LICENSE y `protomaps/protomaps-leaflet` (consultados `2026-12-02`, HTTP `200`).
9. **QGIS (`GPL-2.0`):** https://raw.githubusercontent.com/qgis/QGIS/master/COPYING y https://qgis.org/ (consultados `2026-12-02`, HTTP `200`).
10. **Photon (`Apache-2.0`) y Pelias (`MIT`):** https://raw.githubusercontent.com/komoot/photon/master/LICENSE y https://raw.githubusercontent.com/pelias/pelias/master/LICENSE (consultados `2026-12-02`, HTTP `200`).
11. **OpenFreeMap (referencia comparativa):** https://openfreemap.org/ (consultado `2026-12-02`, HTTP `200`).
12. **Documentos internos base:** [docs/research/source-inventory.md](./source-inventory.md), [docs/research/legal-research.md](./legal-research.md), [docs/research/oss-evaluation.md](./oss-evaluation.md), [docs/research/source-samples/renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json).
