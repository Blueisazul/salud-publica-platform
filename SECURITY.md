# Política de Seguridad — SANVIA

> **Estado:** Línea base inicial definida en Fase F0 (`BLOCK-00`), actualizada en contexto el `2026-12-06` durante la reconciliación documental de F2 (sin alterar controles ni instrucciones de reporte).
> **Contexto:** Este repositorio ([Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform)) es **público**. Toda persona que contribuya debe tratar cualquier archivo agregado al historial de Git como potencialmente visible de forma permanente.

## 1. Alcance actual

Estado real verificado de fases en el workspace local:

- **F0 (Auditoría e inicialización):** completada y respaldada en `origin/main` (`280b276`).
- **F1 (Investigación y viabilidad):** cierre formal documentado localmente; el respaldo remoto en GitHub del cierre formal permanece pendiente (en `origin/main` constan los entregables de investigación previos al acta de cierre).
- **F2 (Arquitectura y diseño funcional):** **en curso, no cerrada** (`ADR-01` / `DEC-11` aprobada localmente; `ADR-02`–`ADR-11` y diseño de seguridad/privacidad en estado `Propuesto`).
- **F3 (Adquisición y procesamiento):** **bloqueada y no iniciada**.

SANVIA todavía no cuenta con código ejecutable, servicios desplegados ni dependencias instaladas. Esta política mantiene los controles preventivos mínimos vigentes durante F2 y previos a cualquier implementación en F3+.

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

El diseño propuesto de seguridad, RBAC, minimización de datos y amenazas del MVP se detalla en [docs/architecture/security-privacy-model.md](./docs/architecture/security-privacy-model.md) (estado **`Propuesto`**, pendiente de aprobación del propietario en F2) y será auditado antes de cualquier publicación en **F9** (ver [ROADMAP.md](./ROADMAP.md) y [docs/audits/BLOCK-00-repository-audit.md](./docs/audits/BLOCK-00-repository-audit.md)).
