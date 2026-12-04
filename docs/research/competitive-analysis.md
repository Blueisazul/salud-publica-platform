# Análisis Competitivo y de Productos Existentes — SANVIA (F1-05 / INV-05)

- **Proyecto:** SANVIA
- **Fase / Bloque:** F1 — `F1-05` (Tarea del roadmap: `INV-05 — Análisis competitivo`)
- **Prioridad:** P1
- **Fecha de verificación directa:** 2026-12-02
- **Estrategia evaluada:** *OSS-first* (`[INTEGRACIÓN_OSS]` como enfoque evaluado, **sin instalación ni integración efectiva**).
- **Documentos base inspeccionados:** [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), [ROADMAP.md](../../ROADMAP.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [decision-register.md](../decisions/decision-register.md), [BLOCK-00-repository-audit.md](../audits/BLOCK-00-repository-audit.md), [source-inventory.md](./source-inventory.md), [legal-research.md](./legal-research.md), [oss-evaluation.md](./oss-evaluation.md) y [geospatial-research.md](./geospatial-research.md).

---

## 1. Resumen ejecutivo

Este análisis evalúa plataformas peruanas (públicas y privadas), el caso de referencia **Convocatorias de Trabajo**, cuatro referentes internacionales (`NHS.uk`, `Healthdirect Australia`, `CNES Brasil` y `GOV.UK`) y soluciones OSS reutilizables de alto nivel para responder con objetividad qué está ya cubierto, qué vacíos reales justifican a SANVIA, qué conviene reutilizar y qué **no** debería desarrollarse.

### Conclusiones principales (sin sesgo)
1. **Ambigüedad documentada sobre *Convocatorias de Trabajo*:** La búsqueda en todos los documentos del repositorio y el historial Git arrojó **`0` menciones** previas (discrepancia frente al enunciado del bloque). Se identificó como candidato principal en el Perú a **`convocatoriasdetrabajo.com`** (junto con homónimos como `convocatoriasperu.net.pe`, `convocatoriascas.com` y el portal estatal `talentoperu.servir.gob.pe`, que presentó *timeout*). Su principal lección transferible es la **arquitectura de agregación con fichas legibles por departamento/entidad y enlace directo al PDF oficial sin re-alojarlo**; en cambio, su modelo publicitario y su ausencia de revisión profesional/trazabilidad de calidad **no son transferibles al ámbito sanitario**.
2. **Qué YA está cubierto mejor por soluciones existentes en Perú (no replicar):**
   - La **orientación clínica o telefónica 24/7 con profesionales** está cubierta gratuitamente por la **Línea 113 Salud / Infosalud** y **Teleatiendo (MINSA)** → SANVIA debe **enlazarlos/derivar**, nunca competir con ellos.
   - Las **citas médicas, recetas y afiliación nominal** están cubiertas por **EsSalud (`MiConsulta` / `¿Dónde me atiendo?`)** y **SIS** → deliberadamente **fuera de alcance**.
   - La **comparación de precios de medicamentos en farmacias/boticas** está cubierta por el **Observatorio de Precios DIGEMID** → solo enlazable (sin scraping no autorizado).
   - El **registro administrativo legal de IPRESS** corresponde a **SUSALUD / RENIPRESS** → SANVIA no crea un registro paralelo, sino una capa ciudadana trazable sobre el dato oficial `ODC-By`.
3. **Vacíos reales que justifican a SANVIA (hipótesis funcionales respaldadas por `F1-01` y `F1-04`):** Ninguna plataforma peruana pública actual combina en una experiencia ciudadana accesible: (a) **directorio nacional de establecimientos con confianza geográfica explícita** (exponiendo que `25.71%` de activos en RENIPRESS no tienen coordenadas, `2,123` están en `483` clústeres duplicados y `20` se desvían `>500 km`), (b) **vínculo directo entre procedimientos de orientación revisados y las normas vigentes del MINSA** (inspirado en el patrón de fecha de revisión de `NHS.uk`), y (c) **trazabilidad visible de fuente, fecha de corte y límites**.
4. **Oportunidades clave de reutilización OSS para evaluar en F2:** Además del stack evaluado en `F1-03`/`F1-04`, se identificaron soluciones maduras compatibles con `Django` como **`Wagtail 8.1`** (`BSD-3-Clause`, CMS editorial con moderación, aprobaciones, revisiones y biblioteca documental), **`django-simple-history 3.13.0`** (`BSD`), **`django-reversion 6.5.2`** (`BSD`) y **`django-fsm-2 4.3.0`** (`MIT`). Por el contrario, **`Directus 12.7.0`** queda descartado por su licencia no-OSI (`Monospace Sustainable Core License 1.0`), y **`CKAN`** (`AGPL-3.0`) y **`Paperless-ngx`** (`GPL-3.0`) se descartan por sobredimensionamiento y copyleft fuerte.

---

## 2. Alcance, continuidad y metodología

- **Continuidad verificada (`2026-12-02`):** Se comprobó rama `main` @ `d48edbf` sin cambios no relacionados alterados, y se confirmó que `docs/research/competitive-analysis.md` no existía. No se repitieron investigaciones de fuentes (`F1-01`), legales (`F1-02`), OSS base (`F1-03`) ni geoespaciales (`F1-04`); sus resultados se integran como evidencia heredada.
- **Niveles de evidencia aplicados:** Se distingue explícitamente entre **evidencia directa** (inspección HTTP/HTML/PyPI/npm/`LICENSE` ejecutada el `2026-12-02`), **información declarada por el proveedor**, **inferencia**, **hipótesis** (escenarios ciudadanos sin entrevistas aún) e **información no verificada**.

---

## 3. Análisis del caso de referencia: Convocatorias de Trabajo

### 3.1 Desambiguación y discrepancia documental (`Evidencia directa`)
- **Hallazgo de auditoría interna:** Una búsqueda exhaustiva de `convocatoria` en todos los archivos del repositorio (incluyendo `ROADMAP.md`, `PROJECT_CONTEXT.md` y auditorías F0/F1) y en `git log --all` devolvió **`0` coincidencias**. Por tanto, la referencia a **Convocatorias de Trabajo** no figura aún en el `ROADMAP.md` versionado en el repositorio (proviene presumiblemente de documentación externa del proyecto).
- **Plataformas homónimas identificadas en el Perú (ambigüedad documentada):**
  1. **`convocatoriasdetrabajo.com`** *(candidato principal analizado abajo)* — Portal agregador privado muy difundido en Perú que centraliza ofertas públicas (CAS, D.L. 728, 276, prácticas) y privadas.
  2. **`convocatoriasperu.net.pe`** y **`convocatoriascas.com`** — Agregadores peruanos independientes con nombres similares y modelo parecido (no inspeccionados en detalle para no mezclar características).
  3. **Talento Perú — SERVIR (`https://talentoperu.servir.gob.pe/`)** — Plataforma oficial estatal de difusión de ofertas públicas (presentó ***timeout*** al consultarla el `2026-12-02`).
- **Qué evidencia desambiguaría definitivamente:** Confirmación explícita del propietario indicando la URL exacta de la plataforma que desea usar como referencia funcional. Las observaciones siguientes corresponden **exclusivamente** a **`https://www.convocatoriasdetrabajo.com/`**.

### 3.2 Estudio de `https://www.convocatoriasdetrabajo.com/` (consultado el `2026-12-02`)

| Atributo | Análisis basado en observación directa e inferencia delimitada |
| :--- | :--- |
| **Propuesta de valor** | *Observación directa:* Centraliza y traduce en fichas legibles las convocatorias de empleo público dispersas en cientos de portales institucionales del Perú (`CONVOCATORIAS DE TRABAJO 2026 - EMPLEOS PERÚ - CAS - PRACTICAS`). |
| **Público objetivo** | Ciudadanos/postulantes peruanos que buscan empleo en el sector público (ministerios, gobiernos regionales, municipalidades, **redes de salud**, empresas estatales). |
| **Problema que resuelve** | Alta fragmentación de los portales institucionales y baja disponibilidad/usabilidad de portales oficiales (evidenciada el `2026-12-02` con el *timeout* de `talentoperu.servir.gob.pe`). |
| **Fuentes y adquisición** | *Observación directa:* En la ficha inspeccionada (`oferta-de-empleo-...-91615.html`, AMAG), enlaza a dos PDFs oficiales alojados directamente en el servidor de la entidad (`amag.edu.pe/.../Cronograma...pdf` y `Convocatoria...pdf`). *Inferencia:* Combina recolección/curación periódica de portales institucionales sin API estatal unificada. |
| **Frecuencia de actualización** | *Observación directa:* Publicaciones fechadas al mes en curso (`diciembre 2026`); frecuencia exacta diaria/horaria `No verificada`. |
| **Buscador, filtros y organización** | *Observación directa:* Buscador en portada + índices directos por **departamento** (`buscar-trabajos-en-AMAZONAS-1.html`, `AREQUIPA`, `CALLAO`, `CUSCO`, etc., `654` menciones departamentales en portada) y por **tipo de entidad** (incluso `bolsa-trabajo-en-redes-de-salud-21.html` y `bolsa-trabajo-en-GOBIERNOS-REGIONALES-7.html`). |
| **Fichas de detalle y enlaces fuente** | *Observación directa:* URL descriptiva con ID numérico, encabezado claro (`H1`) y **enlaces directos a los PDFs oficiales de cronograma y bases en la entidad emisora** (no re-aloja el PDF institucional). |
| **Experiencia móvil y accesibilidad** | *Observación directa:* Incluye `<meta name="viewport">` (`mobile_vp=True`); cumplimiento de accesibilidad WCAG `No verificado`. |
| **Transparencia, atribución y monetización** | *Observación directa:* Contiene referencias a aviso legal/privacidad e identifica a la entidad convocante; **monetizado mediante Google AdSense** (`googlesyndication`/`adsbygoogle` detectado en HTML). |
| **Tecnologías y licencias** | *Observación directa:* Sitio propietario con rutas `.php`/`.html` estáticas amigables para SEO; licencia de software cerrada (`No verificada`, no es OSS). |
| **Fortalezas** | Navegación territorial inmediata por departamento, URLs indexables, estructura repetible de fichas y enlace directo a documentos oficiales de respaldo. |
| **Debilidades** | Ruido publicitario (AdSense), riesgo de enlaces rotos o convocatorias cerradas sin actualización inmediata, y ausencia de métricas verificables de calidad o gobernanza editorial formal. |
| **Adoptable conceptualmente por SANVIA** | (1) **Navegación territorial rápida por departamento/distrito**, (2) **fichas estandarizadas** que simplifican información estatal dispersa, y (3) **patrón de enlace directo al PDF oficial en la entidad** (coincidente con la recomendación conservadora de `F1-02`). |
| **NO transferible al ámbito sanitario** | (1) Monetización con anuncios invasivos (daña confianza ciudadana y privacidad), (2) publicación sin revisión profesional ni fechas de caducidad/vigencia explícitas, y (3) tolerancia a errores de dirección/disponibilidad (en empleo un error cuesta un trámite; en rabia/urgencias cuesta vidas). |

---

## 4. Mapeo del ecosistema peruano

### 4.1 Directorios y registros sanitarios
- **SUSALUD / RENIPRESS (`gob.pe/susalud`, PNDA `SRC-01`):** Es la autoridad y registro legal de establecimientos públicos y privados (`27,101` activos al `30-11-2026`). **Qué ofrece:** Padrón oficial nacional `ODC-By` mensual. **Qué NO ofrece:** Interfaz ciudadana moderna y móvil, filtros de confianza geográfica, depuración de `483` clústeres de coordenadas duplicadas, ni relación entre establecimientos y procedimientos de atención. *No debe confundirse el registro administrativo oficial con una plataforma de orientación ciudadana.*
- **GEOMINSA / GeoRIS (`geominsa.minsa.gob.pe`):** Visor ArcGIS Enterprise del MINSA (`RIS`, `293` CSMC, `RENIPRESS_PERU`). **Qué ofrece:** Capas temáticas ricas para gestión técnica. **Qué NO ofrece:** Usabilidad móvil simple para un ciudadano en urgencia, transparencia sobre licencias (`NO VERIFICADA`) ni explicación de límites de calidad.
- **EsSalud `¿Dónde me atiendo?` (`dondemeatiendo.essalud.gob.pe`, HTTP `200`):** Servicio oficial exclusivo para asegurados de EsSalud que consulta centro asignado por DNI. **Fuera de alcance de SANVIA** (requiere datos personales/DNI y afiliación); solo conviene mencionarlo o enlazarlo para asegurados EsSalud.

### 4.2 Información y orientación sanitaria
- **MINSA / Gob.pe (`gob.pe/minsa`, `/normas-legales`, `/informes-publicaciones`):** Canal oficial de normas técnicas, resoluciones ministeriales y campañas. **Limitaciones verificadas (`F1-01`/`F1-02`):** Dispersión entre decenas de miles de resoluciones administrativas y normas técnicas, ausencia de indicador estructurado de vigencia/derogación, PDFs extensos/escaneados y falta de conexión directa entre una guía ciudadana y los establecimientos cercanos.
- **Línea 113 Salud — Infosalud (MINSA):** Servicio estatal gratuito **24/7** por teléfono (`113`), WhatsApp/Telegram y correo con profesionales multidisciplinarios (medicina, vacunación, salud mental, SIS, SUSALUD). **Juicio objetivo:** **Cubre mejor que cualquier sitio web la orientación personalizada y el contacto humano inmediato.** SANVIA **no debe competir** con la Línea 113, sino **destacarla prominentemente como canal oficial de derivación**.
- **BVS MINSA (`bvs.minsa.gob.pe`) y portales regionales DIRIS/DIRESA/GERESA:** BVS orienta a público técnico/académico (`repositorio.minsa.gob.pe` presentó *timeout* en `F1-01`); los portales regionales presentan heterogeneidad extrema (`F1-01`: timeouts en portales propios, slugs no uniformes en Gob.pe).

### 4.3 Acceso a servicios de salud (frontera de alcance de SANVIA)
- **MINSA Teleatiendo (`teleatiendo.minsa.gob.pe`, HTTP `200`):** Teleorientación y telemonitoreo clínico oficial → **Deliberadamente FUERA DE ALCANCE** (SANVIA no brinda atención médica).
- **EsSalud MiConsulta (`miconsulta.essalud.gob.pe`, HTTP `200`) y consulta nominal SIS:** Citas médicas, recetas y estado personal de seguro → **FUERA DE ALCANCE** (tratamiento de datos personales/clínicos).
- **DIGEMID Observatorio de Precios (`opm-digemid.minsa.gob.pe`):** Búsqueda nacional de precios de medicamentos en farmacias/boticas → **Ya cubierto oficialmente; NO replicar ni raspar** (`F1-02`), solo enlazar cuando sea pertinente.
- **Plataformas privadas transaccionales** (directorios de citas médicas privadas / clínicas): Orientadas a médicos particulares y reserva comercial pagada; no cubren el sistema público (MINSA/GORE/EsSalud) ni normas técnicas ni trazabilidad oficial.

### 4.4 Plataformas de datos y mapas
- **PNDA (`datosabiertos.gob.pe`):** Infraestructura de publicación de archivos abiertos (`ODC-By` en RENIPRESS, vigilancia CDC, límites IGN), pero dirigida a analistas/desarrolladores, no a ciudadanos comunes.
- **GeoPerú (`visor.geoperu.gob.pe`) / GEOIDEP (`geoidep.gob.pe`) / REUNIS (`minsa.gob.pe/reunis/`):** Orientadas a gestión pública e indicadores estadísticos (Power BI en REUNIS con `© Derechos Reservados 2026`; licencias `NO VERIFICADA` en GeoPerú/GEOIDEP).

---

## 5. Referencias internacionales pertinentes (verificadas el `2026-12-02`)

| Producto | País y responsable | URL oficial (HTTP `200` el `2026-12-02`) | Qué estudiar / lección concreta para SANVIA | Limitación / diferencia |
| :--- | :--- | :--- | :--- | :--- |
| **NHS.uk (Services & Health A to Z)** | Reino Unido — NHS England | [nhs.uk/nhs-services/](https://www.nhs.uk/nhs-services/) y [nhs.uk/conditions/rabies/](https://www.nhs.uk/conditions/rabies/) | **Referente de oro en gobernanza editorial:** en la propia página de rabia muestra explícitamente **`Page last reviewed: 03 August 2026`** y **`Next review due: 03 August 2029`**, lenguaje llano, separación clara de urgencias (`999`/`111`) y diseño móvil accesible. | Entidad estatal con presupuesto clínico propio y servicios integrados en tiempo real (SANVIA es independiente y solo informativa). |
| **Healthdirect Australia (Service Finder)** | Australia — Healthdirect Australia (Gobierno Australiano) | [healthdirect.gov.au/australian-health-services](https://www.healthdirect.gov.au/australian-health-services) | **Referente de directorio nacional de servicios sanitarios (NHSD):** búsqueda por ubicación + tipo de servicio, mapa claro, transparencia de origen de datos y avisos no sustitutivos de atención médica. | Integración directa con red oficial nacional de proveedores (en Perú no existe API oficial de cartera/horarios en tiempo real). |
| **CNES — DataSUS** | Brasil — Ministério da Saúde | [cnes.datasus.gov.br/](https://cnes.datasus.gov.br/) | **Análogo latinoamericano directo de RENIPRESS:** confirma que incluso con un registro estatal masivo y consolidado existe una brecha grande entre el portal técnico-administrativo y una orientación ciudadana comprensible. | Interfaz técnico-administrativa (misma limitación estructural que RENIPRESS). |
| **GOV.UK** | Reino Unido — Government Digital Service (GDS) | [gov.uk/](https://www.gov.uk/) | **Referente de arquitectura de información pública:** lenguaje claro, páginas centradas en tareas ciudadanas (*"qué hacer"*), historial de cambios visible, atribución y accesibilidad móvil estricta. | Plataforma estatal unificada; en Perú `gob.pe` está adoptando partes de este modelo pero aún sin integración temática profunda por procedimiento sanitario + directorio georreferenciado. |

---

## 6. Investigación de soluciones OSS reutilizables (evaluadas sin instalar)

*No se repiten los componentes ya evaluados en [oss-evaluation.md](./oss-evaluation.md) (`HTTPX`, `pypdf`, `pdfplumber`, `Tesseract`, `Pydantic`, `pandas`, `PostgreSQL`, `Django`, `FastAPI`, `Vue 3`) ni en [geospatial-research.md](./geospatial-research.md) (`PostGIS`, `Leaflet`, `MapLibre GL JS`, `PMTiles`, `QGIS`). Aquí se evalúan soluciones OSS de nivel de producto/aplicación para catálogos, gestión documental, flujos de orientación y moderación/auditoría.*

### 6.1 Directorios, catálogos y administración editorial

| Solución y repo oficial | Función | Licencia (`2026-12-02`) | Versión / Actividad | Compat. Python/stack | Complejidad / Requisitos / Coste | Riesgos y limitaciones | Adecuación MVP |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | :---: |
| **Wagtail** (`wagtail/wagtail`) | CMS editorial sobre Django: moderación, flujos de aprobación, revisiones, fechas de revisión, biblioteca de documentos | **`BSD-3-Clause`** (verificada en `LICENSE` y PyPI) | **`8.1`** (`2026-11-02`, muy activo, `py>=3.11`) | **Nativa con Django** (misma BD PostgreSQL) | Media; cero servicios extra; coste \$0 | Añade estructura de CMS si solo se necesitan pocas páginas; excelente si SANVIA crece en guías revisadas y biblioteca documental | **Alta** *(candidato F2 si se adopta Django)* |
| **django-simple-history** (`jazzband/django-simple-history`) | Historial completo de cambios por registro (quién/cuándo/qué cambió) en modelos Django | **`BSD`** (PyPI) | **`3.13.0`** (`2026-07-22`, mantenido por Jazzband) | Nativa Django (`py>=3.10`) | Muy baja; cero servicios extra; coste \$0 | Crecimiento de tablas de historial si no se gestiona retención en snapshots masivos | **Muy alta** *(ideal para trazabilidad F3/F7)* |
| **django-reversion** (`etianen/django-reversion`) | Versionado y restauración (*rollback*) de objetos en Django Admin | **`BSD`** (PyPI) | **`6.5.2`** (`2026-11-12`, activo) | Nativa Django (`py>=3.11`) | Baja; cero servicios extra; coste \$0 | Útil para fichas editoriales/normativas, menos eficiente para `36k` filas bulk | **Alta** *(para contenidos revisados)* |
| **django-fsm-2** (`django-commons/django-fsm-2`) | Máquina de estados finitos en modelos Django (p. ej. `BORRADOR → EN_REVISION → APROBADO → CADUCADO`) | **`MIT`** (PyPI) | **`4.3.0`** (`2026-10-28`, mantenido por Django Commons) | Nativa Django (`py>=3.11`) | Muy baja; cero servicios extra; coste \$0 | Solo modela transiciones de estado; no incluye UI editorial propia (se usa dentro de Django Admin) | **Muy alta** *(para flujo de aprobación F7)* |
| **CKAN** (`ckan/ckan`) | Portal completo de catálogos de datos abiertos (similar a PNDA) | **`AGPL-3.0`** | Activo, complejo | Python (arquitectura propia pesada) | **Muy alta** (exige Solr + Redis + PostgreSQL); alto coste RAM | **Sobredimensionado** para un directorio ciudadano y copyleft `AGPL-3.0`; replica PNDA innecesariamente | **Descartado** |
| **Directus** (`directus/directus`) | Headless CMS / backoffice sobre SQL | **`Monospace Sustainable Core License 1.0`** *(NO es OSS OSI)* | `12.7.0` (`2026-11-18`) | Node.js (añade segundo backend) | Media; segundo runtime | **Licencia source-available con restricciones comerciales** + duplica stack fuera de Python | **Descartado** |
| **Paperless-ngx** (`paperless-ngx/paperless-ngx`) | Gestor documental personal/interno con OCR | **`GPL-3.0`** (verificada en `LICENSE`) | Activo | Django + Celery + Redis | **Alta** (diseñado como archivo privado, no biblioteca ciudadana pública) | Licencia `GPL-3.0` + arquitectura orientada a archivo doméstico/oficina con Redis/Celery | **Descartado** |

### 6.2 Flujos y orientación configurable (sin motores de diagnóstico clínico)
*Restricción obligatoria:* **No se recomiendan motores de decisión clínica (CDSS) ni algoritmos diagnósticos automáticos.** En SANVIA, un flujo de orientación (como el piloto de mordeduras de animales) debe ser un **árbol informativo determinista, transparente, versionado, ligado a normas vigentes y validado por profesionales**.

| Solución y repo | Función | Licencia (`2026-12-02`) | Versión / Fecha | Evaluación para SANVIA |
| :--- | :--- | :---: | :---: | :--- |
| **XState** (`statelyai/xstate`) | Motor de máquinas de estado y diagramas declarativos en TypeScript/JS | **`MIT`** | `5.33.4` (`2026-11-07`) | Compatible con `Vue 3 + TypeScript`; útil si los flujos interactivos en frontend crecen en ramificaciones/excepciones sin lógica ad-hoc. Curva moderada para editores no técnicos. |
| **SurveyJS (`survey-core`)** (`surveyjs/survey-library`) | Motor de formularios ramificados con condiciones en JS/Vue | **`MIT`** *(solo el runtime; el editor visual Survey Creator es comercial)* | `3.3.0` (`2026-12-02`) | Muy bueno para formularios con saltos condicionales, pero orientado a encuestas (riesgo de parecer cuestionario clínico si se diseña mal) y editor visual pago. |
| **Esquema declarativo propio en JSON/YAML versionado + validación Pydantic** | Representar pasos, preguntas informativas, condiciones no excluyentes, referencias normativas (`NTS 131-MINSA`), versión y responsable de revisión | Licencia propia de SANVIA (`DEC-11`) | N/A | **Máxima claridad, trazabilidad y auditoría** para el piloto de mordeduras/rabia: cada cambio pasa por revisión humana/Git y se renderiza en Vue 3 sin caja negra ni dependencias pesadas. |

---

## 7. Matriz competitiva basada en evidencia

*Valores oficiales estrictos: `Sí` | `Parcial` | `No` | `No verificado` | `No aplicable`.*

| Plataforma | Público objetivo | Directorio | Búsqueda / filtros | Geografía (mapa) | Calidad / confianza explícita | Procedencia de fuentes | Fecha / frec. actualización | Docs oficiales | Orientación ("qué hacer") | Accesib. / móvil | Transp. de límites | Reutilización (datos/API/OSS) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`convocatoriasdetrabajo.com`** *(ref. agregador Perú)* | Postulantes empleo público | Sí *(empleo)* | Sí *(depto., entidad, régimen)* | No | No | Sí *(entidad y enlace PDF)* | Parcial *(mes/año)* | Sí *(enlace PDF oficial)* | Parcial *(pasos de postulación)* | Parcial *(viewport móvil; WCAG no verif.)* | Parcial | No *(sitio propietario con ads)* |
| **RENIPRESS / SUSALUD (PNDA `SRC-01`)** | Analistas / entidades / ciudadanía técnica | Sí *(padrón CSV)* | Parcial *(en descarga, no UX ciudadana)* | No *(solo columnas lat/lon en CSV)* | No *(no advierte duplicados ni inversión dict)* | Sí *(SUSALUD)* | Sí *(mensual verificada)* | No *(solo diccionario PDF)* | No | No aplicable *(CSV)* | No | **Sí (`ODC-By` CSV + XML DCAT)** |
| **MINSA / Gob.pe (`SRC-04`)** | Ciudadanía general y sector salud | No *(solo artículos dispersos)* | Parcial *(filtros por tipo/fecha en normas)* | No | No *(no marca normas derogadas)* | Sí *(MINSA)* | Sí *(fecha publicación)* | Sí *(PDFs `cdn.www.gob.pe`)* | Parcial *(campañas dispersas)* | Sí *(diseño Gob.pe móvil)* | Parcial | Parcial *(sin API/RSS; Art. 9.b D.L. 822)* |
| **Línea 113 Salud / Teleatiendo (MINSA)** | Ciudadanía que requiere atención/orientación | No | No aplicable *(telefónico/web clínico)* | No | No aplicable | Sí *(MINSA)* | No verificado | No | **Sí *(atención 24/7 con profesionales)*** | Sí *(teléfono gratuito 113 / WhatsApp)* | Sí | No aplicable |
| **PNDA (`datosabiertos.gob.pe`)** | Investigadores, devs, entidades | Parcial *(datasets sueltos)* | Parcial *(búsqueda de datasets)* | No | No *(fechas de metadato ≠ datos)* | Sí *(entidad publicadora)* | Parcial *(desigual por ficha)* | Parcial *(diccionarios)* | No | Parcial | Parcial | **Sí (`ODC-By` en mayoría; verificar cada ficha)** |
| **GEOMINSA / GeoPerú (`SRC-05`/`07`)** | Gestores públicos y técnicos SIG | Parcial *(capas EESS)* | Parcial *(capas/filtros SIG)* | **Sí** *(visores GIS)* | No *(no expone confianza por pin)* | Parcial *(entidades nodo)* | No verificado | No | No | Parcial *(visores pesados en móvil)* | No | No verificado *(sin licencia abierta declarada)* |
| **NHS.uk (Reino Unido)** | Ciudadanía general | **Sí** *(Find a Service)* | **Sí** *(código postal, servicio)* | **Sí** | **Sí** *(estándar editorial)* | **Sí** *(NHS)* | **Sí** *(last reviewed / next review due)* | Parcial *(guías integradas)* | **Sí** *(muy clara + 999/111)* | **Sí** *(móvil + WCAG)* | **Sí** *(límites claros)* | Parcial *(API NHS con registro)* |
| **Healthdirect Australia** | Ciudadanía general | **Sí** *(NHSD)* | **Sí** *(ubicación, especialidad, horario)* | **Sí** | Parcial | **Sí** *(NHSD / gobierno)* | Parcial | Parcial | **Sí** | **Sí** | **Sí** *(descargo explícito)* | Parcial *(acceso socios NHSD)* |
| **CNES / DataSUS (Brasil)** | Gestores, investigadores, ciudadanía | **Sí** *(registro nacional)* | Parcial *(filtros técnico-admin.)* | Parcial | No | **Sí** *(Ministério da Saúde)* | Sí *(mensual)* | Parcial | No | Parcial | Parcial | Sí *(datos abiertos DataSUS)* |

---

## 8. Análisis de necesidades ciudadanas (hipótesis funcionales)

> **Advertencia metodológica:** No se han realizado entrevistas ni pruebas con usuarios reales todavía. Los siguientes `7` escenarios son **hipótesis funcionales** que deberán validarse con usuarios y profesionales sanitarios antes de congelar el diseño de F6.

| Escenario ciudadano (hipótesis) | Soluciones existentes hoy | Fricciones observadas | Información faltante / riesgo de desinformación | Oportunidad de mejora y **límites de lo que SANVIA puede prometer** |
| :--- | :--- | :--- | :--- | :--- |
| **1. Localizar un establecimiento de salud** | RENIPRESS CSV (técnico), GEOMINSA (SIG pesado), Google Maps (datos no oficiales/desactualizados), EsSalud (solo asegurados) | No existe un buscador ciudadano ágil y abierto que filtre por UBIGEO, sector (MINSA/GORE/EsSalud/Privado) y categoría usando el padrón oficial activo | `25.52%` de RENIPRESS está cerrado o de baja; mapas comerciales muestran centros cerrados o sin categoría oficial | Ofrecer búsqueda rápida sobre `ACTIVO` (`27,101`) por departamento/provincia/distrito. **Límite:** no garantiza atención en tiempo real ni disponibilidad de citas/stock. |
| **2. Saber si la ubicación en mapa es confiable** | Ninguna plataforma peruana muestra confianza geográfica | `25.71%` de activos sin coordenadas, `2,123` en `483` clústeres duplicados (p. ej. `126` en un punto de Piura) y `20` a `>500 km` | Enviar a una persona en urgencia a un centroide urbano o a otro departamento | Mostrar explícitamente los `7` estados de confianza (`F1-04`), ocultando pines dudosos. **Límite:** `PENDIENTE_DE_CORROBORACION` indica dato RENIPRESS consistente, no verificación física en terreno. |
| **3. Encontrar información oficial sobre un procedimiento** | Gob.pe MINSA, BVS MINSA, campañas sueltas, Línea 113 | Resultados fragmentados entre cientos de resoluciones administrativas; lenguaje jurídico-técnico inaccesible | Confusión sobre pasos administrativos y requisitos | Fichas en lenguaje claro estructuradas por tarea ciudadana + derivación a Línea 113. **Límite:** orientación exclusivamente informativa, nunca clínica. |
| **4. Entender qué documento o norma sustenta la información** | Gob.pe `/normas-legales` y PDFs sueltos | Las páginas informativas raramente enlazan de forma trazable a la RM/NTS exacta y sus modificatorias | Contenido desactualizado sin respaldo auditable | Vincular cada ficha de orientación al identificador, fecha y URL oficial de la norma (ej. `RM 024-2017-MINSA` + `RM 1176-2023-MINSA`). **Límite:** SANVIA no emite interpretación jurídica vinculante. |
| **5. Resolver información contradictoria entre portales** | Consulta manual en MINSA, DIRESA/GERESA, EsSalud, prensa | Portales regionales desactualizados o caídos; normas modificadas sin aviso de derogación en Gob.pe | Seguir protocolos obsoletos o acudir a sedes cerradas | Centralizar referencia a la norma nacional vigente verificada y mostrar explícitamente fecha de revisión y conflictos detectados. **Límite:** depende de revisión humana periódica (`F7`). |
| **6. Conocer la fecha de actualización real** | Metadatos PNDA (a veces desacoplados del archivo real, comprobado en `F1-01`), Gob.pe (solo fecha de publicación) | El ciudadano no sabe si el dato es de ayer o de hace 4 años (ej. ficha legada RENIPRESS 2021 aún online) | Tomar decisiones con datos caducos | Mostrar siempre **tres fechas**: fecha de corte oficial (`30-11-2026`), fecha de ingesta en SANVIA y fecha de última revisión editorial (patrón `NHS.uk`). **Límite:** no detecta cambios institucionales no publicados. |
| **7. Orientación inicial ante una mordedura de animal (piloto)** | Línea 113, artículos dispersos de Gob.pe, búsquedas en Google/IA con alto riesgo de error | Pánico, consejos caseros peligrosos, dificultad para saber a qué establecimiento público cercano acudir y qué exige la norma de rabia | Riesgo vital extremo si se retrasa atención o se sugiere no vacunarse | Guía clara revisada por profesional sanitario anclada a `NTS 131-MINSA/2017/DGIESP`, priorizando atención presencial inmediata + Línea 113 + directorio de centros públicos activos cercanos. **Límite estricto:** cero diagnóstico, cero triaje excluyente y cero promesa de stock de vacuna antirrábica en una IPRESS específica. |

---

## 9. Diferenciación y propuesta de valor provisional

*No se afirma que SANVIA sea "la primera, única o mejor" plataforma. Se separa rigurosamente el estado real de cada diferenciador:*

- **Diferenciación demostrada hoy (solo a nivel de oportunidad verificada por evidencia):** Ningún producto peruano verificado en `F1-01`–`F1-05` expone simultáneamente el padrón `RENIPRESS` depurado con **estados explícitos de confianza geográfica**, trazabilidad normativa verificada y gobernanza de revisión fechada.
- **Diferenciación potencial (en diseño / todavía no implementada):**
  1. Transparencia radical de calidad geográfica (evitar falsos pines de los `483` clústeres y `20` errores `>500 km`).
  2. Trazabilidad documental verificable (procedimiento revisado ↔ norma oficial vigente ↔ URL y fecha de revisión).
  3. Orientación ciudadana comprensible y anónima (privacidad por diseño sin datos personales, `F1-02`).
  4. Código abierto auditable y reproducible (licencia a definir en `DEC-11`).
- **Diferenciación dependiente de autorizaciones o recursos externos:**
  - Enriquecimiento con capas RIS/CSMC de **GEOMINSA (`SRC-05`)** → depende de confirmación legal del MINSA.
  - Disponibilidad real de vacunas/horarios/servicios (UPSS) por IPRESS → **no disponible en RENIPRESS**; requeriría convenios o fuentes abiertas adicionales inexistentes hoy.
  - Validación clínica del piloto de rabia → depende de colaboración con profesionales sanitarios habilitados.
- **Propuesta de valor provisional (no comercial):** *"SANVIA busca ser una capa independiente, abierta y verificable que organiza información sanitaria oficial del Perú —establecimientos activos con confianza geográfica explícita, normativa enlazada y orientación revisada no clínica— declarando siempre su origen, fecha de actualización y límites."*

---

## 10. Oportunidades de reutilización y desarrollo propio

| Capacidad de SANVIA | Clasificación | Solución / Enfoque | Qué cubre y qué trabajo adicional / riesgo implica |
| :--- | :---: | :--- | :--- |
| **Backend, Auth, Admin, ORM y Migraciones** | **`[INTEGRACIÓN_OSS]`** | `Django` + `DRF` (o `FastAPI` en ADR `DEC-01`) | Resuelve base web y panel de administración/permisos; requiere configuración de apps modulares y hardening de seguridad. |
| **Historial de auditoría, versionado y estados de aprobación (F7)** | **`[INTEGRACIÓN_OSS]`** | `django-simple-history` + `django-fsm-2` (+ `django-reversion` / evaluar `Wagtail`) | Cubre trazabilidad de ediciones humanas y transiciones `BORRADOR → EN_REVISION → APROBADO` sin construir auditoría desde cero. |
| **Mapas interactivos y tiles estáticos** | **`[INTEGRACIÓN_OSS]`** | `MapLibre GL JS` (o `Leaflet`) + `PMTiles` estático de Perú | Resuelve visualización sin servidor de tiles ni dependencias comerciales; requiere script periódico de generación del `.pmtiles` (`ODbL`). |
| **Búsqueda textual y espacial** | **`[INTEGRACIÓN_OSS]`** | `PostgreSQL` + `PostGIS` + `FTS` (`spanish`+`unaccent`+`pg_trgm`) | Evita motores dedicados (`OpenSearch`/`Meilisearch`) en el MVP; requiere configurar índices y pruebas de relevancia. |
| **QA espacial offline** | **`[INTEGRACIÓN_OSS]`** | `QGIS` (escritorio, fuera de producción) | Permite auditar visualmente los `193` centros públicos sin coordenadas y los polígonos IGN sin desplegar servidor SIG. |
| **CMS editorial para biblioteca y guías revisadas** | **`[ADAPTACIÓN_OSS]`** | `Wagtail 8.1` *(si se elige Django en F2)* | Aporta flujos editoriales y fechas de revisión tipo `NHS.uk`; requiere evaluar en F2 si su complejidad compensa frente a `Django Admin` puro para el MVP. |
| **Pipeline de adquisición, normalización y control de calidad RENIPRESS** | **`[DESARROLLO_PROPIO_JUSTIFICADO]`** | Módulo Python (`HTTPX` + `Pydantic` + `pandas` + `pytest`) | Ninguna herramienta genérica conoce la inversión `NORTE`/`ESTE` de RENIPRESS, la detección de clústeres multi-UBIGEO, los `7` estados de confianza ni la comparación mensual `30-10` vs. `30-11`. |
| **Flujos declarativos de orientación ciudadana (piloto rabia)** | **`[DESARROLLO_PROPIO_JUSTIFICADO]`** | Esquema JSON/YAML versionado + renderizador Vue 3 (+ opcional `XState` si crece) | Evita cajas negras clínicas; asegura trazabilidad línea a línea con `NTS 131-MINSA/2017/DGIESP`, revisión profesional y descargos fijos. |
| **Módulo de índice normativo `Gob.pe` (metadatos + enlaces)** | **`[DESARROLLO_PROPIO_JUSTIFICADO]`** | Extractor cortés (`HTTPX` + `Beautiful Soup`) respetando `robots.txt` | Adapta la estructura específica de `gob.pe/institucion/minsa/normas-legales` sin redistribuir PDFs sin licencia verificada. |
| **Telemedicina, citas, triaje/diagnóstico, consulta DNI (SIS/EsSalud), comparador de precios DIGEMID, red social/cuentas ciudadanas** | **`[NO_DESARROLLAR]`** | Enlazar a `Línea 113`, `Teleatiendo`, `EsSalud`, `SIS` y `DIGEMID` | Ya existen canales oficiales competentes o conllevan alto riesgo legal/clínico/de privacidad (`Ley 29733` / `Art. 290 CP`). |
| **OCR automatizado sobre PDFs escaneados de `Gob.pe` y consumo de `GEOMINSA`** | **`[PENDIENTE_DE_EVIDENCIA]`** | `Tesseract`/`OCRmyPDF` y consulta `GEOMINSA` | Bloqueado hasta: (a) validación legal de copia/OCR (`F1-02`), (b) benchmark OCR en español (`F1-03`) y (c) autorización oficial de licencias (`F1-04`). |

---

## 11. Riesgos y limitaciones

1. **Riesgo sanitario por falsa sensación de cobertura o disponibilidad:** Aunque SANVIA muestre un establecimiento `ACTIVO` y bien ubicado, RENIPRESS **no informa si ese centro tiene vacuna antirrábica en stock ni si atiende urgencias 24h en ese instante**; el diseño UX debe evitar crear expectativas falsas.
2. **Riesgo de confundir presencia institucional con validación clínica:** Enlazar una guía de `Gob.pe` no garantiza que no haya sido modificada posteriormente por otra RM (limitación ya detectada en `F1-01`).
3. **Dependencia de fuentes sin API ni SLA:** `talentoperu.servir.gob.pe` y `repositorio.minsa.gob.pe` presentaron *timeouts* en pruebas reales; `Gob.pe` carece de API/RSS oficial y puede cambiar su HTML.
4. **Riesgo de licencias y terceros:** `Directus` no es OSS OSI (`BSL`/Monospace); `CKAN` (`AGPL-3.0`) y `Paperless-ngx` (`GPL-3.0`) imponen copyleft fuerte; servicios gratuitos externos de mapas pueden cambiar cuotas o precios; prohibido copiar contenidos, diseño o bases de plataformas de terceros (`convocatoriasdetrabajo.com`, `DIGEMID`, `REUNIS`).
5. **Ausencia de validación con usuarios reales:** Los escenarios de la Sección 8 son hipótesis funcionales pendientes de pruebas de usabilidad en F2/F6.

---

## 12. Recomendación estratégica

1. **Productos de referencia recomendados:** **NHS.uk** (gobernanza editorial con fechas de revisión visibles, claridad y derivación a urgencias), **Healthdirect Australia** (UX de buscador de servicios sanitarios), **GOV.UK** (claridad de información pública) y **`convocatoriasdetrabajo.com`** (únicamente en su patrón de navegación territorial por departamento + ficha resumen con enlace directo al PDF oficial en la entidad).
2. **Soluciones a descartar:** `CKAN`, `Directus`, `Paperless-ngx`, motores de decisión clínica automáticos, clonación de `REUNIS`/`DIGEMID`, y cualquier plataforma comercial/SaaS paga como dependencia del MVP.
3. **Componentes OSS adicionales a pasar a evaluación arquitectónica en F2:** `django-simple-history`, `django-fsm-2`, `django-reversion` y evaluación opcional de `Wagtail 8.1` (junto con el stack ya recomendado en `F1-03`/`F1-04`: `Django` vs. `FastAPI`, `PostgreSQL+PostGIS+FTS`, `Vue 3+TS`, `MapLibre/Leaflet+PMTiles`, `HTTPX+Pydantic+pandas+pytest`, `QGIS` offline).
4. **Funcionalidades que NO tiene sentido desarrollar:** Diagnóstico/triaje clínico, telemedicina, citas médicas, verificación nominal de seguros SIS/EsSalud, precios de medicamentos DIGEMID, cuentas ciudadanas en el MVP, portal de datos abiertos genérico tipo CKAN, ni scraping masivo de 25 portales regionales.
5. **Capacidades que SÍ justifican desarrollo propio:** Pipeline de ingesta/auditoría/confianza geográfica de RENIPRESS (`7` estados + `17` metadatos), catálogo normativo enlazado (`Gob.pe` metadatos + estado de vigencia revisado) y flujos declarativos versionados de orientación no clínica revisados por profesionales.
6. **Diferenciación real sostenible:** Confianza geográfica honesta + trazabilidad verificable norma↔orientación + fechas explícitas de revisión editorial + privacidad sin datos personales + transparencia de límites.
7. **Riesgos a resolver antes de construir:** Aprobación de `DEC-11`, validación jurídica/sanitaria del piloto de rabia (`NTS 131-MINSA/2017` y descargos), limpieza de los dos datos de contacto en `source-inventory.md` y verificación de cobertura 2026 de `DISTRITOS_LIMITES.zip` (IGN `ODC-By`).
8. **Oportunidades que requieren acuerdos institucionales (post-MVP):** Acceso autorizado/estructurado a `GEOMINSA/GeoRIS` (MINSA DGAIN), consulta de stock/cartera UPSS o vacunas antirrábicas (MINSA/CENARES/DIRIS) y convenios con colegios/profesionales sanitarios para revisión continua de contenidos.
9. **Alcance razonable para el MVP (presupuesto \$0):** (a) Directorio nacional de IPRESS `ACTIVO` (`RENIPRESS` `ODC-By`) con filtros por UBIGEO/sector/categoría, mapa `PMTiles` y estados de confianza explícitos; (b) Biblioteca inicial de metadatos y enlaces a normas vigentes relevantes (`Gob.pe`); (c) Piloto acotado de orientación informativa no clínica ante mordeduras de animales revisado por profesional sanitario y con derivación visible a `Línea 113` y centros públicos cercanos; (d) Backoffice interno de validación y auditoría (`F7`).

---

## 13. Evidencias y fuentes consultadas (`2026-12-02`)

| Nombre | Organización | País | URL oficial | Estado `2026-12-02` | Observación directa / Limitación |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Convocatorias de Trabajo** | Privada (agregador) | Perú | https://www.convocatoriasdetrabajo.com/ | HTTP `200` | Filtros por depto./entidad (incl. redes de salud), AdSense, enlaces directos a PDFs oficiales; ambigüedad vs. homónimos sin URL en `ROADMAP.md` |
| **Talento Perú** | SERVIR | Perú | https://talentoperu.servir.gob.pe/ | *Timeout* | Inaccesible en la consulta; evidencia fricción de disponibilidad en portales públicos |
| **EsSalud ¿Dónde me atiendo? / MiConsulta** | EsSalud | Perú | https://dondemeatiendo.essalud.gob.pe/ y https://miconsulta.essalud.gob.pe/ | HTTP `200` | Servicios nominales exclusivos para asegurados EsSalud (fuera de alcance) |
| **MINSA Teleatiendo** | MINSA | Perú | https://teleatiendo.minsa.gob.pe/ | HTTP `200` | Servicio clínico oficial de teleorientación (fuera de alcance; derivar) |
| **Línea 113 Salud / Infosalud** | MINSA | Perú | https://www.gob.pe/minsa *(verificado vía Gob.pe)* | Verificado | Canal gratuito 24/7 con profesionales de salud (complementar/enlazar) |
| **NHS.uk (Services & Rabies)** | NHS England | Reino Unido | https://www.nhs.uk/nhs-services/ y https://www.nhs.uk/conditions/rabies/ | HTTP `200` | Fechas visibles `Page last reviewed: 03 August 2026` / `Next review due: 03 August 2029` |
| **Healthdirect Australia** | Healthdirect Australia | Australia | https://www.healthdirect.gov.au/australian-health-services | HTTP `200` | Buscador nacional de servicios sanitarios (NHSD) con transparencia y descargos |
| **CNES — DataSUS** | Ministério da Saúde | Brasil | https://cnes.datasus.gov.br/ | HTTP `200` | Registro administrativo nacional análogo a RENIPRESS |
| **GOV.UK** | Government Digital Service | Reino Unido | https://www.gov.uk/ | HTTP `200` | Referente de diseño centrado en tareas ciudadanas y claridad |
| **Wagtail / django-simple-history / django-reversion / django-fsm-2** | Torchbox / Jazzband / Django Commons | Internacional | PyPI (`2026-12-02`) y `wagtail/wagtail` `LICENSE` | HTTP `200` | `Wagtail 8.1` (`BSD-3-Clause`), `django-simple-history 3.13.0` (`BSD`), `django-reversion 6.5.2` (`BSD`), `django-fsm-2 4.3.0` (`MIT`) |
| **XState / SurveyJS (`survey-core`)** | Stately / Devsoft Baltic | Internacional | npm (`2026-12-02`) | HTTP `200` | `XState 5.33.4` (`MIT`), `survey-core 3.3.0` (`MIT`; editor Creator comercial) |
| **Directus / CKAN / Paperless-ngx** | Monospace / CKAN / Paperless-ngx | Internacional | npm + GitHub raw `LICENSE` (`2026-12-02`) | HTTP `200` | `Directus 12.7.0` (`Monospace Sustainable Core License 1.0`, no OSI), `CKAN` (`AGPL-3.0`), `Paperless-ngx` (`GPL-3.0`) |
| **Investigaciones previas SANVIA** | SANVIA | Perú | [source-inventory.md](./source-inventory.md), [legal-research.md](./legal-research.md), [oss-evaluation.md](./oss-evaluation.md), [geospatial-research.md](./geospatial-research.md) | Verificados | Entradas base de `INV-01`, `INV-04`, `INV-02` e `INV-03` |
