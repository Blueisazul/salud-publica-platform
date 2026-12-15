# Auditoría y Resolución Controlada de Dependencias Frontend (PR #9, #10 y #12)

- **Tipo:** Mantenimiento transversal de seguridad y dependencias (`frontend/`, sin crear identificador ficticio de roadmap)
- **Fecha:** `2026-12-15`
- **Base `origin/main`:** `884a09fd288b9ca0f56cef6860e55a9c1bdc1f2e`
- **Estado del bloque:** **`COMPLETADA Y VERIFICADA`** *(solución consolidada validada en worktree aislado y sometida a PR hacia `main`; sin fusiones automáticas ni cierre de PRs existentes)*
- **Compuerta de publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` (intacta; `0` cambios en `backend/`, `F4` cartografía PR #16 intacta, `F6` intacta)

---

## 1. Estado real verificado de las PR de Dependabot y PR #16

| PR | Rama / Commit | Estado GitHub | Cambios reales | Diagnóstico |
| :--- | :--- | :---: | :--- | :--- |
| **PR #9** | `dependabot/npm_and_yarn/frontend/happy-dom-21.0.4` (`75a1c72`) | `OPEN` | `happy-dom` `^16.8.1 → ^21.0.4` (`+81/-17` en lockfile) | Necesaria y segura; corrige vulnerabilidades críticas en `happy-dom`. |
| **PR #10** | `dependabot/npm_and_yarn/frontend/multi-34d1d9f6c3` (`8eb930b`) | `OPEN` | `vitest` `^3.0.5 → ^5.1.2` (`+96/-325` en lockfile; elimina `tinypool@1.1.1` y sube `@vitest/mocker` a `5.1.2`) | **Idéntica bit a bit a PR #12** (`git diff 8eb930b 0be359a` vacío; mismo tree `cbcbc789`). |
| **PR #12** | `dependabot/npm_and_yarn/frontend/multi-ca49f9bc68` (`0be359a`) | `OPEN` | `vitest` `^3.0.5 → ^5.1.2` (`+96/-325` en lockfile; elimina `tinypool@1.1.1` y sube `@vitest/mocker` a `5.1.2`) | **Duplicado exacto de PR #10** (mismo diff y mismo tree `cbcbc789`). |
| **PR #16** *(solo referencia)* | `feat/f4-pmtiles-cartography` (`f4efbe6`) | `OPEN` (`MERGEABLE`) | Pipeline PMTiles F4 + validación WebGL | Intacta y fuera de alcance. |

---

## 2. Matriz comparativa y decisión técnica

| Paquete | Actual (`main`) | Propuesta consolidada | Tipo | Vulnerabilidades verificadas resueltas | Cambios incompatibles relevantes | Licencias (`ADR-01`) | Riesgo de regresión | Decisión |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| **`happy-dom`** | `^16.8.1` (`16.8.1`) | **`^21.0.4`** (`21.0.4`) | Mayor (`devOnly`) | **Críticas / Altas:** `CVE-2025-61927` (`GHSA-37j7-fg3j-429f`), `CVE-2025-62410`, `CVE-2026-33943` (`GHSA-6q6h-j7hj-3r64`), `CVE-2026-118660` (`GHSA-c8p4-j97h-3vg8`), `CVE-2026-34226` (`GHSA-w4gp-fjgq-3q4g`), `GHSA-5fpq-26gf-qwcr`. | Desactiva por defecto evaluación JS en `<script>`, carga externa de CSS e iframes (`v20+`/`v21+`); requiere Node `>=20`. SANVIA no depende de ninguna de esas funciones en sus pruebas. | `MIT` (y 6 transitivas `MIT`, `dev: true`) — compatible `Apache-2.0`. | Bajo (verificado en pruebas + `axe-core`). | **ADOPTAR** (consolidado) |
| **`vitest`** (`+ @vitest/mocker`, `- tinypool`) | `^3.0.5` (`3.2.7`) | **`^5.1.2`** (`5.1.2`) | Mayor (`devOnly`) | **Críticas (`tinypool`):** `GHSA-5gmw-xhrv-c9v3`, `GHSA-85c8-ppgw-ccpr` (eliminado `tinypool@1.1.1`). **Moderadas (`@vitest/mocker`):** `GHSA-82fw-gwwq-j7x9` (`CVE-2026-84373`), `GHSA-xp26-3454-mjgp` (`CVE-2026-112950`), `GHSA-qxg6-89mg-rqv8`. | Requiere Node `^22.12.0 \|\| ^24.0.0 \|\| >=26.0.0` (CI usa Node 22) y peer `vite >= 6.4.0`; `clearMocks: true` por defecto; elimina `tinypool` y `vite-node`. | `MIT` (añade `obug@3.0.0` `MIT`, elimina `22` paquetes). | Bajo (verificado en pruebas). | **ADOPTAR** (consolidado; reemplaza PR #10 y #12) |
| **`vite`** *(ajuste de piso peer)* | `^6.1.0` (`6.4.6`) | **`^6.4.6`** (`6.4.6`) | Parche de rango (`devOnly`) | N/A (mantiene exactamente `vite@6.4.6` ya bloqueado). | Ninguno; evita salto a Vite 7/8 y alinea `package.json` con el peerDependency `^6.4.0` exigido por `vitest@5.1.2`. | `MIT` | Nulo | **ADOPTAR** (higiene de peerDependency) |

### Respuestas explícitas sobre PR #10 vs PR #12
1. **¿Pueden coexistir?** No: generan exactamente el mismo árbol Git (`cbcbc7896596b411ce2eacb1e68f5a6abe3569ee`).
2. **¿Una vuelve redundante a la otra?** Sí, son **100% redundantes entre sí**: cualquiera de las dos actualiza `vitest` y `@vitest/mocker` a `5.1.2` y elimina `tinypool`.
3. **¿Qué quedaría desactualizado si solo se adopta una?** Entre PR #10 y PR #12 nada; respecto al resto de alertas, `happy-dom` quedaría vulnerable en `16.8.1` y `vite` en `package.json` seguiría declarando `^6.1.0` por debajo del piso `^6.4.0` de `vitest@5.1.2`.
4. **¿Existe una combinación más coherente?** Sí: una **única PR consolidada** con `happy-dom@^21.0.4`, `vitest@^5.1.2` y `vite@^6.4.6` sobre `origin/main` (`884a09f`), evitando el conflicto de lockfile entre PR #9 y PR #10/#12 y eliminando las `3` vulnerabilidades críticas de una sola vez.
5. **¿Conviene quedarse en Vitest 3?** No: Vitest `3.x` no recibe backports para los avisos de `@vitest/mocker` ni elimina `tinypool@1.x`, y Vitest `5.1.2` resultó totalmente compatible con Node 22 CI, `vite@6.4.6`, Vue Test Utils, `happy-dom@21.0.4` y `axe-core`.

---

## 3. Resultados de la validación experimental (worktree aislado)

| Escenario | Paquetes (`npm ci`) | Lint | Typecheck | Vitest + `axe-core` | Build | `npm audit --omit=dev` | `npm audit` total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Línea base `origin/main` (`884a09f`)** | `278` | `0` err | `0` err | `5/5` archivos, `19/19` `PASS` (`1.74s`, Vitest `3.2.7`) | OK (`2.92s`) | `0` vulns | `3 critical, 8 moderate (11)` |
| **2. PR #9 (`75a1c72`, pre-F5)** | `283` | `0` err | `0` err | `4/4` archivos, `16/16` `PASS` (`1.74s`, Vitest `3.2.7`) | OK (`2.92s`) | `0` vulns | `2 critical, 8 moderate (10)` |
| **3. PR #10 / #12 (`8eb930b`, pre-F5)** | `257` | `0` err | `0` err | `4/4` archivos, `16/16` `PASS` (`1.33s`, Vitest `5.1.2`) | OK (`3.09s`) | `0` vulns | `1 critical, 7 moderate (8)` |
| **4. Consolidada (`happy-dom@^21.0.4` + `vitest@^5.1.2` + `vite@^6.4.6` sobre `main`)** | **`262`** | **`0` err** | **`0` err** | **`5/5` archivos, `19/19` `PASS` (`1.20s`, Vitest `5.1.2`)** | **OK (`2.86s`)** | **`0` vulns** | **`0 critical, 0 high, 7 moderate (7)`** |

- **Integridad de cadena de suministro:** 100% de paquetes añadidos/actualizados provienen de `https://registry.npmjs.org/`, tienen hashes SRI `sha512-...` y `hasInstallScript: false`.

---

## 4. Riesgos residuales y acciones humanas recomendadas

- **Riesgos residuales (fuera del alcance de PR #9/#10/#12):** permanecen `7` avisos **moderados** exclusivamente en `devDependencies` (`minimatch` y `glob` transitivos bajo `vue-tsc@2.2.12` / `@vue/language-core` y `@vue/test-utils` / `js-beautify`). Resolverlos requeriría saltar `vue-tsc` a `3.x` (cambio mayor separado), por lo que se documentan como mantenimiento futuro sin impacto en el bundle de producción (`0` vulnerabilidades en producción).
- **Requisito mínimo de Node.js para desarrolladores locales:** `vitest@5.1.2` requiere `Node >= 22.12.0` (ya satisfecho por CI `node-version: "22"`).
- **Acciones que requieren decisión del propietario:**
  1. Revisar y fusionar la PR consolidada de endurecimiento de dependencias frontend.
  2. Tras su fusión, cerrar PR #9, PR #10 y PR #12 como reemplazadas (o dejar que Dependabot las cierre automáticamente).
