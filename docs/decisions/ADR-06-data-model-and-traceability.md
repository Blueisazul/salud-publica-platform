# ADR-06 — Modelo de datos inicial, separación crudo/validado y trazabilidad (`DEC-10`)

- **Identificador:** `ADR-06`
- **Decisión asociada:** `DEC-10` ([docs/decisions/decision-register.md](./decision-register.md)) *(alineada con [ADR-11](./ADR-11-publication-retention-and-traceability.md) para `DEC-12` y `DEC-13`, ambos `Aprobado` el `2026-12-06`).*
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; sin migraciones ni tablas creadas todavía).*

---

## 1. Contexto
SANVIA transforma datos oficiales dispersos y con problemas verificados de calidad (`RENIPRESS` con `25.52%` inactivos, `25.71%` activos sin coordenadas, `483` clústeres y teléfonos placeholder; `Gob.pe` sin campo estructurado de vigencia normativa) en un directorio y una biblioteca confiables. Cualquier error silencioso o pérdida de linaje compromete la credibilidad cívica y la seguridad informativa del proyecto.

## 2. Problema
Se requiere definir un modelo de datos canónico que: (a) preserve intacta la procedencia y los valores originales de fuente sin sobrescribirlos al normalizar o corregir manualmente, (b) impida que conectores automatizados publiquen directamente datos sin validar, (c) distinga documento capturado de norma vigente, y (d) permita reconstruir el historial completo de cambios.

## 3. Requisitos
- Separación explícita en 3 capas: **crudo (`Evidence`/`IngestionRun`) → normalizado/en revisión (`ValidationIssue`/`Review`) → publicado**.
- Cobertura completa de los campos exigidos para el Directorio (17 atributos/trazabilidad) y la Biblioteca Normativa (14 atributos/trazabilidad) definidos en [docs/architecture/data-model.md](../architecture/data-model.md).
- Cero entidades de cuentas ciudadanas, pacientes o historiales clínicos en el MVP.
- Historial auditable y reconstruible de cambios administrativos y de ingesta.

## 4. Alternativas evaluadas
1. **Alternativa A — Modelo relacional normalizado en 17 entidades con capa de evidencia (`Source`, `SourceResource`, `IngestionRun`, `Evidence`), entidades de dominio separadas (`Establishment`, `Address`, `GeographicLocation`, `AdministrativeArea`, `Document`, `DocumentVersion`, `DocumentSource`, `NormativeRelationship`) y auditoría explícita (`ValidationIssue`, `Review`, `AuditEvent`), apoyable en `django-simple-history` y `django-fsm-2` si se aprueba `ADR-02`.**
2. **Alternativa B — Modelo plano simplificado (2–3 tablas con sobrescritura directa *upsert* por cada corte mensual).**
3. **Alternativa C — Event Sourcing puro sobre almacén de eventos.**

## 5. Evidencia
- `F1-01` ([source-inventory.md](../research/source-inventory.md)): `317` registros cambiaron entre los cortes mensuales de octubre y noviembre 2026 en RENIPRESS (`104` cambios de `ESTADO`, `24` de coordenadas) y las bajas nunca se eliminan físicamente.
- `F1-04` ([geospatial-research.md](../research/geospatial-research.md)): modelo conceptual de `17` metadatos de trazabilidad geográfica.
- `F1-05` ([competitive-analysis.md](../research/competitive-analysis.md)): verificación de `django-simple-history 3.13.0` (`BSD-3`), `django-fsm-2 4.3.0` (`MIT`) y `django-reversion 6.5.2` (`BSD-3`).
- Especificación detallada y diagrama ER en [docs/architecture/data-model.md](../architecture/data-model.md).

## 6. Licencias
- Esquema propio de SANVIA bajo `Apache-2.0` (`ADR-01`).
- Paquetes auxiliares candidatos de auditoría/estados (si se aprueba `ADR-02`): `django-simple-history` (`BSD-3-Clause`), `django-fsm-2` (`MIT`), `django-reversion` (`BSD-3-Clause`) — todos permisivos y 100% compatibles con `Apache-2.0`.
- `raw_payload_json` en `Evidence` se poblará únicamente para fuentes con licencia que permita conservación/reutilización (`ODC-By`); para fuentes `LINK_ONLY`/`METADATA_AND_LINK` (`Gob.pe` guías) solo se guardan metadatos propios, URL oficial y marca de verificación.

## 7. Seguridad
- `AuditEvent` es *append-only* (sin permisos de edición o borrado para roles `Editor`/`Validador`).
- Campos internos (`raw_payload_json`, notas de `Review`, `reviewer_user_id`, `ValidationIssue`) nunca se exponen en los contratos públicos `/api/v1/*`.
- Ausencia total de tablas PII/PHI ciudadanas, reduciendo la superficie regulatoria bajo `Ley N.° 29733` y `D.S. N.° 016-2024-JUS`.

## 8. Coste operativo
- **Alternativa A:** Complejidad moderada y manejable en `PostgreSQL` (`17` tablas claras); evita el coste operativo y cognitivo del *Event Sourcing* puro (Alternativa C) y evita la pérdida irreversible de evidencia y correcciones humanas que sufriría un *upsert* plano (Alternativa B).

## 9. Ventajas (Alternativa A recomendada)
- Protege las correcciones manuales verificadas (ej. las `193` IPRESS públicas sin coordenadas): un nuevo corte mensual de RENIPRESS actualiza `raw_*` y genera `ValidationIssue` si hay discrepancia, pero nunca destruye `validated_*`.
- Permite auditar exactamente qué versión de fuente respaldó cada dato mostrado en una fecha determinada.
- Separa `Document` (identidad normativa), `DocumentVersion` (captura), `DocumentSource` (URLs oficiales) y `NormativeRelationship` (modificaciones/derogaciones), resolviendo la carencia de control de vigencia de `Gob.pe`.

## 10. Desventajas
- Requiere más migraciones, consultas `JOIN` y disciplina en pruebas que un modelo plano de 3 tablas (mitigable mediante vistas/consultas optimizadas y servicios de dominio bien encapsulados).
- Las políticas de retención de `Evidence` y `AuditEvent` y las cuatro dimensiones de estado documental (`processing_status`, `review_status`, `validity_status`, `publication_status`) se articulan con [ADR-11](./ADR-11-publication-retention-and-traceability.md) (`DEC-12` y `DEC-13`, `Propuesto`) y [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md).

## 11. Consecuencias
- Si se aprueba, las migraciones iniciales de F3/F4/F5 seguirán el catálogo de 17 entidades de [docs/architecture/data-model.md](../architecture/data-model.md).
- Impone que ningún conector de F3 pueda publicar directamente en vistas ciudadanas sin atravesar las reglas de validación y aprobación humana ([ADR-11](./ADR-11-publication-retention-and-traceability.md) / `DEC-12`, `Propuesto`).
- Mantiene la puerta abierta para añadir en fases posteriores (sin alterar el núcleo) el esquema declarativo versionado de orientación ciudadana cuando el propietario autorice reactivar ese módulo.

## 12. Recomendación
Se recomienda aprobar la **Alternativa A** (modelo relacional normalizado en 17 entidades con separación estricta crudo/normalizado/validado e historial reconstruible vía `AuditEvent`, complementable con `django-simple-history` y `django-fsm-2` si se aprueba `ADR-02`).

## 13. Estado
**`Aprobado`** (`2026-12-06`, por decisión expresa del propietario; sin migraciones ni código implementado todavía).

## 14. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente la **Alternativa A** para el núcleo F3: modelo relacional normalizado en **`17` entidades**, arquitectura de **tres capas** (`crudo → normalizado/revisión → publicado`), **cuatro dimensiones de estado documental** (`processing_status`, `review_status`, `validity_status`, `publication_status`) y bitácora **`AuditEvent` *append-only*** (complementable con `django-simple-history` y `django-fsm-2` sobre el backend aprobado en `ADR-02`). Esta decisión cierra `DEC-10`.
