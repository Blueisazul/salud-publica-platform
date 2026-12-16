# Auditoría Técnica y de Seguridad — SANVIA `F7`: Flujo de Revisión Editorial y Auditoría Humana

- **Fase / Bloque:** `F7` — Actualización y administración *(primer bloque funcional: flujo administrativo de revisión editorial de establecimientos)*
- **Fecha:** `2026-12-15`
- **Base `origin/main`:** `e3928621208ab0d141bfc0071331c63fcc89f423`
- **Estado del bloque:** **`IMPLEMENTADA, PENDIENTE DE VALIDACIÓN CI / MERGE`** *(pruebas locales SQLite `87/87` aprobadas; validación real PostgreSQL 17 + PostGIS 3.5 en GitHub Actions CI)*
- **Estado global de `F7`:** **`PARCIAL`** *(permanecen pendientes para cierre de F7: sistema de alertas activas de frescura `DEC-14`, consola editorial de documentos y runbooks de respaldo `DEC-13`)*
- **Estado de `F4`:** **`PARCIAL`** *(este bloque entrega la herramienta administrativa que permitirá ejecutar la revisión editorial real sobre Capa 2 cuando se aprovisione staging PostgreSQL/PostGIS)*
- **Compuerta de publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` (intacta; `0` despliegues, `0` publicaciones)

---

## 1. Matriz de reutilización OSS-first (`0` dependencias nuevas, `17` entidades `ADR-06` intactas)

| Necesidad F7 | Componente existente reutilizado | Trabajo nuevo acotado |
| :--- | :--- | :--- |
| Cola y detalle administrativo | Django Admin + `StrictlyReadOnlyGovernanceAdmin` | Rutas personalizadas `editorial-queue/` y `<pk>/editorial-review/` en `EstablishmentAdmin.get_urls()` + 2 plantillas nativas `admin/base_site.html` |
| Permisos administrativos | Django `auth` + `Permission` | Permiso específico `establishments.can_review_establishments` (`0005_establishment_review_permission.py`, solo metadatos `AlterModelOptions`) |
| Decisión editorial atómica | `EstablishmentEditorialService`, `Review`, `ValidationIssue` | Método `record_editorial_decision()` con `select_for_update()`, guardia optimista y 5 decisiones semánticas sin autopublicación |
| Trazabilidad inmutable | `AuditEvent` append-only (ORM + trigger DB PostgreSQL) | Emisión atómica en la misma transacción que `Review` y `Establishment` (fail-closed) |
| Contexto de frescura (`DEC-14`) | `SourceFreshnessChecker` | Lectura pasiva (`record_audit=False`) en detalle de revisión; integración futura para alertas activas documentada |

---

## 2. Transiciones permitidas, seguridad y migración

- **Decisiones editoriales (`EditorialDecision`):**
  - `APROBAR_EDITORIAL` → `Review.Action.APROBAR` → `editorial_status = APROBACION_LOTE` (`is_publicly_visible = False` siempre; nunca `PUBLICADO`; rechaza inactivos, bloqueantes abiertas y aprobaciones duplicadas).
  - `REQUIERE_CORRECCION` / `REQUIERE_EVIDENCIA` → `Review.Action.RECHAZAR` → `editorial_status = EN_REVISION_MANUAL`.
  - `RECHAZAR_PUBLICACION` → `Review.Action.RETIRAR` → `editorial_status = RETIRADO` (`is_publicly_visible = False`).
  - `OCULTAR_PIN` → `Review.Action.OCULTAR_PIN` → nueva `GeographicLocation(is_mappable=False, is_current=True)` no destructiva (`geom_point = NULL` en PostGIS).
- **Seguridad administrativa:**
  - `StrictlyReadOnlyGovernanceAdmin` permanece intacto (`add`/`change`/`delete`/`actions` bloqueados incluso para superusuarios).
  - Separación de 4 niveles probada: anónimo (`302`), autenticado sin staff (`302`), staff sin `establishments.can_review_establishments` (`403`) y revisor autorizado (`200`/`302`).
  - Protección CSRF (`Client(enforce_csrf_checks=True)`), métodos `GET`/`POST` estrictos (`405`), justificación obligatoria (`5–2000` chars), URL de respaldo restringida a `http://`/`https://` y `reviewer_user` ligado exclusivamente a `request.user`.
- **Migración aditiva reversible:** [0005_establishment_review_permission.py](../../backend/apps/establishments/migrations/0005_establishment_review_permission.py) — únicamente `AlterModelOptions` para registrar el permiso `can_review_establishments` (cero alteraciones de tablas, columnas o datos).

---

## 3. Puntos de integración con `DEC-14` y limitaciones vigentes

- El detalle de revisión muestra pasivamente el estado de `SourceFreshnessChecker` (última captura, estado y umbral en días). Un sistema completo de alertas activas/notificaciones `DEC-14` y la gestión de respaldos `DEC-13` quedan para bloques posteriores de `F7`.
- La validación de `test_postgis_f7_editorial_review_atomic_trigger_and_hide_pin` requiere PostgreSQL 17 + PostGIS 3.5 real (ejecutada en GitHub Actions CI; omitida en SQLite local).
