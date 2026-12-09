# Política de Seguridad — SANVIA

> **Estado:** Línea base inicial definida en Fase F0 (`BLOCK-00`), actualizada el `2026-12-09` tras el cierre post-merge de F3 ([PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1), merge commit `da8ad25`, CI post-merge `48377341003`; sin alterar reglas preventivas ni instrucciones de reporte).
> **Contexto:** Este repositorio ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform)) es **público**. Toda persona que contribuya debe tratar cualquier archivo agregado al historial de Git como potencialmente visible de forma permanente.

## 1. Alcance actual

Estado real verificado de fases en el workspace local:

- **F0 (Auditoría e inicialización):** **`COMPLETADA Y RESPALDADA`** en `origin/main` (`280b276`).
- **F1 (Investigación y viabilidad):** **`CERRADA FORMALMENTE`** (veredicto histórico `VIABLE CON CONDICIONES`; entregables en `280b276` y acta de cierre formal en `f503276`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml`).
- **F2 (Arquitectura y diseño funcional):** **`CERRADA FORMALMENTE`** el `2026-12-06` (`ADR-01`–`ADR-11` y diseño de seguridad/privacidad aprobados por el propietario; `Apache-2.0` detectada por GitHub; IGN diferido a F4).
- **F3 (Adquisición y procesamiento):** **`COMPLETADA Y VERIFICADA`** (`2026-12-09`): base backend (`9af0ea9`), `SRC-01` RENIPRESS (`24cca7a`), `SRC-04` Gob.pe/MINSA (`ac631b6`, modo estricto `METADATA_AND_LINK`, `raw_payload_json=None`, sin HTML ni PDFs), bloque `F3-06` (`f9d0e67`: promoción controlada con `Review` humana y protección de campos curados, reprocesamiento factual `SRC-04`, endurecimiento solo lectura de `EvidenceAdmin`/`IngestionRunAdmin`/`AuditEventAdmin` y frescura `DEC-14`) y [PR `#1`](https://github.com/Blueisazul/salud-publica-platform/pull/1) (`da8ad25`) integrados en `origin/main` y validados en **GitHub Actions CI con PostgreSQL 17 + PostGIS 3.5** (runs `pull_request` [`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442)/[`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268) y post-merge [`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003), `15/15` pasos en `success`). **F4 permanece `NO INICIADA`. Sin producto público, sin endpoints ciudadanos de catálogo ni servicios desplegados.**
  - *Límite documentado de Django Admin vs. base de datos:* El modo solo lectura en `AuditEventAdmin`, `EvidenceAdmin` e `IngestionRunAdmin` protege exclusivamente la interfaz/capa de aplicación Django Admin y no sustituye los privilegios de rol de PostgreSQL (`REVOKE UPDATE, DELETE, TRUNCATE`) ni los triggers de base de datos (ver plantilla SQL en [postgis_extensions.sql](./backend/apps/establishments/postgis_extensions.sql), donde `trg_audit_event_append_only` está validado en CI y la provisión de permisos `REVOKE` para el rol DBA queda reservada a **F9**).

Esta política mantiene los controles preventivos obligatorios tras el cierre de F3 y previos a cualquier publicación en F9.

## 2. Reglas obligatorias de seguridad en el repositorio

1. **Cero secretos en Git:** Queda estrictamente prohibido commitear archivos `.env`, tokens, claves API, contraseñas, certificados privados (`*.pem`, `*.key`, `*.p12`) o credenciales de servicios externos.
2. **Privacidad y datos de salud (PII/PHI):** Queda prohibido subir al repositorio datos personales identificables, historiales clínicos, formularios de pacientes o volcados reales con información sensible.
3. **Verificación previa al commit:** Antes de registrar cambios, revisar `git status` y `git diff` para confirmar que no se incluyan archivos temporales, credenciales ni datos sensibles.
4. **Uso de `.gitignore`:** Respetar y mantener actualizado [.gitignore](./.gitignore) conforme evolucionen las herramientas aprobadas en F2+.
5. **Sin servicios externos ni dependencias no autorizadas:** No incorporar credenciales, servicios pagos ni dependencias sin revisión previa y aprobación correspondiente.

## 3. Controles de seguridad en GitHub (estado al `2026-12-09`)

### Verificados directamente por el agente vía API pública de GitHub
- **Protección de la rama `main` (`ACTIVA`, verificada vía API):** Ruleset [`29032373`](https://github.com/Blueisazul/salud-publica-platform/rules/29032373) (`"Protect main"`, `enforcement: active` sobre `refs/heads/main`, actualizado `2026-12-09T18:02:10.964Z`) bloquea eliminaciones (`deletion`), bloquea *force-push* (`non_fast_forward`) y exige *Pull Request* (`pull_request`, `required_approving_review_count: 0`).
- **Status check obligatorio de CI (`ACTIVO`, verificado vía API):** `required_status_checks` habilitado en el Ruleset `29032373` exigiendo exactamente **`Django + PostgreSQL 17 + PostGIS 3.5 + FTS/unaccent/pg_trgm`** (`GitHub Actions`, `integration_id: 15368`) con **`strict_required_status_checks_policy: true`** (*Require branches to be up to date before merging*: ON). Validado en `pull_request` ([`48323714442`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48323714442), [`48324617268`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48324617268)) y post-merge ([`48377341003`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48377341003), `15/15` pasos `success`).
- **Dependency Graph (`ACTIVO`, verificado vía API):** workflow dinámico `Dependency Graph` (`445767144`, runs [`48104418944`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48104418944) y [`48372551096`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/48372551096) `completed / success`).

### Confirmados por el propietario mediante la interfaz de GitHub *(no consultables por API pública sin autenticación admin)*
- **Dependabot alerts:** **ON** (confirmado por el propietario).
- **Dependabot security updates:** **ON** (confirmado por el propietario).
- **Secret scanning:** **ON** (confirmado por el propietario).
- **Secret scanning alerts:** **ON** (confirmado por el propietario).
- **Push protection:** **ON** (confirmado por el propietario).
- **Política de coste US\$0:** mantener deshabilitados *AI Scan* y *Copilot Autofix*; evaluar *GitHub Private Vulnerability Reporting* y `CodeQL` gratuito cuando corresponda.
- **Mantenimiento CI no bloqueante:** GitHub Actions emite una advertencia de deprecación sobre Node.js 20 en `actions/checkout@v4` y `actions/setup-python@v5` (observada en run `48377341003`), registrada como mantenimiento pendiente sin afectar el cierre de F3.

## 4. Cómo reportar un problema de seguridad

Si detectas una vulnerabilidad, un secreto expuesto accidentalmente o un riesgo de privacidad en este repositorio:

- **No abras un Issue público** con detalles explotables ni reproduzcas el valor de un secreto expuesto.
- **Contacta directamente al propietario del repositorio** (`Blueisazul` en GitHub) o utiliza *GitHub Private Vulnerability Reporting* una vez habilitado en la pestaña *Security* del repositorio.
- Incluye únicamente: ubicación del archivo o componente afectado, descripción del riesgo, impacto estimado y pasos mínimos para reproducir o verificar.

## 5. Evolución de esta política

El diseño de seguridad, RBAC, minimización de datos y amenazas del MVP se detalla en [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) (aprobado como línea base de F2 el `2026-12-06`; controles de F3 implementados y verificados; provisión SQL `REVOKE` de rol DBA y auditoría pre-lanzamiento reservados a **F9**; ver [ROADMAP.md](./ROADMAP.md), [F3-closure-audit-consolidated.md](./docs/audits/F3-closure-audit-consolidated.md) y [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)).
