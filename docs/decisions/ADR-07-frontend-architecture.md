# ADR-07 — Arquitectura frontend independiente, framework y Tailwind CSS (`DEC-02`)

- **Identificador:** `ADR-07` *(siguiente identificador libre tras `ADR-01`–`ADR-06`)*
- **Decisión asociada:** `DEC-02` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06` bajo **Paquete 1**: `Vue 3 + TypeScript + Vite + Tailwind CSS v4` + color principal `#4DC6E2`; todavía sin paquetes instalados ni aplicación frontend implementada).*

---

## 1. Contexto
En el diseño F2 inicial se había planteado un frontend integrado al backend (`Django Templates + HTMX`). Posteriormente, el propietario estableció una directriz explícita: **el frontend ciudadano debe estar arquitectónicamente separado del backend** y utilizar **Tailwind CSS** como tecnología de estilos junto con un sistema de diseño tokenizado ([sanvia-design-system.md](../design-system/sanvia-design-system.md)).

El MVP ciudadano comprende exclusivamente dos módulos públicos de solo lectura (**Directorio de establecimientos sanitarios** con `27,101` fichas activas + mapa interactivo, y **Biblioteca normativa** con metadatos y enlaces oficiales), sin autenticación ciudadana, bajo licencia `Apache-2.0` (`DEC-11` aprobada), presupuesto inicial US\$0 y desarrollo local en Windows por un desarrollador individual.

## 2. Problema
Se debe definir:
1. Cómo organizar la separación entre el frontend ciudadano independiente y el backend REST + backoffice interno (`Django Admin` si se aprueba `ADR-02`).
2. Qué framework frontend OSS y qué estrategia de renderizado (**SSR / SSG / híbrido** vs. **SPA pura**) maximizan SEO para miles de fichas públicas, velocidad en teléfonos económicos con conectividad limitada, accesibilidad WCAG 2.2 AA, integración con mapas interactivos (`PMTiles`) y sostenibilidad para un desarrollador individual.
3. Cómo integrar **Tailwind CSS `v4.3.5`** sin duplicar tokens ni introducir complejidad innecesaria.

## 3. Requisitos
- Separación arquitectónica clara: frontend ciudadano independiente consumiendo `/api/v1/*`; administración interna separada en el backend.
- Capacidad de operar ambos componentes bajo un **mismo dominio vía proxy inverso** (evitando problemas de CORS en producción) dentro de un **monorepo** (`backend/` y `frontend/`).
- Excelente SEO para fichas individuales de establecimientos (`/directorio/:cod_ipress`) y normas (`/normativa/:id`).
- Carga inicial reducida y fluida en teléfonos Android económicos y redes móviles lentas en el Perú.
- Accesibilidad WCAG 2.2 AA y soporte limpio para islas interactivas de mapas (`PMTiles` + `MapLibre GL JS`/`Leaflet`).
- Integración nativa con **Tailwind CSS `v4.3.5`** (`@tailwindcss/vite` + `@theme` *CSS-first*).
- Licencias OSS 100% compatibles con `Apache-2.0` (`DEC-11`), compatibilidad con Windows y presupuesto US\$0 en licencias.

## 4. Evaluación: frontend integrado vs. independiente y topología de repositorio

| Dimensión | Frontend integrado (`Django Templates + HTMX`) *(revisado/descartado por directriz)* | Frontend independiente en monorepo (`backend/` + `frontend/`) *(adoptado como marco)* |
| :--- | :--- | :--- |
| Separación de responsabilidades | Acoplado al ciclo de plantillas del backend | **Separación estricta:** contrato REST versionado (`/api/v1/*`) desacoplado de la interfaz ciudadana |
| Sistema de diseño y componentes | Plantillas parciales con menor tipado de propiedades | Componentes fuertemente tipados en TypeScript + tokens Tailwind CSS v4 verificables |
| Administración interna | Compartida en el mismo framework | `Django Admin` permanece como interfaz interna aislada (`/admin/`), sin mezclar código ciudadano |
| Despliegue y dominio | Un solo servicio | **Mismo dominio vía proxy inverso** (`/` → frontend; `/api/v1/*` y `/admin/*` → backend), evitando CORS en producción y permitiendo despliegues independientes si el proyecto crece |

## 5. Comparación de frameworks y estrategias de renderizado (`17` criterios)

Versiones y licencias verificadas en vivo en `registry.npmjs.org` el `2026-12-04`:
- **`Nuxt` (`4.7.1`, `MIT`) + `Vue 3` (`3.5.47`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`) + `Vite` (`8.4.1`, `MIT`)**
- **`Vue 3` (`3.5.47`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`) + `Vite` (`8.4.1`, `MIT`)** *(SPA pura)*
- **`React` (`19.3.1`, `MIT`) + `TypeScript` (`7.0.2`, `Apache-2.0`)** *(con `Vite` SPA o meta-framework como `Next.js`)*

| Criterio | 1. **`Nuxt 4 + Vue 3 + TS`** *(Renderizado híbrido)* | 2. **`Vue 3 + TS + Vite`** *(SPA pura)* | 3. **`React 19 + TS`** *(contraste)* |
| :--- | :--- | :--- | :--- |
| **Madurez y mantenimiento** | Muy alta (`4.7.1`, `2026-11-30`), respaldo comunitario y de ecosistema Vue | Muy alta (`3.5.47`, `2026-12-03`), núcleo estable y ligero | Muy alta (`19.3.1`, `2026-10-14`), ecosistema masivo |
| **Licencia** | `MIT` (compatible con `Apache-2.0`) | `MIT` (compatible con `Apache-2.0`) | `MIT` (compatible con `Apache-2.0`) |
| **Ecosistema OSS** | Router, `useFetch`, `<Head>`/`SEO`, `routeRules` e islas cliente integrados | Requiere ensamblar `vue-router`, `@unhead/vue` y caché | Enorme, pero fragmentado; SSR real suele acoplar a `Next.js`/Vercel |
| **Seguridad** | Escape HTML por defecto, separación de variables `runtimeConfig` (públicas vs. privadas SSR) | Escape por defecto; toda config queda expuesta en cliente | Escape por defecto; mayor superficie si se adoptan Server Actions complejos |
| **Rendimiento móvil / red lenta** | **Alto:** HTML ya renderizado en primer byte (FCP rápido) + hidratación selectiva; mapa cargado diferido en `<ClientOnly>` | Bueno tras caché, pero **peor carga inicial** (descarga y ejecuta JS antes de mostrar el contenido de la ficha) | Similar a SPA o más pesado en JS base si incluye meta-framework |
| **Accesibilidad** | Semántica HTML directa en SFC + gestión de títulos/enfoque entre rutas | Buena, requiere gestionar anuncios de ruta y `<title>` manualmente | Buena (bibliotecas como Radix/React Aria), pero mayor boilerplate |
| **SEO (fichas IPRESS y normas)** | **Excelente:** HTML completo, `<title>`, `<meta>` y datos estructurados por cada una de las `27,101` fichas desde servidor | **Limitado:** SPA vacía inicial; indexación dependiente de ejecución JS y sin vistas previas sociales fiables | Limitado en SPA pura; excelente con meta-framework pero con mayor complejidad |
| **SSR / SSG / Híbrido** | **Híbrido nativo (`routeRules`):** SSR cacheado/SWR para fichas dinámicas + prerender estático para Inicio/Acerca + `<ClientOnly>` para el mapa | Solo CSR (SPA); sin SSR nativo | Requiere `Next.js` / `React Router` SSR (mayor curva y riesgo de acople a proveedor) |
| **Experiencia de desarrollo** | Muy ergonómica (SFC, auto-imports controlados, tipado de rutas) | Muy simple y directa | Buena, pero mayor verborrea JSX/hooks/estado |
| **Compatibilidad Tailwind CSS v4** | **Nativa** vía `@tailwindcss/vite` (`4.3.5`) | **Nativa** vía `@tailwindcss/vite` (`4.3.5`) | **Nativa** vía `@tailwindcss/vite` (`4.3.5`) |
| **Complejidad para 1 desarrollador** | Media-baja (convenciones claras evitan ensamblar 6 librerías) | **Mínima** en build y despliegue | Media-alta (más decisiones de estado, router, fetching y SSR) |
| **Compatibilidad con Windows** | Verificada sobre Node.js nativo en Windows | Excelente sobre Node.js nativo en Windows | Excelente sobre Node.js nativo en Windows |
| **Coste operativo (US\$0)** | US\$0 en licencias; **requiere pequeño proceso Node (`Nitro`, ~80–150 MB RAM)** en SSR *(en [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) `Topología A` `Cat. 3` sin tarjeta el límite de `10 ms` CPU en Workers favorece modo prerenderizado/estático o `Vue 3 + Vite`; SSR continuo requiere `Topología B`)* | US\$0 en licencias y **0 MB de proceso servidor** (archivos estáticos puros en proxy/CDN, compatible con `Topología A` de [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md)) | Igual que Nuxt (si usa SSR) o que Vue+Vite (si SPA pura) |
| **Integración con API REST** | Excelente (`useFetch` / cliente tipado con llamada interna servidor-servidor en SSR y misma URL en cliente) | Excelente (`fetch` / cliente tipado sobre `/api/v1/*`) | Excelente (`fetch` / `TanStack Query`) |
| **Facilidad de pruebas** | Muy buena (`Vitest`, `@nuxt/test-utils`, `axe-core`) | Muy buena (`Vitest`, `@vue/test-utils`, `axe-core`) | Muy buena (`Vitest`, Testing Library, `axe-core`) |
| **Mantenimiento futuro** | Alto orden estructural y alineado con `F1-03` (familia Vue 3) | Muy limpio y mínimo si nunca se requiere SSR | Mayor rotación de patrones en ecosistema React |

## 6. Evaluación de Tailwind CSS (`v4.3.5`)
- **Versión y licencia:** `tailwindcss@4.3.5` y `@tailwindcss/vite@4.3.5` (`MIT`, `2026-11-06`), 100% compatible con `Apache-2.0` (`DEC-11`).
- **Configuración *CSS-first*:** Utiliza `@import "tailwindcss";` y `@theme { ... }` en CSS nativo (sin depender del `tailwind.config.js` heredado de v3), exponiendo los tokens semánticos de [design-tokens.md](../design-system/design-tokens.md) como variables CSS nativas y clases utilitarias desde una única fuente de verdad.
- **Rendimiento:** Generación bajo demanda con *tree-shaking* automático (<15 KB CSS gzipped típico), óptimo para conectividad limitada.

## 7. Evidencia
- Verificación en vivo en `registry.npmjs.org` el `2026-12-04` (`tailwindcss@4.3.5`, `@tailwindcss/vite@4.3.5`, `vue@3.5.47`, `nuxt@4.7.1`, `vite@8.4.1`, `react@19.3.1`, `typescript@7.0.2`, `maplibre-gl@6.21.0`, `leaflet@1.9.4`).
- Validación matemática de `24/24` pares de contraste WCAG 2.2 AA de la paleta semántica propuesta en [design-tokens.md](../design-system/design-tokens.md).
- Especificaciones de soporte en `docs/design-system/` y contratos desacoplados en [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md).

## 8. Licencias
Todas las herramientas propuestas usan licencias permisivas (`MIT` en `Nuxt`, `Vue 3`, `Vite`, `Tailwind CSS`; `Apache-2.0` en `TypeScript`; `BSD-2/3` en `Leaflet`/`MapLibre`/`PMTiles`), **plenamente compatibles con `Apache-2.0` (`DEC-11`)** y presupuesto US\$0.

## 9. Seguridad y comunicación con API
- Despliegue recomendado **bajo el mismo dominio vía proxy inverso** (`/` → frontend; `/api/v1/*` → backend REST; `/admin/*` → `Django Admin` aislado), eliminando CORS en producción y evitando exponer tokens administrativos al frontend ciudadano.
- Cero autenticación ciudadana en el MVP; cabeceras `CSP`/`HSTS`/`X-Content-Type-Options`, separación estricta entre variables públicas y privadas y manejo accesible de errores de red (ver [ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md), Sección 5).

## 10. Ventajas, desventajas y riesgos
- **Ventajas de `Nuxt 4 + Vue 3 + TypeScript + Tailwind CSS v4` (híbrido):** Resuelve el SEO real de `27,101` fichas IPRESS y la biblioteca normativa (donde una SPA pura flaquea), acelera el primer renderizado en teléfonos económicos, aísla el mapa `PMTiles` en `<ClientOnly>` para no bloquear el HTML inicial y mantiene la familia Vue 3 ya evaluada en `F1-03` sin acoplarse a un proveedor comercial.
- **Desventajas y riesgos:** Añade un pequeño proceso Node.js (`Nitro`) en producción si se activa SSR (acoplado a la decisión de [ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) / `DEC-04`: `Topología A` sin tarjeta impone `10 ms` de CPU en Workers, mientras `Topología B` habilita SSR completo), y requiere disciplina para evitar errores de hidratación entre servidor y cliente. **Mitigación:** Nuxt permite activar prerenderizado/modo estático o adoptar **`Vue 3 + TypeScript + Vite`** como plan B si el propietario aprueba `Topología A` estrictamente sin tarjeta en `ADR-08`.

## 11. Consecuencias (incluyendo impacto justificado en `ADR-02`)
1. **Revisión justificada de `ADR-02` (`DEC-01`):** La recomendación de `Django + DRF` en [ADR-02](./ADR-02-backend-framework.md) sigue siendo plenamente válida, pero su rol cambia de servir plantillas ciudadanas a actuar exclusivamente como **API REST v1 (`/api/v1/*`) + servicios de dominio + ingesta + backoffice interno aislado (`Django Admin`)**. Esto mantiene la mayor ventaja de Django (backoffice de curaduría listo) mientras concede independencia total al frontend ciudadano.
2. **Despliegue ([ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) / `DEC-04`, `Propuesto`):** La selección entre `Nuxt 4` híbrido SSR y el respaldo estático `Vue 3 + TypeScript + Vite` debe decidirse conjuntamente con `ADR-08` (`Topología A` `Cat. 3` sin tarjeta vs. `Topología B` VPS Linux bajo mismo dominio).
3. **Sistema de diseño:** Toda implementación futura en F6 seguirá [sanvia-design-system.md](../design-system/sanvia-design-system.md), [design-tokens.md](../design-system/design-tokens.md), [component-guidelines.md](../design-system/component-guidelines.md), [accessibility.md](../design-system/accessibility.md) y [page-specifications.md](../design-system/page-specifications.md).

## 12. Decisión adoptada por el propietario (`2026-12-06` — Paquete 1)
En coherencia con la aprobación del **Paquete 1** de despliegue US\$0 sin tarjeta ([ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md) — `Topología A`), el propietario aprobó expresamente:
1. **Stack frontend aprobado:** **`Vue 3 + TypeScript + Vite + Tailwind CSS v4`** (`@tailwindcss/vite`) como aplicación ciudadana independiente en monorepo (`backend/` + `frontend/`), servida como artefacto estático en `Cloudflare Pages` bajo el mismo dominio vía `Cloudflare Workers` (`/api/v1/*` hacia backend REST; `/admin/*` aislado en `Django Admin`). **`Nuxt 4` (híbrido SSR/cliente)** se conserva como ruta evolutiva documentada y compatible a nivel de componentes Vue 3 únicamente si en el futuro se aprueba migrar a `Topología B` (VPS Linux con proceso Node), mientras `React + TypeScript` y `Django Templates + HTMX` quedan descartados.
2. **Color principal de identidad visual aprobado:** **`#4DC6E2`** (reemplazando la propuesta preliminar `#0F5C6E`). Para garantizar cumplimiento verificable de contraste **WCAG 2.2 AA** sobre fondos claros (`#4DC6E2` logra `9.36:1` con tinta oscura `#121212`, pero solo `2.00:1` con `#FFFFFF`), `#4DC6E2` se emplea como color principal de marca y superficie de acción primaria con texto oscuro `#121212`, complementado con un tono cian oscuro derivado (`#0E6B82`, `6.10:1` sobre `#FFFFFF`) para texto de enlaces y anillo `focus-visible` (ver [design-tokens.md](../design-system/design-tokens.md)).

## 13. Estado
**`Aprobado`** (`2026-12-06`, bajo **Paquete 1**; sin dependencias instaladas ni aplicación frontend implementada todavía).

## 14. Trazabilidad de cierre (`DEC-02`)
Esta aprobación cierra `DEC-02` dentro del marco del Paquete 1. La migración a `Nuxt 4` SSR requerirá una revisión posterior acoplada a `ADR-08` si el propietario autoriza infraestructura con proceso Node en producción.
