# ADR-11 — Política de publicación, conservación y trazabilidad (`DEC-12` y `DEC-13`)

- **Identificador:** `ADR-11`
- **Decisiones asociadas:** `DEC-12` (Política de publicación y validación de información) y `DEC-13` (Política de conservación de documentos y datos) ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional (segunda ola)
- **Fecha de redacción:** `2026-12-05`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`, incluyendo **Opción 1** para visibilidad de documentos `SUSTITUIDO`; sin flujos implementados todavía).*

---

## 1. Problema y contexto
En salud pública, publicar información desactualizada, una norma derogada presentada como vigente o una ubicación incorrecta genera daño real. Los hallazgos de F1 confirmaron:
- En `Gob.pe` (`SRC-04`) una norma derogada sigue accesible con HTTP `200` sin campo estructurado de vigencia; además las guías narrativas están sujetas al `D.L. N.° 822` y no deben redistribuirse como PDFs completos sin revisión legal.
- En `RENIPRESS` (`SRC-01`) los cortes mensuales modifican cientos de registros (`317` en un mes) y existen anomalías espaciales (`25.71%` sin coord., `483` clústeres, `20` `>500 km`) que requieren curaduría humana persistente sin que el siguiente corte mensual sobrescriba silenciosamente las correcciones validadas.

## 2. Alternativas
1. **Alternativa A — Ciclo de vida explícito de 9 etapas con separación total entre captura, validación técnica, revisión humana, verificación de vigencia, aprobación y publicación + `AuditEvent` *append-only* + metadatos/enlaces sin redistribución de PDFs** (apoyable en `django-simple-history` + `django-fsm-2` si se aprueba `ADR-02`).
2. **Alternativa B — Publicación automática directa tras validación sintáctica (*auto-publish*) con *upsert* plano.** *(Descartada: expone normas derogadas o anomalías geográficas silenciosas y destruye historial.)*
3. **Alternativa C — Almacenamiento y redistribución local de todos los PDFs oficiales descargados.** *(Descartada en el MVP: viola la restricción jurídica `D.L. N.° 822` sobre guías narrativas sin autorización y multiplica coste de almacenamiento bajo presupuesto US\$0.)*

## 3. Criterios de evaluación
Prevención de publicación de información errónea o derogada, reconstrucción completa del historial de cambios, protección contra sustitución silenciosa, cumplimiento legal (`D.L. N.° 822`, `Ley N.° 29733`/`D.S. N.° 016-2024-JUS`, `ODC-By`), velocidad de retirada ante errores críticos y viabilidad operativa para un equipo pequeño.

## 4. Evidencia verificable (`2026-12-05`)
- Política detallada, diagrama de 9 etapas y matrices de transición y retención en [docs/architecture/publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md).
- Verificación en PyPI el `2026-12-05` de paquetes candidatos de soporte (compatibles con `Apache-2.0`, aún no instalados):
  - `django-simple-history` `3.13.0` (`2026-07-22`, `BSD-3-Clause`, `github.com/django-commons/django-simple-history`).
  - `django-fsm-2` `4.3.0` (`2026-10-28`, `MIT`, `github.com/django-commons/django-fsm-2`).
  - `django-reversion` `6.5.2` (`2026-11-12`, `BSD-3-Clause`, `github.com/etianen/django-reversion`).
- Hallazgos jurídicos y de fuentes de `F1-01` ([source-inventory.md](../research/source-inventory.md)) y `F1-02` ([legal-research.md](../research/legal-research.md)).

## 5. Comparación y reglas centrales
- **Ciclo de 9 etapas obligatorio:** `1. Captura → 2. Procesamiento → 3. Validación técnica → 4. Revisión humana → 5. Verificación de vigencia → 6. Aprobación de publicación → 7. Publicación → 8. Sustitución o retirada → 9. Conservación histórica`.
- **Dimensiones de estado separadas (Biblioteca Normativa, alineadas con [data-model.md](../architecture/data-model.md) y [publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md)):**
  - `processing_status`: `ENCONTRADO → PROCESADO → CLASIFICADO` (o `DESCARTADO`) — nunca implica autorización de publicación ni convierte contenido procesado/OCR en publicable.
  - `review_status`: `PENDIENTE_REVISION → EN_REVISION → VIGENCIA_VERIFICADA → INTERPRETACION_REVISADA` *(si incluye resumen)* `→ APROBADO_PUBLICACION` (o `RECHAZADO`) — exclusivamente mediante acción humana (`Review`), sin transiciones automáticas.
  - `validity_status`: `NO_VERIFICADA | VIGENTE | MODIFICADA | DEROGADA` — contrastado por humano.
  - `publication_status`: `NO_PUBLICADO → PUBLICADO → SUSTITUIDO / RETIRADO → ARCHIVADO` — controla la visibilidad en `/api/v1/documents`.
  - **Regla anti-inferencia:** Que un enlace oficial responda HTTP `200` **nunca** autoriza marcar automáticamente un documento como `VIGENTE`.
  - **Metadatos + enlaces:** Se publican únicamente metadatos propios y enlaces directos a la fuente oficial, sin redistribuir PDFs completos sin revisión legal.
- **No sustitución silenciosa:** Todo nuevo corte crea un `IngestionRun` y `Evidence` con hash `SHA-256`; si un registro modificado entra en conflicto con un campo `validated_*` previamente curado, se abre una `ValidationIssue` para decisión humana (`Review`) en vez de sobrescribir.
- **Auditoría, backups y retirada:** `AuditEvent` *append-only* (sin borrado/edición para roles operativos), backups lógicos diarios cifrados (`pg_dump`) con prueba periódica de restauración, minimización estricta de PII y protocolo de retirada de emergencia (`RETIRADO` con invalidación de caché y motivo auditado en `<15 min`).

## 6. Riesgos y limitaciones
- **Cuello de botella editorial humano:** Exigir revisión humana de vigencia normativa y curaduría de anomalías (`193` IPRESS públicas) demanda tiempo humano constante; el sistema debe priorizar colas por severidad y exhibir fechas de `última revisión` / `próxima revisión` (patrón `NHS.uk`).
- **Normativa sanitaria clínica pospuesta:** Si en fases futuras se reactivara la orientación sobre mordeduras/rabia, requerirá adicionalmente validación profesional sanitaria y revisión legal de descargos antes de alcanzar `INTERPRETACION_REVISADA` / `APROBADO_PUBLICACION`.

## 7. Recomendación
Aprobar la **Alternativa A** para **`DEC-12`** y **`DEC-13`**: ciclo de 9 etapas con máquina de estados estricta (implementable con `django-fsm-2` + `django-simple-history` si se aprueba `ADR-02`), prohibición de publicación directa y de sustitución silenciosa, conservación mediante `SHA-256` + `Evidence` + `AuditEvent` *append-only*, política de metadatos y enlaces oficiales para normativa sin redistribución de PDFs, y protocolo formal de retirada de emergencia.

## 8. Consecuencias técnicas
- Toda vista pública `/api/v1/establishments*` y `/api/v1/documents*` filtrará por defecto por `publication_status = 'PUBLICADO'` y `review_status = 'APROBADO_PUBLICACION'` (además de `operational_status = 'ACTIVO'` en IPRESS). Conforme a la **Opción 1 aprobada por el propietario (`2026-12-06`)**, los documentos con `publication_status = 'SUSTITUIDO'` quedan **ocultos por defecto** en `GET /api/v1/documents` y solo son consultables de forma histórica explícita mediante `include_superseded=true` o acceso desde `NormativeRelationship`, exhibiendo obligatoriamente advertencia prominente **`DOCUMENTO SUSTITUIDO — NO VIGENTE`**, enlace directo a la norma sucesora, directiva `noindex` y preservación íntegra de versiones, relaciones y `AuditEvent`.
- Las transiciones entre `processing_status`, `review_status`, `validity_status` y `publication_status` serán validadas en la capa de dominio (impidiendo saltos ilegales o automáticos como `PROCESADO → PUBLICADO`) y escribirán automáticamente un `AuditEvent`.

## 9. Consecuencias operativas y económicas
- Coste de licencias: **US\$0** (`BSD-3` / `MIT`).
- Coste de almacenamiento bajo control al evitar guardar PDFs completos y fotografías `IMAGEN_1..3` (manteniendo la BD cómodamente por debajo de `500 MB`–`1 GB` en el MVP).
- Exige disciplina editorial documentada con fechas de caducidad de revisión.

## 10. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente la **Alternativa A** ([publication-and-retention-policy.md](../architecture/publication-and-retention-policy.md): ciclo de 9 etapas, cuatro dimensiones de estado, `AuditEvent` *append-only*, metadatos+enlaces sin redistribuir PDFs, `SHA-256`, backups y retirada `<15 min`) junto con la **Opción 1 para documentos `SUSTITUIDO`** (ocultos por defecto en `GET /api/v1/documents`; consulta histórica explícita mediante `include_superseded=true` o relaciones normativas; advertencia prominente `DOCUMENTO SUSTITUIDO — NO VIGENTE`; enlace a norma sucesora; `noindex`; conservación íntegra de versiones, relaciones y auditoría). Esta decisión cierra `DEC-12` y `DEC-13`.

## 11. Criterios que obligarían a revisar la decisión
Aprobación futura de asesoría legal que autorice almacenar/indexar copias locales de PDFs estatales (`DEC-06` OCR), reactivación futura del módulo de orientación sobre mordeduras/rabia, o crecimiento del equipo editorial que requiera flujos multi-nivel de aprobación.
