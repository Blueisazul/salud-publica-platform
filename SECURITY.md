# Política de Seguridad — SANVIA

> **Estado:** Línea base inicial definida en Fase F0 (`BLOCK-00`).
> **Contexto:** Este repositorio ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform)) es **público**. Toda persona que contribuya debe tratar cualquier archivo agregado al historial de Git como potencialmente visible de forma permanente.

## 1. Alcance actual

SANVIA se encuentra en la fase **F0 — Auditoría e inicialización** y todavía no cuenta con código ejecutable, servicios desplegados ni dependencias instaladas. Esta política establece los controles preventivos mínimos antes de iniciar investigación (F1), diseño (F2) e implementación (F3+).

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

Esta política será ampliada en **F2** (modelo de amenazas, autenticación administrativa, controles de privacidad y cumplimiento) y auditada antes de cualquier publicación en **F9** (ver [ROADMAP.md](./ROADMAP.md) y [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)).
