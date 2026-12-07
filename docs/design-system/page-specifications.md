# Especificación de Páginas y Estados del MVP — SANVIA (Fase F2 — Aprobado)

- **Estado:** **`Aprobado`** *(especificación aprobada el `2026-12-06` bajo [ADR-07](../decisions/ADR-07-frontend-architecture.md) y [ADR-11](../decisions/ADR-11-publication-retention-and-traceability.md); sin código ni vistas implementadas todavía).*
- **Aviso sobre ejemplos:** Cualquier nombre, número de norma o código mostrado en esta especificación con fines ilustrativos es **estrictamente FICTICIO** (marcado como `[EJEMPLO FICTICIO]`) y no representa datos oficiales vigentes.

---

## 1. Mapa de navegación del MVP

```mermaid
flowchart LR
    Home["/ (Inicio)"]
    Dir["/directorio (Búsqueda y Mapa IPRESS)"]
    DirDetail["/directorio/:cod_ipress (Ficha Establecimiento)"]
    Lib["/normativa (Biblioteca Normativa)"]
    LibDetail["/normativa/:id (Ficha Documental)"]
    About["/fuentes (Metadatos, Licencias y Límites)"]

    Home --> Dir
    Home --> Lib
    Home --> About
    Dir --> DirDetail
    Lib --> LibDetail
```

---

## 2. Página de Inicio (`/`)

- **Objetivo:** Orientar en menos de 10 segundos hacia el Directorio o la Biblioteca Normativa con claridad cívica y sin elementos promocionales.
- **Estructura vertical:**
  1. **Header global** (identidad `SANVIA`, navegación, enlace de emergencia `Línea 113 Salud`).
  2. **Cabecera editorial sobria (`max-w-[68ch]`):** `H1` (`text-7xl` escritorio / `text-5xl` móvil): propósito de SANVIA (información oficial pública de salud del Perú, trazable y verificable) + aviso visible de independencia no estatal.
  3. **Buscador principal unificado:** Selector de ámbito (`Establecimientos` | `Normas oficiales`) + campo de texto (`min-h-[44px]`) + botón `Buscar` (`action-primary`).
  4. **Dos tarjetas de acceso principal (`2 cols` escritorio / `1 col` móvil):**
     - *Directorio de establecimientos sanitarios:* búsqueda por nombre, categoría y `UBIGEO` sobre padrón `RENIPRESS` (`ESTADO = ACTIVO`) con transparencia de confianza geográfica.
     - *Biblioteca normativa oficial:* búsqueda por institución, materia y vigencia con enlaces directos a `Gob.pe`.
  5. **Bloque de cobertura, actualización y límites:** Resume las fuentes activas (`GET /api/v1/sources/metadata`), fecha del último corte aprobado, límites no clínicos (no diagnostica, no garantiza stock de vacunas ni citas) y derivación a **Línea 113 Salud**, `SIS`, `EsSalud` y `DIGEMID`.
  6. **Footer global.**

---

## 3. Directorio de establecimientos (`/directorio` y `/directorio/:cod_ipress`)

### 3.1 Listado y mapa (`/directorio`)
- **Barra de búsqueda y controles:** Buscador textual, selector de ordenamiento, tabs accesibles **`Lista` | `Mapa`** (en escritorio opción de vista combinada `Lista + Mapa` en `12 cols`; en móvil tabs separados para no saturar pantalla ni datos).
- **Filtros territoriales y sectoriales:** `Departamento → Provincia → Distrito` (`UBIGEO`), `Sector`, `Categoría`, casilla *"Solo ubicaciones verificadas en mapa"* y chips de filtros activos removibles.
- **Área de resultados:**
  - Contador accesible (`aria-live="polite"`): p. ej. `[EJEMPLO FICTICIO] Mostrando 1–20 de 142 establecimientos activos (108 con pin en mapa; 34 sin ubicación verificada visibles en lista)`.
  - Tarjetas `EstablishmentCard` con nombre, categoría, sector, dirección, distrito/provincia/departamento, código `COD_IPRESS`, `ConfidenceBadge` y fecha de corte.
  - Paginación sincronizada con parámetros URL (`?ubigeo=...&page=...`).
- **Visor de mapa (isla cliente `<ClientOnly>`):** Alimentado por `GET /api/v1/establishments/locations` (solo `is_mappable = true`), sobre `PMTiles` estático de Perú, con banner de aviso cuando `unmapped_matching_count > 0` y botón rápido para volver a la lista.

### 3.2 Ficha individual (`/directorio/:cod_ipress`)
- **Breadcrumbs:** `Inicio / Directorio / [Nombre establecimiento]`.
- **Bloque principal:** `H1` nombre oficial, badges de `ESTADO: ACTIVO`, `CATEGORIA`, `SECTOR`, código `COD_IPRESS` y red/microrred (si existe).
- **Bloque de ubicación:** Dirección completa, `UBIGEO` (`Departamento / Provincia / Distrito`), `ConfidenceBadge` explícito y:
  - Si `is_mappable = true`: mapa centrado en la coordenada validada/declarada + aviso acorde al nivel de confianza.
  - Si `is_mappable = false`: **sin mapa engañoso**; alerta `unverified` explicando que el establecimiento está activo pero carece de coordenada validada y recomendando confirmar la dirección.
- **Bloque de contacto y horario:** Muestra teléfono y horario únicamente si no son placeholders; incluye nota de que pueden cambiar sin previo aviso en la fuente oficial.
- **Bloque de procedencia y trazabilidad:** Fuente (`RENIPRESS — SUSALUD vía PNDA`), licencia (`ODC-By 1.0`), fecha del corte mensual y fecha de última verificación.
- **Aviso institucional:** Derivación visible a **Línea 113 Salud**.

---

## 4. Biblioteca normativa (`/normativa` y `/normativa/:id`)

### 4.1 Búsqueda normativa (`/normativa`)
- **Filtros:** Búsqueda textual (título, número de norma, resumen), `Institución`, `Tipo documental`, `Materia`, `Estado de vigencia` y `Rango de fechas`.
- **Resultados:** Tarjetas `DocumentCard` ordenadas por relevancia o fecha de publicación descendente, mostrando siempre `ValidityBadge` (`Vigente`, `Modificada`, `Derogada`, `Vigencia no verificada`), institución, número y fecha.

### 4.2 Ficha documental (`/normativa/:id`)
- **Breadcrumbs:** `Inicio / Biblioteca normativa / [Número de norma]`.
- **Encabezado:** `H1` título oficial, número y tipo documental, institución responsable, fecha de publicación, fecha de vigencia (si verificada) y `ValidityBadge` prominente.
- **Advertencia obligatoria permanente (alerta `warning`):** *"La localización de un documento oficial en SANVIA es estrictamente informativa y no equivale a una interpretación jurídica ni a un procedimiento sanitario validado para casos individuales."*
- **Banner obligatorio para documentos `SUSTITUIDO` (Opción 1 aprobada en `ADR-11`):** Cuando el usuario acceda a un documento con `publication_status = 'SUSTITUIDO'` (vía filtro histórico explícito `include_superseded=true` o enlace desde `NormativeRelationship`), la ficha muestra en cabecera una alerta `error` de alta prominencia con el texto exacto **`DOCUMENTO SUSTITUIDO — NO VIGENTE`**, enlace directo a la norma vigente sucesora y metaetiqueta `noindex`.
- **Enlace oficial:** Botón primario **"Abrir documento en fuente oficial"** hacia la URL verificada en `Gob.pe` / `cdn.www.gob.pe` (sin redistribuir copias de PDFs no autorizados).
- **Resumen editorial y relaciones normativas:** Resumen en lenguaje llano (si fue revisado) y lista enlazada de normas modificatorias/derogatorias (`NormativeRelationship`).
- **Procedencia:** Fuente, método de captura de metadatos, fecha de captura y fecha de última revisión humana.

---

## 5. Especificación obligatoria de estados generales y casos límite

| Estado | Comportamiento visual, mensaje al usuario y recuperación |
| :--- | :--- |
| **1. Carga inicial** | *Skeletons* estructurales que reservan altura (evitando *layout shift* CLS), `aria-busy="true"` y texto accesible *"Cargando información..."*; estáticos bajo `prefers-reduced-motion`. |
| **2. Error de API (`5xx` / timeout)** | Alerta `error` en lenguaje llano (*"No pudimos consultar el servicio en este momento. Tus filtros se conservaron."*), botón **"Reintentar"** y derivación alternativa a **Línea 113 Salud** o `Gob.pe`. |
| **3. Sin conexión (*offline*)** | Banner `warning` detectado vía evento `offline`/fallo de red (*"Parece que no tienes conexión a internet. Verifica tu red e intenta nuevamente."*), preservando la búsqueda escrita. |
| **4. Sin resultados** | Estado vacío limpio explicando qué filtros están aplicados, sugerencias breves (revisar ortografía o ampliar distrito) y botón **"Limpiar filtros"**. |
| **5. Recurso no disponible (`404` / IPRESS inactiva)** | Página `404` clara indicando que el establecimiento no existe o no figura como `ACTIVO` en el último corte oficial, o que el documento no está publicado, con enlaces al buscador correspondiente. |
| **6. Datos incompletos** | Cada campo ausente o placeholder (`CATEGORIA='0'`, `TELEFONO='NO TIENE'`, `HORARIO` vacío) muestra explícitamente *"No registrado en la fuente oficial"* en `text-tertiary`, nunca valores inventados ni cadenas basura. |
| **7. Coordenadas no verificadas** | Se omite el pin si `is_mappable = false` (o se etiqueta con `warning` si es `DECLARADA_EN_PERU`), mostrando siempre la dirección textual, `UBIGEO` y explicación clara del nivel de confianza. |
| **8. Documento con vigencia no verificada** | Badge `unverified` (*"Vigencia pendiente de revisión"*) + aviso de confirmar vigencia directamente en la fuente oficial enlazada (`Gob.pe` / `SPIJ`) antes de tomar decisiones. |
