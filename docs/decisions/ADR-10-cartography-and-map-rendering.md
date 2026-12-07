# ADR-10 — Cartografía, representación geográfica y tiles estáticos (`DEC-08`)

- **Identificador:** `ADR-10`
- **Decisión asociada:** `DEC-08` (Proveedor cartográfico) ([docs/decisions/decision-register.md](./decision-register.md)) *(complementa [ADR-04](./ADR-04-geospatial-and-territorial-limits.md) / `DEC-07`, también `Aprobado` el `2026-12-06`).*
- **Fase:** F2 — Arquitectura y diseño funcional (segunda ola)
- **Fecha de redacción:** `2026-12-05`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`: **`MapLibre GL JS + PMTiles`** con extracto compacto `<25 MiB` bajo Paquete 1 y vista Lista obligatoria; sin librerías instaladas, sin generación de `PMTiles` y con descarga de `DISTRITOS_LIMITES.zip` del IGN **diferida**).*

---

## 1. Problema y contexto
El Directorio de establecimientos del MVP necesita mostrar un mapa interactivo confiable de las IPRESS activas mapeables (`is_mappable = true`), respetando:
- Presupuesto inicial de **US\$0** en licencias y sin proveedores comerciales pagos (Google Maps, Mapbox).
- Prohibición estricta de usar `tile.openstreetmap.org` como servidor de producción (política oficial *OSM Tile Usage Policy*, verificada HTTP `200` el `2026-12-05`) y prohibición de usar `nominatim.openstreetmap.org` para geocodificación masiva (*Nominatim Usage Policy*, verificada HTTP `200` el `2026-12-05`).
- Restricciones de privacidad ciudadana (evitar fugas de IP + ubicación consultada a servidores externos de teselas).
- Rendimiento en teléfonos Android económicos y accesibilidad WCAG 2.2 AA con alternativa textual obligatoria en lista.

## 2. Alternativas
1. **Alternativa A — `MapLibre GL JS` (`6.21.0`, `BSD-3-Clause`) + `PMTiles` (`4.5.0`, `BSD-3-Clause`) + `@protomaps/basemaps` (`5.7.2`, `BSD-3-Clause`) sobre archivo estático `peru.pmtiles` (datos OSM `ODbL 1.0`).**
2. **Alternativa B — `Leaflet` (`1.9.4`, `BSD-2-Clause`) + `protomaps-leaflet` (`5.1.0`, `BSD-3-Clause`) + `PMTiles` (`4.5.0`) sobre archivo estático `peru.pmtiles` (renderizado Canvas 2D sin WebGL).**
3. **Alternativa C — Servidor propio de teselas (`TileServer GL` / `Martin` / `GeoServer`) o proveedor comercial con cuota gratuita (`MapTiler`, `Stadia Maps`).** *(Descartadas por coste operativo/RAM de servidor de tiles permanente o riesgo de límites/tarjeta/dependencia externa en proveedores comerciales.)*

## 3. Criterios de evaluación
Licencia compatible con `Apache-2.0`, mantenimiento activo, tamaño de bundle y rendimiento en móviles de gama baja (con y sin WebGL), accesibilidad y alternativa de lista, compatibilidad con `HTTP Range` (`206 Partial Content`) y mapas estáticos, cumplimiento de `ODbL 1.0` y atribución OSM, reproducibilidad de generación y coste de alojamiento/actualización.

## 4. Evidencia verificable (`2026-12-05`)
Verificación directa en `registry.npmjs.org` y archivos `LICENSE` de GitHub el `2026-12-05`:
- `maplibre-gl`: `v6.21.0` (`2026-12-04`, `BSD-3-Clause`, `github.com/maplibre/maplibre-gl-js`).
- `leaflet`: `v1.9.4` (`2023-05-18`, `BSD-2-Clause`, `github.com/Leaflet/Leaflet`).
- `pmtiles`: `v4.5.0` (`BSD-3-Clause`, `LICENSE` verificado HTTP `200` en `github.com/protomaps/PMTiles`).
- `protomaps-leaflet`: `v5.1.0` (`BSD-3-Clause`, `LICENSE` verificado HTTP `200` en `github.com/protomaps/protomaps-leaflet`).
- `@protomaps/basemaps`: `v5.7.2` (`BSD-3-Clause`, `github.com/protomaps/basemaps`).
- Políticas `OSM Tile Usage Policy` y `Nominatim Usage Policy`: verificadas HTTP `200` el `2026-12-05`.

## 5. Comparación

| Criterio | Alternativa A: **`MapLibre GL JS` + `PMTiles`** | Alternativa B: **`Leaflet` + `protomaps-leaflet` + `PMTiles`** |
| :--- | :--- | :--- |
| **Mantenimiento** | Muy activo (`v6.21.0`, `2026-12-04`) | Estable pero lento (`v1.9.4` desde `2023-05-18`); `protomaps-leaflet` activo (`5.1.0`) |
| **Licencia** | `BSD-3-Clause` (compatible `Apache-2.0`) | `BSD-2-Clause` + `BSD-3-Clause` (compatible `Apache-2.0`) |
| **Renderizado y peso** | WebGL vectorial fluido, etiquetas nítidas, ~`220 KB` gzipped (cargado diferido en `<ClientOnly>`) | Canvas 2D sin WebGL, ~`60–80 KB` gzipped, excelente en móviles muy antiguos sin WebGL |
| **Datos vectoriales y `HTTP Range`** | Soporte nativo vía protocolo `pmtiles://` y `HTTP 206 Range` | Soporte nativo vía `protomaps-leaflet` + `pmtiles` y `HTTP 206 Range` |
| **Accesibilidad** | Requiere envoltorio accesible + vista Lista obligatoria | Controles DOM nativos ligeramente más simples + vista Lista obligatoria |
| **Generación y actualización de tiles** | Reproducible offline con CLI `pmtiles extract` desde builds públicos Protomaps/OSM (`ODbL`) con recorte `bbox` Perú (actualización trimestral/semestral) | Idéntico archivo `peru.pmtiles` reproducible |

## 6. Riesgos y limitaciones
- **Alojamiento del archivo `peru.pmtiles` (cruce con `ADR-08` / `DEC-04`):** Un archivo vectorial detallado de todo el Perú pesa típicamente `80–250 MiB`, superando el límite de `25 MiB` por archivo de `Cloudflare Pages`. Soluciones: (a) alojarlo en VPS Linux propio con `Nginx/Caddy` (`HTTP Range`), (b) alojarlo en `Cloudflare R2` (`Cat. 4`, exige tarjeta), o (c) usar un extracto compacto `<25 MiB` (niveles de zoom generales) en modo piloto sin tarjeta, manteniendo siempre la **vista Lista accesible** como canal primario sin mapa.
- **Licencia `ODbL 1.0` de datos OSM:** Exige atribución visible (`© OpenStreetMap contributors`) y **mantener estrictamente separada** la base cartográfica base (OSM `ODbL`) del padrón RENIPRESS (`ODC-By`): las coordenadas de RENIPRESS nunca se derivan ni enriquecen desde OSM en el MVP, evitando crear una base derivada sujeta a *Share-Alike*.
- **Compatibilidad WebGL en gama baja:** En dispositivos sin WebGL funcional, `MapLibre GL JS` falla al inicializar el lienzo; el componente de mapa deberá detectar soporte WebGL y degradar automáticamente a la vista Lista + aviso claro (o preferir Alternativa B si se prioriza compatibilidad Canvas 2D universal).

### Reglas de calidad geográfica preservadas (`ADR-04`) y compuerta IGN
Se mantienen intactas todas las reglas de `INV-03` y `ADR-04`: `NORTE = latitud`, `ESTE = longitud`, prohibido inventar coordenadas, prohibido usar centroides distritales como ubicación de IPRESS, prohibido mostrar pines no verificados (`SIN_COORDENADAS`, `(0,0)`, clústeres multi-UBIGEO, `>500 km`) como ubicaciones confirmadas, trazabilidad obligatoria de procedencia/confianza y alternativa de lista accesible siempre presente.

**Compuerta pendiente del IGN (`DISTRITOS_LIMITES.zip`):** Este bloque **no** descargó, abrió ni inspeccionó `DISTRITOS_LIMITES.zip`. Antes de habilitar validación punto-en-polígono en F4 se requiere: (1) autorización expresa del propietario para descargarlo desde la ficha oficial PNDA (`ODC-By 1.0`) en un directorio de trabajo fuera de Git, (2) verificación de hash `SHA-256`, estructura ZIP, `.prj`/CRS, formato de códigos `UBIGEO`, validez geométrica (`ST_IsValid`) y cobertura sobre los `1,891` UBIGEOs `2026`, y (3) aprobación de carga en `AdministrativeArea` sin redistribuir copias brutas no autorizadas en Git.

## 7. Recomendación
Se recomienda **`MapLibre GL JS` (`BSD-3-Clause`) + `PMTiles` (`BSD-3-Clause`) + `@protomaps/basemaps` (`BSD-3-Clause`)** sobre un archivo estático reproducible **`peru.pmtiles`** (datos OSM `ODbL 1.0` con atribución visible) cargado diferidamente en isla `<ClientOnly>`, con degradación automática a la vista Lista si el navegador carece de WebGL.

**Alternativa recomendada si el propietario prioriza compatibilidad máxima con dispositivos muy antiguos sin WebGL y bundle JS mínimo:** **`Leaflet` (`BSD-2-Clause`) + `protomaps-leaflet` (`BSD-3-Clause`) + `PMTiles`** (utilizando exactamente el mismo archivo `peru.pmtiles`, por lo que cambiar de cliente en el futuro es de bajo coste).

## 8. Consecuencias técnicas
- El mapa se encapsula en un único componente cliente (`MapIsland`) alimentado por `GET /api/v1/establishments/locations` (`GeoJSON` de solo registros `is_mappable = true` + `unmapped_matching_count`).
- Cero llamadas en tiempo de ejecución a `tile.openstreetmap.org` o `nominatim.openstreetmap.org`.

## 9. Consecuencias operativas y económicas
- Coste de licencias: **US\$0**.
- Generación/actualización del archivo `peru.pmtiles`: proceso batch offline reproducible (trimestral o semestral) sin servidores SIG 24/7; alojamiento sujeto a la decisión de `ADR-08` (`DEC-04`).

## 10. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente la **Alternativa A: `MapLibre GL JS + PMTiles`** (`@protomaps/basemaps`, `BSD-3-Clause` + datos OSM `ODbL 1.0` con atribución visible) operando dentro de las restricciones del **Paquete 1** ([ADR-08](./ADR-08-deployment-and-zero-budget-hosting.md)): archivo **`PMTiles` compacto compatible con el límite de `25 MiB` de `Cloudflare Pages`** y **vista de Lista accesible obligatoria** siempre que la cartografía no sea viable (falta de WebGL, limitación de red o registros con `is_mappable = false`). `Leaflet + protomaps-leaflet` permanece como contingencia documentada sobre el mismo formato `PMTiles`. La descarga de `DISTRITOS_LIMITES.zip` del IGN permanece **diferida**. Esta decisión cierra `DEC-08`.

## 11. Criterios que obligarían a revisar la decisión
Tasa alta de dispositivos ciudadanos sin soporte WebGL en analítica técnica futura (migrar a `Leaflet + protomaps-leaflet`); restricción de hosting que impida servir `HTTP Range` para `PMTiles`; o cambio futuro de políticas en los builds públicos de Protomaps (generar entonces `peru.pmtiles` directamente desde extracto Geofabrik Perú con `Planetiler`, `Apache-2.0`).
