# F6 — Investigación Normativa, Vigencia y Matriz de Evidencia (Piloto de Mordedura de Animal y Rabia)

- **Fase:** `F6` — Orientación ciudadana *(etapa exclusiva de investigación, diseño y validación previa; **no implementada ni aprobada para publicación**)*.
- **Fecha de consulta de fuentes:** `2026-12-15`
- **Política de fuente:** `METADATA_AND_LINK` (`Art. 9.b D.L. N.° 822`; no se redistribuyen PDFs ni HTML oficiales en Git; no se ejecutan descargas masivas ni OCR).

---

## 1. Inventario y verificación normativa (Entregables 1 y 2)

| Norma / Documento | Tipo y número | Institución emisora | Aprobación / Publicación | URL oficial de referencia | SHA-256 archivo | Modificaciones conocidas | Estado de vigencia comprobado (`2026-12-15`) |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **NTS N.° 131-MINSA/2017/DGIESP** — *Norma Técnica de Salud para la Vigilancia, Prevención y Control de la Rabia Humana en el Perú* | Resolución Ministerial `RM N.° 024-2017/MINSA` | MINSA (DGIESP) | `2017-01-17` | `https://www.gob.pe/institucion/minsa/normas-legales` *(ficha oficial RM 024-2017/MINSA)* y repositorio CDC Perú (`dge.gob.pe`) | `NO DESCARGADO` *(política `METADATA_AND_LINK`)* | Modificada en numerales `6.2.1` y `6.2.4` por `RM N.° 1176-2023-MINSA` | **`PENDIENTE DE VERIFICACIÓN`** *(no se halló norma derogatoria expresa en búsqueda pública 2024–2026, pero falta cotejo jurídico del texto consolidado íntegro en SPIJ/El Peruano)* |
| **Modificatoria de la NTS N.° 131-MINSA/2017/DGIESP** (numerales `6.2.1` y `6.2.4`) | Resolución Ministerial `RM N.° 1176-2023-MINSA` | MINSA | `2023-12-30` | `https://www.gob.pe/institucion/minsa/normas-legales` y `https://busquedas.elperuano.pe/` | `NO DESCARGADO` | Actualiza pautas de vacunas antirrábicas de cultivo celular y esquemas postexposición | **`PENDIENTE DE VERIFICACIÓN`** *(requiere verificación literal de anexos y confirmación de ausencia de modificatorias posteriores en 2024–2026)* |
| **Orientación ciudadana MINSA — "Tríada preventiva de la rabia"** | Campaña y notas informativas oficiales | MINSA / DIRIS / DIRESA / GERESA | Comunicaciones continuas (`2023–2026`) | `https://www.gob.pe/minsa` *(sección campañas/noticias rabia)* | N/A | N/A | **Informativa oficial** *(no sustituye norma técnica ni acto médico; requiere validación sanitaria antes de redacción final en SANVIA)* |
| **Vigilancia epidemiológica y boletines de rabia** | Boletines y alertas epidemiológicas | CDC Perú (`DGE`) | Periódica | `https://www.dge.gob.pe/` | N/A | Referencia epidemiológica operativa | **Complementaria** *(útil para contexto territorial, no para reglas clínicas)* |
| **Marco de protección de datos personales en salud** | `Ley N.° 29733` y Reglamento `D.S. N.° 016-2024-JUS` | Congreso / MINJUSDH | `D.S. 016-2024-JUS`: publ. `2024-11-30`, vigente desde `2025-03-30` | `https://www.gob.pe/minjus` | N/A | Reemplaza al anterior reglamento `D.S. N.° 003-2013-JUS` | **Vigente** *(verificado como marco obligatorio para minimización de datos sensibles de salud)* |

### Cadena normativa y relaciones previstas en F5 (`NormativeRelationship`)

```mermaid
flowchart LR
    RM2023["RM N.° 1176-2023-MINSA<br/>(2023-12-30)"] -->|"MODIFICA (numerales 6.2.1 y 6.2.4)"| NTS2017["RM N.° 024-2017/MINSA<br/>NTS N.° 131-MINSA/2017/DGIESP"]
    MINSA_WEB["Orientación ciudadana MINSA<br/>(Tríada preventiva, gob.pe)"] -.->|"COMPLEMENTA (divulgación)"| NTS2017
    CDC["Alertas y boletines CDC Perú"] -.->|"COMPLEMENTA (vigilancia)"| NTS2017
```

### Vacíos e incertidumbres detectados (no ocultados)

1. **Verificación jurídica consolidada pendiente:** sin acceso directo al texto consolidado en SPIJ ni verificación de los anexos íntegros de `RM N.° 1176-2023-MINSA`, **no debe afirmarse** que cada numeral de la `NTS N.° 131-MINSA/2017/DGIESP` permanece inalterado.
2. **Disponibilidad operativa regional (DIRIS/DIRESA/GERESA):** los establecimientos que efectivamente cuentan con vacuna antirrábica humana o inmunoglobulina varían por red asistencial y stock en tiempo real; RENIPRESS (`SRC-01`) **no** informa disponibilidad de biológicos.
3. **Límite de autoridad institucional:** los textos de EsSalud o notas de prensa regionales son referencias complementarias y no sustituyen la rectoría normativa del MINSA.

---

## 1B. Matriz de concordancia normativa (Objetivo 1 — `9` columnas)

| Norma | Fuente | Publicación | Modificación | Texto original (numeral/alcance) | Texto aplicable (cotejo literal) | Vigencia (evidencia y consulta) | Incertidumbre | Revisión |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`RM N.° 024-2017/MINSA`** — Aprueba `NTS N.° 131-MINSA/2017/DGIESP` | MINSA (`gob.pe/institucion/minsa/normas-legales`, CDC Perú `dge.gob.pe`) | `2017-01-17` (Diario Oficial El Peruano / portal MINSA) | Modificada por `RM N.° 1176-2023-MINSA` (numerales `6.2.1` y `6.2.4`) | Norma técnica integral sobre vigilancia, prevención y control de rabia humana (incl. medidas inmediatas, evaluación de exposición, observación animal y profilaxis) | **`NO COTEJADO LITERALMENTE`** *(falta descarga verificada del PDF oficial original)* | **`PENDIENTE DE VERIFICACIÓN`** (`2026-12-15`; sin derogatoria detectada en búsqueda pública, pero sin verificación en SPIJ) | Posibles modificatorias o anexos operativos `2024–2026` no indexados en búsqueda abierta | `PENDIENTE` — Revisor normativo (Expediente 3) |
| **`RM N.° 1176-2023-MINSA`** — Modifica `NTS N.° 131-MINSA/2017/DGIESP` | MINSA (`gob.pe/institucion/minsa/normas-legales`, `busquedas.elperuano.pe`) | `2023-12-30` (Diario Oficial El Peruano) | Modifica numerales `6.2.1` y `6.2.4` de la `NTS N.° 131-MINSA/2017/DGIESP` | Numerales `6.2.1` y `6.2.4` originales (vacunas antirrábicas humanas y esquemas postexposición 2017) | **`NO COTEJADO LITERALMENTE`** *(referencias secundarias señalan actualización de vía intradérmica y esquemas postexposición, pero el texto oficial literal no se obtuvo)* | **`PENDIENTE DE VERIFICACIÓN`** (`2026-12-15`) | Redacción literal exacta de los numerales `6.2.1` y `6.2.4` y posibles anexos técnicos | `PENDIENTE` — Revisor normativo y médico (Expedientes 1 y 3) |
| **Tríada preventiva de la rabia** (comunicación ciudadana) | MINSA (`https://www.gob.pe/minsa`) | Comunicaciones oficiales continuas (`2023–2026`) | N/A | 1) Lavar herida con abundante agua y jabón (>= 10 min); 2) Identificar al animal; 3) Acudir al establecimiento de salud | Referencia divulgativa oficial verificada en portal `gob.pe` (`2026-12-15`); no equivale a texto legal vinculante | **Informativa oficial** (`2026-12-15`) | Exactitud de tiempos y lenguaje bajo escenarios especiales (`EXC-01`–`EXC-09`) | `PENDIENTE` — Revisores médico, zoonosis y accesibilidad (Expedientes 1, 2 y 5) |
| **`Ley N.° 29733` + `D.S. N.° 016-2024-JUS`** | Congreso / MINJUSDH (`https://www.gob.pe/minjus`) | `D.S. 016-2024-JUS`: publ. `2024-11-30`, vigente desde `2025-03-30` | Deroga y reemplaza al reglamento anterior `D.S. N.° 003-2013-JUS` | Marco de datos personales y datos sensibles de salud | Verificado marco general: datos de salud = datos sensibles, consentimiento expreso, posible ODP prioritario, reporte ANPD en `48 h` | **Vigente** (`2026-12-15`, verificación referencial; cotejo jurídico pendiente) | Alcance exacto sobre registros efímeros en navegador y logs de proxy/CDN | `PENDIENTE` — Revisor legal/privacidad (Expediente 4) |

---

## 1C. Informe de fuentes no accesibles y limitaciones (`2026-12-15`)

Comprobación HTTP directa realizada con `User-Agent: SANVIA-Bot/0.1` el `2026-12-15`:

| Fuente primaria inspeccionada | Resultado técnico observado | Limitación documentada | Acción de gobernanza |
| :--- | :--- | :--- | :--- |
| **SPIJ (`https://spij.minjus.gob.pe/`)** | `HTTP 200`, cascarón SPA JavaScript (`<title>/</title>`) sin texto normativo estático accesible por cliente HTTP | Requiere sesión interactiva / consulta jurídica humana para validar texto consolidado vigente | Mantener vigencia consolidada en `PENDIENTE DE VERIFICACIÓN` hasta cotejo humano en SPIJ |
| **El Peruano (`https://busquedas.elperuano.pe/`)** | `HTTP 200` → redirige a `?ci=full&fecha=20261215` (aplicación SPA) | Sin descarga directa automatizada de ediciones históricas desde cliente HTTP simple | Cotejar manualmente la publicación de `2017-01-17` y `2023-12-30` |
| **Gob.pe MINSA (`https://www.gob.pe/institucion/minsa/normas-legales`)** | Listado dinámico JS; una URL numérica sugerida por búsqueda web (`.../5053641-...`) redirigió a una resolución municipal no relacionada (`muniasia`) y fue **descartada** | Sin descarga de PDF oficial verificado ni cálculo de `SHA-256` en este bloque | Prohibido citar URLs sin verificación HTTP directa; el revisor normativo deberá adjuntar los PDFs oficiales canónicos y sus hashes `SHA-256` fuera de Git |

---

## 2. Matriz de evidencia y trazabilidad (Entregable 3)

Separa rigurosamente: **(a) fuente**, **(b) resumen informativo**, **(c) interpretación técnica**, **(d) recomendación ciudadana propuesta**, **(e) validación profesional** y **(f) aprobación para publicación**.

| Tema | Fuente y numeral | Evidencia / Resumen informativo | Interpretación técnica (SANVIA) | Mensaje ciudadano propuesto *(borrador no aprobado)* | Revisión profesional | Aprobación publicación |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| **Lavado inicial de la herida** | MINSA (`gob.pe`, Tríada preventiva) y `NTS 131` (medidas inmediatas) | Lavar de inmediato con abundante agua y jabón durante al menos 10 minutos para reducir carga viral y bacteriana. | Acción física inicial de seguridad inmediata; debe mostrarse **antes** de cualquier pregunta informativa. | *"Lava la herida de inmediato con abundante agua y jabón durante al menos 10 minutos."* | `PENDIENTE` | `NO APROBADO` |
| **Identificación del animal** | MINSA (`gob.pe`, Tríada preventiva) y `NTS 131` | Ubicar e identificar al animal agresor (dueño, domicilio, especie, comportamiento) sin ponerse en riesgo, para que el personal sanitario evalúe observación por 10 días u otra conducta. | Pregunta puramente informativa para ayudar al ciudadano a comunicar datos al establecimiento; nunca decide tratamiento. | *"Si es seguro hacerlo, anota si el animal tiene dueño, dónde vive y sus características para informarlo al personal de salud."* | `PENDIENTE` | `NO APROBADO` |
| **Atención inmediata en establecimiento** | MINSA (`gob.pe`, Tríada preventiva) y `NTS 131` | Acudir sin demora al establecimiento de salud más cercano para evaluación por personal sanitario. | Enlaza al directorio `F4` (`/api/v1/establishments`) advirtiendo que SANVIA **no garantiza stock** de vacunas ni inmunoglobulinas. | *"Acude cuanto antes a un establecimiento de salud para que el personal sanitario evalúe tu caso."* | `PENDIENTE` | `NO APROBADO` |
| **Evaluación del riesgo y profilaxis** | `NTS 131` + `RM 1176-2023-MINSA` (numerales `6.2.1` y `6.2.4`) | El personal sanitario clasifica la exposición y decide si corresponde vacuna antirrábica (incl. esquemas actualizados) o inmunoglobulina. | **Límite clínico estricto:** SANVIA **prohíbe** calcular categorías de exposición, dosis, vías o calendarios. | *"El personal de salud evaluará la herida y la situación del animal para decidir si necesitas vacuna, suero u otro cuidado."* | `PENDIENTE` | `NO APROBADO` |
| **Observación del animal y seguimiento** | `NTS 131` (vigilancia y control) | La observación del animal (cuando corresponde) y el seguimiento del esquema son indicados y supervisados por el establecimiento de salud. | SANVIA no reemplaza controles ni indica suspender, modificar o completar esquemas. | *"Sigue estrictamente las indicaciones y fechas de control que te entregue el personal de salud."* | `PENDIENTE` | `NO APROBADO` |
| **Línea de orientación oficial** | MINSA — Línea 113 Salud | Canal oficial gratuito del MINSA para orientación en salud 24/7. | Derivación permanente visible en todas las etapas del flujo. | *"Para orientación oficial gratuita comunícate con la Línea 113 Salud."* | `PENDIENTE` | `NO APROBADO` |
