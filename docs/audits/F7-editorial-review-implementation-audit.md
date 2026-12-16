# Auditoría Técnica y de Seguridad — SANVIA `F7`: Flujo de Revisión Editorial y Auditoría Humana

- **Fase / Bloque:** `F7` — Actualización y administración *(primer bloque funcional: flujo administrativo de revisión editorial de establecimientos)*
- **Fecha:** `2026-12-15`
- **Base `origin/main`:** `e3928621208ab0d141bfc0071331c63fcc89f423`
- **Pull Request:** [#18](https://github.com/Blueisazul/salud-publica-platform/pull/18) (`feat/f7-editorial-review-workflow` → `main`, abierta, lista para decisión humana de fusión)
- **Estado del bloque:** **`REVISADA Y CORREGIDA, LISTA PARA DECISIÓN DE MERGE`** *(pruebas locales SQLite `88 passed, 2 skipped, 11 deselected`; migración `0005` verificada en aplicación y reversión `0005 ↔ 0004`; validación PostgreSQL 17 + PostGIS 3.5 ejecutada en GitHub Actions CI)*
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

---

## 4. Hallazgos y correcciones de la revisión final independiente (PR #18)

Durante la auditoría final independiente previa al merge se detectaron y corrigieron los siguientes defectos acotados con pruebas de regresión:

1. **[ALTO] Renderizado silenciosamente vacío del contexto de frescura `DEC-14` (`editorial_detail.html`):** la plantilla referenciaba atributos inexistentes (`resource_name`, `last_success_at`, `threshold_days`) en `ResourceFreshnessReport`. Corregido a `resource_identifier`, `last_content_change_at|default:last_run_at` y `max_stale_days`, con aserción directa en prueba.
2. **[MEDIO] Máquina de estados de `OCULTAR_PIN` (`editorial.py`):** se bloquea `OCULTAR_PIN` sobre estados no promovidos o terminales (`CAPTURADO_STAGING`, `RETIRADO`, `SUSTITUIDO`), conservándolo únicamente para estados editables y para ocultamiento de emergencia de pin en `PUBLICADO` sin alterar `editorial_status`.
3. **[MEDIO] Concurrencia optimista obligatoria en formulario web (`editorial_views.py`, `editorial_detail.html`):** `expected_editorial_status` y `expected_evidence_id` pasan a `required=True` con renderizado explícito de errores para impedir que un POST omita la guardia optimista, junto con bloqueo progresivo de doble envío en el botón de envío.
4. **[MEDIO] Consistencia `cod_ipress` / `pk` en consultas de incidencias, revisiones y auditoría (`editorial_views.py`, `editorial.py`):** la cola y el detalle ahora coinciden tanto `cod_ipress` como `str(pk)` (alineados con `EstablishmentEditorialService`), con orden determinista `("cod_ipress", "pk")` y prueba `CaptureQueriesContext` confirmando cero N+1 entre páginas de 20 y 5 registros.
5. **[BAJO] Accesibilidad semántica en plantillas Admin (`editorial_queue.html`, `editorial_detail.html`):** incorporados `role="status"`, `role="alert"`, `aria-label` y `<th scope="col">`.
