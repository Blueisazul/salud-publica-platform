# ADR-04 — Estrategia geoespacial, calidad de coordenadas y límites territoriales (`DEC-07`)

- **Identificador:** `ADR-04`
- **Decisión asociada:** `DEC-07` ([docs/decisions/decision-register.md](./decision-register.md)) *(complementada por [ADR-10](./ADR-10-cartography-and-map-rendering.md) para `DEC-08` — cartografía y renderizado de mapas, también `Aprobado` el `2026-12-06`).*
- **Fase:** F2 — Arquitectura y diseño funcional
- **Fecha de redacción:** `2026-12-04`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06`; descarga de `DISTRITOS_LIMITES.zip` del IGN **diferida** — no descargar ni incorporar sin autorización posterior).*

---

## 1. Contexto
El análisis empírico `INV-03` ([geospatial-research.md](../research/geospatial-research.md)) sobre `RENIPRESS_30-11-2026.csv` demostró defectos críticos en los datos geográficos oficiales:
- `6,967` IPRESS activas sin coordenadas (`25.71%`: `193` públicas y `6,673` privadas).
- `2,123` IPRESS activas concentradas en `483` clústeres de coordenadas duplicadas exactas (`104` cruzan `UBIGEO`, `4` cruzan departamentos, un clúster con `126` IPRESS en un punto y `37` en un punto por defecto de Lima).
- `20` IPRESS activas desviadas a más de `500 km` de su departamento declarado.
- Inversión de columnas en el diccionario PDF oficial (`NORTE` es Latitud y `ESTE` es Longitud en `WGS84`).

Además, `DISTRITOS_LIMITES.zip` del IGN (`ODC-By 1.0`, PNDA) no se encuentra disponible localmente en esta fase y no ha sido descargado por restricción de autorización.

## 2. Problema
Publicar directamente las coordenadas crudas de RENIPRESS en un mapa ciudadano dirigiría a personas a ubicaciones falsas o a cientos de kilómetros de distancia, generando riesgo sanitario real. Por otro lado, usar `Nominatim` o `tile.openstreetmap.org` públicos para geocodificar o servir mapas infringiría sus políticas de uso.

## 3. Requisitos
- Nunca publicar coordenadas dudosas, inválidas o pertenecientes a clústeres no verificados como ubicaciones confiables.
- Prohibir el uso de centroides distritales como coordenadas de establecimientos.
- Preservar separación estricta entre coordenadas crudas (`raw_*`) y validadas (`validated_*`), con trazabilidad de procedencia y fecha.
- Validar contra límites administrativos oficiales verificados (`UBIGEO` + polígonos IGN `ODC-By` cuando se autorice su inspección).
- Respetar las políticas de OpenStreetMap (`ODbL`, *Tile Usage Policy*, *Nominatim Usage Policy*) y el presupuesto US\$0.

## 4. Alternativas evaluadas
1. **Alternativa A — Taxonomía de `7` estados de confianza + validación determinista por etapas (bounding box + detección de clústeres + cruce punto-en-polígono con IGN `DISTRITOS_LIMITES.zip` previa inspección) + revisión manual prioritaria de `193` IPRESS públicas con `QGIS` offline.**
2. **Alternativa B — Geocodificación automatizada masiva con `Nominatim` público o `Photon` autohospedado sobre los `6,967` faltantes.**
3. **Alternativa C — Publicación sin mapa (solo listado UBIGEO) descartando totalmente la capa espacial.**

## 5. Evidencia
- `INV-03` ([geospatial-research.md](../research/geospatial-research.md)): métricas reproducibles sobre `36,388` registros RENIPRESS, políticas OSM/Nominatim, ficha PNDA de `limites-departamentales` del IGN (`ODC-By`, `2023-08-01`) y taxonomía de `7` estados y `17` metadatos.
- Inspección local del `2026-12-04`: confirmado que `DISTRITOS_LIMITES.zip` no existe localmente; su inspección técnica de 9 puntos queda documentada como compuerta obligatoria previa a F4 ([f2-design-report.md](../architecture/f2-design-report.md), Sección 4.2).

## 6. Licencias
- **RENIPRESS (`SRC-01`):** `ODC-By 1.0` (atribución obligatoria a SUSALUD/PNDA).
- **Límites IGN (`limites-departamentales`):** `ODC-By 1.0` (atribución obligatoria a IGN/PNDA; contenido interno pendiente de inspección autorizada).
- **Fuentes excluidas por falta de licencia:** `GEOMINSA`/`GeoRIS` y `GEOIDEP`/`GeoPerú` permanecen excluidas (`NO IMPLEMENTAR por ahora`).
- **`QGIS` (QA offline):** `GPL-2.0` como herramienta de escritorio independiente (sin impacto sobre el código `Apache-2.0` de SANVIA).
- **Cartografía base (`DEC-08` → [ADR-10](./ADR-10-cartography-and-map-rendering.md), `Propuesto`):** `PMTiles` (`BSD-3-Clause`) con datos OSM (`ODbL 1.0` con atribución), evitando `tile.openstreetmap.org` y sin introducir derivaciones `ODbL` sobre RENIPRESS al no mezclar geocodificación OSM en el MVP.

## 7. Seguridad
- Privacidad ciudadana: el mapa basado en `PMTiles` estático propio (propuesto en [ADR-10](./ADR-10-cartography-and-map-rendering.md) / `DEC-08`) evita enviar la IP y consultas geográficas del ciudadano a servidores de teselas de terceros.
- Integridad: toda corrección manual de coordenadas exige un registro `Review` autenticado con fuente de corroboración y genera `AuditEvent`, sin sobrescribir `raw_norte_lat`/`raw_este_lon`.

## 8. Coste operativo
- **Licencias:** US\$0.
- **Esfuerzo humano:** Focalizado y manejable (`193` IPRESS públicas activas sin coordenadas frente a `6,673` privadas), sin coste de APIs comerciales de mapas ni servidores de geocodificación permanentes.

## 9. Ventajas (Alternativa A recomendada)
- Elimina el riesgo de mostrar pines erróneos (`>500 km`, `(0,0)`, clústeres de `126` establecimientos) sin ocultar los establecimientos en la búsqueda por listado/UBIGEO.
- Funciona en dos etapas sin bloquear F3: validación UBIGEO + bounding box + clústeres de inmediato, y activación de `ST_Contains` distrital en cuanto se inspeccione y apruebe `DISTRITOS_LIMITES.zip`.
- Cero infracciones de políticas de `Nominatim` u `OSM` y cero costes de APIs pagas.

## 10. Desventajas
- Inicialmente el `25.71%` de las IPRESS activas (y los clústeres multi-UBIGEO) no aparecerán como pines en el mapa, requiriendo comunicación clara en la UX.
- Hasta completar la inspección autorizada de `DISTRITOS_LIMITES.zip`, las coordenadas plausibles permanecerán en estado `DECLARADA_EN_PERU` y no podrán ascender automáticamente a `COINCIDENTE_CON_DISTRITO`.

## 11. Consecuencias
- El modelo `GeographicLocation` implementará los `7` estados de confianza y el flag derivado `is_mappable` ([data-model.md](../architecture/data-model.md)), y `/api/v1/establishments/locations` filtrará estrictamente `is_mappable = true` devolviendo además el conteo `unmapped_matching_count` ([ux-ui-and-api-contracts.md](../architecture/ux-ui-and-api-contracts.md)).
- Se establece como compuerta previa a F4 la descarga autorizada y verificación de los 9 criterios sobre `DISTRITOS_LIMITES.zip` del IGN (CRS, campos UBIGEO, `ST_IsValid`, cobertura sobre los `1,891` UBIGEOs `2026`).
- Queda vinculada a [ADR-10](./ADR-10-cartography-and-map-rendering.md) (`DEC-08`, `Propuesto`: selección entre `MapLibre GL JS` y `Leaflet + protomaps-leaflet` sobre `PMTiles` Perú).

## 12. Recomendación
Se recomienda aprobar la **Alternativa A** (taxonomía de `7` estados de confianza, reglas deterministas anti-clústeres y anti-inversión, prohibición de centroides, compuerta de inspección autorizada de `DISTRITOS_LIMITES.zip` del IGN y revisión manual prioritaria de IPRESS públicas) y rechazar la geocodificación masiva automática en el MVP.

## 13. Estado
**`Aprobado`** (`2026-12-06`, por decisión expresa del propietario; sin descarga de límites IGN ni implementación todavía).

## 14. Decisión adoptada por el propietario (`2026-12-06`)
El propietario aprobó expresamente la **Alternativa A** (`7` estados de confianza, reglas anti-inversión `NORTE=Lat`/`ESTE=Lon`, bloqueo de clústeres multi-UBIGEO y anomalías `>500 km`, prohibición de centroides y de `Nominatim` masivo, y revisión prioritaria con `QGIS` offline) cerrando `DEC-07`. **Compuerta diferida:** el propietario decidió expresamente **diferir la descarga e inspección de `DISTRITOS_LIMITES.zip` del IGN**; las tareas dependientes de polígonos IGN en F4 permanecen bloqueadas/diferidas hasta autorización independiente, manteniendo el respaldo determinista `UBIGEO` + *bounding box* (`DECLARADA_EN_PERU`).
