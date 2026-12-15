# SANVIA — Frontend Ciudadano del Directorio (`F4-05`)

Aplicación ciudadana independiente del directorio de establecimientos sanitarios del Perú, construida conforme a [ADR-07](../docs/decisions/ADR-07-frontend-architecture.md), [ADR-10](../docs/decisions/ADR-10-cartography-and-map-rendering.md), [ux-ui-and-api-contracts.md](../docs/architecture/ux-ui-and-api-contracts.md) y el [Sistema de Diseño SANVIA](../docs/design-system/sanvia-design-system.md).

> **Aviso de publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` permanece desactivado en el backend. Mientras el catálogo público no cuente con autorización expresa, la API responde `HTTP 503` y el frontend muestra un aviso claro de servicio temporalmente deshabilitado sin aparentar un catálogo vacío.

## Stack aprobado y licencias

| Paquete | Rol | Licencia |
| :--- | :--- | :--- |
| `vue` (`^3.5`) | Framework reactivo UI | `MIT` |
| `vue-router` (`^4.5`) | Rutas estables (`/`, `/directorio/:codIpress`, `/normativa`, `/normativa/:id`) | `MIT` |
| `maplibre-gl` (`^5.1`) | Renderizador cartográfico vectorial desacoplado | `BSD-3-Clause` |
| `pmtiles` (`^4.3`) | Protocolo `pmtiles://` sobre `HTTP Range` | `BSD-3-Clause` |
| `@protomaps/basemaps` (`^5.7`) | Estilos base vectoriales para `PMTiles` | `BSD-3-Clause` |
| `tailwindcss` + `@tailwindcss/vite` (`^4.1`) | Estilos *CSS-first* con tokens SANVIA (`#4DC6E2`, `#121212`, `#0E6B82`) | `MIT` |
| `vite` (`^6.1`), `typescript` (`^5.7`), `vue-tsc` (`^2.2`) | Build y verificación de tipos | `MIT` / `Apache-2.0` |
| `vitest` (`^3.0`), `@vue/test-utils` (`^2.4`), `happy-dom` (`^16.8`), `axe-core` (`^4.10`) | Pruebas unitarias, de componentes y accesibilidad WCAG 2.2 AA (dev) | `MIT` / `MPL-2.0` |

Código propio de SANVIA bajo **`Apache-2.0`** ([LICENSE](../LICENSE)).

## Instalación y comandos

Requisitos: Node.js `>= 20` (probado localmente en Node `24.22.2` / npm `11.19.1` y en CI en Node `22` LTS).

```powershell
cd frontend
npm ci
npm run dev        # Servidor local http://127.0.0.1:5173 con proxy /api/v1 -> http://127.0.0.1:8000
npm run lint       # ESLint (Vue 3 + TypeScript)
npm run typecheck  # vue-tsc --noEmit
npm test           # Vitest + Vue Test Utils + axe-core (fixtures sintéticos ficticios)
npm run build      # Compilación de producción en frontend/dist/
```

## Variables de entorno (`.env.example`)

- `VITE_API_BASE_URL=/api/v1`: ruta relativa hacia la API REST F4-04 (en desarrollo utiliza `server.proxy` de Vite hacia `VITE_DEV_API_TARGET=http://127.0.0.1:8000`, evitando abrir CORS en Django).
- `VITE_PMTILES_URL=`: vacío por defecto. Cuando se autorice e incorpore un archivo `PMTiles` compacto (`< 25 MiB`, datos OSM `ODbL 1.0`), basta definir su ruta local o HTTPS autorizada para activar el mapa sin reescribir componentes. El adaptador rechaza explícitamente `tile.openstreetmap.org`, `nominatim.openstreetmap.org` y proveedores comerciales.

## Accesibilidad y atribución

- Cumplimiento objetivo **WCAG 2.2 AA**: contraste verificado en tokens (`#4DC6E2` + `#121212` `9.36:1`; enlaces/foco `#0E6B82` `6.10:1`), enlace *"Saltar al contenido principal"*, foco visible, regiones `aria-live`, navegación por teclado, soporte `prefers-reduced-motion` y vista de lista accesible independiente de WebGL y `PMTiles`.
- Atribución visible de datos oficiales (`RENIPRESS — SUSALUD vía PNDA, ODC-By 1.0`; límites referenciales `IGN, ODC-By 1.0`) y atribución condicional `© OpenStreetMap contributors (ODbL 1.0)` cuando se active `PMTiles`.
