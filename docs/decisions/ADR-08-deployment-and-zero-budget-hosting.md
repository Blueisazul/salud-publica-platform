# ADR-08 — Arquitectura de despliegue y alojamiento con presupuesto US\$0 (`DEC-04`)

- **Identificador:** `ADR-08` *(siguiente identificador libre tras `ADR-01`–`ADR-07`)*
- **Decisión asociada:** `DEC-04` ([docs/decisions/decision-register.md](./decision-register.md))
- **Fase:** F2 — Arquitectura y diseño funcional (segunda ola)
- **Fecha de redacción:** `2026-12-05`
- **Fecha de aprobación:** `2026-12-06`
- **Estado:** **`Aprobado`** *(por decisión expresa del propietario el `2026-12-06` bajo **Paquete 1 / `Topología A`** estrictamente US\$0 sin tarjeta; sin cuentas creadas ni servicios desplegados todavía).*

---

## 1. Problema y contexto
SANVIA cuenta con un presupuesto inicial de **US\$0** y desarrollo local en **Windows**, pero su arquitectura propuesta combina backend (`Django + DRF` en `ADR-02`), base de datos espacial (`PostgreSQL + PostGIS` en `ADR-03`), frontend independiente (`Nuxt 4 + Vue 3 + TS + Tailwind CSS v4` o fallback estático `Vue 3 + Vite` en `ADR-07`), archivo cartográfico estático `peru.pmtiles` con soporte **HTTP `Range`** (`ADR-10`) y tareas periódicas de adquisición (`ADR-09`).

La investigación directa de planes vigentes (`2026-12-05`) demuestra que **software libre (US\$0 en licencias) no equivale a alojamiento productivo ilimitado sin tarjeta**: varios planes gratuitos tienen expiración destructiva (`Render Free Postgres`: 30 días), pausas manuales (`Supabase`: 7 días), límites de archivo (`Cloudflare Pages`: 25 MiB máx., insuficiente para un `peru.pmtiles` completo) o exigen tarjeta de pago (`Cloudflare R2`, `Oracle Cloud Always Free`, `Koyeb`).

## 2. Alternativas
1. **Alternativa A — Servicios separados estrictamente sin tarjeta (`Cat. 3`, arranque US\$0 puro):** `Cloudflare Pages + Workers` (frontend estático `Vue 3 + Vite` o `Nuxt` ligero + proxy mismo dominio) + `Render Free Web Service` (`Django + DRF` + `/admin/*`) + `Neon Free` (`PostgreSQL + PostGIS`, `1 GB`, `100 CU-h/mes`, despertar automático) + `GitHub Actions` (`cron` mensual de ingesta).
2. **Alternativa B — VPS Linux único todo-en-uno (`Oracle Cloud Always Free` [`Cat. 4`, exige tarjeta + verificación telefónica] o micro-VPS Linux ~US\$4–6/mes):** `Nginx/Caddy` (proxy mismo dominio + TLS + HTTP `Range` para `peru.pmtiles`) + `Django + DRF` + `Nuxt 4 Nitro` + `PostgreSQL + PostGIS` + `Cron`.
3. **Alternativa C — PaaS sin proxy de mismo dominio (dominios separados, p. ej. `sanvia.org` + `api.sanvia.org`):** simplifica enrutamiento inicial pero añade CORS en producción, latencia de doble TLS y fricción de cookies/CSRF en `/admin/*`.
4. **Opciones descartadas:** `Render Free PostgreSQL` (`Cat. 5`: borra BD a los 30 días), `PythonAnywhere Free` (`Cat. 1/2`: lista blanca saliente bloquea portales peruanos, sin `PostGIS`) y `Koyeb Free` (`Cat. 4`: BD limitada a `5 h/mes` + retención temporal de tarjeta US\$29).

## 3. Criterios de evaluación
Límites reales (CPU, RAM, disco, transferencia), suspensión y arranque en frío, persistencia y soporte `PostGIS`, backups/exportación, TLS/mismo dominio, soporte HTTP `Range` para `PMTiles`, compatibilidad con Windows en local, requisito de tarjeta o cobros automáticos y coste previsible de escalamiento.

## 4. Evidencia verificable (`2026-12-05`)
Matriz completa con clasificación en 5 categorías de coste y enlaces a documentación oficial de proveedores en [docs/architecture/deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md):
- `Neon Free`: `1 GB`/proyecto, `100 CU-h/mes`, `PostGIS` soportado, auto-despertar en ms, sin cargos por exceso (`Cat. 3`).
- `Render Free Web`: `512 MB` RAM, `750 h/mes`, duerme tras `15 min` con arranque en frío ~`50–60 s`, sin tarjeta (`Cat. 3`).
- `Cloudflare Pages/Workers Free`: ancho de banda ilimitado, **máx. `25 MiB`/archivo**, Workers `100k req/día` (`10 ms` CPU), sin tarjeta (`Cat. 3`).
- `Cloudflare R2`: `10 GB` + `HTTP Range` gratis, **exige tarjeta y cobra excedentes (`Cat. 4`)**.
- `Oracle Cloud Always Free`: ARM `2–4` OCPUs / `12–24 GB` RAM / `200 GB` disco, **exige tarjeta válida + teléfono (`Cat. 4`)** y riesgo de reclamación de instancias ociosas.

## 5. Comparación
Ver tabla comparativa y contraste mismo dominio vs. dominios separados en [deployment-and-hosting-evaluation.md](../architecture/deployment-and-hosting-evaluation.md) (Secciones 1 y 2). En síntesis:
- **Alternativa A** cumple estrictamente US\$0 sin tarjeta, pero sufre arranque en frío de `~60 s` en backend y choca con el límite de `25 MiB` para `peru.pmtiles` completo (obligando a usar `PMTiles` compacto `<25 MiB` o enlace externo de mapa en el piloto inicial, y favoreciendo frontend estático `Vue 3 + Vite` sobre `Nuxt SSR` si el límite de `10 ms` CPU de Workers queda corto).
- **Alternativa B** resuelve todos los límites técnicos (cero arranques en frío, `Nuxt 4 SSR`, `PostGIS`, `peru.pmtiles` completo con `HTTP Range` y proxy en mismo dominio), pero **no es US\$0 sin tarjeta**: requiere tarjeta/identidad (`Oracle Always Free`, `Cat. 4`) o micro-presupuesto (~US\$4–6/mes).

## 6. Riesgos y limitaciones
- **Cambio unilateral de planes gratuitos:** Proveedores PaaS reducen cuotas con frecuencia; toda la aplicación debe permanecer portable (`venv` / `Dockerfile` estándar + `pg_dump` exportable).
- **Arranque en frío en salud pública:** Una espera de `50–60 s` en `Render Free` resulta aceptable para pruebas/piloto cerrado, pero **inadecuada para consulta ciudadana masiva**.
- **Restricción de `25 MiB` para `PMTiles`:** Impide subir un extracto detallado completo de Perú a `Cloudflare Pages` sin almacenamiento de objetos (`R2`, `Cat. 4`) o VPS propio.
- **Desarrollo en Windows:** Se mantiene desarrollo local nativo en `venv` + `SQLite`/`PostgreSQL` local (sin exigir `Docker Desktop`), y contenedores estándar `Docker Engine`/`Podman` solo en Linux de despliegue.

## 7. Recomendación
- **Recomendación principal para fase de pruebas y lanzamiento piloto estrictamente sin tarjeta (`Cat. 3`):** **Alternativa A** (`Cloudflare Pages/Workers` con enrutamiento bajo mismo dominio + `Render Free Web Service` para `Django + DRF` + `Neon Free` con `PostGIS` + `GitHub Actions` para batch mensual), **acoplada al fallback estático `Vue 3 + Vite` (o `Nuxt` prerenderizado) y a un extracto `PMTiles` compacto `<25 MiB`** hasta confirmar presupuesto/tarjeta.
- **Alternativa de contingencia recomendada para producción ciudadana estable (si el propietario acepta registrar tarjeta sin coste en `Cat. 4` o un micro-presupuesto de US\$4–6/mes):** **Alternativa B** (VPS Linux único con `Nginx/Caddy + Django + PostGIS + Nuxt 4 Nitro + peru.pmtiles + Cron`), que habilita la arquitectura completa sin arranques en frío ni límites de `25 MiB`.

## 8. Consecuencias técnicas
- Todo el código en F3+ deberá mantenerse desacoplado de servicios propietarios del proveedor (variables de entorno estándar, `pg_dump` portable, cero funciones propietarias de `Supabase` o `Cloudflare` en la lógica de negocio).
- Si se elige Alternativa A, se recomienda coordinar con `ADR-07` (`DEC-02`) evaluar la salida estática de `Nuxt`/`Vue+Vite` para no agotar los `10 ms` de CPU de Cloudflare Workers.
- Si en algún escenario se operara con dominios separados (Alternativa C), deberán aplicarse `CORS_ALLOWED_ORIGINS` estrictas y `CSRF_TRUSTED_ORIGINS` únicamente para `/admin/*`.

## 9. Consecuencias operativas y económicas
- Coste de licencias: **US\$0** en ambas alternativas.
- Coste de infraestructura: **US\$0 sin tarjeta** en Alternativa A (con límites de *cold start* y `25 MiB`); **US\$0 con tarjeta/identidad** (`Oracle Always Free`, `Cat. 4`) o **~US\$4–6/mes** (micro-VPS Linux) / **US\$7+/mes** (`Render Starter`) al superar los límites del piloto.

## 10. Decisión adoptada por el propietario (`2026-12-06` — Paquete 1 / `Topología A`)
El propietario aprobó expresamente la **Alternativa A (`Topología A` — Paquete 1 estrictamente US\$0 sin tarjeta)**: **`Cloudflare Pages/Workers`** (frontend estático `Vue 3 + TS + Vite + Tailwind CSS v4` y enrutamiento bajo mismo dominio) + **`Render Free Web Service`** (`Django + DRF` + `/admin/*`) + **`Neon Free`** (`PostgreSQL + PostGIS`) + **`GitHub Actions`** (batch programado), aceptando explícitamente sus restricciones documentadas (*cold starts* ~`50–60 s` en `Render Free`, límite `25 MiB`/archivo en `Cloudflare Pages` para `PMTiles` compacto, `10 ms` CPU en Workers y `1 GB`/`100 CU-h` en `Neon Free`). **`Topología B`** (`Oracle Always Free` / micro-VPS) se conserva como ruta de contingencia/migración futura no aprobada todavía. Esta decisión cierra `DEC-04` **sin autorizar aún la creación de cuentas externas ni el despliegue operativo**.

## 11. Criterios que obligarían a revisar la decisión
Arranques en frío `>15 s` afectando usuarios reales; consumo `>80%` de `Neon Free` (`1 GB` o `100 CU-h/mes`); necesidad de alojar `peru.pmtiles` `>25 MiB`; cambios de términos en `Render`, `Neon` o `Cloudflare`; o habilitación de tráfico sostenido con `Nuxt SSR`.
