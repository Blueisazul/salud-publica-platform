# F6 — Paquete de Expedientes de Validación Profesional (Piloto Mordedura de Animal y Rabia)

- **Fase / Bloque:** `F6` — Orientación ciudadana
- **Fecha de preparación del paquete:** `2026-12-15`
- **Estado global:** **`PENDIENTE DE REVISIÓN EXTERNA`** *(ningún expediente cuenta todavía con revisor asignado, firma, colegiatura ni aprobación; el agente técnico no sustituye a un profesional habilitado)*.

---

## Expediente 1 — Revisión Médica / Asistencial

- **Objeto de revisión:** Seguridad clínica del contenido informativo, adecuación de las medidas inmediatas de seguridad, límites estrictos de no diagnóstico/no triaje y correspondencia con la práctica asistencial vigente en el Perú.
- **Documentos y versiones examinados:** [rabies-pilot-normative-research.md](./rabies-pilot-normative-research.md) (`v0.2`), [rabies-pilot-citizen-flow-and-safety.md](./rabies-pilot-citizen-flow-and-safety.md) (`v0.1`).
- **Perfil profesional requerido:** Médico cirujano colegiado y habilitado (CMP) con experiencia en atención primaria, emergencias o infectología.
- **Preguntas concretas para el revisor:**
  1. ¿Es segura y suficiente la redacción propuesta de la tríada preventiva (lavado con agua y jabón al menos 10 minutos, identificación del animal solo si es seguro, atención inmediata en establecimiento)?
  2. ¿Existe alguna redacción en las Etapas A–F que pueda inducir al ciudadano a autoevaluar riesgo o demorar la consulta presencial?
  3. ¿Las advertencias `EXC-01` a `EXC-09` cubren los escenarios críticos de consulta inmediata sin invadir decisiones médicas (vacunas, inmunoglobulina, suturas, antibióticos)?
- **Afirmaciones que necesitan validación:** Mensaje de lavado inicial (10 min), advertencia de atención sin demora ante heridas graves/mucosas/murciélagos (`EXC-04`, `EXC-05`, `EXC-06`) y advertencia de no suspender esquemas iniciados (`EXC-09`).
- **Riesgos asociados:** Falsa sensación de seguridad ante heridas pequeñas o mordeduras de murciélago; demora en el acceso a profilaxis postexposición en una enfermedad de letalidad ~100% tras inicio sintomático.
- **Evidencias que debe aportar el revisor:** Dictamen escrito fechado, número de colegiatura verificable por el propietario (fuera de Git público), lista de correcciones obligatorias y aprobación explícita de los textos finales.
- **Resultado:** `PENDIENTE` *(opciones: Aprobado | Aprobado con observaciones | Rechazado | Pendiente)*
- **Fecha y responsable de la revisión:** `PENDIENTE`
- **Registro de observaciones y resolución:** `Sin observaciones registradas todavía.`

---

## Expediente 2 — Revisión Epidemiológica / Zoonosis

- **Objeto de revisión:** Contexto epidemiológico de rabia urbana y silvestre en el Perú, vigilancia de animales agresores, excepciones (`EXC-01`–`EXC-08`) y derivación operativa hacia establecimientos de salud y autoridades locales.
- **Documentos y versiones examinados:** [rabies-pilot-normative-research.md](./rabies-pilot-normative-research.md) (`v0.2`), [rabies-pilot-citizen-flow-and-safety.md](./rabies-pilot-citizen-flow-and-safety.md) (`v0.1`).
- **Perfil profesional requerido:** Especialista en epidemiología de campo o vigilancia y control de zoonosis (experiencia en MINSA / CDC Perú / DIRIS / DIRESA / GERESA).
- **Preguntas concretas para el revisor:**
  1. ¿Es adecuada la explicación sobre la identificación del animal agresor y la posible observación por 10 días bajo evaluación sanitaria?
  2. ¿Es segura la indicación de no manipular cadáveres de animales sospechosos (`EXC-02`) y notificar al establecimiento/autoridad sanitaria?
  3. ¿Qué advertencias adicionales exige la realidad de rabia silvestre (murciélagos, fauna silvestre) o zonas rurales con acceso limitado (`EXC-03`, `EXC-04`, `EXC-08`)?
- **Afirmaciones que necesitan validación:** Tratamiento informativo de animal desconocido, animal muerto, animal silvestre, murciélagos y brotes locales.
- **Riesgos asociados:** Manipulación riesgosa de animales sospechosos o muertos; subestimación del riesgo en regiones con circulación de rabia urbana o silvestre.
- **Evidencias que debe aportar el revisor:** Dictamen escrito fechado, validación de excepciones `EXC-01`–`EXC-08` y recomendaciones de redacción territorial.
- **Resultado:** `PENDIENTE`
- **Fecha y responsable de la revisión:** `PENDIENTE`
- **Registro de observaciones y resolución:** `Sin observaciones registradas todavía.`

---

## Expediente 3 — Revisión Normativa Consolidada

- **Objeto de revisión:** Cotejo literal y vigencia consolidada de `RM N.° 024-2017/MINSA` (`NTS N.° 131-MINSA/2017/DGIESP`), `RM N.° 1176-2023-MINSA` (numerales `6.2.1` y `6.2.4`) y verificación de ausencia de modificatorias o derogatorias posteriores (`2024–2026`).
- **Documentos y versiones examinados:** [rabies-pilot-normative-research.md](./rabies-pilot-normative-research.md) (`v0.2`, Matriz de Concordancia §1B e Informe de Fuentes No Accesibles §1C).
- **Perfil profesional requerido:** Especialista en normativa sanitaria o gestor documental jurídico con acceso directo a SPIJ (`spij.minjus.gob.pe`) y Diario Oficial El Peruano.
- **Preguntas concretas para el revisor:**
  1. ¿Continúa vigente la `NTS N.° 131-MINSA/2017/DGIESP` en su versión modificada por `RM N.° 1176-2023-MINSA` a la fecha actual?
  2. ¿Existen resoluciones ministeriales, directivas o alertas posteriores (`2024–2026`) que modifiquen, complementen o deroguen alguno de sus numerales aplicables?
  3. ¿Cuáles son las URLs oficiales canónicas verificadas y los hashes `SHA-256` de los PDFs oficiales para registrarlos en `F5` (`Document` / `DocumentVersion` / `DocumentSource`) bajo `METADATA_AND_LINK`?
- **Afirmaciones que necesitan validación:** Toda la columna `Texto aplicable` y `Vigencia` de la Matriz de Concordancia (§1B).
- **Riesgos asociados:** Basar orientación ciudadana en numerales modificados o derogados; enlazar URLs incorrectas o rotas.
- **Evidencias que debe aportar el revisor:** Referencias exactas de El Peruano / SPIJ, URLs oficiales verificadas HTTP `200`, hashes `SHA-256` calculados sobre los PDFs oficiales (conservados fuera de Git) y registro `Review` en `F5`.
- **Resultado:** `PENDIENTE`
- **Fecha y responsable de la revisión:** `PENDIENTE`
- **Registro de observaciones y resolución:** `Sin observaciones registradas todavía.`

---

## Expediente 4 — Revisión Legal y de Privacidad

- **Objeto de revisión:** Cumplimiento de la `Ley N.° 29733`, Reglamento `D.S. N.° 016-2024-JUS` (datos sensibles de salud), límites de `D.L. N.° 822` (`METADATA_AND_LINK`) e idoneidad de descargos de responsabilidad no clínica.
- **Documentos y versiones examinados:** [privacy-and-compliance-audit.md](./privacy-and-compliance-audit.md) (`v0.1`), [rabies-pilot-citizen-flow-and-safety.md](./rabies-pilot-citizen-flow-and-safety.md) (`v0.1`).
- **Perfil profesional requerido:** Abogado colegiado en el Perú especialista en derecho sanitario y protección de datos personales.
- **Preguntas concretas para el revisor:**
  1. ¿El diseño 100% anónimo sin persistencia de respuestas sanitarias en servidor evita constituir un banco de datos personales/sensibles bajo `D.S. N.° 016-2024-JUS`?
  2. ¿Qué requisitos de anonimización o retención mínima aplican a los logs de acceso HTTP (`IP + ruta`) en infraestructura edge/proxy?
  3. ¿Los descargos no clínicos y de no garantía de stock en establecimientos RENIPRESS son jurídicamente claros y suficientes?
- **Afirmaciones que necesitan validación:** Ausencia de obligación de ODP/inscripción de banco de datos si no se almacenan respuestas; suficiencia del descargo de responsabilidad y respeto a `Art. 9.b D.L. N.° 822`.
- **Riesgos asociados:** Incumplimiento sancionable por la ANPD bajo `D.S. N.° 016-2024-JUS`; responsabilidad civil por interpretación errónea de la orientación ciudadana.
- **Evidencias que debe aportar el revisor:** Opinión legal escrita fechada y redacción final aprobada de descargos y avisos de privacidad.
- **Resultado:** `PENDIENTE`
- **Fecha y responsable de la revisión:** `PENDIENTE`
- **Registro de observaciones y resolución:** `Sin observaciones registradas todavía.`

---

## Expediente 5 — Revisión de Accesibilidad y Comprensión Ciudadana

- **Objeto de revisión:** Lenguaje llano (español peruano), comprensión inmediata bajo situación de estrés/urgencia, jerarquía visual de alertas y cumplimiento manual WCAG 2.2 AA en navegador real.
- **Documentos y versiones examinados:** [rabies-pilot-citizen-flow-and-safety.md](./rabies-pilot-citizen-flow-and-safety.md) (`v0.1`), [docs/design-system/accessibility.md](../design-system/accessibility.md).
- **Perfil profesional requerido:** Especialista en accesibilidad digital (WCAG 2.2 AA) y diseño de contenidos claros para servicios públicos.
- **Preguntas concretas para el revisor:**
  1. ¿Un ciudadano bajo estrés tras una mordedura identifica en menos de 10 segundos las tres acciones inmediatas y el número de Línea 113 Salud?
  2. ¿Se distinguen sin ambigüedad las advertencias urgentes (`EXC-01`–`EXC-09`) sin depender únicamente del color?
  3. ¿La redacción evita jerga técnica innecesaria ("profilaxis", "inmunoglobulina") o la explica en lenguaje accesible sin perder rigor?
- **Afirmaciones que necesitan validación:** Claridad de textos propuestos, orden de lectura para lectores de pantalla y usabilidad en pantallas móviles `360 px`.
- **Riesgos asociados:** Abandono o mala interpretación de advertencias urgentes por sobrecarga textual o lenguaje técnico inaccesible.
- **Evidencias que debe aportar el revisor:** Informe de revisión de legibilidad/comprensión y verificación manual de criterios WCAG 2.2 AA cuando exista prototipo autorizado.
- **Resultado:** `PENDIENTE`
- **Fecha y responsable de la revisión:** `PENDIENTE`
- **Registro de observaciones y resolución:** `Sin observaciones registradas todavía.`
