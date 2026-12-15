# F6 — Matriz de Validación Profesional, Viabilidad y Decisión Recomendada

- **Bloque:** `F6` — Investigación, diseño y validación previa del piloto de mordedura de animal y rabia
- **Estado del piloto:** **`BLOQUEADO PARA IMPLEMENTACIÓN/PUBLICACIÓN HASTA VALIDACIÓN PROFESIONAL Y NORMATIVA`**
- **Compuerta técnica:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` (intacta)

---

## 1. Matriz de validación profesional y gobernanza (Entregable 9)

Ninguna de las revisiones siguientes ha sido ejecutada todavía. **No se simula aprobación clínica ni legal.** Esta matriz resume el paquete documental y remite a los `5` expedientes completos independientes en [professional-validation-dossiers.md](./professional-validation-dossiers.md) (con los `10` campos obligatorios de auditoría, todos en estado `PENDIENTE`), complementados por la auditoría de privacidad [privacy-and-compliance-audit.md](./privacy-and-compliance-audit.md) y el borrador arquitectónico [ADR-12-configurable-guidance-procedures.md](../decisions/ADR-12-configurable-guidance-procedures.md) (`BORRADOR — NO APROBADO`):

| Dominio de revisión | Cuestiones obligatorias a validar | Perfil profesional requerido | Evidencia requerida para aprobar | Estado actual |
| :--- | :--- | :--- | :--- | :---: |
| **1. Revisión médica / asistencial** | Exactitud y claridad de la tríada preventiva (lavado 10 min), ausencia de instrucciones clínicas impropias, pertinencia de advertencias de atención urgente (`EXC-01` a `EXC-09`) y límite estricto de no triaje. | Médico cirujano colegiado (CMP) con experiencia en atención primaria / emergencias o infectología. | Acta o registro `Review` firmado con observaciones resueltas y versión exacta revisada. | **`PENDIENTE`** |
| **2. Revisión epidemiológica / zoonosis** | Coherencia con la vigilancia de rabia urbana y silvestre en el Perú (perros, gatos, murciélagos, fauna silvestre, observación 10 días, notificación de animal muerto). | Especialista en epidemiología / zoonosis (experiencia en MINSA / CDC Perú / DIRIS / DIRESA). | Registro `Review` validando advertencias territoriales y manejo de excepciones. | **`PENDIENTE`** |
| **3. Revisión normativa consolidada** | Confirmación literal de vigencia de `RM N.° 024-2017/MINSA` (`NTS N.° 131-MINSA/2017/DGIESP`), `RM N.° 1176-2023-MINSA` (numerales `6.2.1` y `6.2.4`) y verificación en SPIJ/El Peruano de ausencia de modificatorias o derogatorias posteriores (`2024–2026`). | Especialista en normativa sanitaria / gestor documental con acceso a SPIJ / El Peruano. | Registro de documentos verificados en `F5` (`Document` + `DocumentVersion` + `NormativeRelationship` + `Review`). | **`PENDIENTE`** |
| **4. Revisión legal y privacidad** | Idoneidad de descargos de responsabilidad no clínica, cumplimiento de `Ley N.° 29733` + `D.S. N.° 016-2024-JUS` (ausencia de banco de datos sensibles de salud) y límites de `D.L. N.° 822` (`METADATA_AND_LINK`). | Abogado colegiado especialista en derecho sanitario y protección de datos personales (Perú). | Opinión jurídica favorable y texto aprobado de descargos. | **`PENDIENTE`** |
| **5. Accesibilidad y comprensión ciudadana** | Claridad en lenguaje llano (español peruano), comprensión bajo estrés/urgencia, cumplimiento WCAG 2.2 AA en navegador real y ausencia de falsa sensación de seguridad. | Especialista en UX accesible / pruebas con usuarios ciudadanos. | Checklist WCAG 2.2 AA + informe de comprensión lectora. | **`PENDIENTE`** |

---

## 2. Informe de viabilidad y decisión recomendada (Entregable 10)

### Evaluación de viabilidad

- **Viabilidad técnica:** **ALTA.** Los módulos `F4` (directorio de establecimientos) y `F5` (biblioteca documental, versiones, relaciones normativas, `Review` y `AuditEvent`) ya están integrados y verificados en `main` (`3a21ca9`). El flujo propuesto puede implementarse en el futuro sobre capacidades nativas de Django + PostgreSQL + Vue 3 sin motores externos ni servicios pagos.
- **Viabilidad legal y de privacidad:** **ALTA CON CONDICIONES.** Manteniendo operación 100% anónima sin persistencia de respuestas sanitarias en servidor ni logs, se mitiga el riesgo regulatorio bajo `Ley N.° 29733` y `D.S. N.° 016-2024-JUS`.
- **Viabilidad sanitaria y de publicación:** **CONDICIONADA / BLOQUEADA ACTUALMENTE.** Al tratarse de una enfermedad con letalidad cercana al 100% una vez aparecen síntomas clínicos, publicar orientación ciudadana sin verificación literal de la normativa vigente ni revisión médica/epidemiológica/legal formal representa un riesgo inaceptable.

### Condiciones que bloquean la implementación y publicación

1. Cotejo literal y registro verificado en `F5` de `RM N.° 024-2017/MINSA` (`NTS N.° 131-MINSA/2017/DGIESP`) y `RM N.° 1176-2023-MINSA`, confirmando en SPIJ/El Peruano su estado de vigencia consolidado `2026`.
2. Validación formal por revisores competentes en los `5` dominios de la matriz (médico, epidemiológico/zoonosis, normativo, legal y accesibilidad).
3. Aprobación de un ADR específico para el modelo de procedimiento configurable (`GuidanceProcedure` / `ProcedureVersion`) antes de alterar el número aprobado de `17` entidades (`ADR-06`).
4. Autorización expresa del propietario para implementar y, en una compuerta posterior separada, habilitar publicación.

### Decisión recomendada

**Dictamen:** **`VIABLE CON CONDICIONES — NO IMPLEMENTAR NI PUBLICAR TODAVÍA`**.

**Siguiente paso recomendado:**
1. Conservar este paquete documental (`docs/f6/`) como insumo oficial para gestionar la **revisión normativa consolidada en SPIJ/El Peruano** y la **revisión profesional (médica, zoonosis y legal)**.
2. Paralelamente, si el propietario desea avanzar en frentes sin bloqueo clínico mientras se gestiona la revisión profesional, pueden atenderse los pendientes técnicos ya identificados fuera de F6: respaldo documental de `F5` (`docs/f5-post-merge-closure`), evaluación de la rama UX/UI (`feat/ux-ui-design-system-refresh`), alertas Dependabot de `frontend/` o cierre de `peru.pmtiles` (`<25 MiB`) para `F4`.
