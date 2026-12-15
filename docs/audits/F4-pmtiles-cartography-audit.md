# Auditoría Cartográfica y Evaluación de Alojamiento — `peru.pmtiles` (`F4`)

- **Fase / Bloque:** `F4` — Directorio sanitario y georreferenciación *(pendiente cartográfico `peru.pmtiles` del cierre de `F4`; sin inventar nuevo identificador de roadmap)*
- **Fecha:** `2026-12-15`
- **Estado del bloque cartográfico:** **`COMPLETADA Y VERIFICADA`** *(generación reproducible, validación técnica y compatibilidad frontend verificadas; alojamiento y publicación ciudadana permanecen `PENDIENTE` / `BLOQUEADA` hasta autorización expresa)*
- **Estado general de F4:** **`PARCIAL`** *(permanecen pendientes: decisión de alojamiento/despliegue, revisión editorial de datos reales en staging/Capa 2 y validación integral de cierre de F4)*
- **Compuerta de publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` (intacta)

---

## 1. Gobernanza de datos, fuentes y licencias

| Campo | Valor verificado |
| :--- | :--- |
| **Capa / Artefacto** | Base cartográfica vectorial `peru.pmtiles` (PMTiles v3, teselas MVT comprimidas `gzip`) |
| **Proveedor / Fuente** | Protomaps OpenStreetMap Basemaps Builds (`20261215.pmtiles`, esquema `v4.15.2`) |
| **Instituciones responsables** | OpenStreetMap contributors (datos cartográficos), Natural Earth, Who's On First; empaquetado OSS por Protomaps |
| **URL de origen** | `https://build.protomaps.com/20261215.pmtiles` (catálogo `https://build-metadata.protomaps.dev/builds.json`) |
| **Fecha de publicación del build** | `2026-12-15T09:03:44.268Z` (`b3sum: 3121353197471515cf41102d49197c936b01cd20ae9015d581b9ba46e854aa27`, `md5sum: 6TTkBEo/ZKHZupV/3QIweg==`) |
| **Fecha de captura y generación** | `2026-12-15` |
| **Licencias de datos** | **ODbL 1.0** (OpenStreetMap), **Public Domain** (Natural Earth), **CC0 / CC-BY** (Who's On First) |
| **Atribución obligatoria** | `© OpenStreetMap contributors (ODbL 1.0)` (renderizada de forma visible en [pmtilesAdapter.ts](../../frontend/src/services/pmtilesAdapter.ts) y [EstablishmentMap.vue](../../frontend/src/components/EstablishmentMap.vue)) |
| **Separación de licencias (`ADR-10`)** | Base OSM (`ODbL 1.0`) estrictamente separada del padrón RENIPRESS (`ODC-By 1.0`) y límites IGN (`ODC-By 1.0`). No se incrustan capas RENIPRESS, IGN ni datos personales en `peru.pmtiles`, evitando contaminación *Share-Alike*. |
| **Cobertura geográfica** | Perú completo: `[-81.4, -18.4, -68.6, 0.05]` (`EPSG:4326`), cubriendo el `100%` de la envolvente oficial de los `1,891` distritos IGN (`[-81.33, -18.35, -68.65, -0.04]`) sin eliminación territorial. |
| **Sistema de referencia espacial** | Límites en `EPSG:4326`; teselas vectoriales MVT en `EPSG:3857` (Web Mercator estándar MapLibre). |
| **Herramienta OSS utilizada** | `protomaps/go-pmtiles` **`v1.31.2`** (`BSD-3-Clause`, commit `a3e4951e`, `pmtiles.exe` `SHA-256: 5d6fe5b31e5626fe894c150456558100faa0ff6b6346af7a3158d503741d13db`). Sin nuevas dependencias en `backend/` ni `frontend/`. |
| **Script reproducible** | [scripts/cartography/build_peru_pmtiles.py](../../scripts/cartography/build_peru_pmtiles.py) (`python scripts/cartography/build_peru_pmtiles.py`) |

---

## 2. Resultados de generación y validación técnica

| Criterio | Resultado verificado |
| :--- | :--- |
| **Ruta local (fuera de Git)** | `backend/var/cartography/peru.pmtiles` *(excluido por `.gitignore` vía `*.pmtiles` y `backend/var/`)* |
| **Manifiesto de procedencia** | `backend/var/cartography/peru.pmtiles.provenance.json` |
| **Tamaño final** | **`23,408,755` bytes (`22.3243 MiB`)** — **`2.6757 MiB` por debajo del límite obligatorio de `25 MiB` (`26,214,400` bytes)** |
| **SHA-256 (`peru.pmtiles`)** | `ce1b7671f9e244872343ceda8c48bbbe59e769cbb8a49dbdd8ea097295f3932c` |
| **Integridad del contenedor** | `pmtiles verify`: **`PASS`** (`tile_type: mvt`, `tile_compression: gzip`) |
| **Niveles de zoom** | `minzoom: 0`, `maxzoom: 10` (`2,355` teselas vectoriales; MapLibre realiza *overzoom* vectorial limpio para `z > 10`) |
| **Capas vectoriales (`9`)** | `boundaries`, `buildings`, `earth`, `landcover`, `landuse`, `places`, `pois`, `roads`, `water` *(esquema Protomaps v4 compatible con `@protomaps/basemaps`; `0` capas no autorizadas ni personales)* |
| **Verificación de teselas MVT reales (`z=10`)** | Lima (`292/546`: `50,207` B), Cusco (`307/550`: `44,246` B), Iquitos (`303/522`: `17,652` B), Piura (`282/526`: `37,793` B), Tacna (`312/564`: `16,340` B) — `5/5` válidas (`rc=0`) |
| **Validación repetible (`--validate-only`)** | `verified: true`, mismo `SHA-256` confirmado |

---

## 3. Integración y pruebas del frontend (`MapLibre GL JS` + `PMTiles`)

- **Adaptador desacoplado ([pmtilesAdapter.ts](../../frontend/src/services/pmtilesAdapter.ts)):** `VITE_PMTILES_URL` configurable, bloqueo estricto de `tile.openstreetmap.org`, `nominatim.openstreetmap.org` y proveedores comerciales, atribución obligatoria `© OpenStreetMap contributors (ODbL 1.0) | RENIPRESS — SUSALUD vía PNDA (ODC-By 1.0)`.
- **Manejo de errores en tiempo de ejecución ([EstablishmentMap.vue](../../frontend/src/components/EstablishmentMap.vue)):** añadido manejador asíncrono `mapInstance.on("error", ...)` para degradar limpiamente al aviso accesible y la vista de lista si falla la descarga o lectura `HTTP Range` de `peru.pmtiles`, complementando la degradación por falta de WebGL o URL no configurada.
- **Pruebas ejecutadas (`frontend/`):**
  - `npm run lint` (`eslint .`): `0` errores.
  - `npm run typecheck` (`vue-tsc --noEmit`): `0` errores.
  - `npm run test` (`vitest run`): **`5` archivos / `20/20` pruebas aprobadas** (incluye `axe-core` WCAG 2.2 AA y la nueva prueba de contrato `buildPmtilesStyle("/tiles/peru.pmtiles")` verificando `pmtiles://`, capas Protomaps v4, atribución ODbL/ODC-By y ausencia de hosts prohibidos).
  - `npm run build` (`vite build`): compilación exitosa (`2.89 s`).
- **Pendiente de entorno (no simulado):** inspección visual interactiva en navegador real con WebGL habilitado sirviendo `/tiles/peru.pmtiles` localmente (entorno CI/Vitest utiliza `happy-dom` sin contexto WebGL real).

---

## 4. Evaluación de alojamiento compatible con `ADR-08` (US\$0 sin tarjeta)

| Aspecto | Evaluación verificada (`Cloudflare Pages Free`, `ADR-08` Paquete 1) |
| :--- | :--- |
| **Compatibilidad de tamaño** | **APTA:** `peru.pmtiles` pesa **`22.32 MiB`**, respetando estrictamente el tope de **`25 MiB` por archivo** de Cloudflare Pages sin requerir Cloudflare R2 ni tarjeta bancaria. |
| **Soporte `HTTP Range` (`206 Partial Content`)** | **APTA:** Cloudflare Pages sirve activos estáticos con soporte estándar de `Accept-Ranges: bytes` / `206 Partial Content`, permitiendo que `pmtiles` descargue únicamente el directorio y las teselas del viewport visible. |
| **CORS y mismo dominio** | Sirviendo el archivo bajo el mismo origen del frontend (`/tiles/peru.pmtiles`), no se requiere CORS inter-dominio ni se filtran consultas de ubicación a terceros. |
| **Caché y actualización** | Cabeceras recomendadas vía `_headers` al desplegar en F9: `Cache-Control: public, max-age=604800, immutable` (con nombre versionado o invalidación en despliegue trimestral/semestral). |
| **Coste y límites** | Plan gratuito (`Cat. 3`, US\$0 sin tarjeta, ancho de banda estático ilimitado bajo términos de uso estándar de Cloudflare Pages). |
| **Alternativa local de desarrollo** | Copiar `backend/var/cartography/peru.pmtiles` a `frontend/public/tiles/peru.pmtiles` (ignorado por `.gitignore`) y definir `VITE_PMTILES_URL=/tiles/peru.pmtiles` en `frontend/.env.local` (el servidor de desarrollo Vite soporta `HTTP Range`). |
| **Estado actual** | **NO DESPLEGADO NI PUBLICADO.** No se crearon cuentas, no se contrataron servicios y no se subió `peru.pmtiles` a ningún host externo. |

---

## 5. Riesgos, limitaciones y decisiones que requieren al propietario

1. **Nivel de detalle urbano (`z0–z10`):** para mantenerse por debajo de `25 MiB` sin tarjeta (`Cloudflare Pages`), el extracto cubre Perú completo hasta `z10` con *overzoom* vectorial en cliente. Si en producción se requiriera detalle de calles secundarias (`z11–z14`, `~80–250 MiB`), será necesario activar `Topología B` (`ADR-08`) o almacenamiento de objetos con tarjeta (`R2`, `Cat. 4`) — decisión reservada al propietario.
2. **Actualización periódica:** el script [build_peru_pmtiles.py](../../scripts/cartography/build_peru_pmtiles.py) permite regenerar el archivo trimestral o semestralmente fijando `--build-key`, verificando automáticamente `<25 MiB` y `SHA-256`.
3. **Compuertas vigentes:** no publicar `peru.pmtiles`, no crear cuentas de hosting y no habilitar `SANVIA_PUBLIC_CATALOG_ENABLED` sin autorización expresa del propietario.
