# Investigación Legal Peruana y Gobernanza de Información — SANVIA (F1-02 / INV-04)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-02` (Tarea del roadmap: `INV-04 — Cumplimiento legal`)
- **Prioridad:** P0
- **Fecha de verificación primaria:** 2026-12-02
- **Alcance documental:** Investigación técnica-documental del marco jurídico peruano aplicable a SANVIA. **Este documento no constituye asesoría ni opinión jurídica definitiva**; identifica obligaciones verificadas, riesgos, vacíos normativos y cuestiones que requieren validación por asesoría legal humana especializada y aprobación expresa del propietario.
- **Documentos base inspeccionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [CHANGELOG.md](../../CHANGELOG.md), [README.md](../../README.md), [decision-register.md](../decisions/decision-register.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [source-inventory.md](./source-inventory.md) y [source-samples/README.md](./source-samples/README.md).

---

## 1. Resumen ejecutivo

Esta investigación evalúa el marco jurídico peruano y de licenciamiento aplicable a **SANVIA** como plataforma independiente de orientación e información sobre servicios públicos de salud del Perú, incluyendo el contexto del primer piloto previsto sobre **orientación ante mordeduras de animales y posible necesidad de atención relacionada con profilaxis antirrábica**.

### Hallazgos principales
1. **Arquitectura de privacidad sin datos personales en el MVP (`Ley N.° 29733` y nuevo Reglamento `D.S. N.° 016-2024-JUS`):** El nuevo Reglamento de Protección de Datos Personales (publicado el `2024-11-30`, vigente desde `2025-03-31`) endurece las obligaciones de transparencia, responsabilidad proactiva, seguridad y notificación de incidentes (48 horas), y protege con estándar reforzado los **datos sensibles de salud**. **Conclusión clave:** El MVP de SANVIA **puede y debe operar sin recopilar datos personales identificables ni conservar consultas ciudadanas personales** (operación anónima/sin estado en flujos de orientación), minimizando la exposición legal y evitando el tratamiento de datos sensibles de salud.
2. **Acceso público no equivale a libre reutilización (`TUO Ley N.° 27806`, `D.S. N.° 007-2024-JUS`, `D.L. N.° 822`):** Que un portal estatal sea públicamente accesible no autoriza automáticamente la descarga masiva, el almacenamiento de copias o la redistribución. Bajo el **Artículo 9 del D.L. N.° 822**, los **textos oficiales legislativos, administrativos y judiciales** (como Resoluciones Ministeriales o Normas Técnicas aprobadas por RM) y los **simples hechos o datos** no son objeto de derecho de autor (siempre respetando integridad y citando fuente), pero **las compilaciones/bases de datos originales, mapas, fotografías y publicaciones institucionales con autoría sí gozan de protección**.
3. **Licencias de fuentes de `INV-01` y discrepancia de RENIPRESS:**
   - **RENIPRESS (`SRC-01`)** en la Plataforma Nacional de Datos Abiertos (PNDA) declara **`ODC-By 1.0`** (permite almacenamiento, transformación y publicación de datos derivados con atribución obligatoria), pero su espejo en `http://datos.susalud.gob.pe` (`SRC-02`) declara **`PDDL 1.0`**. Sin asumir cuál prevalece, la postura conservadora verificada es **cumplir íntegramente `ODC-By`** (atribución expresa a SUSALUD/RENIPRESS) y **no redistribuir las fotografías `IMAGEN_1..3`** (licencia `NO VERIFICADO`).
   - **GEOMINSA/GeoRIS (`SRC-05`), GEOIDEP/GeoPerú (`SRC-07`), Gob.pe (`SRC-04`), CDC PDFs (`SRC-12`), BVS (`SRC-13`) y DIGEMID (`SRC-14`)** carecen de licencia abierta verificada (`NO VERIFICADO`). **REUNIS (`SRC-08`)** declara **`© Derechos Reservados 2026`**. En estos casos rige la alternativa conservadora: **no redistribuir documentos/capas sin confirmación**; para normativa oficial en Gob.pe, priorizar metadatos propios, URL oficial, fecha de consulta y enlace al PDF oficial.
4. **Separación estricta en cartografía y software:** Debe distinguirse entre la licencia del software cartográfico (ej. **Leaflet**, `BSD-2-Clause`), la licencia de datos de **OpenStreetMap (`ODbL 1.0`)** —con su cláusula *Share-Alike* para bases derivadas— y las políticas restrictivas de uso de los servidores públicos de tiles (`OSM Tile Usage Policy`) y geocodificación (`Nominatim Usage Policy`), que **prohíben uso intensivo o caché/geocodificación masiva contra infraestructura gratuita comunitaria**.
5. **Responsabilidad sanitaria y piloto de rabia humana (`Ley N.° 26842`, `Código Penal Art. 290`, `Código Civil Art. 1969`):** SANVIA debe operar estrictamente fuera del acto médico (ni diagnóstico, ni triaje clínico decisorio, ni prescripción). Para el piloto de mordeduras/rabia, toda orientación informativa debe anclarse a la normativa vigente del MINSA (**NTS N.° 131-MINSA/2017/DGIESP**, aprobada por `RM N.° 024-2017-MINSA` y modificada por `RM N.° 1176-2023-MINSA`, verificando previamente si existen modificatorias posteriores), pasar por **revisión profesional sanitaria**, y mostrar avisos visibles de no sustitución médica y derivación inmediata a establecimientos oficiales y emergencias.
6. **Evaluación de `DEC-11` (Licencia del software SANVIA):** Se compararon **MIT**, **Apache-2.0** y **AGPL-3.0**. Se recomienda **Apache-2.0** como opción equilibrada (permisiva, concesión expresa de patentes, alta compatibilidad con ecosistema cívico/público) o **AGPL-3.0** solo si el propietario prioriza impedir versiones SaaS cerradas sin retorno de mejoras. **`DEC-11` permanece `PENDIENTE` de aprobación expresa del propietario.**

---

## 2. Alcance y metodología

### 2.1 Entrada verificada y continuidad
Antes de redactar este documento se inspeccionaron directamente en el repositorio local (`main` @ `d48edbf`, sin sincronizar Git ni modificar archivos existentes) los `10` documentos de F0 y los artefactos de `F1-01` ([source-inventory.md](./source-inventory.md), [source-samples/README.md](./source-samples/README.md), la copia local de `renipress-dcat-metadata.xml` —posteriormente excluida del respaldo público y referenciada mediante su [ficha DCAT XML oficial en PNDA](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml)— y [renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json)), confirmando que no existía previamente `docs/research/legal-research.md` y que `DEC-11`, `DEC-12` y `DEC-13` permanecen abiertas. No se repitió la investigación técnica `INV-01`.

### 2.2 Fuentes primarias y verificación directa
Se priorizaron normas oficiales publicadas en **Gob.pe** (Congreso de la República, MINJUSDH/ANPD/ANTAIP, PCM, INDECOPI, MINSA), así como los textos originales oficiales de licencias y políticas (**Open Data Commons**, **OpenStreetMap Foundation**, **Open Source Initiative**, **Free Software Foundation** y **Leaflet**). Todas las URLs citadas fueron comprobadas directamente mediante solicitudes HTTP GET el **2026-12-02**, verificando título, fecha de publicación y correspondencia con la norma citada.

### 2.3 Clasificación obligatoria de resultados
En todo el documento se emplean exclusivamente las siguientes categorías oficiales:
- **`VERIFICADO`:** Respaldado por fuente primaria suficiente comprobada directamente.
- **`PARCIALMENTE VERIFICADO`:** Existe evidencia primaria, pero falta confirmar un aspecto relevante (por ejemplo, ausencia de modificatorias posteriores en texto consolidado SPIJ o alcance interpretativo concreto).
- **`NO VERIFICADO`:** No se encontró evidencia primaria suficiente (por ejemplo, términos de uso o licencia no publicados).
- **`REQUIERE ASESORÍA LEGAL`:** Interpretación o decisión jurídica que no debe darse por resuelta mediante investigación técnica.
- **`NO APLICABLE`:** Con justificación explícita.

---

## 3. Marco normativo peruano verificado

*Fecha de consulta directa de todas las URLs: **2026-12-02**. Nota metodológica: el acceso a texto consolidado oficial en SPIJ no fue verificado artículo por artículo en este bloque; donde existan dudas sobre modificatorias recientes, se indica explícitamente `PARCIALMENTE VERIFICADO` y la necesidad de contraste jurídico humano.*

| Norma (Número y tipo) | Nombre oficial | Entidad emisora | Publicación / Vigencia | Estado comprobado y relación normativa | Artículos / materias clave | URL oficial verificada | Alcance en SANVIA | Clasificación / Incertidumbres |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ley N.° 29733** | Ley de Protección de Datos Personales | Congreso de la República | Pub.: `2011-07-03` | Vigente (modificada por D.L. N.° 1353 y normas conexas; reglamentada hoy por D.S. N.° 016-2024-JUS) | Objeto y ámbito (Art. 1–3), definiciones de datos personales/sensibles/salud (Art. 2), principios rectores (Art. 4–12), consentimiento y excepciones (Art. 13–14), derechos ARCO (Art. 18–27), obligaciones del titular de banco/encargado (Art. 28) | [gob.pe — Ley 29733](https://www.gob.pe/institucion/congreso-de-la-republica/normas-legales/243470-29733) | Regula cualquier eventual dato personal o sensible (logs, formularios, analítica, consultas ciudadanas, datos de contacto en catálogos) | **`VERIFICADO`** *(alcance exacto sobre metadatos/IP en analítica: `REQUIERE ASESORÍA LEGAL`)* |
| **D.S. N.° 016-2024-JUS** | Reglamento de la Ley N.° 29733, Ley de Protección de Datos Personales | MINJUSDH / Poder Ejecutivo | Pub.: `2024-11-30` / Vigencia: `2025-03-31` *(implementación gradual para Oficial de Datos)* | Vigente; **derogó el D.S. N.° 003-2013-JUS** | Principios de transparencia y responsabilidad proactiva, ámbito extraterritorial, notificación de incidentes de seguridad en 48 h, documento de seguridad, Oficial de Datos Personales, transferencias transfronterizas | [gob.pe/anpd — D.S. 016-2024-JUS](https://www.gob.pe/institucion/anpd/normas-legales/6554453-16-2024-jus) | Define el estándar operativo vigente si SANVIA llega a tratar datos personales; refuerza diseñar MVP sin datos personales | **`VERIFICADO`** *(aplicabilidad concreta de umbrales del Oficial de Datos según forma jurídica de SANVIA: `REQUIERE ASESORÍA LEGAL`)* |
| **D.S. N.° 021-2019-JUS** | TUO de la Ley N.° 27806, Ley de Transparencia y Acceso a la Información Pública | MINJUSDH / Poder Ejecutivo | Pub.: `2019-12-10` | Vigente (consolida Ley N.° 27806 y modificatorias; reglamentada hoy por D.S. N.° 007-2024-JUS) | Principio de publicidad, información pública vs. excepciones (secreta, reservada y confidencial — incluyendo datos personales cuya publicidad invada intimidad), portales de transparencia | [gob.pe/minjus — D.S. 021-2019-JUS](https://www.gob.pe/institucion/minjus/normas-legales/1434443-021-2019-jus) | Establece el derecho de acceso ciudadano frente a entidades públicas, pero **no otorga licencia universal de reutilización comercial/redistribución** | **`VERIFICADO`** |
| **D.S. N.° 007-2024-JUS** | Reglamento de la Ley N.° 27806, Ley de Transparencia y Acceso a la Información Pública | MINJUSDH / Poder Ejecutivo | Pub.: `2024-05-16` | Vigente; **derogó el D.S. N.° 072-2003-PCM** | Obligaciones de entrega digital, Portal de Transparencia Estándar, definiciones tecnológicas, límites de confidencialidad | [gob.pe/antaip — D.S. 007-2024-JUS](https://www.gob.pe/institucion/antaip/normas-legales/5579109-007-2024-jus) | Marco actual para solicitudes formales de acceso si SANVIA requiere confirmar información no publicada (ej. DIGEMID o vigencia normativa) | **`VERIFICADO`** |
| **D.L. N.° 1412** y **D.S. N.° 029-2021-PCM** | Ley de Gobierno Digital y su Reglamento | Poder Ejecutivo / PCM | Pub.: `2018-09-13` y `2021-02-19` | Vigentes (articulados con D.U. N.° 006-2020 y D.S. N.° 157-2021-PCM) | Gobernanza de datos públicos, interoperabilidad, arquitectura digital, servicios digitales y seguridad digital en entidades públicas | [gob.pe/pcm — D.L. 1412](https://www.gob.pe/institucion/pcm/normas-legales/289706-1412) / [D.S. 029-2021-PCM](https://www.gob.pe/institucion/pcm/normas-legales/1705101-029-2021-pcm) | Regula a las entidades públicas (fuentes de SANVIA), incluyendo obligaciones de publicación abierta e interoperabilidad | **`VERIFICADO`** |
| **D.S. N.° 016-2017-PCM**, **D.U. N.° 006-2020**, **D.S. N.° 157-2021-PCM**, **D.S. N.° 085-2023-PCM**, **RM N.° 049-2026-PCM** | Marco de Datos Abiertos, Sistema Nacional de Transformación Digital, Política al 2030 y Estrategia Nacional de Gobierno de Datos 2026–2030 | PCM / SGTD | `2017-02-12`, `2020-01-09`, `2021-09-25`, `2023-07-28`, `2026-02-13` | Vigentes en sus respectivos ámbitos (la Estrategia 2017–2021 cumplió horizonte, siendo el marco activo de gobierno de datos la PNTD 2030 y la ENGD 2026–2030) | Modelo de Datos Abiertos Gubernamentales, Plataforma Nacional de Datos Abiertos (`datosabiertos.gob.pe`), datos como activo estratégico y estándares de apertura | [D.S. 016-2017-PCM](https://www.gob.pe/institucion/pcm/normas-legales/292314-016-2017-pcm) / [D.U. 006-2020](https://www.gob.pe/institucion/pcm/normas-legales/395320-006-2020) / [D.S. 157-2021-PCM](https://www.gob.pe/institucion/pcm/normas-legales/2174363-157-2021-pcm) / [D.S. 085-2023-PCM](https://www.gob.pe/institucion/pcm/normas-legales/4471543-085-2023-pcm) / [RM 049-2026-PCM](https://www.gob.pe/institucion/pcm/normas-legales/7739698-049-2026-pcm) | Sustenta la existencia de PNDA y la publicación en formatos abiertos con licencia; no sustituye la verificación individual de licencia por dataset | **`VERIFICADO`** |
| **D.U. N.° 007-2020** | Decreto de Urgencia que aprueba el Marco de Confianza Digital | Poder Ejecutivo / PCM | Pub.: `2020-01-09` | Vigente (referenciado directamente en el pie de página de PNDA) | Confianza digital, seguridad digital, protección de datos y derechos en entorno digital | [gob.pe/pcm — D.U. 007-2020](https://www.gob.pe/institucion/pcm/normas-legales/395322-007-2020) | Marco transversal de seguridad y confianza digital aplicable al ecosistema digital peruano | **`VERIFICADO`** |
| **D.L. N.° 822** *(y Decisión Andina 351)* | Ley sobre el Derecho de Autor | Poder Ejecutivo (administrada por INDECOPI) | Pub. original: `1996-04-24` *(texto actualizado en Gob.pe)* | Vigente (con diversas modificatorias como D.L. N.° 1076, Ley N.° 30276, etc.) | Obras protegidas incluyendo bases de datos/compilaciones originales, mapas y fotos (Art. 5); **exclusiones: textos oficiales legislativos/administrativos/judiciales y simples hechos/datos** (Art. 9); derechos patrimoniales (Art. 31, 37); límites y derecho de cita (Art. 41–44) | [gob.pe — D.L. 822](https://www.gob.pe/institucion/pcm/normas-legales/1670023-822) / [gob.pe/indecopi](https://www.gob.pe/indecopi) | Regula qué contenidos estatales pueden reproducirse, transformarse o redistribuirse y cuáles requieren licencia expresa | **`PARCIALMENTE VERIFICADO`** *(texto consolidado completo en SPIJ y jurisprudencia INDECOPI sobre guías técnicas estatales: `REQUIERE ASESORÍA LEGAL`)* |
| **D.S. N.° 069-2011-PCM** | Decreto Supremo que crea el Portal de Información de Datos Espaciales del Perú (GEOIDEP) | PCM | Pub.: `2011-07-27` | Vigente (citado en portada actual de `geoidep.gob.pe`) | Creación de GEOIDEP y articulación de servicios geoespaciales del Estado (IDEP) | [gob.pe/pcm — D.S. 069-2011-PCM](https://www.gob.pe/institucion/pcm/normas-legales/292464-069-2011-pcm) | Marco institucional de GEOIDEP/IDEP; **no define una licencia abierta uniforme** para las capas publicadas por cada entidad | **`VERIFICADO`** |
| **Ley N.° 30096** | Ley de Delitos Informáticos | Congreso de la República | Pub.: `2013-10-21` | Vigente (modificada por Ley N.° 30171 y normas posteriores) | Acceso ilícito (Art. 2), atentado contra integridad de datos/sistemas informáticos (Art. 3–4), interceptación, abuso de mecanismos y dispositivos | [gob.pe — Ley 30096](https://www.gob.pe/institucion/congreso-de-la-republica/normas-legales/239569-30096) | Establece frontera penal estricta para extracción automatizada: **prohibido eludir autenticación, controles de acceso o saturar sistemas** | **`VERIFICADO`** |
| **Ley N.° 26842** | Ley General de Salud | Congreso de la República | Pub.: `1997-07-15` | Vigente (múltiples modificatorias, ej. Ley N.° 29414 de derechos de usuarios de servicios de salud) | Interés público de la salud (Título Preliminar), derechos del paciente e información sanitaria, reserva del acto médico y ejercicio profesional | [gob.pe/minsa — Ley 26842](https://www.gob.pe/institucion/minsa/normas-legales/256661-26842) | Delimita la orientación informativa frente a la prestación de servicios de salud y el acto médico | **`PARCIALMENTE VERIFICADO`** *(contraste completo de modificatorias en SPIJ: `REQUIERE ASESORÍA LEGAL`)* |
| **RM N.° 024-2017-MINSA** y **RM N.° 1176-2023-MINSA** | Aprobación y modificación de la **NTS N.° 131-MINSA/2017/DGIESP** (*Norma Técnica de Salud para la Vigilancia, Prevención y Control de la Rabia Humana en el Perú*) | MINSA | Pub.: `2017-01-17` y `2023-12-30` | Normas primarias verificadas en Gob.pe; `RM 1176-2023-MINSA` modificó los numerales 6.2.1 y 6.2.4 | Lineamientos oficiales nacionales para atención de mordeduras y profilaxis antirrábica | [RM 024-2017-MINSA](https://www.gob.pe/institucion/minsa/normas-legales/190520-024-2017-minsa) / [RM 1176-2023-MINSA](https://www.gob.pe/institucion/minsa/normas-legales/4985944-1176-2023-minsa) | Referencia normativa obligatoria para el piloto de orientación ante mordeduras de animales; exige validación profesional de vigencia total antes de publicar | **`PARCIALMENTE VERIFICADO`** *(confirmación de ausencia de modificatorias 2024–2026 vía SPIJ/MINSA antes de publicación clínica)* |
| **D.L. N.° 635 (Art. 290)** y **D.L. N.° 295 (Art. 1969/1970)** | Código Penal (ejercicio ilegal de la medicina) y Código Civil (responsabilidad extracontractual) | Estado Peruano | Vigentes (con modificatorias) | Referencia general de responsabilidad penal y civil en el ordenamiento peruano | Art. 290 CP (sanciona simular calidad médica y emitir diagnósticos/prescripciones sin título, incluso gratuitamente); Art. 1969 CC (indemnización por daño causado por dolo o culpa) | Texto oficial consolidado vía SPIJ *(consulta directa SPIJ no ejecutada en este bloque)* | Fronteras de responsabilidad penal y civil que justifican los límites estrictos no clínicos y descargos de SANVIA | **`PARCIALMENTE VERIFICADO`** *(aplicación concreta a plataformas informativas: `REQUIERE ASESORÍA LEGAL`)* |
| **Ley N.° 29571** | Código de Protección y Defensa del Consumidor | Congreso de la República (INDECOPI) | Pub.: `2010-09-02` | Vigente (con modificatorias) | Deber de idoneidad, información veraz y no inducción a error en relaciones de consumo | [gob.pe/indecopi — Ley 29571](https://www.gob.pe/institucion/indecopi/normas-legales/1244218-29571) | Aplicabilidad depende de si SANVIA opera como proyecto cívico gratuito o proveedor con relación de consumo | **`REQUIERE ASESORÍA LEGAL`** |

---

## 4. Protección de datos personales (`Ley N.° 29733` y `D.S. N.° 016-2024-JUS`)

### 4.1 Marco vigente y autoridad competente (`VERIFICADO`)
- La **Autoridad Nacional de Protección de Datos Personales (ANPD)** —órgano del MINJUSDH ([gob.pe/anpd](https://www.gob.pe/anpd))— administra el Registro Nacional de Protección de Datos Personales y supervisa el cumplimiento de la **Ley N.° 29733** y su nuevo Reglamento aprobado por **D.S. N.° 016-2024-JUS** (vigente desde el `2025-03-31`, que derogó el `D.S. N.° 003-2013-JUS`).
- **Principios aplicables:** Legalidad, consentimiento (cuando no aplique excepción legal), finalidad, proporcionalidad (minimización), calidad, seguridad, disposición de recurso, nivel de protección adecuado, más los principios reforzados en el nuevo Reglamento de **transparencia** y **responsabilidad proactiva (*accountability*)**.
- **Datos sensibles y datos de salud:** La Ley N.° 29733 clasifica expresamente la información relacionada con la **salud física o mental** como **dato sensible**, exigiendo consentimiento expreso y por escrito (o medio electrónico equiparable conforme a reglamento) salvo excepción legal estricta, junto con medidas de seguridad reforzadas.
- **Obligaciones críticas si existe tratamiento de datos personales:** Inscripción de bancos de datos personales ante la ANPD, deber de información previa (Art. 18), atención de derechos ARCO y portabilidad, Documento de Seguridad, notificación de incidentes de seguridad relevantes en plazo de **48 horas** (D.S. N.° 016-2024-JUS), control de encargados de tratamiento y flujo transfronterizo (ej. alojamiento en nube o servicios de analítica en el extranjero), y eventual designación de Oficial de Datos Personales según supuestos/umbrales reglamentarios (`REQUIERE ASESORÍA LEGAL` según estructura societaria/operativa de SANVIA).

### 4.2 Minimización radical y análisis del MVP sin datos personales
- **¿Qué datos necesita realmente SANVIA en el MVP (directorio sanitario, biblioteca normativa y piloto de orientación ante mordeduras)?**
  - **Establecimientos públicos/privados (`RENIPRESS`):** Datos institucionales/empresariales de IPRESS (personas jurídicas o entidades públicas).
  - **Normativa oficial (`Gob.pe`):** Documentos públicos oficiales.
  - **Flujo ciudadano (incluyendo piloto de mordeduras/rabia):** Selección anónima de ubicación aproximada (distrito/UBIGEO elegido por el usuario o geolocalización solo en el navegador del cliente, **sin enviarse ni guardarse asociada a un usuario**) y preguntas informativas ejecutadas **en sesión efímera/cliente sin guardar historial ni identificadores**.
- **Conclusión de diseño legal (recomendación crítica):** El MVP de SANVIA **puede y debe operar sin crear cuentas ciudadanas, sin almacenar consultas de salud, sin guardar coordenadas exactas del ciudadano en servidores y sin analítica invasiva de terceros (cookies de rastreo / perfiles)**. Si no se tratan ni almacenan datos personales de ciudadanos, SANVIA evita constituirse en titular de bancos de datos sensibles de salud (reduciendo drásticamente el riesgo regulatorio).
- **Roles posibles bajo la Ley N.° 29733:**
  - *Sin intervención en tratamiento personal:* Flujo informativo anónimo sin registro de consultas, sin geolocalización persistida y con logs técnicos minimizados (anonimización/truncamiento de IP y retención corta).
  - *Responsable (titular de banco de datos):* Aplica inmediatamente si se agregan formularios de contacto/reporte con correo/nombre, cuentas de administradores en F7 o analítica con identificadores personales; en ese caso deben cumplirse todas las obligaciones del D.S. N.° 016-2024-JUS.
  - *Encargado del tratamiento:* Aplicaría solo si en el futuro SANVIA procesara datos personales por cuenta de una entidad pública o tercero mediante convenio/contrato (`NO APLICABLE` en el MVP actual).

### 4.3 Datos personales presentes en fuentes oficiales públicas (`INV-01`)
Publicar un dato en un portal estatal **no elimina automáticamente la protección de datos personales ni autoriza cualquier finalidad distinta**:
- **Datasets nominales anonimizados (`SRC-06` vigilancia, `SRC-10` SIS/SINADEF):** Aunque carecen de nombres/DNI, la combinación de distrito pequeño + edad + fecha + diagnóstico conlleva riesgo de reidentificación. SANVIA **no debe exponer registros individuales** de estos conjuntos.
- **Datos de contacto de personas naturales en fichas oficiales:** En `INV-01` (`source-inventory.md`) se detectaron dos valores tomados de fuentes públicas: un correo nominal de contacto en la ficha PNDA de SUSALUD y un teléfono móvil repetido en RENIPRESS. Aunque provienen de registros públicos `ODC-By`, por principio de proporcionalidad y minimización **deben anonimizarse/enmascararse antes de publicar el repositorio**. Asimismo, en RENIPRESS los consultorios privados unipersonales pueden contener nombres o teléfonos personales de profesionales; su tratamiento en SANVIA debe limitarse estrictamente a la finalidad informativa de directorio autorizado oficial, respetando la atribución y los mecanismos de actualización/corrección cuando un establecimiento pasa a `BAJA` o cambia datos.

---

## 5. Transparencia y reutilización de información pública

El marco peruano —**TUO de la Ley N.° 27806** (`D.S. N.° 021-2019-JUS`), su nuevo Reglamento (**D.S. N.° 007-2024-JUS**), la **Ley de Gobierno Digital** (`D.L. N.° 1412` y `D.S. N.° 029-2021-PCM`), el **D.S. N.° 016-2017-PCM**, el **D.S. N.° 085-2023-PCM** y la **RM N.° 049-2026-PCM**— impulsa la publicidad estatal y la publicación de datos abiertos en `datosabiertos.gob.pe`. Sin embargo, jurídicamente **es indispensable separar seis facultades distintas**:

| Facultad | Regla jurídica aplicable en el Perú | Consecuencia para SANVIA | Clasificación |
| :--- | :--- | :--- | :---: |
| **1. Acceso a información pública** | Derecho constitucional y legal (Ley N.° 27806) frente a entidades públicas, sujeto a excepciones (secreto, reserva, confidencialidad/privacidad). | Permite consultar portales públicos y solicitar información no publicada. **No equivale a licencia abierta.** | **`VERIFICADO`** |
| **2. Reutilización** | Promovida para datasets abiertos (PNDA con licencia explícita como `ODC-By`). En portales sin licencia (REUNIS, GEOMINSA, DIGEMID), no es irrestricta. | Solo dar por habilitada cuando exista licencia abierta verificada o exclusión legal (Art. 9 D.L. 822). | **`VERIFICADO`** |
| **3. Redistribución** | Requiere licencia expresa (ej. `ODC-By`) o que el objeto esté excluido de derecho de autor (normas oficiales del Art. 9.b D.L. 822, respetando texto y fuente). | **No redistribuir** copias completas de guías institucionales, mapas, fotos o capas sin licencia verificada. | **`VERIFICADO`** |
| **4. Transformación / datos derivados** | Autorizada expresamente por `ODC-By` y `PDDL` (con atribución en `ODC-By`). En textos oficiales (Art. 9.b D.L. 822) debe respetarse la integridad del texto citado; los resúmenes propios en lenguaje claro deben distinguirse del texto oficial. | Permitida en datos `ODC-By` (RENIPRESS); en normativa, diferenciar siempre resumen explicativo propio de texto normativo literal y enlazar al oficial. | **`PARCIALMENTE VERIFICADO`** |
| **5. Almacenamiento local / caché** | Permitido bajo `ODC-By` y para copias de textos legales oficiales; ambiguo para PDFs protegidos, imágenes o capas sin licencia. | Aplicar estrategia conservadora en fuentes sin licencia (metadatos + enlace oficial, ver Sección 8). | **`REQUIERE ASESORÍA LEGAL`** |
| **6. Extracción automatizada** | Ninguna norma de transparencia otorga derecho irrestricto de scraping masivo; está limitada por `robots.txt`, términos del portal y la **Ley N.° 30096** (no acceso ilícito ni afectación de disponibilidad). | Priorizar descargas oficiales/DCAT XML; en navegación web (Gob.pe), respetar `robots.txt` y tasas bajas; prohibido evadir controles. | **`VERIFICADO`** |

---

## 6. Propiedad intelectual y derechos de autor (`D.L. N.° 822`)

Bajo el **Decreto Legislativo N.° 822** (Ley sobre el Derecho de Autor, administrada por INDECOPI, en concordancia con la Decisión Andina 351):

| Tipo de objeto | Régimen bajo D.L. N.° 822 | Qué puede hacer SANVIA | Clasificación |
| :--- | :--- | :--- | :---: |
| **Textos oficiales normativos** (Leyes, D.S., RM, Directivas y NTS aprobadas oficialmente) | **Excluidos de protección** por **Art. 9 inc. b** (*textos oficiales de carácter legislativo, administrativo o judicial*), con obligación de **respetar integridad del texto y citar la fuente**. | Citar, indexar, enlazar y reproducir fielmente citando número de norma, entidad y URL oficial. | **`VERIFICADO`** |
| **Publicaciones institucionales** (manuales, informes, guías clínicas narrativas, infografías) | **No excluidos automáticamente** si contienen expresión creativa, redacción original o diseño editorial más allá del texto dispositivo oficial. | Citar brevemente (Art. 44, derecho de cita con fuente/autor), describir en metadatos y **enlazar al PDF oficial**; evitar redistribuir el PDF completo sin licencia abierta o autorización. | **`REQUIERE ASESORÍA LEGAL`** |
| **Fotografías e imágenes** (ej. `IMAGEN_1..3` de RENIPRESS o fotos de portales) | **Protegidas** como obras fotográficas (Art. 5) o meras fotografías con derechos conexos. | **No descargar ni redistribuir** las imágenes de `app20.susalud.gob.pe:8080` sin licencia expresa verificada. | **`VERIFICADO`** |
| **Mapas y cartografía** | **Protegidos** por Art. 5 (ilustraciones, mapas, planos, croquis y obras plásticas relativas a la geografía/topografía) cuando poseen originalidad en selección/representación. | Usar únicamente cartografía bajo licencia verificada (ej. OSM `ODbL` respetando sus reglas, o datos estatales con licencia confirmada). | **`VERIFICADO`** |
| **Simples hechos o datos brutos** | **Excluidos de protección** por **Art. 9 inc. d** (ej. un nombre de hospital, dirección, UBIGEO o coordenada aislada). | Utilizables como hechos verificables citando fuente oficial. | **`VERIFICADO`** |
| **Bases de datos y compilaciones** | **Protegidas** por Art. 5 (compilaciones de datos que por la **selección o disposición de materias** constituyan creación intelectual). El Perú no tiene derecho *sui generis* europeo, pero sí tutela de compilación original y eventual competencia desleal/términos contractuales. | Cumplir estrictamente la licencia declarada (`ODC-By` en PNDA); no copiar masivamente bases sin licencia (como DIGEMID o REUNIS). | **`PARCIALMENTE VERIFICADO`** |
| **Diccionarios de datos** | Su estructura narrativa/explicativa puede estar cubierta por derechos de autor si excede hechos simples; en PNDA se alojan dentro de la ficha del dataset. | Consultar como referencia técnica interna (sin redistribuir el PDF como propio; citar la fuente). | **`PARCIALMENTE VERIFICADO`** |
| **Metadatos factuales** (URL, título oficial, número de norma, fecha, hash) | Hechos simples (Art. 9 inc. d) y metadatos DCAT abiertos. | Generar, almacenar y publicar libremente metadatos propios con atribución y enlace oficial. | **`VERIFICADO`** |
| **Contenido de terceros en portales públicos** (ej. informes externos, logos, mapas embebidos ArcGIS/Power BI) | Conserva los derechos de sus respectivos titulares originales. | **Nunca asumir licencia estatal** sobre contenido de terceros alojado o embebido en portales públicos. | **`VERIFICADO`** |

---

## 7. Análisis jurídico individual por fuente de `INV-01`

Basado en las evidencias verificadas en [docs/research/source-inventory.md](./source-inventory.md), enfocándose exclusivamente en las consecuencias jurídicas de reutilización:

| Fuente (`INV-01`) | Titular / Responsable | Licencia declarada y evidencia | Atribución | Transformación | Redistribución | Almacenamiento | Extracción automatizada | Datos personales | Riesgo | Clasificación y acción recomendada |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **RENIPRESS — Ficha activa PNDA (`SRC-01`)** | SUSALUD | **`ODC-By 1.0`** (evidencia: ficha PNDA `1e0be7ce-...` y XML DCAT). *Discrepancia con `SRC-02` (`PDDL`), analizada abajo.* | **Obligatoria** (citar SUSALUD / RENIPRESS y licencia ODC-By) | **Permitida** (`ODC-By` Sec. 3.1) | **Permitida** (incl. derivados) | **Permitido** (CSV y derivados); **NO** las fotos `IMAGEN_1..3` (`NO VERIFICADO`) | **Viable y lícita** (descarga directa CSV + XML DCAT público) | Bajo (entidades IPRESS; posible dato de contacto de consultorios unipersonales — aplicar minimización) | **Bajo** *(en CSV)* / **Alto** *(en fotos)* | **`VERIFICADO`** (CSV) / **`NO VERIFICADO`** (fotos). **Usar como fuente maestra en F3 cumpliendo atribución ODC-By; excluir `IMAGEN_1..3` y anonimizar contactos personales.** |
| **RENIPRESS — Portal SUSALUD (`SRC-02`)** | SUSALUD | **`PDDL 1.0`** (evidencia: `http://datos.susalud.gob.pe/...`). Discrepa con `SRC-01` y opera sin HTTPS. | No exigida por PDDL, pero sí por `SRC-01` | Permitida según PDDL | Permitida según PDDL | Permitido según PDDL | Riesgo técnico/integridad por HTTP sin TLS | Igual que `SRC-01` | **Medio** *(inconsistencia documental + falta TLS)* | **`PARCIALMENTE VERIFICADO`**. **No usar como fuente primaria**; preferir `SRC-01` (HTTPS + ODC-By) y solicitar confirmación a SUSALUD si se requiere aclarar `ODC-By` vs `PDDL`. |
| **PNDA — Vigilancia CDC (`SRC-06`), CENARES (`SRC-09`), SIS/SINADEF (`SRC-10`), SUSALUD (`SRC-11`)** | MINSA / CDC / CENARES / SIS / SUSALUD | **`ODC-By 1.0`** verificada individualmente por ficha en `INV-01`. *(No extrapolable a otros datasets PNDA sin verificar: ej. GORE San Martín figura `License Not Specified`.)* | **Obligatoria** por entidad y dataset | **Permitida** | **Permitida** (sujeta a privacidad) | **Permitido** | **Viable** (descargas directas CSV/ZIP/XML) | **Crítico en `SRC-06`/`SRC-10`** (riesgo de reidentificación en registros individuales por distrito pequeño) | **Bajo-Medio** (`SRC-09`) / **Alto** *(privacidad en nominales)* | **`VERIFICADO`** (licencia). **Solo publicar estadísticas agregadas** en datasets epidemiológicos/asistenciales; nunca exponer filas individuales. |
| **MINSA / Gob.pe — Normas y Publicaciones (`SRC-04`)** | MINSA / PCM (SGTD) | **Licencia del portal `NO VERIFICADO`** (`gob.pe/terminos` devolvió `404`). Normas oficiales excluidas de derecho de autor por **Art. 9.b D.L. 822**; informes/guías narrativas potencialmente protegidos. | **Obligatoria** (Art. 9.b D.L. 822: integridad + fuente) | Solo para resúmenes propios claramente diferenciados del texto oficial | **Normas oficiales:** permitida con integridad y fuente. **Informes/guías:** `REQUIERE ASESORÍA LEGAL` | Conservador: almacenar metadatos + URL + enlace oficial; copia temporal para indexación/OCR `REQUIERE ASESORÍA LEGAL` | Sin API/RSS; respetar `robots.txt` (`Disallow: /admin/`, `/*?sheet=`, tasa baja) y Ley 30096 | Bajo (nombres de funcionarios en actos públicos oficiales) | **Medio** | **`PARCIALMENTE VERIFICADO`** (normas) / **`REQUIERE ASESORÍA LEGAL`** (almacenamiento masivo de PDFs de guías). **Adoptar arquitectura conservadora: metadatos + enlace oficial a `gob.pe`/`cdn.www.gob.pe`.** |
| **REUNIS (`SRC-08`)** | MINSA (OGTI) | **`© Derechos Reservados 2026`** (evidencia: pie de página verificado en `minsa.gob.pe/reunis/`). | N/A sin autorización | **No autorizada** | **No autorizada** | **No autorizado** (tableros Power BI cerrados) | **No viable ni autorizada** (Power BI embebido sin licencia abierta) | Bajo (agregado) | **Alto** | **`VERIFICADO`** (restricción expresa). **No extraer ni redistribuir datos de REUNIS**; usar solo como referencia de consulta o buscar equivalentes `ODC-By` en PNDA. |
| **CDC Perú — Salas Semanales PDF (`SRC-12`)** | MINSA / CDC Perú | **`NO VERIFICADO`** (sin licencia explícita en portal ni PDFs semanales) | Obligatoria como cita | Limitada a cita/resumen con fuente | **No autorizada sin confirmación** | Conservador: no redistribuir PDFs; enlazar al boletín oficial | Patrón URL predecible, pero sin autorización explícita de extracción masiva | Bajo (agregado) | **Medio-Alto** | **`NO VERIFICADO`**. **Enlazar a boletines oficiales o usar los CSV `ODC-By` de PNDA (`SRC-06`) hasta confirmar licencia.** |
| **GEOMINSA / GeoRIS (`SRC-05`)** | MINSA (DGAIN / DIPOS) | **`NO VERIFICADO`** (endpoints ArcGIS REST y WMS 1.3.0 no declaran licencia ni términos de reutilización) | Obligatoria si se autoriza | `NO VERIFICADO` | **No autorizada sin confirmación** | **No almacenar copias vectoriales** hasta confirmar permiso | Acceso REST público no equivale a licencia de descarga/redistribución (Ley 30096 + D.L. 822 mapas/compilaciones) | Bajo (establecimientos/RIS) | **Alto** | **`NO VERIFICADO` / `REQUIERE ASESORÍA LEGAL`**. **No ingerir en F3 sin consulta formal al MINSA (DGAIN/OGTI) sobre reutilización de capas GeoRIS.** |
| **GEOIDEP / GeoPerú (`SRC-07`)** | PCM / IGN / entidades nodo | **`NO VERIFICADO`** en descargas ZIP y servicios listados (varía por entidad productora; `D.S. 069-2011-PCM` no fija licencia abierta única) | Obligatoria según nodo | `NO VERIFICADO` | **No autorizada sin validar licencia por capa/entidad** | Pendiente de validar licencia de cada ZIP/servicio | CSW 2.0.2 público para metadatos; descargas ZIP sujetas a licencia individual | Nulo (territorial) | **Medio-Alto** | **`NO VERIFICADO`**. **Usar CSW para descubrimiento de metadatos; validar licencia específica de límites INEI/IGN en `INV-03` antes de ingestar.** |
| **DIGEMID — Observatorio de Precios (`SRC-14`)** | MINSA / DIGEMID | **`NO VERIFICADO`** (portal web interactivo `opm-digemid.minsa.gob.pe`; sin dataset abierto en PNDA) | N/A | **No autorizada** | **No autorizada** | **No autorizado** | **Prohibido scraping no autorizado** (riesgo técnico, términos del portal y Ley 30096) | Bajo (farmacias/boticas) | **Alto** | **`NO VERIFICADO`**. **No utilizar en F3**; gestionar consulta institucional o solicitud bajo Ley N.° 27806 / convenio si se prioriza más adelante. |
| **DIRESA / GERESA / DIRIS (`SRC-15`)** | Gobiernos Regionales / MINSA | **Heterogénea:** `ODC-By` (ej. GORE Arequipa/Junín en PNDA), **`License Not Specified`** (ej. GORE San Martín) y **`NO VERIFICADO`** en portales propios | Obligatoria donde aplique | Solo en datasets `ODC-By` verificados | Solo en datasets `ODC-By` verificados | No unificado | Baja viabilidad y riesgo legal por portal sin términos | Variable | **Alto** | **`PARCIALMENTE VERIFICADO`** (heterogeneidad confirmada). **No automatizar en F3**; evaluar caso por caso solo si se requiere un piloto regional específico. |

### Análisis expreso de la discrepancia de licenciamiento en RENIPRESS (`SRC-01` vs. `SRC-02`)
- **Hecho verificado 1 (`SRC-01`):** La ficha oficial activa en la Plataforma Nacional de Datos Abiertos (`https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress`, ID `1e0be7ce-922c-4a84-a434-619d7d9987f9`, publicada por SUSALUD y actualizada el `2026-11-30`) declara **`Open Data Commons Attribution License` (`ODC-By 1.0`)**.
- **Hecho verificado 2 (`SRC-02`):** El portal propio de datos abiertos de SUSALUD (`http://datos.susalud.gob.pe/dataset/registro-nacional-de-ipress-renipress`, ID `193787f7-369c-44d6-87b2-155ecf5ca623`, actualizado el `2026-11-30`) declara **`Open Data Commons Public Domain Dedication and Licence` (`PDDL 1.0`)**.
- **Consecuencia jurídica:** Ambas licencias pertenecen a Open Data Commons y **permiten almacenamiento, transformación y redistribución (incluso comercial)**. La diferencia clave es que `ODC-By` **exige atribución expresa y mantener avisos de licencia**, mientras `PDDL` dedica la base al dominio público sin obligación legal de atribución.
- **Postura no especulativa (clasificación `PARCIALMENTE VERIFICADO`):** No debe asumirse que `PDDL` prevalece sobre `ODC-By`. Como **`ODC-By` es estrictamente más restrictiva que `PDDL`**, cumplir las obligaciones de **`ODC-By`** (citar expresamente a SUSALUD / RENIPRESS, fecha de corte, URL oficial y aviso `ODC-By`) **satisface simultáneamente ambas declaraciones** y elimina el riesgo práctico para el CSV. Si se requiere certeza formal sobre qué ficha rige o sobre las fotografías `IMAGEN_1..3`, debe solicitarse confirmación escrita a SUSALUD.

---

## 8. Extracción automatizada y conservación de documentos

### 8.1 Distinción entre restricciones técnicas y jurídicas
- **Restricción técnica:** Ausencia de API/RSS, límites de velocidad (*rate limits*), formato Power BI, HTTP sin TLS, timeouts o `robots.txt`.
- **Restricción jurídica:** Licencia de datos/obras (`D.L. N.° 822`), términos de uso del portal, protección de datos personales (`Ley N.° 29733`) y frontera penal de la **Ley N.° 30096 (Ley de Delitos Informáticos)** — en particular el **acceso ilícito** (vulnerando medidas de seguridad o excediendo autorización) y la afectación a la disponibilidad/integridad de sistemas informáticos.
- **Regla estricta de SANVIA:** **Nunca eludir CAPTCHA, autenticación, tokens privados, bloqueos de acceso ni directivas de `robots.txt`**, y nunca generar carga que afecte la disponibilidad de servicios públicos de salud. Un endpoint REST/WMS públicamente accesible (como `GEOMINSA`) **no equivale a una licencia de descarga masiva o redistribución**.

### 8.2 Condiciones por modalidad técnica
1. **Descarga directa de archivos bajo licencia abierta (`RENIPRESS` y datasets `ODC-By` en PNDA):** Lícita y automatizable mediante sus URLs directas y XML DCAT (`VERIFICADO`).
2. **Scraping / recolección HTML en `Gob.pe` (`SRC-04`):** `robots.txt` verificado prohíbe `/admin/`, `/*?sheet=`, `/*&sheet=` e impone `Crawl-delay: 5` a bots específicos. La consulta cortés y paginada por fechas sobre páginas públicas de normas legales tiene riesgo técnico controlable, pero la **descarga masiva y conservación permanente de PDFs institucionales (guías/informes)** requiere validar propiedad intelectual (`REQUIERE ASESORÍA LEGAL`).
3. **Servicios WMS y ArcGIS REST (`GEOMINSA`, `GEOIDEP`):** Los servicios **WMS** están concebidos para visualización cartográfica; las consultas **ArcGIS REST `query`** permiten obtener entidades vectoriales, pero su almacenamiento masivo y republicación sin licencia declarada es **`NO VERIFICADO` / riesgo alto**.

### 8.3 Alternativa conservadora recomendada (base para `DEC-13`)
Para toda fuente documental sin licencia abierta expresa (especialmente `Gob.pe` publicaciones, `CDC PDFs` y `BVS MINSA`), adoptar el **patrón de conservación mínima verificable**:
- Almacenar **metadatos propios factuales** (identificador de norma/documento, título oficial, entidad emisora, fecha de publicación, URL oficial canónica y fecha/hora de última verificación).
- **Enlazar directamente al documento oficial** en el portal del Estado en lugar de redistribuir copias PDF sin licencia verificada.
- Cuando exista base legítima para conservar una copia temporal o de auditoría (por ejemplo, archivos CSV `ODC-By` de RENIPRESS o textos legales excluidos por Art. 9.b D.L. 822), calcular y registrar **hash criptográfico (SHA-256)** y fecha de descarga para garantizar trazabilidad e integridad.
- Evaluar mediante **asesoría legal** si el procesamiento transitorio de PDFs institucionales para indexación/búsqueda interna (sin redistribuir el PDF completo) requiere autorización previa bajo el D.L. N.° 822.

---

## 9. Información geográfica y cartográfica

Es obligatorio separar **cuatro capas jurídicas independientes** (por ejemplo, usar **Leaflet** no implica usar licencia de OpenStreetMap, ni usar tiles gratuitos de OSM):

| Capa | Ejemplo concreto | Licencia / Política verificada (`2026-12-02`) | Obligaciones y restricciones críticas | Clasificación |
| :--- | :--- | :--- | :--- | :---: |
| **1. Software cartográfico** | Leaflet / MapLibre GL JS | **Leaflet:** `BSD-2-Clause` ([LICENSE](https://raw.githubusercontent.com/Leaflet/Leaflet/main/LICENSE)) | Permite uso, modificación y distribución manteniendo aviso de copyright del software. **No regula los mapas ni los datos mostrados.** | **`VERIFICADO`** |
| **2. Datos cartográficos abiertos** | OpenStreetMap (OSM) | **`ODbL 1.0`** ([opendatacommons.org/licenses/odbl/1-0/](https://opendatacommons.org/licenses/odbl/1-0/) y [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright)) | Exige atribución (`© OpenStreetMap contributors`). Cláusula **Share-Alike**: si SANVIA crea una *Derivative Database* mezclando datos OSM con datos propios (por ejemplo, corrigiendo coordenadas RENIPRESS mediante geocodificación con OSM y guardando el resultado mezclado), debe liberar la base derivada bajo `ODbL`. Si se mantienen separadas (*Collective Database*) o solo se genera una imagen/mapa (*Produced Work*), el alcance varía — **requiere diseño cuidadoso y validación legal en `INV-03`/`F2`**. | **`VERIFICADO`** *(aplicación exacta de geocodificación híbrida: `REQUIERE ASESORÍA LEGAL`)* |
| **3. Servicio de mapas (Tiles) y Geocodificación comunitaria** | Servidores de tiles de `tile.openstreetmap.org` y `nominatim.openstreetmap.org` | [OSM Tile Usage Policy](https://operations.osmfoundation.org/policies/tiles/) y [OSM Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/) | **Políticas estrictas de uso:** prohíben descarga masiva de tiles, aplicaciones con alto tráfico sobre servidores comunitarios gratuitos y **geocodificación en lote (*bulk geocoding*) en Nominatim público** (máximo 1 req/s, User-Agent válido, sin uso masivo). Para geocodificar el `25.71%` sin coordenadas de RENIPRESS, SANVIA deberá evaluar **instancia propia/autohospedada** (ej. Pelias/Nominatim local) o proveedor con licencia clara en `INV-03`. | **`VERIFICADO`** |
| **4. Datos geográficos oficiales del Perú** | RENIPRESS (`NORTE`/`ESTE`), GEOMINSA (`SRC-05`), GEOIDEP/GeoPerú (`SRC-07`), polígonos INEI/IGN | **RENIPRESS:** `ODC-By`. **GEOMINSA / GEOIDEP / polígonos INEI-IGN:** licencia **`NO VERIFICADO`** | RENIPRESS puede georreferenciarse y mostrarse con atribución `ODC-By` (corrigiendo la inversión lat/lon del diccionario PDF y filtrando coordenadas inválidas). Para polígonos distritales oficiales (validación punto-en-polígono de los `1,891` UBIGEOs) y capas de `GEOMINSA`, verificar licencia oficial antes de ingerir. | **`PARCIALMENTE VERIFICADO`** |

---

## 10. Responsabilidad sanitaria y orientación ciudadana

### 10.1 Marco jurídico aplicable y diferenciación obligatoria
- **Obligación normativa identificada (`VERIFICADO` / `PARCIALMENTE VERIFICADO`):**
  - La **Ley N.° 26842 (Ley General de Salud)** declara la salud de interés público y reserva el acto médico y la prescripción a profesionales habilitados.
  - El **Artículo 290 del Código Penal** tipifica el **ejercicio ilegal de la medicina**, sancionando a quien, simulando calidad médica o sin título profesional, anuncie, emita diagnósticos, prescriba o aplique medios destinados al cuidado de la salud, **incluso de forma gratuita** (con penas agravadas ante lesiones o muerte).
  - El **Código Civil (Art. 1969)** contempla la responsabilidad civil extracontractual por daños causados por dolo o culpa (potencialmente relevante ante negligencia grave en difusión de información crítica errónea).
  - La aplicabilidad de la **Ley N.° 29571 (Código de Protección y Defensa del Consumidor)** depende de la estructura legal y modelo operativo de SANVIA (`REQUIERE ASESORÍA LEGAL`).
- **Riesgos jurídicos críticos para SANVIA (y el piloto de mordeduras / profilaxis antirrábica):**
  1. **Diagnóstico o triaje clínico encubierto:** Indicar a un ciudadano *"no necesitas vacuna antirrábica"* o *"tu herida es de bajo riesgo"* invade terreno clínico de altísima letalidad (la rabia clínica es casi 100% mortal) y expone a riesgo penal/civil extremo.
  2. **Normas derogadas o desactualizadas:** Citar un esquema de vacunación o procedimiento modificado (por ejemplo, ignorar la modificación de **RM N.° 1176-2023-MINSA** sobre la **NTS N.° 131-MINSA/2017/DGIESP**, o eventuales actualizaciones posteriores).
  3. **Establecimientos inactivos o mal georreferenciados:** Enviar a una persona mordida a una IPRESS en estado `BAJA` (`25.52%` de RENIPRESS), a una coordenada errónea o sin confirmar si realmente dispone de vacuna antirrábica (RENIPRESS **no garantiza stock de vacunas ni atención 24h en tiempo real**).
  4. **Apariencia engañosa de oficialidad:** Presentar SANVIA de forma que parezca un portal oficial del MINSA o SUSALUD.

### 10.2 Límites razonables y recomendaciones de buena práctica (no sustituyen asesoría legal)
Para el MVP y específicamente para el **piloto de mordeduras de animales / rabia humana**:
1. **Límite editorial absoluto:** SANVIA **nunca** debe descartar la necesidad de atención médica ni emitir indicaciones clínicas personalizadas. Ante cualquier mordedura o sospecha de exposición rábica, la orientación debe priorizar **acudir a evaluación inmediata en un establecimiento de salud** y explicar únicamente los pasos generales oficiales citando la **NTS N.° 131-MINSA/2017/DGIESP** vigente.
2. **Revisión profesional sanitaria obligatoria:** Ningún flujo de orientación sanitaria sensible debe publicarse sin validación expresa y fechada por un profesional de la salud habilitado, verificando previamente la vigencia íntegra de la NTS ante MINSA/SPIJ.
3. **Transparencia y descargos visibles permanentes:**
   - Declaración visible de independencia (*"SANVIA es una plataforma informativa independiente; no representa al MINSA ni a SUSALUD"*).
   - Aviso no clínico (*"Esta información es orientativa y no sustituye la evaluación médica presencial ni los servicios de emergencia"*).
   - Aviso de frescura y límites del directorio (*"Datos basados en RENIPRESS [fecha de corte]; la disponibilidad real de vacunas, horarios y atención debe confirmarse directamente con el establecimiento"*).
4. **Higiene obligatoria sobre RENIPRESS:** Mostrar en la vista ciudadana únicamente establecimientos con `ESTADO = 'ACTIVO'`, señalar explícitamente cuando un establecimiento carece de ubicación geográfica verificada y no mostrar teléfonos placeholder como confirmados.

---

## 11. Evaluación de la licencia del software SANVIA (`DEC-11`)

> **Estado de `DEC-11`:** **`PENDIENTE DE APROBACIÓN EXPRESA DEL PROPIETARIO`.** No se selecciona ni se crea archivo `LICENSE` en este bloque. Esta evaluación cubre únicamente el **código fuente del software SANVIA** (los datos ingeridos conservan sus propias licencias, como `ODC-By`, y la documentación puede licenciarse por separado si se desea).

### 11.1 Comparativa de licencias OSS reconocidas (verificadas en OSI / FSF)

| Criterio | **MIT** ([opensource.org/license/mit](https://opensource.org/license/mit)) | **Apache-2.0** ([opensource.org/license/apache-2.0](https://opensource.org/license/apache-2.0)) | **AGPL-3.0** ([gnu.org/licenses/agpl-3.0](https://www.gnu.org/licenses/agpl-3.0.en.html)) |
| :--- | :--- | :--- | :--- |
| **Tipo** | Permisiva minimalista | Permisiva moderna y explícita | Copyleft fuerte (incluye uso en red/SaaS) |
| **Distribución y modificaciones** | Permite redistribuir y modificar libremente, incluso en proyectos propietarios | Permite redistribuir y modificar libremente, exigiendo documentar cambios en archivos modificados y preservar archivo `NOTICE` | Permite redistribuir y modificar, pero **obliga a licenciar toda obra derivada bajo AGPL-3.0** |
| **Uso en servicios alojados (SaaS/web)** | Sin obligación de publicar código fuente modificado | Sin obligación de publicar código fuente modificado | **Sí exige ofrecer el código fuente completo modificado** a cualquier usuario que interactúe con el servicio en red (Sec. 13) |
| **Obligaciones de atribución** | Preservar aviso de copyright y texto de licencia | Preservar copyright, licencia, aviso `NOTICE` y marcas de cambios; excluye uso indebido de marcas | Preservar copyright, avisos, licencia completa y fuente correspondiente |
| **Patentes** | **No contiene cláusula expresa de concesión ni represalia de patentes** | **Concesión expresa de licencia de patentes** por contribuyentes + cláusula defensiva de terminación ante litigio de patentes | **Concesión expresa de patentes** y cláusula defensiva (Sec. 11) |
| **Compatibilidad con dependencias OSS** | Máxima compatibilidad (con casi cualquier licencia OSS) | Muy alta (compatible con MIT, BSD, GPLv3/AGPLv3; **incompatible con GPLv2-only**) | Compatible hacia arriba con MIT/BSD/Apache-2.0, pero **impide que terceros integren código de SANVIA en sistemas bajo licencias permisivas o propietarias** |
| **Relación con datos (`ODC-By` / `ODbL`)** | Independiente de los datos (solo cubre código) | Independiente de los datos (solo cubre código) | Independiente de los datos; obliga a abrir el software servidor si un tercero despliega una variante |
| **Gobernanza, independencia y sostenibilidad** | Facilita máxima adopción por entidades públicas/ONGs, pero no protege frente a uso de marca ni apropiación cerrada | **Excelente equilibrio** para tecnología cívica/pública: facilita adopción institucional (gobiernos/ONGs/academia), protege marca y patentes, y reduce fricción de contribución | Protege contra apropiación comercial cerrada en la nube, pero **puede disuadir adopción institucional o contribuciones** de entidades con políticas anti-AGPL |

### 11.2 Recomendación argumentada (sujeta a decisión del propietario)
1. **Recomendación principal: `Apache-2.0`.** Para una plataforma cívica de salud pública que busca **adopción institucional, transparencia, contribuciones comunitarias y claridad jurídica**, `Apache-2.0` supera a `MIT` al incluir concesión explícita de patentes, protección contra uso no autorizado de marcas/nombres (clave para preservar la independencia de la marca SANVIA) y requisito explícito de documentar modificaciones, sin la fricción institucional que suele generar `AGPL-3.0`.
2. **Alternativa válida según estrategia del propietario: `AGPL-3.0`.** Recomendable **únicamente** si el objetivo estratégico prioritario del propietario es impedir que terceros tomen SANVIA, lo modifiquen y lo operen como servicio web/SaaS cerrado sin devolver las mejoras a la comunidad (aceptando a cambio mayor barrera de adopción por algunas organizaciones).
3. **Alternativa simple: `MIT`.** Solo preferible si se busca la mínima complejidad textual, asumiendo ausencia de cláusulas explícitas de patentes y marcas.
4. **Nota complementaria:** La licencia del código (`DEC-11`) debe revisarse junto con la política de uso de marca/nombre SANVIA y la licencia de documentación propia (p. ej., evaluar CC BY 4.0 o similar en F2 si se desea abrir la documentación editorial).

---

## 12. Matriz consolidada de riesgos y cumplimiento

| Fuente o materia | Evidencia | Condición o restricción | Riesgo | Clasificación | Acción recomendada |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Protección de datos personales (MVP ciudadano)** | Ley N.° 29733 y D.S. N.° 016-2024-JUS (`gob.pe/anpd`) | Datos de salud son sensibles; incidentes notificables en 48 h; deber de información y seguridad | **Crítico** *(si se capturan datos)* | **`VERIFICADO`** | Diseñar MVP **sin cuentas ciudadanas, sin almacenar consultas personales ni geolocalización del usuario** y sin analítica invasiva. |
| **RENIPRESS CSV (`SRC-01` vs `SRC-02`)** | PNDA declara `ODC-By`; `datos.susalud.gob.pe` declara `PDDL` (`INV-01`) | Atribución obligatoria bajo `ODC-By`; HTTP sin TLS en `SRC-02` | **Bajo** *(en CSV)* | **`PARCIALMENTE VERIFICADO`** | Usar `SRC-01` (HTTPS + XML DCAT) cumpliendo estrictamente atribución `ODC-By`; opcionalmente pedir aclaración formal a SUSALUD. |
| **RENIPRESS fotografías (`IMAGEN_1..3`)** | URLs en `app20.susalud.gob.pe:8080`; D.L. N.° 822 Art. 5 | Sin licencia verificada sobre fotografías; servidor HTTP sin TLS | **Alto** | **`NO VERIFICADO`** | **No descargar ni redistribuir fotografías** de IPRESS hasta contar con autorización/licencia expresa. |
| **Gob.pe MINSA normas e informes (`SRC-04`)** | `D.L. 822` Art. 9.b (normas excluidas); `gob.pe/robots.txt`; `gob.pe/terminos` `404` | Respetar integridad/fuente en normas; guías/informes pueden tener derechos; sin API/RSS; respetar `robots.txt` | **Medio** | **`PARCIALMENTE VERIFICADO`** / **`REQUIERE ASESORÍA LEGAL`** | Conservar metadatos + URL oficial + enlace a PDF; consultar asesoría legal antes de almacenar/indexar copias locales de guías/PDFs. |
| **REUNIS (`SRC-08`)** | Pie de página `© Derechos Reservados 2026` y Power BI embebido (`INV-01`) | Sin licencia abierta; extracción masiva no autorizada | **Alto** | **`VERIFICADO`** | **Descartar extracción automatizada**; usar solo datasets abiertos equivalentes en PNDA. |
| **GEOMINSA / GeoRIS (`SRC-05`) y GEOIDEP (`SRC-07`)** | ArcGIS REST/WMS sin licencia declarada; D.S. 069-2011-PCM sin licencia única (`INV-01`) | Acceso técnico público ≠ permiso de descarga/redistribución; mapas protegidos por D.L. 822 Art. 5 | **Alto** | **`NO VERIFICADO`** | **No ingestar capas en F3** hasta confirmar licencia por escrito o identificar equivalente con licencia abierta en `INV-03`. |
| **DIGEMID Observatorio (`SRC-14`)** | Portal interactivo sin API ni dataset en PNDA (`INV-01`); Ley N.° 30096 | Prohibido scraping no autorizado o elusión de controles | **Alto** | **`NO VERIFICADO`** | **No usar en F3**; evaluar consulta institucional o solicitud bajo Ley N.° 27806 en fase posterior. |
| **OSM / Cartografía y Geocodificación** | `ODbL 1.0`, `OSM Tile Usage Policy`, `OSM Nominatim Usage Policy` | *Share-Alike* en bases derivadas; prohibido bulk geocoding/alto tráfico sobre servidores comunitarios gratuitos | **Medio-Alto** | **`VERIFICADO`** | Separar licencias (software vs datos vs servicio); evaluar geocodificador/tiles autohospedados o proveedor con licencia clara en `INV-03`. |
| **Responsabilidad sanitaria y piloto rabia** | Ley N.° 26842, CP Art. 290, CC Art. 1969, `NTS 131-MINSA/2017` + `RM 1176-2023-MINSA` | Prohibido diagnóstico, triaje excluyente o prescripción; riesgo vital en rabia y por IPRESS inactivas (`25.52%`) | **Crítico** | **`PARCIALMENTE VERIFICADO`** / **`REQUIERE ASESORÍA LEGAL`** | Revisión profesional sanitaria obligatoria, confirmación de vigencia total de NTS, descargos visibles y filtrado estricto `ESTADO='ACTIVO'`. |
| **Datos de contacto públicos en `source-inventory.md`** | Auditoría `2026-12-02`: correo nominal PNDA y teléfono repetido RENIPRESS | Principio de minimización en repositorio público | **Bajo** | **`VERIFICADO`** | Anonimizar/enmascarar ambos valores en una tarea autorizada antes de publicar cambios en GitHub. |
| **Licencia del software (`DEC-11`)** | `license: null` en GitHub; comparativa MIT / Apache-2.0 / AGPL-3.0 | Repositorio público sin licencia = "todos los derechos reservados" por defecto | **Alto** | **`PENDIENTE`** *(aprobación del propietario)* | Decisión del propietario en `DEC-11` (recomendación principal: `Apache-2.0`). |

---

## 13. Recomendaciones operativas para SANVIA

### Qué PUEDE hacer SANVIA desde F3 (con base verificada)
- Ingerir, transformar, almacenar y publicar datos derivados del **CSV mensual de RENIPRESS (`SRC-01`)** con **atribución explícita `ODC-By` a SUSALUD/RENIPRESS**, fecha de corte, filtrado ciudadano `ESTADO = 'ACTIVO'` y corrección del mapeo `NORTE = Latitud`, `ESTE = Longitud`.
- Ingerir conjuntos `ODC-By` verificados individualmente en PNDA (ej. vigilancia epidemiológica `SRC-06` **únicamente para salidas agregadas**, nunca registros individuales).
- Indexar y publicar **metadatos factuales propios** (número, título, fecha, entidad, URL oficial) y **enlaces directos** a normas oficiales de `Gob.pe` (`SRC-04`), respetando `robots.txt` y tasas bajas de consulta.
- Operar flujos de orientación ciudadana **anónimos y sin almacenamiento de datos personales** (MVP sin cuentas ciudadanas ni persistencia de consultas).

### Qué PUEDE hacer SANVIA SOLO BAJO CONDICIONES
- Publicar orientación informativa para el **piloto de mordeduras de animales / rabia**: únicamente tras (a) verificar vigencia completa de `NTS N.° 131-MINSA/2017/DGIESP` y modificatorias, (b) aprobación escrita por profesional sanitario habilitado, (c) avisos visibles de no sustitución médica/emergencias y (d) validación legal de los textos de descargo.
- Usar **OpenStreetMap**: cumpliendo atribución `ODbL`, sin usar tiles/Nominatim comunitarios para geocodificación masiva o alto tráfico, y manteniendo clara la frontera entre base derivada y base colectiva.
- Habilitar formularios de contacto, reporte de errores o cuentas administrativas (F7): únicamente implementando aviso de privacidad (Art. 18 Ley 29733), medidas de seguridad, procedimiento de incidentes en 48 h y registro de banco de datos ante la ANPD si corresponde (`D.S. N.° 016-2024-JUS`).

### Qué REQUIERE autorización o confirmación previa
- Ingerir y almacenar capas vectoriales de **GEOMINSA/GeoRIS (`SRC-05`)** o archivos ZIP de **GEOIDEP/GeoPerú (`SRC-07`)** (incluyendo polígonos distritales INEI/IGN): requiere verificar licencia o confirmación de la entidad emisora.
- Conservar localmente y procesar con OCR copias completas de **PDFs de guías/informes institucionales (`Gob.pe`, `BVS`, `CDC`)** para búsqueda de texto completo: requiere validación legal sobre alcances del D.L. N.° 822.
- Definir e incorporar la licencia del repositorio (**`DEC-11`**): requiere aprobación expresa del propietario.

### Qué NO debe realizar SANVIA todavía
- **No** extraer ni redistribuir datos de **REUNIS (`SRC-08`)** (`© Derechos Reservados 2026`).
- **No** hacer scraping de **DIGEMID Observatorio de Precios (`SRC-14`)** ni de portales regionales sin términos claros (`SRC-15`).
- **No** descargar ni redistribuir las fotografías **`IMAGEN_1..3`** de RENIPRESS.
- **No** emitir diagnósticos, puntuaciones clínicas de riesgo ni recomendaciones de no vacunación en el piloto de rabia.
- **No** recolectar datos personales/sensibles de salud de ciudadanos por conveniencia técnica.

---

## 14. Decisiones pendientes e impacto en el registro

Esta investigación aporta insumos verificados pero **no resuelve ni cierra** ninguna decisión pendiente:
- **`DEC-11` (Licencia del software):** Evaluada (MIT / Apache-2.0 / AGPL-3.0; recomendación principal: `Apache-2.0`). **Permanece `PENDIENTE` de aprobación expresa del propietario.**
- **`DEC-12` (Política de publicación y validación):** Requiere incorporar el flujo de revisión sanitaria profesional, descargos obligatorios y verificación periódica de vigencia normativa antes de F2.
- **`DEC-13` (Conservación de documentos y datos):** Requiere adoptar formalmente el patrón conservador (metadatos + URL + hash para copias legítimas; sin redistribución de PDFs/fotos sin licencia) y validar con asesoría legal el alcance del procesamiento OCR transitorio.
- **`DEC-05`, `DEC-06`, `DEC-07`, `DEC-08` y `DEC-14`:** Deben incorporar las restricciones de `robots.txt`, `Ley 30096`, `ODbL`/políticas OSM y las licencias no verificadas de `GEOMINSA`/`GEOIDEP` en `INV-02` e `INV-03`.
- **Nota de gobernanza documental:** En estricto cumplimiento del alcance de `F1-02` (crear únicamente `docs/research/legal-research.md`), no se modificaron `ROADMAP.md`, `CHANGELOG.md`, `decision-register.md` ni `source-inventory.md`; su sincronización queda registrada como pendiente controlada.

---

## 15. Cuestiones que requieren asesoría legal humana

Ninguno de los siguientes puntos debe darse por cerrado mediante investigación técnica automatizada:
1. **Alcance del procesamiento OCR e indexación interna de PDFs estatales (D.L. N.° 822):** Confirmar si almacenar copias privadas temporales/permanentes de guías técnicas e informes del MINSA (`Gob.pe` / `BVS` / `CDC`) exclusivamente para búsqueda/extracción interna sin redistribuir el PDF completo requiere autorización expresa.
2. **Vigencia consolidada y responsabilidad del piloto de rabia humana:** Verificar mediante SPIJ/MINSA que no existan modificatorias posteriores a `RM N.° 1176-2023-MINSA` sobre `NTS N.° 131-MINSA/2017/DGIESP`, y validar la redacción jurídica de los descargos de responsabilidad no clínica (frontera con Ley N.° 26842, CP Art. 290, CC Art. 1969 y eventual aplicabilidad de Ley N.° 29571).
3. **Aplicación exacta del `D.S. N.° 016-2024-JUS` a SANVIA:** Validar según la forma jurídica real del proyecto (iniciativa personal, asociación, entidad) las obligaciones de registro de bancos de datos, tratamiento de logs/IP, uso de datos de contacto de consultorios unipersonales en RENIPRESS y aplicabilidad del Oficial de Datos Personales.
4. **Licenciamiento de fuentes sin declaración explícita (`GEOMINSA`, `GEOIDEP/INEI/IGN`, `Gob.pe`, `IMAGEN_1..3`):** Confirmar si procede consulta formal por escrito o solicitud de acceso/reutilización ante MINSA (OGTI/DGAIN), SUSALUD y PCM-SGTD.
5. **Interacción `ODbL` (OpenStreetMap) + `ODC-By` (RENIPRESS):** Validar antes de F4 que cualquier eventual enriquecimiento geocodificado no genere obligaciones no deseadas de *Share-Alike* incompatibles con el modelo de publicación elegido.
6. **Validación final de `DEC-11` y protección del nombre SANVIA:** Confirmar la licencia definitiva elegida por el propietario y el aviso de independencia institucional frente al Estado peruano.

---

## 16. Referencias y fuentes consultadas

*Todas las URLs fueron verificadas directamente con respuesta HTTP `200` el **2026-12-02**, salvo aquellas marcadas expresamente como consultadas en `INV-01` (`2026-12-01`).*

### Normativa peruana primaria (Gob.pe)
1. **Ley N.° 29733** — Ley de Protección de Datos Personales (`2011-07-03`): https://www.gob.pe/institucion/congreso-de-la-republica/normas-legales/243470-29733
2. **D.S. N.° 016-2024-JUS** — Reglamento de la Ley N.° 29733 (`2024-11-30`): https://www.gob.pe/institucion/anpd/normas-legales/6554453-16-2024-jus
3. **ANPD** — Autoridad Nacional de Protección de Datos Personales: https://www.gob.pe/anpd
4. **D.S. N.° 021-2019-JUS** — TUO de la Ley N.° 27806 (`2019-12-10`): https://www.gob.pe/institucion/minjus/normas-legales/1434443-021-2019-jus
5. **D.S. N.° 007-2024-JUS** — Reglamento de la Ley N.° 27806 (`2024-05-16`): https://www.gob.pe/institucion/antaip/normas-legales/5579109-007-2024-jus
6. **D.L. N.° 1412** — Ley de Gobierno Digital (`2018-09-13`): https://www.gob.pe/institucion/pcm/normas-legales/289706-1412
7. **D.S. N.° 029-2021-PCM** — Reglamento de la Ley de Gobierno Digital (`2021-02-19`): https://www.gob.pe/institucion/pcm/normas-legales/1705101-029-2021-pcm
8. **D.S. N.° 016-2017-PCM** — Estrategia y Modelo de Datos Abiertos Gubernamentales (`2017-02-12`): https://www.gob.pe/institucion/pcm/normas-legales/292314-016-2017-pcm
9. **D.U. N.° 006-2020** — Sistema Nacional de Transformación Digital (`2020-01-09`): https://www.gob.pe/institucion/pcm/normas-legales/395320-006-2020
10. **D.U. N.° 007-2020** — Marco de Confianza Digital (`2020-01-09`): https://www.gob.pe/institucion/pcm/normas-legales/395322-007-2020
11. **D.S. N.° 157-2021-PCM** — Reglamento del D.U. N.° 006-2020 (`2021-09-25`): https://www.gob.pe/institucion/pcm/normas-legales/2174363-157-2021-pcm
12. **D.S. N.° 085-2023-PCM** — Política Nacional de Transformación Digital al 2030 (`2023-07-28`): https://www.gob.pe/institucion/pcm/normas-legales/4471543-085-2023-pcm
13. **RM N.° 049-2026-PCM** — Estrategia Nacional de Gobierno de Datos 2026–2030 (`2026-02-13`): https://www.gob.pe/institucion/pcm/normas-legales/7739698-049-2026-pcm
14. **D.S. N.° 069-2011-PCM** — Creación del Portal GEOIDEP (`2011-07-27`): https://www.gob.pe/institucion/pcm/normas-legales/292464-069-2011-pcm
15. **D.L. N.° 822** — Ley sobre el Derecho de Autor: https://www.gob.pe/institucion/pcm/normas-legales/1670023-822 (autoridad competente: https://www.gob.pe/indecopi)
16. **Ley N.° 30096** — Ley de Delitos Informáticos (`2013-10-21`): https://www.gob.pe/institucion/congreso-de-la-republica/normas-legales/239569-30096
17. **Ley N.° 26842** — Ley General de Salud (`1997-07-15`): https://www.gob.pe/institucion/minsa/normas-legales/256661-26842
18. **RM N.° 024-2017-MINSA** — Aprueba NTS N.° 131-MINSA/2017/DGIESP sobre Rabia Humana (`2017-01-17`): https://www.gob.pe/institucion/minsa/normas-legales/190520-024-2017-minsa
19. **RM N.° 1176-2023-MINSA** — Modifica numerales 6.2.1 y 6.2.4 de la NTS N.° 131-MINSA/2017/DGIESP (`2023-12-30`): https://www.gob.pe/institucion/minsa/normas-legales/4985944-1176-2023-minsa
20. **Ley N.° 29571** — Código de Protección y Defensa del Consumidor (`2010-09-02`): https://www.gob.pe/institucion/indecopi/normas-legales/1244218-29571

### Licencias abiertas, cartografía y software (textos oficiales)
21. **ODC-By 1.0:** https://opendatacommons.org/licenses/by/1-0/
22. **ODC PDDL 1.0:** https://opendatacommons.org/licenses/pddl/1-0/
23. **ODC ODbL 1.0:** https://opendatacommons.org/licenses/odbl/1-0/
24. **OpenStreetMap Copyright and License:** https://www.openstreetmap.org/copyright
25. **OSM Tile Usage Policy:** https://operations.osmfoundation.org/policies/tiles/
26. **OSM Nominatim Usage Policy:** https://operations.osmfoundation.org/policies/nominatim/
27. **Leaflet License (BSD-2-Clause):** https://raw.githubusercontent.com/Leaflet/Leaflet/main/LICENSE
28. **MIT License (OSI):** https://opensource.org/license/mit
29. **Apache License 2.0 (OSI):** https://opensource.org/license/apache-2.0
30. **GNU AGPL-3.0 (OSI / FSF):** https://opensource.org/license/agpl-3-0 y https://www.gnu.org/licenses/agpl-3.0.en.html

### Entradas del repositorio verificadas (`INV-01` — `2026-12-01`)
31. [docs/research/source-inventory.md](./source-inventory.md)
32. [Metadato DCAT XML oficial de RENIPRESS en PNDA](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml) *(copia local `renipress-dcat-metadata.xml` excluida del respaldo público por redistribución pendiente de autorización)*
33. [docs/research/source-samples/renipress-comparison-2026-10-vs-11.json](./source-samples/renipress-comparison-2026-10-vs-11.json)
