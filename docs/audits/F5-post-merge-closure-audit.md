# Auditoría de Cierre Post-Merge — SANVIA `F5` (Biblioteca Documental y Gestión Normativa)

- **Fase / Bloque:** `F5` — Biblioteca documental y gestión normativa
- **Estado final verificado:** **`COMPLETADA Y VERIFICADA` (`2026-12-15`)**
- **Pull Request fusionada:** [PR `#13`](https://github.com/Blueisazul/salud-publica-platform/pull/13) (`feat/f5-normative-library` → `main`, fusionada el `2026-12-15T13:42:11Z`)
- **Commit de merge en `origin/main`:** `3a21ca92de044989c128dd51cbe6d744ee79e8ba` (head de PR: `13668f9c4ac0ae7c5512793218e730df32df840b`, `24` archivos, `+2979/-13`)

---

## 1. Matriz de evidencia por etapa (sin mezclar estados)

| Dimensión | Estado | Evidencia verificada |
| :--- | :--- | :--- |
| **Fusión confirmada** | `VERIFICADA` | `PR #13` `MERGED` en `origin/main` (`3a21ca92de044989c128dd51cbe6d744ee79e8ba`). *(El informe previo `F5-PR-13` corresponde al estado anterior al merge.)* |
| **CI de PR (`pull_request`)** | `VERIFICADA` | Backend run [`49451370234`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49451370234) (`pass`) y Frontend run [`49451370273`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49451370273) (`pass`) sobre `13668f9`. |
| **CI post-merge (`push` en `main`) — Backend** | `VERIFICADA` | Run [`49553860839`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860839) sobre `3a21ca9`: `manage.py check` (`0 issues`), `makemigrations --check --dry-run` (`No changes detected`), `83 passed, 2 skipped, 10 deselected` y **`10/10` `@pytest.mark.postgis` `PASSED`** incluida `test_postgis_f5_documents_fts_unaccent_trgm_and_superseded_guards`. |
| **CI post-merge (`push` en `main`) — Frontend** | `VERIFICADA` | Run [`49553860745`](https://github.com/Blueisazul/salud-publica-platform/actions/runs/49553860745) sobre `3a21ca9`: `npm ci`, `eslint .` (`0` errores), `vue-tsc --noEmit` (`0` errores), **`5` archivos / `19/19` pruebas Vitest + `axe-core` aprobadas** y `vite build` (`2.61 s`). |
| **Gobernanza y seguridad** | `VERIFICADA` | `4` entidades documentales reutilizadas (`17` totales, `0` migraciones, `0` dependencias nuevas); Admin solo lectura (`StrictlyReadOnlyGovernanceAdmin`); idempotencia no destructiva; historial `versions`; relaciones normativas con evidencia; `AuditEvent` append-only; API REST v1 de solo lectura con lista blanca, RFC 7807, `X-Robots-Tag: noindex` en `SUSTITUIDO` y `404` en `NO_PUBLICADO`/`RETIRADO`/`ARCHIVADO`. |
| **Publicación ciudadana** | **`NO PUBLICADO`** | `SANVIA_PUBLIC_CATALOG_ENABLED = False` verificado en `backend/config/settings/base.py:170` (`503` con `0` queries). Sin despliegue ni publicación pública. |

## 2. Riesgos y pendientes vigentes

1. **Throttling sobre `LocMemCache`:** el límite `60/min` (`documents_public` y `establishments_public`) contabiliza por proceso; para despliegues productivos multi-worker se requerirá caché compartida o rate limiting en el proxy/edge (F8/F9).
2. **Ramas y alertas fuera de alcance de F5:** la rama local independiente `feat/ux-ui-design-system-refresh` (`bfa5ca7`) y las alertas Dependabot de dependencias de desarrollo npm de `frontend/` permanecen separadas para evaluación independiente.
3. **Compuerta hacia F6:** antes de implementar `F6` (orientación ciudadana / piloto de mordedura de animal), se requiere una fase previa de investigación, diseño, verificación de vigencia normativa (`NTS N.° 131-MINSA/2017/DGIESP` + `RM N.° 1176-2023-MINSA`), revisión sanitaria profesional y validación legal de descargos.
