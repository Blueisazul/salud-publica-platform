# Política de Seguridad — SANVIA

> **Estado:** Línea base inicial definida en Fase F0 (`BLOCK-00`), actualizada el `2026-12-06` tras la formalización de decisiones de F2 y transición F2 → F3 (sin alterar controles ni instrucciones de reporte).
> **Contexto:** Este repositorio ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform)) es **público**. Toda persona que contribuya debe tratar cualquier archivo agregado al historial de Git como potencialmente visible de forma permanente.

## 1. Alcance actual

Estado real verificado de fases en el workspace local:

- **F0 (Auditoría e inicialización):** completada y respaldada en `origin/main` (`280b276`).
- **F1 (Investigación y viabilidad):** cerrada formalmente y respaldada en `origin/main` (entregables en `280b276` y acta de cierre formal en `f503276`, excluyendo `docs/research/source-samples/renipress-dcat-metadata.xml`).
- **F2 (Arquitectura y diseño funcional):** **cerrada formalmente el `2026-12-06`** (`ADR-01`–`ADR-11` y diseño de seguridad/privacidad aprobados por el propietario; `Apache-2.0` detectada por GitHub; IGN diferido).
- **F3 (Adquisición y procesamiento):** **`PARCIAL`** (`2026-12-07`, primer bloque técnico local implementado y auditado en [backend/](./backend/README.md) con fixtures sintéticos y entorno `.venv` local; **sin producto público, sin descargas reales, sin validación real PostgreSQL/PostGIS ni servicios desplegados**; controles manuales de GitHub aún **pendientes** del propietario).

Esta política mantiene los controles preventivos obligatorios durante el desarrollo local de F3 y previos a cualquier publicación en F9.

## 2. Reglas obligatorias de seguridad en el repositorio

1. **Cero secretos en Git:** Queda estrictamente prohibido commitear archivos `.env`, tokens, claves API, contraseñas, certificados privados (`*.pem`, `*.key`, `*.p12`) o credenciales de servicios externos.
2. **Privacidad y datos de salud (PII/PHI):** Queda prohibido subir al repositorio datos personales identificables, historiales clínicos, formularios de pacientes o volcados reales con información sensible.
3. **Verificación previa al commit:** Antes de registrar cambios, revisar `git status` y `git diff` para confirmar que no se incluyan archivos temporales, credenciales ni datos sensibles.
4. **Uso de `.gitignore`:** Respetar y mantener actualizado [.gitignore](./.gitignore) conforme evolucionen las herramientas aprobadas en F2+.
5. **Sin servicios externos ni dependencias no autorizadas:** No incorporar credenciales, servicios pagos ni dependencias sin revisión previa y aprobación correspondiente.

## 3. Controles recomendados en GitHub (para el propietario del repositorio)

Durante la auditoría `BLOCK-00` se observó que la rama `main` no tiene protección activa (`protected: false`). Como buena práctica de gobernanza en GitHub (fuera del alcance de modificación automática de F0), se recomienda que el propietario configure cuando corresponda:

- Protección de la rama `main` (evitar *force-push* y eliminaciones accidentales).
- Activación de *Secret Scanning* y *Push Protection* de GitHub.
- Activación de *Dependabot alerts* una vez que existan manifiestos de dependencias en F3+.
- Habilitación de *GitHub Security Advisories* privados para recepción de reportes.

## 4. Cómo reportar un problema de seguridad

Si detectas una vulnerabilidad, un secreto expuesto accidentalmente o un riesgo de privacidad en este repositorio:

- **No abras un Issue público** con detalles explotables ni reproduzcas el valor de un secreto expuesto.
- **Contacta directamente al propietario del repositorio** (`Blueisazul` en GitHub) o utiliza *GitHub Private Vulnerability Reporting* una vez habilitado en la pestaña *Security* del repositorio.
- Incluye únicamente: ubicación del archivo o componente afectado, descripción del riesgo, impacto estimado y pasos mínimos para reproducir o verificar.

## 5. Evolución de esta política

El diseño de seguridad, RBAC, minimización de datos y amenazas del MVP se detalla en [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) (aprobado como línea base de F2 el `2026-12-06`, pendiente de implementación en F3+ y auditoría pre-lanzamiento en **F9**; controles manuales en GitHub aún pendientes del propietario; ver [ROADMAP.md](./ROADMAP.md) y [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)).
