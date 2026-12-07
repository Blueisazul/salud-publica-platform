# Guía de Componentes del Sistema de Diseño — SANVIA (Fase F2 — Aprobado)

- **Estado:** **`Aprobado`** *(aprobado el `2026-12-06` bajo [ADR-07](../decisions/ADR-07-frontend-architecture.md); especificación de anatomía, variantes, comportamiento responsive y estados; sin componentes implementados todavía).*
- **Dependencia directa:** Todos los componentes consumen exclusivamente los tokens semánticos de [design-tokens.md](./design-tokens.md) y cumplen los criterios de [accessibility.md](./accessibility.md).

---

## 1. Matriz estándar de estados interactivos y no interactivos

### 1.1 Reglas transversales para componentes interactivos (`7` estados obligatorios)
| Estado | Comportamiento visual y semántico estándar |
| :--- | :--- |
| **`Default`** | Tokens semánticos base (`action-primary`, `surface-base`, `border-strong`), altura táctil mínima `44px`. |
| **`Hover`** | Cambio de superficie (`action-primary-hover` o `surface-muted`) y subrayado en enlaces en `duration-fast` (`150ms`). |
| **`Focus-visible`** | Anillo exterior `2px solid var(--color-focus-ring)` con `outline-offset: 2px`; **nunca** `outline: none` sin reemplazo visible. |
| **`Active`** | Oscurecimiento sutil o borde enfatizado sin desplazamiento brusco de layout. |
| **`Disabled`** | `opacity` controlada preservando lectura o token neutro, `cursor: not-allowed`, `aria-disabled="true"` (sin responder a teclado/clic). |
| **`Loading`** | Indicador de carga accesible (`aria-busy="true"`, `aria-live="polite"`), bloqueo de doble envío y etiqueta textual (p. ej. *"Buscando..."*). |
| **`Error`** | Borde `status-error-border`, fondo `status-error-bg`, texto `status-error-text`, icono de alerta y mensaje enlazado vía `aria-describedby` + `aria-invalid="true"`. |

### 1.2 Componentes no interactivos (tarjetas informativas, badges, alertas, bloques de procedencia)
Aplican únicamente los estados pertinentes: **normal/informativo**, **verificado (`success`)**, **advertencia (`warning`)**, **error/derogado (`error`)**, **no verificado (`unverified`)**, **dato ausente/incompleto** y **cargando (*skeleton*)**.

---

## 2. Estructura global

| Componente | Anatomía | Variantes / Densidad | Comportamiento responsive y casos límite |
| :--- | :--- | :--- | :--- |
| **Header** | Enlace *"Saltar al contenido principal"*, área de identidad SANVIA, navegación principal, acceso rápido Línea 113 | Fijo discreto (`64px`, `surface-base`, borde `border-subtle`) | En `<1024px` colapsa enlaces secundarios al menú móvil sin ocultar el acceso al buscador o identidad. |
| **Logo y área de identidad** | Marca textual `SANVIA` + subtítulo breve (*Información de salud pública — Perú*), enlazado a `/` | Compacta (móvil) y extendida (escritorio) | No suplantar escudos ni logotipos del MINSA/SUSALUD. |
| **Navegación principal** | Lista semántica `<nav>` con `Inicio`, `Directorio`, `Biblioteca normativa`, `Acerca y fuentes` | Activo marcado con borde inferior `action-primary` + `aria-current="page"` | Estados: `default`, `hover`, `focus-visible`, `active`. |
| **Navegación móvil** | Botón menú `44x44px` (`aria-expanded`, `aria-controls`) + *drawer* lateral con *focus trap* y cierre por `Escape` | Única variante accesible | Bloquea scroll del fondo al abrirse y devuelve foco al disparador al cerrarse. |
| **Breadcrumbs** | `<nav aria-label="Ruta de navegación">` con `<ol>`: `Inicio / Directorio / Ficha` | Compacta (`text-sm`) | En móvil trunca niveles intermedios preservando enlace al listado padre. |
| **Contenedor de contenido** | `<main id="main-content">` (`max-w-[1200px]`, padding `space-5`/`space-7`) | Estándar (`12 cols`) y lectura editorial (`max-w-[68ch]`) | Evita desbordamiento horizontal a `320px` y con zoom `200%`–`400%`. |
| **Footer** | Identidad independiente, enlaces a Directorio/Normativa/Fuentes/Licencia `Apache-2.0`, atribución `RENIPRESS (ODC-By)` y `OSM (ODbL)` | `surface-subtle` con borde superior `border-subtle` | Apila columnas verticalmente en móvil. |
| **Avisos institucionales** | Banner sobrio con icono + texto claro de límites no clínicos y derivación a **Línea 113 Salud** | Compacto (cabecera de fichas) y extendido (portada) | Nunca ocultable permanentemente en fichas donde exista riesgo de confusión clínica. |

---

## 3. Componentes de búsqueda y filtrado

- **Campo de búsqueda:** `<label>` visible siempre asociado por `for/id`, input `16px` (`min-h-[44px]`), botón limpiar (`44x44px`), soporte de `Enter`; soporta los 7 estados interactivos (conservando el texto ante error de API).
- **Botón de búsqueda:** Variante `primary` (`action-primary` `#4DC6E2`, texto oscuro `action-primary-text` `#121212` para `9.36:1` WCAG 2.2 AA); ancho completo en móvil si está apilado; entra en estado `loading` durante la consulta.
- **Filtros y selectores (`Departamento → Provincia → Distrito`, `Sector`, `Categoría`, `Institución`, `Vigencia`):** En escritorio panel lateral visible (`4 cols`); en móvil botón *"Filtros (N)"* que abre modal/*drawer* accesible. Selectores dependientes se deshabilitan (`disabled`) hasta elegir el nivel superior y muestran estado `loading` si cargan opciones.
- **Etiquetas de filtros activos (chips):** Píldoras (`radius-full`) con texto + botón `×` con `aria-label="Quitar filtro <nombre>"` y enlace *"Limpiar todos"*.
- **Ordenamiento:** `<select>` nativo accesible (`Relevancia`, `Nombre A–Z`, `Más recientes`) vinculado a la URL (`query string`) para compartir y navegar con botón Atrás.
- **Paginación:** `<nav aria-label="Paginación">` con `Anterior`, páginas numeradas (`aria-current="page"`), `Siguiente` y conteo explícito (*"Mostrando 1–20 de N resultados"*).
- **Estado sin resultados:** Icono neutro, título claro, explicación de filtros activos y botón directo *"Limpiar filtros"*.

---

## 4. Componentes del Directorio de establecimientos

- **Tarjeta de establecimiento (`EstablishmentCard`):**
  - *Anatomía:* Encabezado (`NOMBRE` enlazado a la ficha + badge `CATEGORIA` y `SECTOR`), cuerpo (`DIRECCION`, `DISTRITO / PROVINCIA / DEPARTAMENTO`, código `COD_IPRESS` en `tabular-nums`), pie (indicador de confianza geográfica + fuente y fecha de corte).
  - *Densidad:* Cómoda por defecto (`space-5`/`space-6`); si faltan categoría (`SIN_CATEGORIA`) o dirección, muestra texto explícito *"No registrado en fuente oficial"*.
- **Ficha individual:** Secciones ordenadas: (1) Encabezado y estado `ACTIVO`, (2) Dirección y `UBIGEO`, (3) Ubicación geográfica y mapa (o recuadro de ubicación no verificada), (4) Contacto/horario (omitiendo placeholders con nota aclaratoria), (5) Procedencia, licencia `ODC-By` y fecha de corte, (6) Derivación a **Línea 113 Salud**.
- **Indicador de confianza geográfica (`ConfidenceBadge`):** Combina **icono + etiqueta textual + color semántico**:
  - `VERIFICADA_MANUALMENTE` / `COINCIDENTE_CON_DISTRITO` → `success` (icono verificación).
  - `DECLARADA_EN_PERU` → `warning` (icono aviso: *"Coordenada oficial sin corroboración distrital"*).
  - `SIN_COORDENADAS` / `INCONSISTENCIA_TERRITORIAL` / `DUPLICADO_PENDIENTE` → `unverified` (icono mapa tachado: *"Sin ubicación verificada en mapa — ver dirección"*).
- **Mapa y alternativa textual al mapa:** Contenedor `radius-lg` cargado como isla cliente (`<ClientOnly>`), con controles accesibles de zoom/centrado, atribución `OSM/ODbL`, contador de resultados ocultos del mapa (`unmapped_matching_count`) y botón/tab explícito **"Ver como lista"** para usuarios de teclado, lectores de pantalla o conexiones lentas.
- **Bloque de fuente y fecha de actualización:** Muestra siempre `Fuente: RENIPRESS (SUSALUD vía PNDA)`, `Licencia: ODC-By 1.0`, `Corte oficial: YYYY-MM-DD` y `Última verificación`.

---

## 5. Componentes de la Biblioteca normativa

- **Tarjeta documental (`DocumentCard`):** Título oficial enlazado a la ficha, número y tipo de norma (`RM`, `DS`, `NTS`, `Directiva`), institución emisora, fecha de publicación, badge de vigencia (`VIGENTE`=`success`, `MODIFICADA`=`warning`, `DEROGADA`=`error`, `NO_VERIFICADA`=`unverified`) y enlace rápido a fuente oficial.
- **Ficha documental:** Metadatos estructurados (institución, tipo, número, fecha de publicación, fecha de vigencia si verificada, última revisión humana), resumen editorial (si existe), bloque de relaciones normativas (`Modifica a`, `Derogada por`), botón destacado **"Abrir documento en fuente oficial"** (identificado como enlace externo con `rel="noopener noreferrer"` e icono de salida externa), bloque de procedencia y **advertencia permanente** sobre que localizar una norma no equivale a interpretación jurídica ni consejo sanitario validado.

---

## 6. Componentes transversales

| Componente | Variantes | Estados obligatorios / Casos límite |
| :--- | :--- | :--- |
| **Botones** | `primary`, `secondary`, `ghost`, `danger` (solo acciones destructivas de filtro/cierre) | 7 estados interactivos; nunca botón solo-icono sin `aria-label`. |
| **Enlaces** | Inline (siempre subrayado), navegación, externo (icono + texto accesible *"abre en fuente oficial"*) | `default`, `hover`, `focus-visible`, `active`, `visited` (en listados largos). |
| **Badges** | `neutral`, `info`, `success`, `warning`, `error`, `unverified` | No interactivos; siempre texto explícito + icono opcional (nunca solo color). |
| **Alertas** | `info`, `warning`, `error`, `success` | `role="status"` (info/éxito) o `role="alert"` (errores críticos); borde izquierdo enfatizado + icono. |
| **Tooltips** | Breve aclaración sobre términos técnicos (`UBIGEO`, `IPRESS`, `ODC-By`) | Activables por `hover` **y** `focus` de teclado; cierre con `Escape`; nunca albergan enlaces ni información crítica oculta. |
| **Popovers** | Contenido contextual interactivo (ej. detalle de atribución) | Cierre con `Escape` y clic exterior; foco gestionado. |
| **Modales** | Filtros móviles, confirmación o aviso ampliado | `role="dialog"`, `aria-modal="true"`, *focus trap*, cierre por `Escape` y restauración de foco. |
| **Tabs** | Cambio `Lista` / `Mapa` en Directorio | Patrón WAI-ARIA `tablist`/`tab`/`tabpanel`, flechas izquierda/derecha. |
| **Listas y tablas** | Listas semánticas `<ul>/<dl>` y tablas con `<th scope="col">` | En móvil las tablas complejas colapsan a tarjetas o scroll horizontal con indicador accesible (`tabindex="0"`). |
| **Skeletons / Loading** | Tarjeta *skeleton*, ficha *skeleton*, spinner textual | Respetan `prefers-reduced-motion` (estáticos sin parpadeo); `aria-busy="true"`. |
| **Empty states y mensajes de error/éxito** | Sin resultados, error de API con botón *"Reintentar"*, sin conexión | Lenguaje llano sin jerga técnica ni códigos internos; botón de recuperación claro. |
