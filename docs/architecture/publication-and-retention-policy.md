# Política de Publicación, Conservación y Trazabilidad — SANVIA (`DEC-12` y `DEC-13`)

- **Estado:** **`Aprobado`** *(especificación de gobernanza editorial y retención aprobada por el propietario el `2026-12-06` junto con [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md) y **Opción 1** para `SUSTITUIDO`; sin implementación todavía).*
- **Alcance:** Directorio de establecimientos (`RENIPRESS` `ODC-By`) y Biblioteca normativa (`Gob.pe MINSA`, metadatos propios + enlaces oficiales sin redistribuir PDFs).

---

## 1. Ciclo de vida en 9 etapas (separación estricta captura vs. publicación)

```mermaid
flowchart LR
    S1["1. Captura (Conector / IngestionRun)"]
    S2["2. Procesamiento (Normalización + SHA-256)"]
    S3["3. Validación Técnica (Pydantic + Reglas Espaciales)"]
    S4["4. Revisión Humana (Review / ValidationIssue)"]
    S5["5. Verificación de Vigencia (Normativa / Estado ACTIVO)"]
    S6["6. Aprobación de Publicación (Rol Validador)"]
    S7["7. Publicación (Catálogo Ciudadano /api/v1/*)"]
    S8["8. Sustitución o Retirada (Nueva versión o Retracción)"]
    S9["9. Conservación Histórica (AuditEvent + Evidence)"]

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9
    S3 -->|"Error crítico / bloqueado"| S9
    S4 -->|"Rechazado"| S9
```

**Reglas invariantes:**
1. **Ningún conector publica directamente** en el catálogo ciudadano (etapa 1 nunca salta a etapa 7).
2. **Prohibida la sustitución silenciosa:** una nueva captura mensual o documental crea un nuevo `IngestionRun` / `Evidence` / `DocumentVersion` y registra diferencias en `AuditEvent`; nunca borra ni sobreescribe silenciosamente datos validados manualmente (`validated_*`).
3. **Prohibido inferir vigencia por disponibilidad HTTP:** que una URL en `gob.pe` o `cdn.www.gob.pe` siga devolviendo HTTP `200` **no** demuestra que la norma esté vigente.

---

## 2. Matriz de estados y transiciones permitidas

### 2.1 Biblioteca normativa (`Document` / `DocumentVersion`)

Para evitar sobrecargar un único atributo con conceptos distintos, el modelo de datos ([data-model.md](./data-model.md)) y esta política separan explícitamente **cuatro dimensiones de estado**:

| Dimensión (campo en `Document`) | Valores permitidos | Qué representa | Quién puede modificarlo |
| :--- | :--- | :--- | :--- |
| **Estado de procesamiento (`processing_status`)** | `ENCONTRADO` → `PROCESADO` → `CLASIFICADO` (o `DESCARTADO`) | Avance técnico de localización, normalización y clasificación. **Nunca convierte un documento ni un eventual resultado OCR en contenido publicable.** | Sistema (batch) / `Editor` en clasificación |
| **Estado de revisión (`review_status`)** | `PENDIENTE_REVISION` → `EN_REVISION` → `VIGENCIA_VERIFICADA` → `INTERPRETACION_REVISADA` *(si incluye resumen)* → `APROBADO_PUBLICACION` (o `RECHAZADO`) | Avance de validación humana (`Review`), sin transiciones automáticas desde el procesamiento. | `Editor` / `Validador` |
| **Estado de vigencia (`validity_status`)** | `NO_VERIFICADA` \| `VIGENTE` \| `MODIFICADA` \| `DEROGADA` | Vigencia jurídica contrastada por humano. **Nunca inferida de un HTTP `200`.** | `Editor` / `Validador` |
| **Estado de publicación (`publication_status`)** | `NO_PUBLICADO` → `PUBLICADO` → `SUSTITUIDO` / `RETIRADO` → `ARCHIVADO` | Autorización y visibilidad efectiva en el catálogo ciudadano (`/api/v1/documents`). | Exclusivamente `Validador` (y `Admin` en retirada de emergencia) |

**Matriz de estados del ciclo de vida y transiciones permitidas (sin transiciones automáticas a publicación):**

| Etapa / Estado | Dimensión afectada | Significado | Quién puede asignarlo | Transiciones permitidas | Visible en `/api/v1/documents` (regla provisional) |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`ENCONTRADO`** | `processing_status` | URL y metadato básico detectados por conector (`IngestionRun`); `publication_status = NO_PUBLICADO` | Sistema (batch) | → `PROCESADO`, `DESCARTADO` | No |
| **`PROCESADO`** | `processing_status` | Metadatos normalizados, URL verificada, `Evidence` registrada *(no publicable)* | Sistema (batch) | → `CLASIFICADO`, `DESCARTADO` | No |
| **`CLASIFICADO`** | `processing_status` | Asignados tipo documental, institución, número y materias; habilita cola de revisión humana | `Editor` / Sistema + revisión | → pasa a `review_status = EN_REVISION` (o `DESCARTADO`) | No |
| **`DESCARTADO`** | `processing_status` | Registro excluido por duplicado, ruido o fuera de alcance; `publication_status = NO_PUBLICADO` | Sistema (reglas) / `Editor` | Estado terminal técnico (conservado en historial) | No |
| **`VIGENCIA_VERIFICADA`** | `review_status` | Vigencia (`validity_status`) contrastada por humano y relaciones `NormativeRelationship` registradas | `Editor` / `Validador` | → `INTERPRETACION_REVISADA`, `APROBADO_PUBLICACION` *(solo ficha metadato+enlace sin resumen editorial)*, `RECHAZADO` | No |
| **`INTERPRETACION_REVISADA`** | `review_status` | Resumen en lenguaje llano y advertencias no clínicas revisadas por humano *(obligatorio si incluye resumen o guía)* | `Validador` *(+ profesional sanitario/legal si algún día se reactiva orientación)* | → `APROBADO_PUBLICACION`, `EN_REVISION`, `RECHAZADO` | No |
| **`APROBADO_PUBLICACION`** | `review_status` | Aprobado formalmente mediante `Review` con fecha y responsable | `Validador` | Habilita cambiar `publication_status` → `PUBLICADO` | No *(hasta marcar `PUBLICADO`)* |
| **`PUBLICADO`** | `publication_status` | Visible al ciudadano con enlace oficial, `validity_status` y fecha de revisión | `Validador` | → `SUSTITUIDO`, `RETIRADO` | **Sí** |
| **`SUSTITUIDO`** | `publication_status` | Reemplazado por nueva versión o norma derogatoria (se conserva trazabilidad histórica completa) | `Validador` | → `ARCHIVADO` | **No por defecto** *(Opción 1 aprobada: solo con `include_superseded=true` o desde `NormativeRelationship`)* |
| **`RETIRADO`** | `publication_status` | Ocultado de vista ciudadana por error grave, enlace inválido o aviso legal | `Validador` / `Admin` | → `review_status = EN_REVISION` o `publication_status = ARCHIVADO` | **No** |
| **`ARCHIVADO`** | `publication_status` | Registro histórico cerrado fuera de circulación pública | `Validador` / `Admin` | Estado terminal de publicación (conservado en historial) | **No** |

> **Regla aprobada sobre `SUSTITUIDO` en `/api/v1/documents` (*Opción 1 aprobada por el propietario el `2026-12-06` en [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md)*):**
> 1. La consulta por defecto de `GET /api/v1/documents` **oculta** documentos con `publication_status = 'SUSTITUIDO'` y devuelve únicamente registros con `publication_status = 'PUBLICADO'` y `review_status = 'APROBADO_PUBLICACION'`.
> 2. Se permite la **consulta histórica explícita** mediante el parámetro opt-in `include_superseded=true` o mediante acceso directo desde relaciones normativas (`NormativeRelationship`).
> 3. Toda visualización de un documento `SUSTITUIDO` exhibe obligatoriamente la advertencia prominente **`DOCUMENTO SUSTITUIDO — NO VIGENTE`**, enlace directo a la norma sucesora y directiva `noindex`, conservando íntegras todas las versiones (`DocumentVersion`), relaciones (`NormativeRelationship`) y eventos de auditoría (`AuditEvent`).

### 2.2 Establecimientos (`Establishment` / `GeographicLocation`)
| Estado editorial | Transiciones permitidas | Regla de publicación |
| :--- | :--- | :--- |
| **`CAPTURADO_STAGING`** → **`VALIDADO_TECNICAMENTE`** | Si no existen bloqueos críticos ni discrepancia con correcciones manuales previas, pasa a cola de **`APROBACION_LOTE`** (`Review` del corte mensual). | Nunca se publica si `operational_status != 'ACTIVO'`. |
| **`EN_REVISION_MANUAL`** | Abierto automáticamente ante `ValidationIssue` crítica/alta (p. ej. `193` IPRESS públicas sin coord., `483` clústeres, `>500 km`). | Puede publicarse en **lista** con `is_mappable = false` y etiqueta `unverified`, pero **nunca como pin en mapa**. |
| **`PUBLICADO`** → **`SUSTITUIDO`** / **`RETIRADO`** | Si un nuevo corte cambia `ESTADO` a `BAJA`/`CIERRE`, sale de la vista ciudadana (`is_publicly_visible = false`) conservando historial. | Cambio auditable en `AuditEvent`. |

---

## 3. Política de conservación, hashes, backups y retirada (`DEC-13`)

| Activo / Información | Regla de conservación y formato | Integridad y acceso | Retención y eliminación |
| :--- | :--- | :--- | :--- |
| **Evidencias originales `ODC-By` (`RENIPRESS`)** | Conservar metadatos de corte + hash `SHA-256` del CSV + `raw_payload_json` para registros cambiados; los CSV completos (~20 MB/mes) se archivan fuera de Git (o se reproducen desde PNDA con su SHA-256) | Hash `SHA-256` verificado al ingerir; solo lectura tras captura | Conservar metadatos y diffs indefinidamente; snapshots crudos >12 meses pueden archivarse en frío |
| **Documentos normativos (`Gob.pe`)** | **Solo metadatos propios + URL oficial + fecha de verificación HTTP** (sin redistribuir PDFs completos). `file_sha256` solo si existe base legal verificada para conservación interna | Prohibida redistribución de copias PDF sin revisión legal | Metadatos y relaciones normativas conservados indefinidamente para trazabilidad de derogaciones |
| **Registros normalizados, `Review` y `AuditEvent`** | `AuditEvent` estrictamente ***append-only*** (sin `UPDATE`/`DELETE` para roles operativos) | RBAC de mínimo privilegio; cifrado en tránsito (TLS) y en reposo en backups | Conservación histórica permanente para reconstrucción de cualquier estado publicado |
| **Datos personales / minimización** | Cero PII ciudadana; teléfonos placeholder en RENIPRESS ocultos; canales de rectificación/supresión para consultorios unipersonales | Revisión periódica de logs (sin IP completas ni consultas GPS) | Supresión o enmascaramiento trazable mediante `Review` + `AuditEvent` |
| **Backups y restauración** | `pg_dump` lógico diario comprimido y cifrado en ubicación separada de la app | Prueba trimestral de restauración local/staging antes de F9 | Retención rotativa (7 diarios, 4 semanales, 6 mensuales) |
| **Retirada de información incorrecta (retracción)** | Protocolo de emergencia: rol `Validador`/`Admin` cambia a `RETIRADO` en `<15 min` (efecto inmediato al invalidar caché) registrando motivo en `Review` + `AuditEvent` | Trazabilidad obligatoria del motivo (error de fuente, coordenada peligrosa, norma derogada o solicitud legal) | No se borra el historial; queda oculto al ciudadano hasta nueva verificación |
