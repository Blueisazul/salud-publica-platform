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
