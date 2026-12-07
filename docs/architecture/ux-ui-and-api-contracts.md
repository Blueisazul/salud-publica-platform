# Diseño UX/UI y Contratos API del MVP — SANVIA (Fase F2)

- **Estado:** **`Aprobado`** *(especificación funcional y de contratos aprobada por el propietario el `2026-12-06` bajo Paquete 1 y Opción 1 de [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md); sin componentes visuales ni endpoints implementados todavía).*
- **Alcance cubierto:** Exclusivamente los dos módulos aprobados para el MVP — **(1) Directorio de establecimientos sanitarios** y **(2) Biblioteca normativa con metadatos y enlaces oficiales**. No incluye módulos pospuestos (orientación sobre mordeduras/rabia, OCR masivo, IA conversacional ni cuentas ciudadanas).
- **Principios de experiencia:** *Mobile-first*, accesible (objetivo de diseño `WCAG 2.2 AA`, aún no implementado ni auditado sobre interfaz funcional; alineado con [accessibility.md](../design-system/accessibility.md) y [ADR-07](../decisions/ADR-07-frontend-architecture.md)), lenguaje llano en español peruano, bajo consumo de datos, transparencia de procedencia y límites no clínicos visibles en todo momento.

---

## 1. Principios transversales de interfaz ciudadana

1. **Identidad independiente y aviso no clínico:** Encabezado y pie claros indicando que SANVIA es una plataforma cívica independiente (no representa al MINSA ni a SUSALUD), no realiza diagnósticos ni garantiza disponibilidad en tiempo real de vacunas o citas, con enlace/botón visible a la **Línea 113 Salud** y emergencias.
2. **Privacidad sin fricción:** Acceso inmediato sin registro, sin cookies de seguimiento y sin solicitar ubicación GPS al cargar la página (si en el futuro se ofrece un botón voluntario *"Cerca de mí"*, se procesará solo en el navegador del usuario o en consulta efímera sin almacenamiento en servidor).
3. **Honestidad geográfica y normativa:** Todo dato mostrado exhibe **fuente oficial**, **fecha de corte/actualización** y **estado de confianza o vigencia** mediante etiquetas textuales + iconos accesibles (nunca dependientes solo del color).

---

## 2. Flujos UX/UI — Módulo 1: Directorio de establecimientos

```mermaid
flowchart TD
    Home["Página inicial: Buscador rápido, accesos Directorio/Normativa y aviso Línea 113"]
    Search["Búsqueda y filtros: Texto libre, UBIGEO, Sector, Categoría y Estado geográfico"]
    Results["Vista de resultados: Lista accesible (incluye IPRESS sin mapa) y Mapa opcional"]
    Detail["Ficha del establecimiento: Datos RENIPRESS, procedencia, fecha y confianza geográfica"]
    Map["Mapa interactivo: solo pines con is_mappable=true y contador de no mapeables"]

    Home --> Search
    Search --> Results
    Results --> Detail
    Results <--> Map
    Map --> Detail
```

### Pantallas y requisitos mínimos del Directorio
1. **Página inicial:** Barra única de búsqueda (nombre, distrito o código `COD_IPRESS`), acceso directo a *Directorio de establecimientos* y *Biblioteca normativa*, banner sobrio con límites no clínicos y derivación a **Línea 113 Salud** / servicios oficiales (`SIS`, `EsSalud`, `DIGEMID`).
2. **Búsqueda y filtros geográficos:**
   - Campo textual (tolera tildes y errores menores vía `unaccent` + `pg_trgm`).
   - Filtros encadenados `Departamento → Provincia → Distrito` (`UBIGEO`), `Sector` (Público MINSA/GORE/EsSalud/Sanidad vs. Privado), `Categoría` (`I-1`..`III-2`, `Sin categoría`) y casilla opcional *"Mostrar solo establecimientos con ubicación verificada en mapa"*.
   - Filtro permanente por defecto: solo IPRESS `ESTADO = 'ACTIVO'`.
3. **Vista de resultados:** Tarjetas ordenables por relevancia, nombre o categoría; muestra siempre nombre, categoría, sector, distrito/provincia/departamento, dirección y **etiqueta de confianza geográfica** (p. ej. `Ubicación verificada`, `Coordenada oficial sin corroborar`, `Sin ubicación en mapa — ver dirección`).
4. **Mapa:** Muestra **únicamente** pines con `is_mappable = true` (`VERIFICADA_MANUALMENTE`, `COINCIDENTE_CON_DISTRITO` o `DECLARADA_EN_PERU` no perteneciente a clústeres multi-UBIGEO). Incluye contador visible del tipo *"Mostrando X en mapa; Y establecimientos adicionales sin ubicación mapeable disponibles en la lista"* y atribución `© OpenStreetMap contributors` / `SUSALUD RENIPRESS (ODC-By)`.
5. **Ficha del establecimiento:**
   - Identificación (`NOMBRE`, `COD_IPRESS`, `CATEGORIA`, `CLASIFICACION`, `INSTITUCION`, red/microrred si aplica).
   - Ubicación textual (`DIRECCION`, `DISTRITO / PROVINCIA / DEPARTAMENTO`, `UBIGEO`).
   - Mapa embebido **solo si `is_mappable = true`**; en caso contrario, recuadro informativo claro (*"Este establecimiento está activo en RENIPRESS, pero sus coordenadas oficiales no están disponibles o no superaron la validación territorial. Verifica la dirección antes de desplazarte."*).
   - Teléfono y horario mostrados con advertencia cuando provengan sin validación directa (ocultando placeholders `NO TIENE`/`ACTUALIZAR`/`000-000000`).
   - Bloque obligatorio de **Procedencia y trazabilidad**: fuente (`RENIPRESS — SUSALUD vía PNDA`), licencia (`ODC-By`), fecha del corte mensual y fecha de última verificación.

---

## 3. Flujos UX/UI — Módulo 2: Biblioteca normativa

```mermaid
flowchart TD
    LibHome["Página de búsqueda normativa: Texto libre y filtros Institución/Tipo/Materia/Vigencia"]
    LibRes["Resultados normativos: Relevancia o fecha con distintivo de vigencia"]
    LibDetail["Ficha documental: Metadatos, vigencia, relaciones, enlace oficial y aviso no clínico"]
    OffURL["Fuente oficial externa (Gob.pe / cdn.www.gob.pe)"]

    LibHome --> LibRes
    LibRes --> LibDetail
    LibDetail --> OffURL
```

### Pantallas y requisitos mínimos de la Biblioteca Normativa
1. **Página de búsqueda:** Campo textual por título, número de norma (ej. `RM 1176-2023-MINSA`) o materia; filtros por `Institución emisora` (`MINSA`, `SUSALUD`, etc.), `Tipo documental` (`Ley`, `D.S.`, `R.M.`, `Directiva`, `NTS`, `Guía`), `Materia/Tema`, `Rango de fechas` y `Estado de vigencia` (`Vigente`, `Modificada`, `Derogada`, `No verificada`).
2. **Resultados:** Lista clara con título, número de norma, institución, fecha de publicación y distintivo visible de vigencia (`Vigente` / `Modificada` / `Derogada` / `Vigencia no verificada`).
3. **Ficha documental:**
   - Metadatos completos (institución responsable, tipo, número, fecha de publicación, fecha de vigencia si verificada, última revisión humana).
   - Resumen descriptivo breve (cuando exista revisión editorial) y lista de normas relacionadas (`Modifica a`, `Modificada por`, `Derogada por`).
   - Botón destacado **"Ver documento en fuente oficial"** apuntando a la URL verificada en `gob.pe` / `cdn.www.gob.pe` (sin redistribuir copias de PDFs no autorizados).
   - **Advertencia obligatoria permanente:** *"La localización de un documento oficial en SANVIA es estrictamente informativa y no equivale a una interpretación jurídica ni a un procedimiento o recomendación sanitaria validada para casos individuales. Ante dudas médicas o emergencias, comuníquese con la Línea 113 Salud o acuda a un establecimiento de salud."*

---

## 4. Contratos API REST v1 (propuestos)

- **Convenciones generales:**
  - Prefijo: `/api/v1/` (solo lectura `GET` para el dominio público del MVP).
  - Formato: `application/json; charset=utf-8`.
  - Paginación estándar: `page` (default `1`), `page_size` (default `20`, máximo `100`), devolviendo `meta: { total, page, page_size, total_pages }`.
  - Errores consistentes (`RFC 7807` / `application/problem+json`): `{ "type", "title", "status", "detail", "errors": [...] }` para `400` (parámetro inválido), `404` (no encontrado), `429` (límite de tasa excedido) y `500` (error interno sin trazas sensibles).
  - **Campos internos estrictamente excluidos de toda respuesta pública:** `reviewer_user_id`, notas internas de `Review`, `raw_payload_json`, `phone_raw` cuando sea placeholder, `raw_norte_lat`/`raw_este_lon` cuando `is_mappable = false`, detalles de `ValidationIssue` internos y registros `Establishment` con `operational_status != 'ACTIVO'`.

### 4.1 `GET /api/v1/establishments` — Buscar establecimientos
- **Parámetros de consulta:**
  - `q` (string, max `120`): búsqueda textual sobre nombre, dirección y código IPRESS.
  - `department_code` (2 dígitos), `province_code` (4 dígitos), `ubigeo` (6 dígitos).
  - `sector` (`PUBLICO` | `PRIVADO` | `MIXTO`), `organization` (slug/código), `category` (`I-1`..`III-2` | `SIN_CATEGORIA`).
  - `mappable_only` (`true` | `false`, default `false`), `confidence_state` (lista de estados permitidos).
  - `sort` (`relevance` | `name_asc` | `name_desc` | `category_asc`, default `relevance` si hay `q`, o `name_asc`).
  - `page`, `page_size`.
- **Respuesta `200 OK` (ejemplo de estructura):**
  ```json
  {
    "meta": { "total": 142, "page": 1, "page_size": 20, "total_pages": 8 },
    "data": [
      {
        "id": "est_00002806",
        "cod_ipress": "00002806",
        "name": "HOSPITAL NACIONAL ...",
        "category": "III-1",
        "institution": "MINSA",
        "sector": "PUBLICO",
        "status": "ACTIVO",
        "address": "AV. ...",
        "ubigeo": "150101",
        "department": "LIMA",
        "province": "LIMA",
        "district": "LIMA",
        "location": {
          "is_mappable": true,
          "confidence_state": "COINCIDENTE_CON_DISTRITO",
          "precision_level": "EXACTA",
          "lat": -12.0464,
          "lon": -77.0428
        },
        "provenance": {
          "source_code": "SRC-01",
          "source_name": "RENIPRESS (SUSALUD - PNDA)",
          "license": "ODC-By 1.0",
          "source_snapshot_date": "2026-11-30"
        }
      }
    ]
  }
  ```

### 4.2 `GET /api/v1/establishments/{cod_ipress}` — Consultar ficha de establecimiento
- **Parámetros:** `cod_ipress` (8 dígitos; valida formato y devuelve `400` si es inválido o `404` si no existe o no está `ACTIVO`).
- **Campos públicos adicionales:** `classification`, `facility_type`, `disa`, `red`, `microred`, `phone` (`null` si `phone_is_placeholder = true`), `schedule_text`, `location` (con `lat: null, lon: null` y `warning_message` cuando `is_mappable = false`), `provenance` (`captured_at`, `last_verified_at`, `official_source_url`, `attribution_text`), `disclaimer`.

### 4.3 `GET /api/v1/establishments/locations` — Consultar ubicaciones mapeables
- **Propósito:** Alimentar la capa de puntos del mapa en el visor sin transferir campos pesados de ficha y **excluyendo estrictamente registros con `is_mappable = false`**.
- **Parámetros:** `bbox` (`min_lon,min_lat,max_lon,max_lat`, validado dentro de los límites de Perú), mismos filtros `ubigeo`/`sector`/`category`/`q`, `limit` (default `500`, máximo `2000`).
- **Respuesta `200 OK`:** Colección `GeoJSON FeatureCollection` ligera (`cod_ipress`, `name`, `category`, `sector`, `confidence_state`) + `meta: { mapped_count, unmapped_matching_count }` para que la interfaz siempre advierta cuántos establecimientos coincidentes quedaron fuera del mapa por falta de ubicación confiable.

### 4.4 `GET /api/v1/documents` — Buscar documentos normativos
- **Parámetros de consulta:**
  - `q` (string, max `150`): búsqueda textual sobre título, número de norma y resumen.
  - `institution` (código/slug), `document_type` (`LEY`, `DS`, `RM`, `NTS`, `DIRECTIVA`, `GUIA`), `subject` (etiqueta temática), `validity_status` (`VIGENTE`, `MODIFICADA`, `DEROGADA`, `NO_VERIFICADA`).
  - `published_from`, `published_to` (`YYYY-MM-DD`).
  - `include_superseded` (`false` | `true`, default **`false`** — Opción 1 aprobada en [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md)).
  - `sort` (`relevance` | `published_desc` | `published_asc`, default `published_desc` sin `q`).
  - `page`, `page_size`.
- **Respuesta `200 OK`:** Lista paginada con `id`, `norm_number`, `title`, `document_type`, `institution`, `subjects`, `published_at`, `effective_from`, `validity_status`, `publication_status`, `superseded_by_document_id` *(nullable)*, `superseded_warning` *(obligatorio si `publication_status = 'SUSTITUIDO'`: `DOCUMENTO SUSTITUIDO — NO VIGENTE`)*, `last_reviewed_at`, `official_url`, `pdf_url` y `disclaimer_code`. *(Opción 1 aprobada el `2026-12-06`: por defecto devuelve exclusivamente `publication_status = 'PUBLICADO'` y `review_status = 'APROBADO_PUBLICACION'`; solo incluye `SUSTITUIDO` cuando `include_superseded=true`.)*

### 4.5 `GET /api/v1/documents/{id}` — Consultar ficha documental
- **Parámetros:** `id` (identificador canónico del documento). Permite consultar fichas `PUBLICADO` y, para trazabilidad histórica desde relaciones normativas (`NormativeRelationship`), fichas `SUSTITUIDO` (siempre con advertencia `DOCUMENTO SUSTITUIDO — NO VIGENTE`, enlace a norma sucesora y cabecera/metadato `noindex`). `NO_PUBLICADO`, `RETIRADO` y `ARCHIVADO` devuelven `404`.
- **Campos públicos:** Todos los metadatos del documento + `version` (`version_label`, `captured_at`, `extraction_method`, `summary_plain_language`), `official_sources` (lista de URLs oficiales y fecha de última comprobación HTTP), `relationships` (`modifies`, `modified_by`, `repeals`, `repealed_by`), `provenance` y `disclaimer` no clínico/no jurídico obligatorio.

### 4.6 `GET /api/v1/sources/metadata` — Consultar metadatos y procedencia
- **Propósito:** Transparencia pública sobre las fuentes activas en SANVIA, sus licencias, atribución y frescura de última ingesta aprobada.
- **Parámetros:** `source_code` (opcional, ej. `SRC-01`, `SRC-04`).
- **Respuesta `200 OK`:** Lista de fuentes activas con `source_code`, `name`, `institution`, `license_type`, `attribution_text`, `official_portal_url`, `last_approved_snapshot_date`, `last_approved_run_at`, `public_record_count` y `known_limitations` (sin exponer logs de errores internos ni rutas del servidor).

---

## 5. Comunicación Frontend Desacoplado ↔ API y Seguridad

En correspondencia con la arquitectura desacoplada propuesta en [ADR-07](../decisions/ADR-07-frontend-architecture.md) (`DEC-02`) y el [Modelo de Seguridad y Privacidad](./security-privacy-model.md):

### 5.1 Enrutamiento bajo un mismo dominio (reducción de CORS y complejidad)
Se recomienda servir el frontend ciudadano y la API backend **bajo un único dominio público** mediante proxy inverso (`https://sanvia...`):
- `/` y rutas ciudadanas (`/directorio/*`, `/normativa/*`, `/fuentes`) → **Frontend independiente estático** (`Vue 3 + TypeScript + Vite + Tailwind CSS v4` en `Cloudflare Pages`, Paquete 1 aprobado en `ADR-07`/`ADR-08`).
- `/api/v1/*` → **Backend API REST** (`Django + DRF`).
- `/admin/*` (ruta endurecida) → **Backoffice administrativo aislado** (`Django Admin`, nunca enlazado desde la interfaz ciudadana).
- `/tiles/peru.pmtiles` → **Almacenamiento estático** con soporte HTTP `Range`.

**Ventaja clave:** Al compartir origen (`scheme + host + port`), las llamadas del navegador hacia `/api/v1/*` son *same-origin*, eliminando *preflights* `OPTIONS` innecesarios y evitando configuraciones permisivas de CORS en producción.

### 5.2 Políticas de CORS, CSRF, sesiones y autenticación
- **CORS:** Deshabilitado o restringido estrictamente al dominio propio en producción; en desarrollo local Windows (`localhost:3000` → `localhost:8000`) habilitado únicamente mediante lista blanca exacta configurada por variable de entorno (`CORS_ALLOWED_ORIGINS`), nunca `*` con credenciales.
- **Sin autenticación ciudadana en MVP:** Todos los endpoints `/api/v1/*` del MVP son de **solo lectura (`GET`) y anónimos**; no se emiten cookies de sesión, JWT ni tokens al navegador ciudadano.
- **CSRF y sesiones administrativas:** Aisladas exclusivamente en el backoffice (`/admin/*`), con cookies `HttpOnly`, `Secure`, `SameSite=Strict/Lax`, protección CSRF obligatoria en toda escritura (`POST`/`PUT`/`PATCH`/`DELETE`) y sin compartir sesión ni estado con la aplicación ciudadana.
- **Protección de formularios ciudadanos:** Los formularios de búsqueda/filtros solo envían parámetros `GET` validados por esquema (longitud máxima, enumeraciones y formato `UBIGEO`) sin mutar estado del servidor.

### 5.3 Cabeceras de seguridad, variables de entorno, caché y resiliencia
- **Cabeceras HTTP obligatorias (en proxy/app):**
  - `Content-Security-Policy` (estricta: fuentes `Inter` y scripts propios `'self'`, sin `unsafe-inline` innecesario ni rastreadores de terceros).
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains` (bajo HTTPS).
  - `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` bloqueando cámara/micrófono y limitando geolocalización a origen propio si se habilita voluntariamente.
- **Variables de entorno y configuración por entorno:**
  - `PUBLIC_API_BASE` (ej. `/api/v1` en producción mismo-dominio; `http://localhost:8000/api/v1` en dev local) — solo valores no sensibles.
  - `INTERNAL_API_BASE` (solo lado servidor SSR, p. ej. `http://127.0.0.1:8000/api/v1`, nunca expuesto al navegador).
  - Prohibido colocar secretos, credenciales de BD o `SECRET_KEY` en variables públicas del frontend.
- **Límites de solicitudes (*rate limiting*):** Reglas proporcionales por IP en proxy/API (p. ej. `60 req/min` en `/api/v1/establishments*` y `/api/v1/documents*`, más estricto en `/admin/login`), devolviendo `429 Too Many Requests` con cabecera `Retry-After` y formato `RFC 7807`.
- **Caché HTTP:**
  - Fichas y búsquedas públicas: `Cache-Control: public, max-age=300, stale-while-revalidate=3600` + `ETag` derivado de la última ingesta aprobada (invalidación lógica tras cada nuevo corte aprobado).
  - `PMTiles` y fuentes `Inter` WOFF2: caché larga inmutable con versión en nombre de archivo.
- **Manejo accesible de errores de red:** Todo fallo (`4xx`, `5xx`, `429`, timeout o pérdida de conexión) anuncia un mensaje claro mediante `role="alert"` / `aria-live="polite"`, conserva intactos los filtros del usuario, ofrece botón **"Reintentar"** con estado `loading` y mantiene visible la derivación a **Línea 113 Salud** (ver [page-specifications.md](../design-system/page-specifications.md) y [accessibility.md](../design-system/accessibility.md)).
