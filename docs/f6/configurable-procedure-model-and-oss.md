# F6 — Modelo Funcional Configurable, Integración F4/F5, Análisis OSS-First y Privacidad

- **Estado:** **`DISEÑO CONCEPTUAL — NO IMPLEMENTADO`** *(sin nuevos modelos Django, sin migraciones y sin nuevas dependencias en este bloque; cualquier incorporación futura requerirá ADR y autorización expresa)*.

---

## 1. Modelo conceptual de procedimiento configurable (Entregable 6)

El objetivo es representar futuras guías ciudadanas mediante configuración versionada y auditable, **sin convertir nunca una condición de interfaz en una regla clínica**.

```mermaid
erDiagram
    GuidanceProcedure ||--o{ ProcedureVersion : "tiene historial"
    ProcedureVersion ||--o{ ProcedureStep : "ordena etapas"
    ProcedureVersion ||--o{ ProcedureWarning : "define excepciones"
    ProcedureVersion }o--o{ DocumentVersion : "vincula evidencia F5"
    ProcedureVersion }o--o{ Review : "requiere aprobaciones"
    ProcedureVersion ||--o{ AuditEvent : "registra auditoría"
    ProcedureStep }o--o| EstablishmentDirectoryF4 : "enlaza consulta solo lectura"
```

### Separación estricta de reglas

| Tipo de regla | Permitida en SANVIA F6 | Ejemplo |
| :--- | :---: | :--- |
| **Condición de interfaz (UI display)** | **Sí** | Mostrar un bloque informativo adicional si el ciudadano abre el acordeón *"Contacto con murciélago"* |
| **Regla de navegación informativa** | **Sí** | Permitir saltar directamente a la etapa de búsqueda de establecimientos F4 desde una alerta urgente |
| **Regla clínica / cálculo de riesgo** | **PROHIBIDA** | Clasificar exposición en "leve/grave" o calcular si corresponde vacuna/suero |
| **Decisión profesional sanitaria** | **Exclusiva del personal de salud** | Prescribir esquema postexposición, inmunoglobulina, curación o observación del animal |

### Contrato conceptual de configuración (JSON Schema conceptual — solo diseño)

```json
{
  "procedure_code": "PROC-RABIA-MORDEDURA",
  "version_label": "0.1-draft",
  "editorial_status": "BORRADOR_NO_PUBLICADO",
  "title": "Orientación ante mordedura o arañazo de animal",
  "disclaimer_required": true,
  "normative_dependencies": [
    { "document_id": "ref:Document(NTS-131-MINSA-2017-DGIESP)", "document_version_id": "ref:DocumentVersion" },
    { "document_id": "ref:Document(RM-1176-2023-MINSA)", "document_version_id": "ref:DocumentVersion" }
  ],
  "immediate_safety_blocks": ["triada_lavado", "triada_identificacion", "triada_establecimiento"],
  "informative_prompts": [
    { "key": "animal_locatable", "type": "ui_checklist_only", "persisted_in_server": false }
  ],
  "warnings": ["EXC-01", "EXC-02", "EXC-03", "EXC-04", "EXC-05", "EXC-06", "EXC-07", "EXC-08", "EXC-09"],
  "directory_integration": { "endpoint": "/api/v1/establishments", "stock_guarantee": false },
  "governance": {
    "medical_review_id": null,
    "normative_review_id": null,
    "legal_review_id": null,
    "approved_for_publication": false,
    "next_review_due_at": null
  }
}
```

---

## 2. Reutilización e integración con F4 y F5 (Entregable 7)

| Capacidad existente | Módulo reutilizado | Cómo se integra con F6 |
| :--- | :--- | :--- |
| **Base normativa y versiones** | `Document`, `DocumentVersion`, `DocumentSource`, `NormativeRelationship` (`F5`) | Cada `ProcedureVersion` referencia `DocumentVersion` concretas. Si una norma recibe una nueva versión o pasa a `MODIFICADA`/`DEROGADA`/`SUSTITUIDO`, el sistema podrá marcar automáticamente el procedimiento dependiente como **`REQUIERE_RE_REVISION`** (sin despublicar ni modificar textos silenciosamente). |
| **Revisión humana y auditoría** | `Review` (`validation`) + `AuditEvent` (`audit`) + `StrictlyReadOnlyGovernanceAdmin` | Ningún procedimiento podrá publicarse sin registros `Review` de los perfiles obligatorios y rastro append-only en `AuditEvent`. |
| **API normativa** | `GET /api/v1/documents/{id}` (`F5`) | Enlaza al ciudadano desde la Etapa F a la ficha documental oficial y a sus enlaces externos verificados. |
| **Directorio y mapa** | `GET /api/v1/establishments*` (`F4-04`) y componentes `DirectoryView` (`F4-05`) | Reutiliza búsqueda territorial y lista accesible sin abrir CORS, conservando `SANVIA_PUBLIC_CATALOG_ENABLED = False` y advirtiendo que no existe garantía de stock de biológicos. |

---

## 3. Evaluación OSS-First (Entregable 7b)

| Alternativa | Licencia | Compatibilidad stack | Evaluación para SANVIA F6 | Veredicto |
| :--- | :---: | :---: | :--- | :--- |
| **Capacidades nativas existentes (`Django` + `PostgreSQL JSONB/relacional` + `Pydantic` + `Vue 3 / TypeScript`)** | `BSD-3` / `PostgreSQL` / `MIT` (`Apache-2.0` compatible) | **100% nativa** (`0` dependencias nuevas) | Cubre validación estricta de esquema de configuración (`Pydantic`), almacenamiento versionado e inmutable en PostgreSQL, trazabilidad con `Review`/`AuditEvent` y renderizado accesible en Vue 3. | **RECOMENDADA** *(para futura implementación tras ADR)* |
| **Motores externos de reglas/workflow (ej. `Camunda`, `Temporal`, `Drools`, `FormKit`/`SurveyJS` comercial)** | Variada (`Apache-2.0` / dual / propietario) | Baja–Media (añade servicios o licencias duales) | Sobredimensionados para guías informativas lineales sin estado en servidor; además incrementan riesgo de derivar hacia árboles clínicos complejos y rompen presupuesto US\$0 de operación. | **DESCARTADA CON JUSTIFICACIÓN** |

No se instala ningún paquete en este bloque.

---

## 4. Matriz de privacidad, seguridad y cumplimiento (Entregable 8)

Marco jurídico verificado: **`Ley N.° 29733`** (Ley de Protección de Datos Personales) y su nuevo Reglamento **`D.S. N.° 016-2024-JUS`** (publicado `2024-11-30`, vigente desde `2025-03-30`), que clasifica toda información de salud física o mental como **dato sensible** (consentimiento expreso, medidas reforzadas, posible Oficial de Datos Personales prioritario ante tratamiento sistemático y reporte de brechas a la ANPD en `48` horas).

| Dimensión | Decisión de diseño obligatoria | Justificación legal y técnica |
| :--- | :--- | :--- |
| **Identificación ciudadana** | **Cero cuentas, cero DNI, cero nombres, cero teléfonos** | Minimización extrema: la orientación informativa general no requiere identificar al usuario. |
| **Persistencia de respuestas** | **Prohibido almacenar respuestas en backend o BD** | Las listas de verificación de Etapa C se mantienen exclusivamente en memoria efímera del navegador y se descartan al cerrar la pestaña; evita constituir un banco de datos sensibles de salud. |
| **Logs del servidor y proxy** | **No enviar respuestas sanitarias en query strings (`GET ?mordedura=...`)** | Evita exposición accidental de datos de salud en logs HTTP, caché CDN o historial del navegador. |
| **Telemetría y analítica externa** | **Prohibida** (cero Google Analytics, cero píxeles de terceros) | Evita transferencia transfronteriza no consentida de contexto sanitario + IP. |
| **Geolocalización** | **Sin GPS obligatorio**; búsqueda territorial por UBIGEO/distrito en directorio F4 | Mantiene privacidad por diseño (`security-privacy-model.md`). |
| **Compuerta de publicación** | **`SANVIA_PUBLIC_CATALOG_ENABLED = False`** intacta | Ningún flujo ni catálogo se expone sin autorización expresa y validaciones completas. |
