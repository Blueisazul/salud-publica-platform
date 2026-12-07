# Modelo de Seguridad y Privacidad del MVP — SANVIA (Fase F2)

- **Estado:** **`Aprobado`** *(diseño de seguridad y privacidad aprobado como línea base de F2 el `2026-12-06`; sin código ni infraestructura desplegada todavía; controles manuales de GitHub pendientes del propietario).*
- **Marco legal de referencia (`F1-02`):** `Ley N.° 29733` (Protección de Datos Personales del Perú) y su Reglamento vigente `D.S. N.° 016-2024-JUS`, `Ley N.° 30096` (Delitos Informáticos), `D.L. N.° 822` (Derechos de Autor) y `Ley N.° 26842` (Ley General de Salud).
- **Principio central:** **Privacidad por diseño y mínimo privilegio.** El MVP ciudadano opera de forma **100% anónima**: sin cuentas ciudadanas, sin historiales clínicos, sin persistencia de búsquedas personales ni geolocalización del ciudadano en el servidor.

---

## 1. Separación de dominios de usuarios

| Dominio | Tipo de acceso | Datos tratados | Restricciones obligatorias |
| :--- | :--- | :--- | :--- |
| **Ciudadanía (vista pública)** | Anónimo, solo lectura (`GET`) | Consultas efímeras de directorio IPRESS y biblioteca normativa | **Cero cuentas ciudadanas**, cero formularios de síntomas/diagnóstico, cero almacenamiento de GPS o consultas vinculadas a IP en BD, cero rastreadores publicitarios o analítica invasiva. |
| **Administración y curaduría (backoffice)** | Autenticado con RBAC y mínimo privilegio | Cuentas internas de equipo, revisiones (`Review`), aprobaciones de ingesta (`IngestionRun`) y bitácora (`AuditEvent`) | Acceso restringido por rol, sesiones con expiración corta, protección CSRF/fuerza bruta y trazabilidad inmutable de cada cambio. |
| **Procesos de ingesta (batch)** | Proceso interno sin exposición HTTP pública | Lectura de fuentes autorizadas (`SRC-01`, `SRC-04`) y escritura exclusiva en capa cruda/staging | **Sin permisos para publicar directamente** en el catálogo ciudadano ni modificar registros validados manualmente sin generar `ValidationIssue`. |

---

## 2. Autenticación, autorización (RBAC) y mínimo privilegio

1. **Roles administrativos propuestos (3 roles estrictos):**
   - **`Editor / Curador`:** Revisa `ValidationIssue`, propone correcciones geográficas o metadatos normativos en borrador; no puede eliminar registros ni gestionar usuarios.
   - **`Validador / Publicador`:** Aprueba o rechaza `IngestionRun`, promueve fichas y estados de vigencia (`VIGENTE`/`DEROGADA`) a publicación; no gestiona configuración del sistema ni credenciales.
   - **`Administrador técnico`:** Gestiona cuentas, respaldos, parámetros del sistema y permisos; toda acción queda registrada en `AuditEvent`.
2. **Controles de autenticación administrativa:**
   - Contraseñas largas con hashing resistente (`Argon2` o `PBKDF2-SHA256`), sin contraseñas por defecto ni usuarios genéricos (`admin`/`root`).
   - Segundo factor (TOTP/2FA) recomendado antes de exposición a internet en F9.
   - *Rate limiting* y bloqueo progresivo ante intentos fallidos de inicio de sesión; ruta administrativa no trivial (no exponer públicamente `/admin` sin endurecimiento o restricción de red/IP cuando el hosting lo permita).
   - Cookies de sesión con `HttpOnly`, `Secure` (bajo TLS), `SameSite=Lax` (o `Strict`) y caducidad por inactividad.

---

## 3. Seguridad de aplicación, entradas y formularios

- **Validación estricta de entradas:** Todo parámetro de búsqueda, filtro `UBIGEO`, paginación y formulario administrativo se valida por esquema tipado (longitud máxima, listas blancas de enumeraciones, tipos numéricos y rangos geográficos de Perú) en el servidor.
- **Protección contra inyecciones y ataques web comunes (OWASP Top 10):**
  - Consultas parametrizadas vía ORM (prohibido concatenar SQL crudo con entrada de usuario).
  - Escapado automático de plantillas HTML contra XSS y validación estricta de URLs externas (solo esquemas `https://` y `http://` de dominios oficiales verificados; prohibido `javascript:` o `data:`).
  - Protección CSRF obligatoria en todos los formularios administrativos (`POST`/`PUT`/`PATCH`/`DELETE`).
  - Cabeceras HTTP de seguridad en producción: `Content-Security-Policy` (CSP estricta sin scripts de terceros innecesarios), `Strict-Transport-Security` (HSTS), `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: DENY`.
- **Formularios ciudadanos:** En el MVP no existen formularios abiertos de texto libre para relatos médicos ni captura de DNI/teléfono/correo ciudadano (evitando el tratamiento accidental de datos sensibles de salud bajo el `D.S. N.° 016-2024-JUS`).

---

## 4. Gestión de secretos y minimización de datos

- **Variables de entorno:** Toda clave criptográfica (`SECRET_KEY`), credencial de base de datos o parámetro sensible se inyecta exclusivamente mediante variables de entorno locales (`.env` ignorado en [.gitignore](../../.gitignore)) o secretos del entorno de despliegue; nunca en código, migraciones ni documentación.
- **Privacidad en logs y mapas:**
  - Los logs HTTP no deben almacenar cadenas de consulta con coordenadas precisas del usuario ni conservar direcciones IP completas más allá del mínimo técnico de seguridad (anonimización o rotación corta).
  - La estrategia cartográfica basada en **`PMTiles` estático propio** (ver [ADR-04](../decisions/ADR-04-geospatial-and-territorial-limits.md) / `DEC-07` y [ADR-10](../decisions/ADR-10-cartography-and-map-rendering.md) / `DEC-08`, ambos `Propuesto`) evita filtrar la IP y zona de interés del ciudadano a servidores de teselas de terceros.
- **Consultorios unipersonales en RENIPRESS:** Aunque RENIPRESS es público bajo `ODC-By`, se filtran teléfonos placeholder/repetidos y se respeta el derecho de supresión/rectificación si una persona natural titular de un consultorio solicita ajuste respecto a la fuente oficial.

---

## 5. Auditoría, respaldos, recuperación y gestión de vulnerabilidades

1. **Auditoría administrativa:** Toda creación, modificación, aprobación o reversión sobre `Establishment`, `GeographicLocation`, `Document`, `DocumentVersion`, `IngestionRun` o cuentas administrativas escribe un `AuditEvent` inmutable con actor, marca temporal UTC y diferencias antes/después.
2. **Copias de seguridad y recuperación (proporcional al presupuesto US\$0):**
   - Respaldo lógico diario automatizado (`pg_dump` comprimido y cifrado en reposo fuera del servidor de aplicación) de la base de datos (catálogo + revisiones humanas + `AuditEvent`).
   - Los snapshots crudos `ODC-By` mensuales de RENIPRESS son reproducibles desde PNDA y verificables mediante `resource_hash_sha256`.
   - Prueba periódica de restauración en entorno local/staging documentada en runbook antes de F9 (RPO objetivo MVP: `24 h`; RTO objetivo MVP: `< 4 h`).
3. **Gestión de vulnerabilidades y dependencias:**
   - Dependencias fijadas con hashes/versiones en archivos *lock* cuando inicie F3 (todavía no existen en F2).
   - Revisión periódica con herramientas OSS (`pip-audit` / `npm audit` si existiera frontend JS, y *Dependabot alerts* en GitHub una vez existan manifiestos).
   - Política de divulgación coordinada definida en [SECURITY.md](../../SECURITY.md).
   - Controles administrativos de GitHub (**a cargo manual del propietario**): protección de rama `main` (sin *force push* ni borrado), *Secret Scanning* y *Push Protection*.

---

## 6. Matriz proporcional de amenazas y mitigaciones (MVP)

| Amenaza | Prob. | Impacto | Mitigación en el diseño F2 |
| :--- | :---: | :---: | :--- |
| Exposición de secretos en repositorio público GitHub | Media | Crítico | `.gitignore` estricto, variables de entorno, prohibición de credenciales en código y activación manual de *Secret Scanning*/*Push Protection* por el propietario. |
| Captura accidental de datos sensibles de salud (PHI/PII) | Media | Crítico | MVP sin cuentas ciudadanas, sin formularios clínicos abiertos, sin historial de búsquedas y sin persistencia de GPS en servidor. |
| Compromiso del backoffice y alteración maliciosa de ubicaciones o normas | Baja-Media | Crítico | RBAC de mínimo privilegio, 2FA administrativa, CSRF, *rate limiting* y bitácora inmutable `AuditEvent` con rollback por respaldo diario. |
| Envenenamiento o corrupción silenciosa por cambios en RENIPRESS o Gob.pe | Alta | Alto | Conectores aislados en staging, validación por esquema `Pydantic` + reglas espaciales y puerta de aprobación antes de publicar. |
| Suplantación o uso indebido como consejo médico | Media | Crítico | Límites no clínicos permanentes en portada/fichas, orientación antirrábica pospuesta, derivación visible a **Línea 113 Salud** y exclusión de derechos de marca en `Apache-2.0`. |
| Infracción de licencias o scraping ilegal (`Ley 30096` / `D.L. 822`) | Media | Alto | Solo fuentes con base verificada (`SRC-01` `ODC-By`, `SRC-04` metadatos+enlaces respetando `robots.txt`); excluidos `REUNIS`, `DIGEMID`, `GEOMINSA`/`GEOIDEP`, `IMAGEN_1..3` y `PyMuPDF`. |
