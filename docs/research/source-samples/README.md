# Muestras y Metadatos de Fuentes Oficiales (`F1-01`)

Este directorio almacena únicamente **artefactos pequeños, verificados y autorizados** (metadatos oficiales y resúmenes reproducibles) obtenidos durante la investigación [docs/research/source-inventory.md](../source-inventory.md).

> **Política de tamaño y trazabilidad:** Siguiendo las reglas de `F1-01`, **no se almacenan copias completas de bases de datos masivas** (como los archivos CSV completos de ~20 MB de RENIPRESS) en el repositorio Git. Dichos archivos se descargaron temporalmente fuera del repositorio para calcular métricas empíricas exactas y reproducibles.

## Archivos incluidos en el respaldo público

- [renipress-comparison-2026-10-vs-11.json](./renipress-comparison-2026-10-vs-11.json) — Resumen JSON reproducible elaborado por SANVIA con el análisis comparativo ejecutado sobre `RENIPRESS_30-10-2026.csv` (`36,246` registros) y `RENIPRESS_30-11-2026.csv` (`36,388` registros), incluyendo completitud, cambios entre versiones, calidad de coordenadas por sector, consistencia de UBIGEO y discrepancias comprobadas frente al diccionario PDF (atribución del conjunto de datos: SUSALUD / RENIPRESS en PNDA, licencia `ODC-By`).

## Artefacto externo excluido del respaldo público

- **Metadato oficial RDF/DCAT XML de RENIPRESS (PNDA / SUSALUD, `1e0be7ce-922c-4a84-a434-619d7d9987f9`):** disponible directamente en la fuente oficial verificada ([ficha DCAT XML en datosabiertos.gob.pe](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress.xml), consultada el `2026-12-01`). La copia local `renipress-dcat-metadata.xml` se conserva fuera del respaldo público en Git (excluida mediante `.gitignore`) y su redistribución queda pendiente de autorización o verificación expresa, sin asumir que la licencia `ODC-By` del conjunto de datos autorice automáticamente redistribuir copias literales del XML del portal.
