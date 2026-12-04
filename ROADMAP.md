# Roadmap de SANVIA

> **Estado del documento:** Conciliado el `2026-12-03` tras `F1-COHERENCIA` con las decisiones confirmadas del propietario (`DEC-11` diferida al primer ADR de F2 y alcance inicial de F2 confirmado). F1 permanece pendiente de cierre formal y respaldo Git; F2 sigue `PENDIENTE DE AUTORIZACIÓN`.
> **Convención:** No se incluyen porcentajes de avance ni fechas estimadas de finalización; el avance se gobierna por criterios de aceptación verificados y autorización expresa entre fases.

## Resumen de fases

| Fase | Nombre | Dependencias principales | Estado actual |
| :--- | :--- | :--- | :--- |
| **F0** | Auditoría e inicialización | Ninguna | **Completada localmente** (cierre documental de `BLOCK-00` verificado; respaldo Git pendiente del propietario) |
| **F1** | Investigación de fuentes, OSS y viabilidad | Cierre verificado de F0 | **`F1 SUPERADA CON CONDICIONES`** (`6/6` entregables completados localmente; diferimiento de `DEC-11` y alcance inicial de F2 confirmados; pendientes respaldo Git y cierre formal por el propietario) |
| **F2** | Arquitectura y diseño funcional | Cierre formal de F1 + autorización expresa | **`PENDIENTE DE AUTORIZACIÓN`** (no iniciada; alcance inicial confirmado y `DEC-11` diferida al primer ADR de F2) |
| **F3** | Adquisición y procesamiento de información | F2 aprobada | **No iniciada** |
| **F4** | Directorio sanitario y georreferenciación | F2, F3 | **No iniciada** |
| **F5** | Biblioteca documental y gestión normativa | F2, F3 | **No iniciada** |
| **F6** | Orientación ciudadana | F2, F4, F5 | **No iniciada** |
| **F7** | Actualización y administración | F3, F4, F5 | **No iniciada** |
| **F8** | Inteligencia asistida y expansión | F5, F6, F7 | **No iniciada** |
| **F9** | Calidad, publicación y lanzamiento | F3–F8 (según alcance MVP definido en F2) | **No iniciada** |

---

## F0 — Auditoría e inicialización

- **Objetivo:** Verificar con evidencia el estado real del repositorio, sincronizar el entorno local con `origin`, identificar riesgos y decisiones abiertas, y establecer la base documental y de gobernanza de SANVIA sin desarrollar funcionalidades.
- **Alcance:** Auditoría de Git, estructura, entorno, tecnologías existentes, calidad y seguridad inicial; creación de documentación fundacional (`PROJECT_CONTEXT.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `BLOCK-00-repository-audit.md`, `decision-register.md`, `.gitignore`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`) y ampliación breve de `README.md` conservando `# SANVIA`.
- **Dependencias:** Acceso al repositorio remoto [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) y autorización del propietario.
- **Entregables:**
  - [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)
  - [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md)
  - [ROADMAP.md](./ROADMAP.md)
  - [ARCHITECTURE.md](./ARCHITECTURE.md)
  - [docs/decisions/decision-register.md](./docs/decisions/decision-register.md)
  - [README.md](./README.md), [.gitignore](./.gitignore), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), [CHANGELOG.md](./CHANGELOG.md)
- **Criterios de aceptación:** Repositorio local clonado y vinculado a `origin/main`; historial previo preservado y título `# SANVIA` conservado en `README.md`; hechos diferenciados de hipótesis; riesgos y decisiones pendientes registrados (sin licencia definitiva seleccionada); documentos verificados en existencia, consistencia y enlaces internos; cero funcionalidades implementadas y cero commits/pushes no autorizados.
- **Riesgos conocidos:** Repositorio público sin protección en `main` ni licencia definida (`DEC-11`); ausencia de herramientas de contenedores/BD/OCR en el host actual.
- **Estado:** Completada localmente (`BLOCK-00` verificado; pendiente de respaldo Git por el propietario).

---

## F1 — Investigación de fuentes, OSS y viabilidad

- **Objetivo:** Investigar con evidencia las fuentes oficiales de salud pública del Perú, analizar el marco jurídico, las herramientas *open-source*, la calidad geoespacial y el ecosistema comparable para determinar la viabilidad de un MVP con presupuesto inicial de US\$0 antes de diseñar arquitectura.
- **Alcance ejecutado:**
  - `INV-01` (`F1-01`): Inventario y verificación de `16` fuentes oficiales peruanas y comparación empírica de dos cortes mensuales de RENIPRESS (`30-10-2026` y `30-11-2026`).
  - `INV-04` (`F1-02`): Investigación legal peruana (protección de datos, transparencia, D.L. N.° 822, delitos informáticos, responsabilidad sanitaria/piloto de rabia y evaluación comparativa de `DEC-11`).
  - `INV-02` (`F1-03`): Evaluación de `31` herramientas/componentes OSS en `10` categorías con pruebas locales reversibles sin instalación.
  - `INV-03` (`F1-04`): Investigación geoespacial integral (calidad espacial RENIPRESS, fuentes oficiales IGN/INEI/GEOMINSA/GEOIDEP, políticas OSM/Nominatim, `PMTiles` y trazabilidad).
  - `INV-05` (`F1-05`): Análisis competitivo y de productos existentes (Perú, referentes internacionales y soluciones OSS reutilizables).
  - Consolidación (`F1-06`): Informe integral de viabilidad y propuesta de alcance MVP.
- **Dependencias:** Cierre verificado de F0 y autorización expresa del usuario para iniciar F1.
- **Entregables verificados en disco:**
  - [docs/research/source-inventory.md](./docs/research/source-inventory.md) (`INV-01` / `F1-01`) + [docs/research/source-samples/README.md](./docs/research/source-samples/README.md)
  - [docs/research/legal-research.md](./docs/research/legal-research.md) (`INV-04` / `F1-02`)
  - [docs/research/oss-evaluation.md](./docs/research/oss-evaluation.md) (`INV-02` / `F1-03`)
  - [docs/research/geospatial-research.md](./docs/research/geospatial-research.md) (`INV-03` / `F1-04`)
  - [docs/research/competitive-analysis.md](./docs/research/competitive-analysis.md) (`INV-05` / `F1-05`)
  - [docs/research/feasibility-report.md](./docs/research/feasibility-report.md) (`F1-06` — Informe integral de viabilidad)
- **Criterios de aceptación:** `6/6` entregables de investigación verificados con evidencia primaria; viabilidad del MVP evaluada (`VIABLE CON CONDICIONES`); cero código de producción implementado ni dependencias instaladas. **Decisiones confirmadas por el propietario (`2026-12-03`):** diferimiento expreso de `DEC-11` al primer ADR de F2 (selección de licencia aún abierta) y alcance inicial confirmado de F2. **Pendientes administrativos para cierre formal:** revisión final del propietario, respaldo Git (`commit`/`push`) y autorización expresa de cierre de F1 e inicio de F2.
- **Riesgos conocidos:** Licencias no verificadas en `GEOMINSA`/`GEOIDEP`/`Gob.pe` guías/`IMAGEN_1..3` y derechos reservados en `REUNIS`; brecha geográfica y duplicidad en RENIPRESS (`25.71%` activos sin coord., `483` clústeres, `20` `>500 km`); necesidad de revisión profesional sanitaria y legal para el piloto de rabia; benchmark OCR y cobertura `2026` de `DISTRITOS_LIMITES.zip` (IGN) pendientes.
- **Veredicto y estado:** **`F1 SUPERADA CON CONDICIONES`** *(no cerrada formalmente hasta completar respaldo Git y recibir autorización expresa del propietario)*.

---

## F2 — Arquitectura y diseño funcional

- **Objetivo:** Definir la arquitectura técnica, el modelo de datos canónico y los flujos funcionales y editoriales de SANVIA dentro del alcance inicial confirmado, resolviendo mediante ADRs las decisiones abiertas registradas en [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) (iniciando con **`DEC-11` — Licencia del software** en el primer ADR de F2).
- **Alcance inicial confirmado por el propietario (`2026-12-03`):**

  | Componente | Decisión confirmada |
  | :--- | :--- |
  | Directorio de establecimientos | **INCLUIR** |
  | Biblioteca normativa con metadatos y enlaces oficiales | **INCLUIR** |
  | Orientación sobre mordeduras y profilaxis antirrábica | **POSPONER** |
  | OCR masivo | **POSPONER** |
  | Integraciones sin licencia o autorización verificada | **NO IMPLEMENTAR por ahora** |

  *(Este alcance confirmado orienta el diseño futuro de F2, pero **no autoriza todavía la publicación de datos, el piloto antirrábico ni el inicio formal de F2**, ni implica aprobación de stack tecnológico o ADRs.)*
- **Actividades previstas en F2:** Redacción y aprobación de ADRs (`DEC-11` en el primer ADR de F2 con evaluación jurídica y técnica, seguido de `DEC-01` a `DEC-14`), diseño del modelo de datos con trazabilidad de fuentes y confianza geográfica, diseño de seguridad/privacidad sin PII ciudadana, definición de flujos de validación humana, arquitectura de despliegue y especificación funcional de los módulos incluidos.
- **Dependencias:** Cierre formal de F1, respaldo Git y autorización expresa del propietario.
- **Entregables:** Conjunto de ADRs en `docs/decisions/` (incluido el primer ADR para `DEC-11`), `ARCHITECTURE.md` actualizado con diseño aprobado, especificación de modelo de datos, política de publicación/conservación y plan de implementación por bloques.
- **Criterios de aceptación:** Decisiones críticas (`DEC-01` a `DEC-14`, empezando por `DEC-11`) documentadas con alternativas, implicaciones jurídicas/técnicas y aprobación expresa; controles de privacidad, confianza geográfica y límites de responsabilidad sanitaria integrados en el diseño; estructura de código definida sin ambigüedad.
- **Riesgos conocidos:** Sobreingeniería para un MVP inicial; elección de tecnologías incompatibles con restricciones de costo o mantenimiento; subestimación del flujo de revisión humana.
- **Estado:** **`PENDIENTE DE AUTORIZACIÓN`** *(no iniciada)*.

---

## F3 — Adquisición y procesamiento de información

- **Objetivo:** Implementar el pipeline trazable de ingesta de fuentes oficiales, almacenamiento crudo/versionado y procesamiento documental/OCR con control de calidad.
- **Alcance:** Conectores de adquisición según fuentes aprobadas en F1/F2, preservación de evidencia original (metadatos, fechas, hashes), pipeline de extracción/OCR, validación automática de esquemas y colas de revisión ante baja confianza.
- **Dependencias:** Arquitectura, modelo de datos y políticas aprobadas en F2.
- **Entregables:** Módulos de ingesta y procesamiento documental/OCR, pruebas automatizadas sobre muestras representativas, registro de linaje de fuentes y documentación operativa.
- **Criterios de aceptación:** Trazabilidad verificable desde cada registro procesado hasta su documento/fuente original; errores de ingesta y baja confianza OCR detectados y aislados sin sobrescribir datos validados; cobertura de pruebas definida en F2 superada.
- **Riesgos conocidos:** Errores silenciosos de OCR en tablas o escaneos degradados; caídas o cambios de estructura en fuentes externas; consumo elevado de recursos en procesamiento por lotes.
- **Estado inicial:** No iniciada.

---

## F4 — Directorio sanitario y georreferenciación

- **Objetivo:** Construir y validar el directorio estructurado de establecimientos sanitarios con georreferenciación verificable y consulta cartográfica confiable.
- **Alcance:** Catálogo de establecimientos, normalización de direcciones, geocodificación con registro de precisión/fuente, visualización y búsqueda geográfica conforme a `DEC-07` y `DEC-08`, y mecanismos de verificación de ubicaciones.
- **Dependencias:** F2 (modelo de datos y ADRs cartográficos) y F3 (datos ingeridos y trazables).
- **Entregables:** API/capa de consulta del directorio sanitario, pipeline de normalización/georreferenciación, interfaz de consulta geográfica y pruebas de precisión y regresión.
- **Criterios de aceptación:** Cada establecimiento muestra fuente oficial, última fecha de verificación y nivel de precisión geográfica; las ubicaciones ambiguas o no verificadas se señalan explícitamente y no se presentan como validadas.
- **Riesgos conocidos:** Coordenadas erróneas que conduzcan a un centro inexistente o mal ubicado; duplicidad de registros entre distintas fuentes oficiales; límites de uso o licencias de proveedores cartográficos.
- **Estado inicial:** No iniciada.

---

## F5 — Biblioteca documental y gestión normativa

- **Objetivo:** Proveer una biblioteca estructurada de normativa y documentación oficial sanitaria con búsqueda confiable, clasificación temática y control de vigencia.
- **Alcance:** Indexación textual y por metadatos (`DEC-09`), gestión de versiones y estados de vigencia (vigente, modificada, derogada), enlaces verificables a publicaciones oficiales y relaciones entre normas y servicios.
- **Dependencias:** F2 y F3 (procesamiento documental y modelo normativo).
- **Entregables:** Repositorio/índice normativo, interfaz de búsqueda y consulta documental, metadatos de vigencia y pruebas de integridad de búsqueda.
- **Criterios de aceptación:** Los documentos muestran estado de vigencia, fecha de publicación y enlace a la fuente oficial; la búsqueda devuelve resultados consistentes y verificables sin alterar el texto normativo original.
- **Riesgos conocidos:** Normativa derogada presentada como vigente; pérdida de contexto en fragmentación de documentos largos; derechos de redistribución de textos oficiales.
- **Estado inicial:** No iniciada.

---

## F6 — Orientación ciudadana

- **Objetivo:** Ofrecer flujos claros, accesibles y seguros para que la ciudadanía localice servicios oficiales, requisitos administrativos y documentación sanitaria pertinente.
- **Alcance:** Interfaz ciudadana accesible, recorridos de orientación informativa basados exclusivamente en fuentes verificadas, avisos visibles de límites no clínicos y derivación explícita a canales oficiales de atención y emergencia.
- **Dependencias:** F2 (diseño UX y política editorial), F4 (directorio sanitario) y F5 (biblioteca normativa).
- **Entregables:** Interfaz de orientación ciudadana, guías de contenido con descargos claros, pruebas de accesibilidad y validación de cumplimiento de límites no médicos.
- **Criterios de aceptación:** Ningún flujo emite diagnósticos ni recomendaciones médicas; toda orientación enlaza a fuentes oficiales verificadas; cumplimiento de criterios básicos de accesibilidad y claridad lingüística definidos en F2.
- **Riesgos conocidos:** Interpretación errónea por parte del usuario como consejo clínico (responsabilidad sanitaria); lenguaje técnico inaccesible; exposición accidental de información personal si existen formularios abiertos.
- **Estado inicial:** No iniciada.

---

## F7 — Actualización y administración

- **Objetivo:** Dotar al proyecto de herramientas de administración, revisión humana, publicación controlada y monitoreo continuo de vigencia de fuentes.
- **Alcance:** Panel/flujos de moderación y publicación (`DEC-12`), auditoría de cambios, alertas de frescura o fallos de ingesta (`DEC-14`), control de acceso y permisos administrativos, y políticas de respaldo y conservación (`DEC-13`).
- **Dependencias:** F3, F4 y F5.
- **Entregables:** Flujos administrativos y de publicación con control de permisos, bitácora de auditoría, alertas de frescura de datos y procedimientos documentados de mantenimiento.
- **Criterios de aceptación:** Separación clara entre datos en borrador/revisión y datos publicados; registro auditable de aprobaciones y ediciones; detección automatizada de fuentes desactualizadas o rotas.
- **Riesgos conocidos:** Acumulación de deuda operativa en revisión manual; vulnerabilidades de autenticación/autorización en interfaces administrativas; pérdida de historial ante actualizaciones destructivas.
- **Estado inicial:** No iniciada.

---

## F8 — Inteligencia asistida y expansión

- **Objetivo:** Evaluar e incorporar, solo si resulta seguro, trazable y financieramente viable, capacidades de asistencia inteligente (por ejemplo, búsqueda semántica o asistencia sobre documentos oficiales) y extensiones planificadas.
- **Alcance:** Evaluación estricta de riesgos de alucinación y responsabilidad sanitaria, diseño de recuperación estrictamente anclada a fuentes oficiales con citas obligatorias, salvaguardas de rechazo ante consultas médicas personales y expansión modular validada.
- **Dependencias:** F5, F6 y F7 estables y con fuentes verificadas.
- **Entregables:** Evaluación de riesgos específica de IA sanitaria, prototipo controlado con evaluación de fidelidad a fuentes, salvaguardas auditadas y decisión de habilitación.
- **Criterios de aceptación:** Respuestas verificablemente fundamentadas en fuentes oficiales vigentes con citas explícitas; rechazo consistente de consultas de diagnóstico/tratamiento; tasa de error evaluada bajo umbral aprobado antes de cualquier exposición pública.
- **Riesgos conocidos:** Alucinaciones con impacto en salud pública; dependencia de APIs pagas o cerradas; filtración de datos personales introducidos por usuarios en consultas libres.
- **Estado inicial:** No iniciada.

---

## F9 — Calidad, publicación y lanzamiento

- **Objetivo:** Verificar de forma integral la calidad técnica, seguridad, privacidad, cumplimiento legal/editorial y estabilidad operativa de SANVIA antes de su publicación pública.
- **Alcance:** Pruebas integrales (funcionales, carga, seguridad, accesibilidad), auditoría previa a lanzamiento, revisión humana de políticas legales/descargos/licencia, documentación de despliegue y operación, y plan de respuesta a incidentes.
- **Dependencias:** Fases del alcance MVP completadas (F3–F7 como mínimo, y F8 solo si fue aprobada).
- **Entregables:** Informe de auditoría pre-lanzamiento, checklist de seguridad y privacidad, runbooks operativos, documentación pública de usuario y autorización formal de publicación.
- **Criterios de aceptación:** Ausencia de vulnerabilidades críticas o altas abiertas; datos iniciales verificados contra fuentes oficiales; licencia y descargos aprobados; procedimientos de respaldo, monitoreo y rollback probados.
- **Riesgos conocidos:** Publicación prematura con datos sin verificar o descargos incompletos; picos de demanda no probados; ausencia de responsable operativo tras el lanzamiento.
- **Estado inicial:** No iniciada.
