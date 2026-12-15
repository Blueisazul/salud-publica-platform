# ADR-12 — Modelo Conceptual Configurable de Procedimientos de Orientación Ciudadana (`BORRADOR — NO APROBADO`)

- **Identificador:** `ADR-12` *(siguiente identificador libre tras `ADR-01`–`ADR-11`)*
- **Fase:** `F6` — Orientación ciudadana
- **Fecha de redacción:** `2026-12-15`
- **Estado:** **`BORRADOR — PROPUESTO (NO APROBADO, NO IMPLEMENTADO)`**
- **Impacto en `ADR-06` (`17` entidades aprobadas):** Esta propuesta **no modifica todavía** el número aprobado de entidades; su eventual implementación requerirá aprobación expresa del propietario para añadir las entidades de procedimientos configurables y sus migraciones aditivas.

---

## 1. Contexto y problema

SANVIA necesita representar procedimientos de orientación ciudadana (empezando por el piloto de mordedura de animal / rabia) de forma trazable, versionada y mantenible sin programar cada flujo desde cero, garantizando al mismo tiempo:
1. Reutilización estricta de la biblioteca documental (`F5`: `Document`, `DocumentVersion`, `NormativeRelationship`), el sistema de revisiones (`Review`), la auditoría append-only (`AuditEvent`) y el directorio de establecimientos (`F4`).
2. Separación absoluta entre **condiciones de interfaz / navegación informativa** y **reglas o decisiones clínicas** (que están prohibidas en SANVIA).
3. Operación 100% anónima y sin persistencia de respuestas ciudadanas (`Ley N.° 29733` + `D.S. N.° 016-2024-JUS`).
4. Presupuesto US\$0 en licencias y cero motores externos innecesarios.

## 2. Alternativas evaluadas (OSS-First)

| Alternativa | Descripción | Ventajas | Desventajas / Riesgos | Veredicto |
| :--- | :--- | :--- | :--- | :--- |
| **Opción A (Recomendada): Capacidades nativas (`Django + PostgreSQL + Pydantic + Vue 3/TypeScript`)** | Modelos Django versionados (`GuidanceProcedure`, `ProcedureVersion`) con esquema declarativo validado por `Pydantic`, enlace M2M a `DocumentVersion` (F5) y `Review` (validation), API REST v1 solo lectura y renderizador Vue 3 accesible. | `0` dependencias nuevas, `100%` alineado con `ADR-02`/`ADR-03`/`ADR-07`, trazabilidad nativa con `AuditEvent` y `StrictlyReadOnlyGovernanceAdmin`, sin estado de usuario en servidor. | Requiere aprobar formalmente la ampliación controlada de `ADR-06` (de `17` a `19` entidades) antes de crear migraciones. | **PROPUESTA RECOMENDADA** *(pendiente de aprobación)* |
| **Opción B: Motores externos de workflow o reglas (`Camunda`, `Temporal`, `Drools`, suites de encuestas comerciales)** | Delegar el flujo en un motor BPMN/reglas externo. | Diseñadores visuales complejos. | Sobreingeniería severa, coste operativo/RAM incompatible con `ADR-08` (US\$0), licencias duales y alto riesgo de derivar hacia árboles clínicos automatizados. | **DESCARTADA CON JUSTIFICACIÓN** |
| **Opción C: IA / RAG conversacional** | Generar orientación dinámica con LLM sobre PDFs normativos. | Flexibilidad aparente. | Riesgo clínico/legal inaceptable (alucinaciones sobre rabia), viola `DEC-06` y política `METADATA_AND_LINK`. | **DESCARTADA CON JUSTIFICACIÓN** |

## 3. Diseño conceptual propuesto (sin implementación en este bloque)

- **`GuidanceProcedure` (identidad lógica):** `code` único (ej. `PROC-RABIA-MORDEDURA`), `title`, `description`, `active_version` (FK nullable), `created_at`.
- **`ProcedureVersion` (versión inmutable y auditable):**
  - `procedure` (FK), `version_label`, `editorial_status` (`BORRADOR`, `EN_REVISION`, `REQUIERE_RE_REVISION`, `APROBADO_PUBLICACION`, `PUBLICADO`, `RETIRADO`, `ARCHIVADO`).
  - `config_json` validado estrictamente con esquema `Pydantic`: contiene únicamente bloques de seguridad inmediata, etapas informativas (`ui_checklist_only`, `persisted_in_server=false`), advertencias/excepciones (`EXC-*`), enlaces al directorio F4 (`stock_guarantee=false`) y textos de descargo. **El esquema Pydantic rechaza explícitamente cualquier clave de puntuación, triaje, diagnóstico, dosis o cálculo de riesgo.**
  - `document_versions` (M2M hacia `documents.DocumentVersion` de `F5`): trazabilidad exacta a las versiones normativas que sustentan el procedimiento.
  - `reviews` (M2M hacia `validation.Review`): exige los `5` expedientes aprobados (médico, epidemiológico, normativo, legal y accesibilidad) antes de poder pasar a `APROBADO_PUBLICACION`.
  - `next_review_due_at`, `published_at`.
- **Mecanismo de invalidación ante cambios en `F5`:** cuando una `DocumentVersion` vinculada recibe una nueva versión o su `Document` cambia a `MODIFICADA`, `DEROGADA` o `SUSTITUIDO`, el servicio editorial identifica todas las `ProcedureVersion` dependientes, registra un `AuditEvent` y marca una bandera/estado `REQUIERE_RE_REVISION` para alerta administrativa (sin alterar textos ni publicar automáticamente).
- **Gobernanza y publicación:** reutiliza `StrictlyReadOnlyGovernanceAdmin` y la compuerta global `SANVIA_PUBLIC_CATALOG_ENABLED = False` más una bandera explícita de aprobación editorial del procedimiento.

## 4. Consecuencias y bloqueos previos a la aprobación

1. **No implementar** modelos, migraciones, endpoints ni vistas hasta que: (a) el propietario apruebe expresamente este `ADR-12` (y la ampliación controlada de `ADR-06`), y (b) se completen la consolidación normativa literal y los `5` expedientes de validación profesional en [professional-validation-dossiers.md](../f6/professional-validation-dossiers.md).
2. Se mantienen `0` dependencias nuevas y `0` cambios en `backend/` y `frontend/` durante este bloque documental.
