# ADR-01 — Licencia del software SANVIA (`DEC-11`)

- **Identificador:** `ADR-01`
- **Decisión asociada:** `DEC-11` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional (primer ADR de F2)
- **Fecha de redacción (propuesta):** `2026-12-04`
- **Fecha de aprobación:** `2026-12-04`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario)*
- **Decisión adoptada:** **Apache License 2.0 (`Apache-2.0`)**, formalizada con el texto oficial íntegro en [LICENSE](../../LICENSE)
- **Ámbito exclusivo:** Código fuente del software SANVIA *(no cubre licencias de datos oficiales, documentos normativos ni términos de servicios externos)*.

---

## 1. Contexto

SANVIA es una plataforma cívica independiente de orientación y acceso informativo a servicios públicos de salud del Perú, desarrollada bajo estrategia *OSS-first* y presupuesto inicial de **US\$0 en licencias**.

Al cierre formal de **F1** (`2026-12-04`, veredicto histórico preservado `VIABLE CON CONDICIONES`), el repositorio público [Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform) fue respaldado en `origin/main` (commit `280b2764604ba9ea796a68f9b292beef9bcff152`) únicamente con documentación e investigación (entonces con `license: null` en GitHub, sin archivo `LICENSE`, sin código fuente ejecutable, sin dependencias instaladas y sin stack tecnológico aprobado).

El propietario confirmó previamente:
1. Diferir la resolución de **`DEC-11`** al **primer ADR de F2** (`ADR-01`), conservando la trazabilidad histórica de F1 (donde la licencia permaneció abierta durante toda la investigación).
2. Acotar el alcance inicial de F2 a **directorio de establecimientos** (`INCLUIR`) y **biblioteca normativa con metadatos y enlaces oficiales** (`INCLUIR`), posponiendo la orientación sobre mordeduras/rabia y el OCR masivo (`POSPONER`) y excluyendo integraciones sin licencia verificada (`NO IMPLEMENTAR por ahora`).

Tras la redacción de la propuesta de `ADR-01` el `2026-12-04`, el propietario aprobó expresamente **`Apache License 2.0 (Apache-2.0)`** el **`2026-12-04`**.

---

## 2. Problema

En un repositorio público de GitHub sin archivo `LICENSE` (`license: null`), el régimen jurídico por defecto es **"todos los derechos reservados"**: terceros no tienen autorización clara para reutilizar, auditar, modificar o contribuir al código fuente.

Antes de escribir código fuente o aprobar dependencias OSS en los siguientes ADRs de F2 (`DEC-01` a `DEC-14`), SANVIA necesita definir una licencia de software que:
1. Sea compatible con un presupuesto inicial de **US\$0** y una estrategia *OSS-first*.
2. Ofrezca claridad jurídica en materia de atribución, patentes, marcas y contribuciones externas.
3. No introduzca incompatibilidades con los candidatos OSS evaluados en F1 ni riesgos *copyleft* inadvertidos.
4. Mantenga una **separación estricta** entre la licencia del código propio de SANVIA y las licencias independientes de datos, documentos oficiales y servicios externos.

---

## 3. Alternativas evaluadas

Se comparan las tres licencias OSI evaluadas como candidatas para `DEC-11`: **`Apache-2.0`**, **`MIT`** y **`AGPL-3.0`**.

| Criterio de evaluación | **Apache License 2.0 (`Apache-2.0`)** | **MIT License (`MIT`)** | **GNU Affero GPL v3 (`AGPL-3.0`)** |
| :--- | :--- | :--- | :--- |
| **Naturaleza** | Permisiva moderna y explícita | Permisiva minimalista | *Copyleft* fuerte (con cláusula de red) |
| **Derechos y obligaciones** | Permite usar, copiar, modificar, distribuir y sublicenciar libremente (incluso comercialmente), exigiendo preservar copyright, licencia, archivo `NOTICE` (si existe) y avisos de modificación en archivos alterados. | Permite usar, copiar, modificar, fusionar, publicar, distribuir, sublicenciar y vender copias, exigiendo únicamente conservar el aviso de copyright y el texto de la licencia. | Permite usar, estudiar, modificar y distribuir, pero **obliga a licenciar toda obra derivada completa bajo `AGPL-3.0`** y poner a disposición el código fuente correspondiente. |
| **Patentes** | **Concesión expresa** de licencia de patentes por cada contribuyente + **cláusula defensiva de terminación** si un usuario litiga por patentes contra la obra (Sec. 3). | **Sin cláusula expresa** de concesión ni terminación defensiva de patentes. | **Concesión expresa** de licencia de patentes y cláusula defensiva de terminación (Sec. 11). |
| **Atribución y avisos de modificación** | Exige conservar copyright, texto de licencia, `NOTICE` y **declarar cambios destacados en archivos modificados**; además **excluye expresamente el uso de marcas registradas** o nombres del proyecto (Sec. 6). | Exige conservar aviso de copyright y permiso; **no exige marcar modificaciones** ni regula el uso de marcas/nombres del proyecto. | Exige conservar avisos de copyright, marcar modificaciones con fecha y ofrecer el código fuente completo correspondiente. |
| **Copyleft y distribución de derivados** | **Sin *copyleft*:** terceros pueden crear derivados cerrados o propietarios (sin poder apropiarse del nombre/marca SANVIA). | **Sin *copyleft*:** terceros pueden crear derivados cerrados sin requisito de `NOTICE` ni marcado de cambios. | ***Copyleft* fuerte:** impide que terceros cierren derivados redistribuidos; todo derivado debe permanecer bajo `AGPL-3.0`. |
| **Uso en servicios de red (SaaS/web)** | **No obliga** a publicar modificaciones si un tercero opera el software solo como servicio web alojado. | **No obliga** a publicar modificaciones en servicios web alojados. | **Sí obliga (Sec. 13):** cualquier usuario que interactúe remotamente por red con una versión modificada tiene derecho a recibir el código fuente correspondiente completo. |
| **Compatibilidad con dependencias OSS** | Muy alta con candidatos permisivos (`MIT`, `BSD-2/3`, `Apache-2.0`, `PostgreSQL`, `MPL-2.0`, `LGPL-3.0` enlazada dinámicamente) y compatible hacia arriba con `GPLv3`/`AGPLv3`. **Incompatible con código `GPL-2.0-only` enlazado en el mismo proceso** *(no afecta servidores independientes como `PostgreSQL`/`PostGIS` ni herramientas offline como `QGIS`)*. | Máxima compatibilidad con casi cualquier licencia OSS (incluida `GPL-2.0-only` y `GPL-3.0`/`AGPL-3.0`). | Compatible hacia arriba al incorporar dependencias permisivas (`MIT`/`BSD`/`Apache-2.0`), pero **incompatible para ser incorporado dentro de proyectos permisivos o sistemas institucionales con políticas restrictivas frente a `AGPL`**. |
| **Riesgos de `PyMuPDF`/`AGPL` y alternativas** | **Inhibe la inclusión accidental de dependencias `AGPL-3.0` como `PyMuPDF`**, obligando a mantener alternativas permisivas (`pypdf` `BSD-3` + `pdfplumber` `MIT`; `Tesseract` `Apache-2.0`) y a revisar jurídicamente `Ghostscript` (`AGPL-3.0`) si en el futuro se activara `OCRmyPDF`. | Igual que `Apache-2.0`: incorporar `PyMuPDF` (`AGPL-3.0`) en el mismo proceso convertiría la obra combinada en `AGPL-3.0` (o exigiría licencia comercial paga), contradiciendo el presupuesto US\$0. | Eliminaría la fricción de licencia con `PyMuPDF` (ambos `AGPL-3.0`), pero **a costa de imponer `AGPL-3.0` a toda la plataforma SANVIA** y asumir sus barreras de adopción y contribución; además `PyMuPDF` ni siquiera es necesario porque el OCR masivo está **pospuesto** y los PDFs nativos se cubren con `pypdf`/`pdfplumber`. |
| **Presupuesto cero (US\$0)** | **US\$0** (sin costes de licencia ni licenciamiento dual comercial). | **US\$0**. | **US\$0** (aunque puede elevar coste de cumplimiento/revisión legal en despliegues de terceros). |
| **Consecuencias para contribuciones externas** | Baja fricción para individuos, academia, ONG y entidades públicas; las cláusulas expresas de patentes y marcas aportan seguridad jurídica tanto a mantenedores como a contribuyentes. | Mínima fricción textual, pero algunos organismos prefieren `Apache-2.0` por su claridad en patentes y contribuciones (Sec. 5). | Puede **disuadir contribuciones o adopción institucional** en entidades públicas, universidades o empresas con políticas internas que prohíben `AGPL-3.0`. |

---

## 4. Separación entre licencia de código, datos, documentos y servicios

Cualquiera que sea la licencia aprobada finalmente para `DEC-11`, **regirá exclusivamente sobre el código fuente propio de SANVIA**. En ningún caso altera ni reemplaza las licencias de las otras tres capas:

1. **Licencia del código fuente (esta decisión — `DEC-11` / `ADR-01`):** Aplica únicamente al código fuente de SANVIA y a las contribuciones al repositorio. *(Para documentación editorial propia podrá evaluarse aparte una licencia de documentación como `CC BY 4.0` en una fase posterior si el propietario lo desea.)*
2. **Licencia de bases de datos y conjuntos de datos oficiales:** Los datos ingeridos conservan la licencia de su titular:
   - `RENIPRESS` en PNDA (`SRC-01`): **`ODC-By 1.0`** (atribución obligatoria a SUSALUD/PNDA; ver [legal-research.md](../research/legal-research.md)).
   - `IGN` límites en PNDA: **`ODC-By 1.0`** (sujeto a verificación técnica de cobertura `2026`).
   - Mapas base `OpenStreetMap` / `PMTiles`: datos bajo **`ODbL 1.0`** (con atribución y reglas *Share-Alike* para bases derivadas) sobre formato/software permisivo (`BSD-3-Clause`).
3. **Licencia de documentos oficiales y publicaciones:** Regida por el **`D.L. N.° 822`** (Perú): los dispositivos legales oficiales están excluidos de derechos patrimoniales bajo el Art. 9.b respetando integridad y fuente, mientras guías técnicas e informes narrativos pueden estar protegidos. Por ello el alcance inicial de F2 incluye la biblioteca normativa **mediante metadatos propios y enlaces directos a fuentes oficiales**, sin redistribuir PDFs completos ni copias externas sin autorización (criterio ya aplicado al excluir `renipress-dcat-metadata.xml` del respaldo público).
4. **Condiciones de uso de servicios externos:** Independientes de la licencia del código (`robots.txt` de `Gob.pe`, `OSM Tile Usage Policy`, `OSM Nominatim Usage Policy`, `REUNIS © Derechos Reservados 2026`, `GEOMINSA`/`GEOIDEP` sin licencia verificada y límites de `DIGEMID` bajo `Ley N.° 30096`).

---

## 5. Evidencia

### 5.1 Evidencia previa de investigación (F1)
- **[docs/research/legal-research.md](../research/legal-research.md)** (`F1-02` / `INV-04`, `2026-12-02`, Sección 11): comparativa jurídica peruana e internacional de `MIT`, `Apache-2.0` y `AGPL-3.0`, con recomendación técnica preliminar hacia `Apache-2.0`.
- **[docs/research/oss-evaluation.md](../research/oss-evaluation.md)** (`F1-03` / `INV-02`, `2026-12-02`, Secciones 5, 6 y 14): auditoría en 7 capas de `31` candidatos OSS (ninguno aprobado todavía), identificando `PyMuPDF` (`AGPL-3.0`/comercial) y `Ghostscript` (`AGPL-3.0`, dependencia de `OCRmyPDF`) como riesgos *copyleft* evitables con `pypdf` (`BSD-3`), `pdfplumber` (`MIT`) y `Tesseract` (`Apache-2.0`).

### 5.2 Verificación directa actualizada (`2026-12-04`)
Para no depender únicamente de F1, se comprobaron nuevamente por HTTP GET los textos oficiales el **`2026-12-04`**:
- `Apache-2.0` (ASF texto oficial íntegro): `https://www.apache.org/licenses/LICENSE-2.0.txt` — **HTTP `200`** (`11,358` bytes, `202` líneas, SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`), incorporado sin modificaciones en [LICENSE](../../LICENSE).
- `Apache-2.0` (OSI): `https://opensource.org/license/apache-2-0` — **HTTP `200`** (*Apache License, Version 2.0 – Open Source Initiative*).
- `MIT` (OSI): `https://opensource.org/license/mit` — **HTTP `200`** (*The MIT License – Open Source Initiative*).
- `AGPL-3.0` (OSI): `https://opensource.org/license/agpl-3-0` — **HTTP `200`** (*GNU Affero General Public License version 3 – Open Source Initiative*; nota: el espejo directo `gnu.org/licenses/agpl-3.0.txt` agotó tiempo de espera el `2026-12-04`, pero el texto OSI se verificó HTTP `200` y el texto FSF constaba verificado en `F1-02`).
- `PyMuPDF` (`COPYING`): `https://raw.githubusercontent.com/pymupdf/PyMuPDF/main/COPYING` — **HTTP `200`** (confirmado `GNU AFFERO GENERAL PUBLIC LICENSE`).
- `OCRmyPDF` (`LICENSE`): `https://raw.githubusercontent.com/ocrmypdf/OCRmyPDF/main/LICENSE` — **HTTP `200`** (confirmado `Mozilla Public License Version 2.0`).
- `Django` (`LICENSE`): `https://raw.githubusercontent.com/django/django/main/LICENSE` — **HTTP `200`** (confirmado `BSD-3-Clause`).
- `ODC-By 1.0`: `https://opendatacommons.org/licenses/by/1-0/` — **HTTP `200`** (confirmado *Open Data Commons Attribution License v1.0*).

---

## 6. Ventajas y desventajas por alternativa

### Alternativa 1 — `Apache-2.0` *(seleccionada y aprobada)*
- **Ventajas:** Concesión y defensa expresa de patentes; exclusión explícita del uso de marca/nombre SANVIA (clave para preservar la independencia cívica y no estatal del proyecto); obliga a documentar cambios en archivos modificados y preservar `NOTICE` cuando exista; amplia aceptación en sector público, ONG y academia; compatible con el ecosistema de candidatos permisivos de F1 (`Django`/`FastAPI`, `Vue 3`, `MapLibre`/`Leaflet`, `PMTiles`, `pypdf`, `pdfplumber`, `Tesseract`).
- **Desventajas:** Permite a terceros desplegar versiones modificadas cerradas en la nube sin devolver el código; incompatible con código `GPL-2.0-only` enlazado directamente en el mismo proceso (evitable con el stack candidato, ya que `PostgreSQL`/`PostGIS` operan como proceso servidor independiente y `QGIS` solo como herramienta offline).

### Alternativa 2 — `MIT` *(evaluada, no seleccionada)*
- **Ventajas:** Texto brevísimo y de máxima compatibilidad con casi cualquier licencia OSS; cero barrera administrativa para terceros.
- **Desventajas:** No ofrece concesión ni terminación defensiva de patentes; no prohíbe explícitamente el uso del nombre/marca SANVIA; no exige identificar modificaciones realizadas por terceros (riesgo de confusión reputacional en un proyecto de información sanitaria).

### Alternativa 3 — `AGPL-3.0` *(evaluada, no seleccionada)*
- **Ventajas:** Protege firmemente contra la apropiación cerrada en servicios SaaS/web (obliga a compartir mejoras con la comunidad bajo Sec. 13); incluye cláusulas expresas de patentes; compatible con dependencias `AGPL-3.0` si alguna vez se quisieran incorporar.
- **Desventajas:** Genera fricción documentada en la adopción y contribución por parte de instituciones públicas, universidades y colaboradores sujetos a políticas anti-AGPL; añade carga de cumplimiento si terceros integran o despliegan módulos derivados; no aporta beneficio técnico inmediato frente a `PyMuPDF` dado que el OCR masivo está pospuesto y existen alternativas permisivas.

---

## 7. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
| :--- | :---: | :--- |
| Publicar código fuente ejecutable sin licencia formalizada | Mitigado (`2026-12-04`) | `ADR-01` aprobado y archivo [LICENSE](../../LICENSE) creado con el texto íntegro oficial de `Apache-2.0` antes de cualquier desarrollo en F3. |
| Confundir la licencia del código con el derecho a redistribuir datos, XMLs o PDFs estatales | Alto | Mantener en `README.md` y la futura interfaz ciudadana la separación explícita entre licencia del software (`Apache-2.0`), atribución `ODC-By`/`ODbL` de datos y enlaces externos a normativa oficial. |
| Contaminación accidental de licencia por dependencias `AGPL` (ej. `PyMuPDF`, `Ghostscript` enlazado) o `GPL-2.0-only` enlazada en proceso | Medio-Alto | Mantener política estricta de revisión de licencias antes de incorporar cualquier dependencia en F2/F3 y descartar `PyMuPDF` (`F1-03`). |
| Uso indebido del nombre SANVIA en forks que ofrezcan consejos médicos no autorizados | Alto | `Apache-2.0` excluye expresamente derechos de marca (Sec. 6); complementar en F2/F3 con avisos de identidad independiente en `README.md` y documentación pública (evaluando `NOTICE` solo cuando existan atribuciones aplicables). |
| Alcance jurídico no sustituible por revisión técnica | Medio | Este ADR es una decisión técnico-documental y **no sustituye asesoría legal humana** si el propietario decide formalizar una entidad jurídica o registrar la marca SANVIA. |

---

## 8. Decisión adoptada y consecuencias

### 8.1 Decisión
Se adopta **`Apache License 2.0 (Apache-2.0)`** como licencia del código fuente del software **SANVIA**, por **decisión expresa del propietario** comunicada y aprobada el **`2026-12-04`**, ratificando la recomendación técnica propuesta a partir de `F1-02`, `F1-03` y la verificación directa de licencias del `2026-12-04`.

- **Alternativas evaluadas y no seleccionadas:** `MIT` y `AGPL-3.0` (conservadas en este ADR como registro de alternativas comparadas).
- **Formalización inmediata:** Creación del archivo [LICENSE](../../LICENSE) en la raíz del repositorio con el texto oficial íntegro de Apache License, Version 2.0 (sin modificaciones ni titularidad de copyright inventada).
- **Archivo `NOTICE`:** No se crea un archivo `NOTICE` en este bloque porque todavía no existe código fuente ni bibliotecas Apache-2.0 de terceros en el repositorio; se creará únicamente si futuras incorporaciones o atribuciones aplicables lo justifican.

### 8.2 Consecuencias operativas y jurídicas
1. **Atribución y conservación de avisos:** Toda redistribución del software SANVIA o de obras derivadas deberá conservar una copia de [LICENSE](../../LICENSE), los avisos de copyright/patentes/marcas aplicables y los avisos destacados de modificación en los archivos alterados (Sec. 4 de `Apache-2.0`).
2. **Patentes y marca:** Cada contribución al software otorga concesión expresa de patentes con cláusula defensiva de terminación (Sec. 3), y la licencia no concede permiso para usar el nombre o marcas de SANVIA (Sec. 6).
3. **Compatibilidad de dependencias en F2/F3:** Las futuras selecciones tecnológicas (`DEC-01`–`DEC-10`, `DEC-12`–`DEC-14`) deberán evitar dependencias `AGPL-3.0` (`PyMuPDF`) y librerías `GPL-2.0-only` enlazadas directamente en el mismo proceso. Esta aprobación **no aprueba todavía ningún stack tecnológico**.
4. **Separación de capas:** `Apache-2.0` aplica exclusivamente al código fuente de SANVIA; los conjuntos de datos oficiales (`ODC-By`, `ODbL`), los documentos normativos (`D.L. N.° 822`) y los servicios externos conservan sus propios regímenes jurídicos y restricciones.

---

## 9. Registro de estado y trazabilidad

- **Estado de `ADR-01`:** **`Aprobado`** (`2026-12-04`).
- **Estado de `DEC-11`:** **`Aprobada (con ADR)`** en [docs/decisions/decision-register.md](./decision-register.md).
- **Archivo `LICENSE`:** Creado en [LICENSE](../../LICENSE) con el texto íntegro oficial de Apache License 2.0 (`2026-12-04`).
- **Trazabilidad histórica:** Durante toda la fase F1 (`F1-01` a `F1-06`, cerrada el `2026-12-04` tras el respaldo `280b276`) `DEC-11` permaneció abierta; su aprobación y formalización corresponden exclusivamente al bloque `F2-DEC11` de la fase F2.
