# Tokens de Diseño SANVIA y Mapeo a Tailwind CSS v4 (Fase F2 — Aprobado)

- **Estado:** **`Aprobado`** *(aprobado por el propietario el `2026-12-06` con color principal **`#4DC6E2`** bajo [ADR-07](../decisions/ADR-07-frontend-architecture.md); sin instalación de Tailwind CSS ni compilación todavía).*
- **Regla fundamental:** Los componentes **nunca** utilizan valores hexadecimales ni píxeles arbitrarios dispersos; consumen exclusivamente **tokens semánticos** o **tokens de componente** mapeados una única vez al bloque `@theme` de Tailwind CSS `v4.3.5`.

---

## 1. Arquitectura en 5 capas

```mermaid
flowchart LR
    L1["Capa 1: Tokens Primitivos (--raw-*)"]
    L2["Capa 2: Tokens Semánticos (--color-*, --space-*, --radius-*)"]
    L3["Capa 3: Tokens de Componente (--btn-*, --card-*, --badge-*)"]
    L4["Capa 4: Variantes de Componente (primary, secondary, warning, unverified)"]
    L5["Capa 5: Estados Interactivos (default, hover, focus-visible, active, disabled, loading, error)"]

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
```

1. **Primitivos:** Valores crudos inmutables (colores base, escala tipográfica, escala de espaciado, radios y duraciones). No se usan directamente en componentes.
2. **Semánticos:** Asignación por intención (`text-primary`, `surface-base`, `action-primary`, `status-warning-text`, `status-unverified-bg`).
3. **De componente:** Enlaces acotados para piezas recurrentes (`--card-bg`, `--input-border`, `--focus-ring-width`) cuando una pieza necesita consistencia transversal.
4. **Variantes:** Combinaciones declarativas (`primary`, `secondary`, `ghost`, `info`, `success`, `warning`, `error`, `unverified`).
5. **Estados interactivos:** Reglas explícitas de contraste, borde y foco para `default`, `hover`, `focus-visible`, `active`, `disabled`, `loading` y `error`.

---

## 2. Catálogo de tokens semánticos de color y validación WCAG 2.2 AA

*(Contraste calculado matemáticamente por luminancia relativa WCAG 2.2 el `2026-12-06`; requisitos: `>= 4.5:1` texto normal, `>= 3.0:1` texto grande y elementos gráficos/controles UI. **Color principal de identidad visual aprobado (`2026-12-06`):** **`#4DC6E2`**. Dado que `#4DC6E2` sobre `#FFFFFF` produce `2.00:1` [insuficiente para texto o anillo sobre blanco], `#4DC6E2` se utiliza sobre fondos/botones primarios con texto oscuro `#121212` [`9.36:1`, PASS AAA] y se complementa con su derivado cian oscuro accesible `#0E6B82` [`6.10:1` sobre `#FFFFFF`] para enlaces textuales y `focus-ring` sobre fondos claros.)*

### 2.1 Superficies, textos, bordes y foco
| Token semántico | Valor hex | Uso previsto | Par evaluado | Ratio calculado | WCAG 2.2 AA |
| :--- | :---: | :--- | :--- | :---: | :---: |
| `surface-base` | `#FFFFFF` | Fondo principal de páginas y fichas | Base | — | — |
| `surface-subtle` | `#FAFAFA` | Fondo secundario de bandas y paneles de filtro | Base | — | — |
| `surface-muted` | `#F5F6F7` | Fondo de cabeceras de tabla, chips neutros, *skeletons* | Base | — | — |
| `surface-strong` | `#121212` | Superficie oscura de alto contraste (ej. tooltip / aviso fuerte) | Con `#FFFFFF` | `18.73:1` | **PASS** |
| `text-primary` | `#121212` | Títulos y texto principal | Sobre `#FFFFFF` / `#FAFAFA` / `#F5F6F7` | `18.73` / `17.95` / `17.31:1` | **PASS** |
| `text-secondary` | `#4B5563` | Subtítulos, descripciones y metadatos | Sobre `#FFFFFF` / `#FAFAFA` | `7.56` / `7.24:1` | **PASS** |
| `text-tertiary` | `#596270` | Etiquetas auxiliares, pies de tabla y fechas de corte | Sobre `#FFFFFF` / `#FAFAFA` | `6.17` / `5.91:1` | **PASS** |
| `text-inverse` | `#FFFFFF` | Texto sobre superficie fuerte oscura (`#121212`) | Sobre `#121212` | `18.73:1` | **PASS** |
| `border-subtle` | `#E5E7EB` | Divisores decorativos y bordes de tarjetas | Decorativo | — | N/A |
| `border-strong` | `#767E8A` | Bordes de inputs, checkboxes y controles interactivos | Sobre `#FFFFFF` (UI `3:1`) | `4.10:1` | **PASS** |
| `focus-ring` | `#0E6B82` | Anillo `focus-visible` (`2px solid` + `offset 2px`, derivado accesible de `#4DC6E2`) | Sobre `#FFFFFF` (UI `3:1`) | `6.10:1` | **PASS** |

### 2.2 Marca, acciones y enlaces *(color principal aprobado: `#4DC6E2`)*
| Token semántico | Valor hex | Uso previsto | Par evaluado | Ratio calculado | WCAG 2.2 AA |
| :--- | :---: | :--- | :--- | :---: | :---: |
| `brand-primary` / `action-primary` | **`#4DC6E2`** | **Color principal de identidad visual**, botón primario, destacados de marca | Con texto oscuro `#121212` (`action-primary-text`) | **`9.36:1`** | **PASS** |
| `action-primary-hover` | `#35B3D1` | Estado *hover*/*active* de acción primaria | Con texto oscuro `#121212` | **`7.60:1`** | **PASS** |
| `action-secondary-bg` | `#FFFFFF` | Fondo de botón secundario (borde `#767E8A`, texto `#121212`) | `#121212` sobre `#FFFFFF` | `18.73:1` | **PASS** |
| `action-secondary-hover` | `#F5F6F7` | Hover de botón secundario | `#121212` sobre `#F5F6F7` | `17.31:1` | **PASS** |
| `link-default` | `#0E6B82` | Enlaces en cuerpo/listados e indicadores de texto sobre claro (derivado accesible de `#4DC6E2`, con subrayado) | Sobre `#FFFFFF` / `#FAFAFA` | `6.10` / `5.84:1` | **PASS** |
| `link-hover` | `#0A5264` | Estado *hover* de enlaces textuales | Sobre `#FFFFFF` | `8.74:1` | **PASS** |

### 2.3 Estados semánticos y de confianza / vigencia *(siempre acompañados de texto + icono)*
| Estado | Fondo (`*-bg`) | Texto (`*-text`) | Borde/Icono (`*-border`) | Ratio texto/fondo | Ratio borde/fondo | WCAG 2.2 AA | Uso en SANVIA |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Información** (`info`) | `#EFF6FF` | `#1D4E89` | `#2563EB` | `7.71:1` | `4.75:1` | **PASS** | Avisos de cobertura, fuente oficial, ayuda |
| **Éxito / Verificado** (`success`) | `#F0FDF4` | `#14532D` | `#15803D` | `8.70:1` | `4.79:1` | **PASS** | `VERIFICADA_MANUALMENTE`, `COINCIDENTE_CON_DISTRITO`, norma `VIGENTE` |
| **Advertencia** (`warning`) | `#FFFBEB` | `#7C3E06` | `#B45309` | `7.95:1` | `4.84:1` | **PASS** | `DECLARADA_EN_PERU` (sin corroboración distrital), norma `MODIFICADA`, aviso no clínico |
| **Error / Derogada** (`error`) | `#FEF2F2` | `#991B1B` | `#DC2626` | `7.60:1` | `4.41:1` | **PASS** | Error de API/formulario, norma `DEROGADA`, coordenada inválida |
| **No verificado** (`unverified`) | `#F1F5F9` | `#475569` | `#64748B` | `6.92:1` | `4.34:1` | **PASS** | `SIN_COORDENADAS`, `INCONSISTENCIA_TERRITORIAL` (sin pin), vigencia `NO_VERIFICADA` |

---

## 3. Especificación de mapeo único a Tailwind CSS v4 (`@theme`)

Ejemplo normativo de cómo se definirán los tokens en `tokens.css` y `main.css` cuando se autorice F6 (sin duplicar valores en configuraciones JS ni en componentes):

```css
/* tokens.css — Capa 1: Primitivos */
:root {
  --raw-white: #ffffff;
  --raw-gray-50: #fafafa;
  --raw-gray-100: #f5f6f7;
  --raw-gray-200: #e5e7eb;
  --raw-gray-500: #767e8a;
  --raw-gray-600: #596270;
  --raw-gray-700: #4b5563;
  --raw-ink-950: #121212;

  /* Color principal de identidad visual aprobado (2026-12-06) y derivados accesibles */
  --raw-brand-primary: #4dc6e2;
  --raw-brand-primary-hover: #35b3d1;
  --raw-cyan-ink: #0e6b82;
  --raw-cyan-ink-hover: #0a5264;

  /* Estados */
  --raw-blue-50: #eff6ff;   --raw-blue-600: #2563eb;   --raw-blue-900: #1d4e89;
  --raw-green-50: #f0fdf4;  --raw-green-700: #15803d;  --raw-green-900: #14532d;
  --raw-amber-50: #fffbeb;  --raw-amber-700: #b45309;  --raw-amber-900: #7c3e06;
  --raw-red-50: #fef2f2;    --raw-red-600: #dc2626;    --raw-red-900: #991b1b;
  --raw-slate-100: #f1f5f9; --raw-slate-500: #64748b;  --raw-slate-700: #475569;
}

/* main.css — Capa 2: Mapeo semántico único para Tailwind CSS v4 */
@import "tailwindcss";

@theme {
  /* Tipografía */
  --font-sans: "Inter", "Inter Fallback", system-ui, -apple-system, "Segoe UI", sans-serif;
  --text-xs: 0.8125rem;   /* 13px */
  --text-sm: 0.875rem;    /* 14px */
  --text-md: 0.90625rem;  /* 14.5px */
  --text-lg: 0.9375rem;   /* 15px */
  --text-xl: 1rem;        /* 16px — base */
  --text-2xl: 1.0625rem;  /* 17px */
  --text-3xl: 1.125rem;   /* 18px */
  --text-4xl: 1.3125rem;  /* 21px */
  --text-5xl: 1.5rem;     /* 24px */
  --text-6xl: 1.75rem;    /* 28px */
  --text-7xl: 2rem;       /* 32px */

  /* Colores semánticos */
  --color-surface-base: var(--raw-white);
  --color-surface-subtle: var(--raw-gray-50);
  --color-surface-muted: var(--raw-gray-100);
  --color-surface-strong: var(--raw-ink-950);
  --color-text-primary: var(--raw-ink-950);
  --color-text-secondary: var(--raw-gray-700);
  --color-text-tertiary: var(--raw-gray-600);
  --color-text-inverse: var(--raw-white);
  --color-border-subtle: var(--raw-gray-200);
  --color-border-strong: var(--raw-gray-500);
  --color-brand-primary: var(--raw-brand-primary);
  --color-action-primary: var(--raw-brand-primary);
  --color-action-primary-hover: var(--raw-brand-primary-hover);
  --color-action-primary-text: var(--raw-ink-950);
  --color-link-default: var(--raw-cyan-ink);
  --color-link-hover: var(--raw-cyan-ink-hover);
  --color-focus-ring: var(--raw-cyan-ink);

  --color-status-info-bg: var(--raw-blue-50);
  --color-status-info-text: var(--raw-blue-900);
  --color-status-info-border: var(--raw-blue-600);
  --color-status-success-bg: var(--raw-green-50);
  --color-status-success-text: var(--raw-green-900);
  --color-status-success-border: var(--raw-green-700);
  --color-status-warning-bg: var(--raw-amber-50);
  --color-status-warning-text: var(--raw-amber-900);
  --color-status-warning-border: var(--raw-amber-700);
  --color-status-error-bg: var(--raw-red-50);
  --color-status-error-text: var(--raw-red-900);
  --color-status-error-border: var(--raw-red-600);
  --color-status-unverified-bg: var(--raw-slate-100);
  --color-status-unverified-text: var(--raw-slate-700);
  --color-status-unverified-border: var(--raw-slate-500);

  /* Espaciado (referencia Bricx preservada) */
  --spacing-1: 6px;
  --spacing-2: 8px;
  --spacing-3: 10px;
  --spacing-4: 12px;
  --spacing-5: 16px;
  --spacing-6: 20px;
  --spacing-7: 24px;
  --spacing-8: 40px;

  /* Radios (corregido radius.md anómalo) */
  --radius-xs: 6px;
  --radius-sm: 10px;
  --radius-md: 14px;
  --radius-lg: 18px;
  --radius-full: 9999px;

  /* Movimiento */
  --duration-fast: 150ms;
  --duration-base: 200ms;
  --duration-slow: 300ms;
}
```

---

## 4. Tokens de componente (Capa 3) y reglas de consumo

- `--card-bg: var(--color-surface-base);` / `--card-border: 1px solid var(--color-border-subtle);` / `--card-radius: var(--radius-md);`
- `--input-bg: var(--color-surface-base);` / `--input-border: 1px solid var(--color-border-strong);` / `--input-radius: var(--radius-sm);` / `--input-min-height: 44px;`
- `--focus-ring-width: 2px;` / `--focus-ring-offset: 2px;` / `--focus-ring-color: var(--color-focus-ring);`
- **Prohibición de estilo ad-hoc:** En revisiones de código de F6 se rechazarán clases arbitrarias de color (`bg-[#...]`, `text-[#...]`) o valores de espaciado/radio fuera de la escala de tokens, salvo excepciones justificadas del visor cartográfico.
