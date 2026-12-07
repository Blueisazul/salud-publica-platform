# Sistema de Diseño SANVIA (Fase F2 — Aprobado)

- **Estado:** **`Aprobado`** *(aprobado por el propietario el `2026-12-06` bajo [ADR-07](../decisions/ADR-07-frontend-architecture.md) / Paquete 1 con color principal **`#4DC6E2`**; sin paquetes instalados ni componentes implementados todavía).*
- **Tecnología de estilos aprobada:** **Tailwind CSS `v4.3.5`** (`MIT`, verificado en `registry.npmjs.org` el `2026-12-06`) con arquitectura *CSS-first* (`@theme` + variables CSS nativas) sobre **`Vue 3 + TypeScript + Vite`**.
- **Documentos asociados:** [design-tokens.md](./design-tokens.md) | [component-guidelines.md](./component-guidelines.md) | [accessibility.md](./accessibility.md) | [page-specifications.md](./page-specifications.md) | [ADR-07](../decisions/ADR-07-frontend-architecture.md).

---

## 1. Intención visual y adaptación de referencia

SANVIA adopta una estética **minimalista, estructurada, editorial, institucional contemporánea, *content-first*, modular, basada en tokens, responsive, accesible y de baja complejidad visual**.

La referencia visual suministrada (Bricx) se utiliza únicamente como inspiración estructural —aprovechando su orden tipográfico, superficies limpias, uso disciplinado del espacio en blanco y modularidad de componentes—, **adaptándola íntegramente a una plataforma cívica de acceso a servicios públicos de salud del Perú**:

| Rasgo de referencia (Bricx) | Adaptación para SANVIA | Qué se descarta expresamente |
| :--- | :--- | :--- |
| Minimalismo, fondos neutros (`#FFFFFF`, `#FAFAFA`) y tinta de alto contraste (`#121212`) | Superficies luminosas y serenas que ponen el foco en datos de establecimientos, alertas de confianza y normativa oficial | Estética de tienda electrónica, *hero banners* promocionales o patrones de conversión comercial |
| Escala tipográfica limpia (`Inter`) y espaciado modular (`6px`–`40px`) | Legibilidad prioritaria para lectura rápida en celulares económicos y situaciones de urgencia informativa | Copiar marca, logotipo, textos, fotografías, ilustraciones o activos de Bricx |
| Tokens semánticos y componentes modulares | Paleta semántica *light-first* con color principal de identidad visual **aprobado (`#4DC6E2`)** emparejado con tinta oscura `#121212` (`9.36:1`) y derivado cian oscuro accesible (`#0E6B82`, `6.10:1`) para enlaces/foco sobre blanco, más estados claros de confianza/vigencia | Nombres semánticos pensados para interfaz oscura copiados literalmente a una interfaz clara |

---

## 2. Evaluación de Tailwind CSS (`v4.3.5`, verificado el `2026-12-04`)

Comprobado directamente en `registry.npmjs.org` el `2026-12-04` (sin instalar paquetes en el repositorio):

| Criterio | Resultado verificado | Implicación para SANVIA |
| :--- | :--- | :--- |
| **Versión estable y licencia** | `tailwindcss@4.3.5` y `@tailwindcss/vite@4.3.5` (`2026-11-06`), licencia **`MIT`** | 100% compatible con `Apache-2.0` (`DEC-11`) y presupuesto US\$0. |
| **Mantenimiento** | Mantenimiento activo de primer nivel (Tailwind Labs); motor nativo Oxide en Rust | Estabilidad y longevidad adecuadas para un proyecto cívico. |
| **Sistema de configuración (v4)** | ***CSS-first* (`@import "tailwindcss";` + bloque `@theme { ... }`)**; ya **no** requiere `tailwind.config.js` heredado de v3 | Permite declarar los tokens de SANVIA directamente como variables CSS nativas y exponer utilidades sin duplicar definiciones. |
| **Variables CSS y tokens** | Cada entrada en `@theme` genera tanto la utilidad Tailwind como la *CSS custom property* (`--color-*`, `--spacing-*`, `--radius-*`, `--text-*`) | Fuente única de verdad: los componentes consumen exclusivamente tokens semánticos (prohibido dispersar valores hexadecimales). |
| **Compilación y rendimiento** | Plugin oficial `@tailwindcss/vite` (compatible con `Vite 8.x`, `Vue 3.5.x` y `Nuxt 4.x`); *tree-shaking* automático que genera un CSS final mínimo (típicamente `<15 KB` gzipped) | Carga ultrarrápida en teléfonos económicos y conectividad limitada en Perú. |
| **Compatibilidad con Windows** | Binarios nativos precompilados para Windows (`x64`/`arm64`) en Node.js | Desarrollo local fluido en Windows sin WSL ni Docker obligatorio. |

---

## 3. Tipografía y evaluación de la escala

### 3.1 Familia y base
- **Familia principal:** `Inter` (autoalojada como fuente variable WOFF2 en el bundle estático para evitar llamadas a Google Fonts por privacidad y rendimiento offline/móvil).
- **Fallback métricamente compatible:** `'Inter', 'Inter Fallback', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif`.
- **Base:** tamaño `16px` (`1rem`), peso `400`, altura de línea `24px` (`1.5`), garantizando lectura cómoda sin sacrificar legibilidad por densidad.

### 3.2 Evaluación de la escala proporcionada y extensión editorial
La escala de referencia suministrada (`xs = 13px` hasta `4xl = 21px`) cubre muy bien metadatos, etiquetas, cuerpo de texto y títulos de tarjetas, **pero resulta insuficiente para encabezados principales (`H1`/`H2`) de páginas públicas y fichas institucionales** donde el usuario necesita orientarse al instante en pantallas de escritorio y móvil.

Por ello se **conservan íntegros los 9 niveles de referencia** y se **proponen 3 niveles editoriales adicionales (`5xl`, `6xl`, `7xl`)** con progresión coherente:

| Token | Tamaño | Line-height | Peso habitual | Uso en SANVIA |
| :--- | :---: | :---: | :---: | :--- |
| `text-xs` | `13px` | `18px` | `400` / `500` | Metadatos secundarios, fechas de corte, atribución `ODC-By`/`ODbL`, badges compactos |
| `text-sm` | `14px` | `20px` | `400` / `500` | Texto auxiliar, ayudas de formulario, subtítulos de tarjeta, celdas de tabla densa |
| `text-md` | `14.5px` | `21px` | `500` | Etiquetas de navegación, botones secundarios, chips de filtros activos |
| `text-lg` | `15px` | `22px` | `400` / `500` | Enlaces de listado, metadatos clave de ficha, texto de alertas |
| `text-xl` *(base)* | `16px` | `24px` | `400` | **Texto principal** de cuerpo, entradas de formulario (evita auto-zoom en iOS), botones primarios |
| `text-2xl` | `17px` | `24px` | `600` | Títulos de tarjetas de establecimiento y documentos normativos en móvil |
| `text-3xl` | `18px` | `26px` | `600` | Subtítulos de sección (`H3`), encabezados de paneles laterales y modales |
| `text-4xl` | `21px` | `28px` | `600` | Encabezados de bloque (`H2` móvil / títulos de tarjeta destacada) |
| `text-5xl` *(extensión)* | `24px` | `32px` | `600` | Títulos de sección en escritorio (`H2`) y título de ficha en móvil (`H1` móvil) |
| `text-6xl` *(extensión)* | `28px` | `36px` | `700` | Título principal de página (`H1` móvil amplio / tablet y ficha en escritorio) |
| `text-7xl` *(extensión)* | `32px` | `40px` | `700` | Título principal de portada (`H1` escritorio, máximo `65ch` de ancho de lectura) |

- **Regla de tablas:** encabezados `13px`/`14px` peso `600` con `tabular-nums` en códigos `COD_IPRESS`, `UBIGEO` y fechas (`YYYY-MM-DD`).
- **Regla de enlaces:** siempre distinguibles no solo por color (subrayado permanente en texto corrido y subrayado en *hover*/*focus* en navegación y listados).

---

## 4. Filosofía de color *(identidad visual aprobada: `#4DC6E2`)*

Se parte de los neutros limpios de la referencia (`#FFFFFF`, `#FAFAFA`, `#F5F6F7`, `#121212`) evitando copiar valores pensados para modo oscuro hacia una interfaz clara. El propietario aprobó el **`2026-12-06`** como **color principal de identidad visual de SANVIA el tono cian `#4DC6E2`** (reemplazando la propuesta preliminar anterior). Debido a la alta luminosidad de `#4DC6E2` (logra **`9.36:1`** con texto oscuro `#121212`, pero solo `2.00:1` sobre `#FFFFFF`), los botones y superficies primarias `#4DC6E2` utilizan **texto oscuro `#121212`**, mientras que los enlaces textuales y anillos de foco sobre superficies claras utilizan su derivado cian oscuro accesible **`#0E6B82`** (`6.10:1` sobre `#FFFFFF`, `5.84:1` sobre `#FAFAFA`). La especificación completa y la validación matemática WCAG 2.2 AA se detallan en [design-tokens.md](./design-tokens.md).

---

## 5. Espaciado y composición modular

Se conserva exactamente la escala de referencia (`space-1` a `space-8`), añadiendo únicamente `space-9` (`56px`) para separación mayor entre bloques en escritorio si fuera necesario, sin excepciones arbitrarias:

| Contexto de composición | Regla obligatoria basada en tokens |
| :--- | :--- |
| **Contenedor principal** | Ancho máximo `1200px` (`75rem`), centrado; padding horizontal `space-5` (`16px`) en móvil, `space-7` (`24px`) en tablet/escritorio. |
| **Columnas y grilla** | Móvil (`<768px`): `1` columna; Tablet (`768px–1023px`): hasta `2` columnas (`gap: space-5`); Escritorio (`>=1024px`): grilla de `12` columnas (`gap: space-7`), layout directorio `4 cols` filtros/lista + `8 cols` resultados/mapa. |
| **Secciones de página** | Separación vertical `space-8` (`40px`) entre secciones principales y `space-6` (`20px`) entre encabezado de sección y contenido. |
| **Tarjetas (directorio / normas)** | Padding interno `space-5` (`16px`) en móvil y `space-6` (`20px`) en escritorio; separación entre elementos internos `space-2` (`8px`) y `space-3` (`10px`). |
| **Formularios y filtros** | Separación etiqueta–campo `space-1` (`6px`); entre campos `space-4` (`12px`) o `space-5` (`16px`); altura mínima táctil de control `44px`. |
| **Navegación y cabeceras** | Altura de barra superior `64px`; separación horizontal entre enlaces `space-5` (`16px`) a `space-6` (`20px`). |
| **Listados y tablas** | Separación entre tarjetas de resultado `space-4` (`12px`); padding de celda de tabla `space-3` (`10px`) vertical y `space-4` (`12px`) horizontal. |

---

## 6. Radios, elevación y movimiento

### 6.1 Corrección documentada del valor anómalo `radius.md`
En la referencia suministrada aparecía `radius.md = 22369600px`, valor anómalo típico de un artefacto de exportación para formas tipo píldora (*full rounded*). **No se adopta literalmente.** Se normaliza en una escala progresiva y predecible:

| Token SANVIA | Valor | Relación con referencia Bricx | Uso |
| :--- | :---: | :--- | :--- |
| `radius-xs` | `6px` | Nivel compacto para badges/etiquetas pequeñas | Badges, etiquetas de estado, bloques de código `UBIGEO` |
| `radius-sm` | `10px` | Conserva `radius.xs = 10px` | Botones, inputs, selectores, alertas compactas |
| `radius-md` | `14px` | **Corrección del valor anómalo `22369600px`** | Tarjetas de establecimientos/normas, popovers y paneles |
| `radius-lg` | `18px` | Conserva `radius.sm = 18px` | Modales, contenedores destacados, visor de mapa |
| `radius-full` | `9999px` | Reemplazo estándar para píldoras | Chips de filtros activos, indicadores circulares |

### 6.2 Sombras y elevaciones
Uso extremadamente discreto (priorizar bordes neutros `1px solid` sobre sombras):
- `elevation-0`: sin sombra (superficies base y tarjetas en reposo con borde `border-default`).
- `elevation-1`: `0 1px 2px rgba(18, 18, 18, 0.06)` (hover sutil de tarjeta interactiva y barra fija).
- `elevation-2`: `0 6px 20px rgba(18, 18, 18, 0.10)` (popovers, tooltips y menús desplegables).
- `elevation-3`: `0 12px 32px rgba(18, 18, 18, 0.14)` (modales y *drawers* móviles).

### 6.3 Movimiento y `prefers-reduced-motion`
- Duraciones conservadas: `duration-fast = 150ms` (hover/foco), `duration-base = 200ms` (desplegables/tabs), `duration-slow = 300ms` (modales/drawers).
- Curva estándar: `cubic-bezier(0.2, 0, 0, 1)`.
- **Regla obligatoria:** bajo `@media (prefers-reduced-motion: reduce)` todas las transiciones y animaciones se reducen a `0.01ms` y se desactivan desplazamientos suaves o *skeleton pulse* agresivos.

---

## 7. Estructura de carpetas propuesta para el futuro frontend *(referencia F3/F6 — no creada)*

```text
frontend/                          # Proyecto desacoplado dentro del mismo repositorio (monorepo)
├── app/ (o src/)
│   ├── assets/css/
│   │   ├── main.css               # @import "tailwindcss"; + @theme (tokens SANVIA)
│   │   └── tokens.css             # Tokens primitivos y semánticos CSS
│   ├── components/
│   │   ├── ui/                    # Botones, badges, alertas, inputs, modales, paginación
│   │   ├── layout/                # Header, Footer, Breadcrumbs, InstitutionalBanner
│   │   ├── directory/             # EstablishmentCard, ConfidenceBadge, MapIsland (ClientOnly)
│   │   └── documents/             # DocumentCard, ValidityBadge, NormativeDisclaimer
│   ├── composables/               # useEstablishmentsApi, useDocumentsApi, useFocusTrap
│   ├── pages/                     # index, directorio/[cod_ipress], normativa/[id]
│   ├── services/                  # Cliente HTTP tipado sobre /api/v1/*
│   └── types/                     # Contratos TypeScript alineados con /api/v1/*
├── public/                        # Fuentes Inter autoalojadas, iconos SVG propios
└── tests/                         # Pruebas unitarias, accesibilidad (axe) y contratos
```
