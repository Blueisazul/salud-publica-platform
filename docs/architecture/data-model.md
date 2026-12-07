# Modelo de Datos Inicial y Trazabilidad — SANVIA (Fase F2)

- **Estado:** **`Aprobado`** *(diseño conceptual y lógico aprobado por el propietario el `2026-12-06` en [ADR-06](../decisions/ADR-06-data-model-and-traceability.md) / `DEC-10`; sin migraciones ni tablas creadas todavía — base obligatoria para F3).*
- **Alcance cubierto:** Directorio de establecimientos sanitarios (`INCLUIR`) y Biblioteca normativa basada en metadatos y enlaces oficiales (`INCLUIR`). Excluye cuentas ciudadanas, historiales clínicos, orientación sobre mordeduras/rabia (`POSPONER`) y texto completo OCR masivo (`POSPONER`).
- **Principio rector:** Separar explícitamente **datos originales de fuente (crudo)**, **datos normalizados** y **datos validados/publicables**, garantizando trazabilidad completa e historial reconstruible.

---

## 1. Arquitectura de tres capas de datos

```mermaid
flowchart LR
    A["Capa 1: Ingesta y Evidencia Cruda (Source, SourceResource, IngestionRun, Evidence)"]
    B["Capa 2: Normalización y Revisión (Establishment, GeographicLocation, Document, ValidationIssue, Review)"]
    C["Capa 3: Vista Ciudadana Publicada (Solo registros validados y ACTIVO con confianza y vigencia)"]

    A -->|"Transformación determinista"| B
    B -->|"Aprobación humana y reglas"| C
    B -.->|"Bitácora inmutable"| D["AuditEvent (Trazabilidad e historial)"]
```

1. **Capa cruda (`Source`, `SourceResource`, `IngestionRun`, `Evidence`):** Conserva qué se consultó, cuándo, desde qué URL, con qué método y qué hash SHA-256 presentó. Nunca se destruye al actualizar.
2. **Capa normalizada y de control (`Establishment`, `GeographicLocation`, `Document`, `ValidationIssue`, `Review`):** Aplica reglas deterministas (`NORTE=Latitud`/`ESTE=Longitud`, limpieza de placeholders telefónicos, clasificación de `7` estados de confianza, detección de clústeres) y registra incidencias de calidad antes de publicar.
3. **Capa publicada (vista ciudadana):** Solo expone registros cuyo estado editorial esté aprobado/publicable (`ESTADO = 'ACTIVO'` para IPRESS), ocultando pines de ubicaciones dudosas y mostrando procedencia, fecha de corte y estado de vigencia normativa.

---

## 2. Diagrama Entidad-Relación (ER)

```mermaid
erDiagram
    Source ||--o{ SourceResource : "expone"
    SourceResource ||--o{ IngestionRun : "ejecuta"
    IngestionRun ||--o{ Evidence : "produce"

    Organization ||--o{ Establishment : "administra"
    EstablishmentType ||--o{ Establishment : "clasifica"
    AdministrativeArea ||--o{ Address : "ubica_territorio"
    AdministrativeArea ||--o{ AdministrativeArea : "jerarquia_ubigeo"

    Establishment ||--o{ Address : "tiene"
    Establishment ||--o{ GeographicLocation : "tiene"
    Evidence ||--o{ Establishment : "respalda"
    Evidence ||--o{ GeographicLocation : "respalda_coord"

    Organization ||--o{ Document : "emite"
    Document ||--o{ DocumentVersion : "versiona"
    DocumentVersion ||--o{ DocumentSource : "referencia"
    SourceResource ||--o{ DocumentSource : "origina"
    Evidence ||--o{ DocumentVersion : "evidencia"
    Document ||--o{ NormativeRelationship : "origen"
    Document ||--o{ NormativeRelationship : "destino"

    IngestionRun ||--o{ ValidationIssue : "detecta"
    ValidationIssue ||--o{ Review : "resuelve"
    Review ||--o{ AuditEvent : "registra"
```

---

## 3. Catálogo de entidades (17 entidades justificadas)

Se conservan las 17 entidades evaluadas porque cada una responde a una separación de responsabilidades real verificada en F1 (fuentes heterogéneas, anomalías espaciales en RENIPRESS y ausencia de control de vigencia en Gob.pe):

### 3.1 Bloque de fuentes, ingesta y evidencia
| Entidad | Propósito | Campos clave |
| :--- | :--- | :--- |
| **`Source`** | Registro maestro de fuentes institucionales (`SRC-01` RENIPRESS PNDA, `SRC-04` Gob.pe MINSA, IGN PNDA). | `id`, `code`, `name`, `institution`, `license_type` (`ODC-By`, `ART_9B_DL822`, `NO_VERIFICADA`), `redistribution_allowed`, `terms_url`, `active`. |
| **`SourceResource`** | Recurso o endpoint concreto de una fuente (p. ej., feed DCAT XML de RENIPRESS, índice filtrado de `gob.pe/institucion/minsa/normas-legales`). | `id`, `source_id`, `resource_identifier`, `canonical_url`, `format` (`CSV`, `HTML`, `XML`, `SHP`), `expected_frequency`, `robots_policy_checked_at`. |
| **`IngestionRun`** | Ejecución trazable de un conector independiente. | `id`, `source_resource_id`, `started_at`, `finished_at`, `extraction_method`, `source_published_at`, `resource_hash_sha256`, `records_seen`, `records_changed`, `errors_count`, `validation_status`, `approval_status` (`PENDING`, `APPROVED`, `REJECTED`). |
| **`Evidence`** | Registro de evidencia puntual que enlaza un corte/captura con una entidad o campo derivado (preservando el payload crudo normalizado en JSON cuando la licencia lo permite, o solo metadato+hash+URL cuando no). | `id`, `ingestion_run_id`, `external_record_id`, `captured_at`, `source_url`, `payload_sha256`, `raw_payload_json` *(nullable; prohibido para contenido cuya copia no esté autorizada)*, `license_note`. |

### 3.2 Bloque del directorio de establecimientos y geografía
| Entidad | Propósito | Campos clave |
| :--- | :--- | :--- |
| **`Organization`** | Institución responsable o administradora (MINSA, SUSALUD, GORE, EsSalud, Sanidad FFAA/PNP, Privado, PCM). Reutilizada tanto para IPRESS como para emisores normativos. | `id`, `name`, `short_name`, `sector_type` (`PUBLICO`, `PRIVADO`, `MIXTO`), `level` (`NACIONAL`, `REGIONAL`, `LOCAL`). |
| **`EstablishmentType`** | Catálogo normalizado de clasificación/tipo/categoría IPRESS (`I-1`..`III-2`, `SIN_CATEGORIA` para `CATEGORIA='0'`, hospitales, centros, puestos, consultorios). | `id`, `classification`, `facility_type`, `category_code`, `description`. |
| **`AdministrativeArea`** | Jerarquía oficial INEI/IGN de 3 niveles (`DEPARTAMENTO` 2 dígitos → `PROVINCIA` 4 → `DISTRITO` 6 dígitos `UBIGEO`). | `id`, `ubigeo_code` *(único, 6 dígitos en distrito)*, `level` (`DEP`, `PROV`, `DIST`), `name`, `parent_id`, `geom_multipolygon` *(nullable hasta validar IGN `DISTRITOS_LIMITES.zip`)*, `geometry_source`, `geometry_version_date`. |
| **`Establishment`** | Entidad canónica del establecimiento sanitario. | `id`, `source_id`, `origin_identifier`, `cod_ipress` *(8 dígitos con ceros a la izquierda, único)*, `name`, `establishment_type_id`, `organization_id`, `category_raw`, `operational_status` (`ACTIVO`, `CIERRE_TEMPORAL`, `BAJA_PROVISIONAL`, `BAJA_DEFINITIVA`), `phone_raw`, `phone_normalized`, `phone_is_placeholder`, `schedule_raw`, `activity_start_date`, `disa_name`, `red_name`, `microred_name`, `is_publicly_visible`, `captured_at`, `last_verified_at`, `primary_evidence_id`. |
| **`Address`** | Dirección original y normalizada asociada a un establecimiento y su `AdministrativeArea` (`UBIGEO`). | `id`, `establishment_id`, `administrative_area_id`, `address_raw`, `address_normalized`, `department_raw`, `province_raw`, `district_raw`, `ubigeo_raw`, `is_current`, `evidence_id`. |
| **`GeographicLocation`** | Separación explícita entre coordenadas crudas de fuente y coordenadas validadas, con nivel de confianza y detección de clústeres. | `id`, `establishment_id`, `raw_norte_lat`, `raw_este_lon`, `validated_lat`, `validated_lon`, `geom_point` *(WGS84 `EPSG:4326`, solo poblado si es válido)*, `confidence_state` *(7 estados)*, `precision_level` (`EXACTA`, `APROXIMADA`, `NINGUNA`), `cluster_id`, `cluster_size`, `crosses_ubigeo`, `distance_to_declared_dept_km`, `corroboration_source`, `is_mappable`, `captured_at`, `last_verified_at`, `evidence_id`. |

### 3.3 Bloque de biblioteca normativa
| Entidad | Propósito | Campos clave |
| :--- | :--- | :--- |
| **`Document`** | Identidad lógica de una norma o documento oficial sanitario (independiente de sus versiones o modificaciones). Separa explícitamente procesamiento, revisión, vigencia y publicación (alineado con [publication-and-retention-policy.md](./publication-and-retention-policy.md) y [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md), ambos `Propuesto`). | `id`, `organization_id`, `title`, `document_type` (`LEY`, `DS`, `DL`, `RM`, `RD`, `DIRECTIVA`, `NTS`, `GUIA`), `norm_number`, `subject_tags`, `published_at`, `effective_from`, `processing_status` (`ENCONTRADO`, `PROCESADO`, `CLASIFICADO`, `DESCARTADO`), `review_status` (`PENDIENTE_REVISION`, `EN_REVISION`, `VIGENCIA_VERIFICADA`, `INTERPRETACION_REVISADA`, `APROBADO_PUBLICACION`, `RECHAZADO`), `validity_status` (`NO_VERIFICADA`, `VIGENTE`, `MODIFICADA`, `DEROGADA`), `publication_status` (`NO_PUBLICADO`, `PUBLICADO`, `SUSTITUIDO`, `RETIRADO`, `ARCHIVADO`), `last_reviewed_at`, `next_review_due_at`, `non_clinical_disclaimer_required`. |
| **`DocumentVersion`** | Captura/versión concreta de un documento (metadatos + referencia de extracción + hash solo si conservación legal está autorizada). | `id`, `document_id`, `version_label`, `captured_at`, `extraction_method` (`HTML_METADATA`, `PDF_NATIVE_META`, `MANUAL`), `file_sha256` *(nullable; solo si se conserva legalmente)*, `summary_plain_language`, `processing_status`, `review_status`, `publication_status`, `evidence_id`. |
| **`DocumentSource`** | Vínculo entre una versión documental y una o más URLs oficiales (`gob.pe`, `cdn.www.gob.pe`, `bvs.minsa.gob.pe`). | `id`, `document_version_id`, `source_resource_id`, `official_url`, `pdf_url`, `is_primary_official`, `last_http_status`, `last_checked_at`, `redistribution_policy` (`LINK_ONLY`, `METADATA_AND_LINK`). |
| **`NormativeRelationship`** | Grafo explícito de relaciones entre normas (`MODIFICA`, `DEROGA`, `REGLAMENTA`, `COMPLEMENTA`, `SUSTITUYE`). | `id`, `source_document_id`, `target_document_id`, `relation_type`, `effective_date`, `evidence_note`, `verified_by_review_id`. |

### 3.4 Bloque de calidad, revisión humana y auditoría
| Entidad | Propósito | Campos clave |
| :--- | :--- | :--- |
| **`ValidationIssue`** | Incidencia detectada automáticamente o manualmente (coordenada `(0,0)`, clúster multi-UBIGEO, desvío `>500 km`, teléfono placeholder, URL oficial rota, vigencia normativa sin verificar). | `id`, `ingestion_run_id`, `entity_type`, `entity_id`, `issue_code`, `severity` (`CRITICA`, `ALTA`, `MEDIA`, `BAJA`), `description`, `status` (`ABIERTA`, `EN_REVISION`, `RESUELTA`, `DESCARTADA`), `detected_at`. |
| **`Review`** | Decisión humana documentada de validación, corrección o aprobación editorial (separa ingesta de publicación). | `id`, `reviewer_user_id`, `entity_type`, `entity_id`, `validation_issue_id`, `action` (`APROBAR`, `RECHAZAR`, `CORREGIR_COORDENADA`, `MARCAR_VIGENCIA`, `OCULTAR_PIN`), `rationale`, `supporting_source_url`, `reviewed_at`. |
| **`AuditEvent`** | Bitácora append-only (inmutable) de cambios relevantes sobre entidades y acciones administrativas. | `id`, `occurred_at`, `actor_type` (`SYSTEM_INGESTION`, `ADMIN_USER`), `actor_id`, `entity_type`, `entity_id`, `event_type`, `diff_before_json`, `diff_after_json`, `ingestion_run_id`, `review_id`. |

---

## 4. Reglas obligatorias de calidad y negocio

### 4.1 Directorio de establecimientos (`RENIPRESS` — `SRC-01`)
1. **Filtrado de visibilidad ciudadana:** Solo los establecimientos con `operational_status = 'ACTIVO'` son visibles en la vista pública (los `9,287` inactivos/cerrados/de baja se conservan en base de datos para trazabilidad histórica e integridad referencial).
2. **Mapeo espacial verificado:** Siempre interpretar `NORTE` como **Latitud** y `ESTE` como **Longitud** en `WGS84 (EPSG:4326)` — ignorando la inversión defectuosa del diccionario PDF oficial.
3. **Prohibición de publicación automática de coordenadas dudosas:** `is_mappable = false` para `SIN_COORDENADAS`, `COORDENADA_INVALIDA`, `FUERA_DE_PERU`, `INCONSISTENCIA_TERRITORIAL` y cualquier clúster con `crosses_ubigeo = true` o `cluster_size >= 3` sin verificación manual individual.
4. **Prohibición de centroides distritales como ubicación de IPRESS:** Nunca poblar `validated_lat`/`validated_lon` con el centroide de `AdministrativeArea`. Los establecimientos no mapeables siguen siendo consultables por búsqueda textual y filtros `UBIGEO` con advertencia explícita.
5. **Limpieza de teléfonos y exclusión de fotografías:** Marcar `NO TIENE`, `ACTUALIZAR`, `0`, `S/N`, `000-000000` y números repetidos masivamente como `phone_is_placeholder = true` (no mostrar como teléfono confirmado); excluir completamente `IMAGEN_1..3` hasta contar con licencia verificada.

### 4.2 Biblioteca normativa (`Gob.pe MINSA` — `SRC-04`)
1. **Separación de procesamiento, revisión, vigencia y publicación:** Un documento recién localizado ingresa con `processing_status = 'ENCONTRADO'`, `review_status = 'PENDIENTE_REVISION'`, `validity_status = 'NO_VERIFICADA'` y `publication_status = 'NO_PUBLICADO'`. Ningún conector ni proceso técnico (incluyendo un eventual OCR futuro) puede promover automáticamente un registro a `PUBLICADO` ni marcar una norma como `VIGENTE` sin revisión humana (`Review`). La exposición pública se gobierna exclusivamente por `publication_status` (ver regla provisional conservadora en [publication-and-retention-policy.md](./publication-and-retention-policy.md) y [ux-ui-and-api-contracts.md](./ux-ui-and-api-contracts.md)).
2. **Solo metadatos propios + enlaces oficiales:** En el MVP no se almacenan ni redistribuyen copias de PDFs de guías narrativas (`redistribution_policy = 'METADATA_AND_LINK'`). `file_sha256` solo se registra cuando exista base legal verificada para conservar copia local.
3. **Advertencia permanente:** Toda ficha documental indica que la localización del documento no equivale a interpretación jurídica ni a procedimiento sanitario aprobado para casos individuales.

### 4.3 Reconstrucción del historial
- Toda actualización de `Establishment`, `GeographicLocation`, `Document`, `DocumentVersion` o `NormativeRelationship` genera un `AuditEvent` con `diff_before_json` y `diff_after_json` (y en implementación Django se evalúa apoyar el versionado de modelos con `django-simple-history` y máquinas de estado con `django-fsm-2`, ver [ADR-06](../decisions/ADR-06-data-model-and-traceability.md)).
- Nunca se sobrescriben `raw_norte_lat`, `raw_este_lon`, `phone_raw` ni `Evidence` cuando un revisor corrige manualmente un registro: la corrección se guarda en los campos `validated_*` enlazados a su `Review`.
