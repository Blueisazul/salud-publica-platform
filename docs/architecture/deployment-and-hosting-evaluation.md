# Evaluación Comparativa de Alojamiento y Despliegue US\$0 — SANVIA (`DEC-04`)

- **Estado:** **`Aprobado (Topología A / Paquete 1)`** *(aprobado por el propietario el `2026-12-06` en [ADR-08](../decisions/ADR-08-deployment-and-zero-budget-hosting.md) aceptando sus cuotas, límites y posibles cold starts; sin cuentas creadas ni despliegues ejecutados todavía).*
- **Fecha de verificación de planes y límites:** `2026-12-05`.
- **Principio de honestidad financiera:** Ningún servicio que exija tarjeta de pago o pueda generar cargos por excedentes se clasifica como "US\$0 sin condiciones". Toda opción se clasifica estrictamente en una de las 5 categorías obligatorias:
  1. **`Cat. 1 — Gratis para desarrollo`** (entorno local Windows).
  2. **`Cat. 2 — Gratis para pruebas`** (staging/QA no apto para producción continua).
  3. **`Cat. 3 — Gratis para producción limitada`** (sin tarjeta obligatoria ni cobros automáticos, con límites estrictos).
  4. **`Cat. 4 — Requiere tarjeta o puede generar cargos`** (aunque disponga de cuota gratuita).
  5. **`Cat. 5 — Periodo gratuito temporal`** (expira o borra datos).

---

## 1. Matriz verificada de proveedores y modalidades (`2026-12-05`)

| Proveedor / Servicio | Cat. | CPU / RAM / Almacenamiento / Transferencia | Suspensión y reactivación | Persistencia, BD y `PostGIS` | Backups, TLS/Proxy y restricciones clave | Tarjeta / Coste al superar límite |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **Entorno local Windows (`venv` + `SQLite` / `PostgreSQL` local)** | **Cat. 1** | Recursos del equipo del desarrollador | N/A | Total en local (`PostGIS` vía instalador Windows o Linux) | Ideal para desarrollo y pruebas unitarias sin Docker Desktop obligatorio | Sin tarjeta; US\$0 |
| **Neon Free (`PostgreSQL` serverless)** | **Cat. 3** | `1 GB` almacenamiento/proyecto (`20 GB` cuenta); `100 CU-hours/mes` (~`400 h` a `0.25 CU` / ~`1 GB` RAM); `5 GB` egress/mes | Escala a cero tras **5 min**; **despierta automáticamente** en cientos de ms | **`PostgreSQL` + `PostGIS` soportado** (`CREATE EXTENSION postgis;`) | `6 h` de restauración instantánea; sin cobros por exceso (fallan escrituras sobre `1 GB`); backup lógico `pg_dump` externo | **No obligatoria**; pago por uso (~US\$0.106/CU-h + US\$0.35/GB-mes) |
| **Supabase Free** | **Cat. 2 / 3** | `500 MB` BD, `500 MB` RAM (CPU compartida), `1 GB` storage, `5 GB` egress/mes | Pausa tras **7 días** de inactividad; exige **reactivación manual** | **`PostgreSQL` + `PostGIS` soportado** | Sin backups automáticos en Free; solo `2` proyectos activos; modo solo lectura al superar `500 MB` | No obligatoria; Pro desde **US\$25/mes** |
| **Render Free Web Service** | **Cat. 3** | `512 MB` RAM, ~`0.1` CPU, `750 h/mes` | Duerme tras **15 min**; **arranque en frío ~50–60 s** | Disco efímero (sin persistencia local); sin cron jobs gratuitos | HTTPS/TLS automático + dominio propio; SMTP saliente bloqueado; útil para `Django + DRF` | **No obligatoria**; Starter always-on **US\$7/mes** |
| **Render Free PostgreSQL** | **Cat. 5** | `256 MB` RAM, `1 GB` disco, `100` conexiones | **EXPIRA a los 30 días** (+14 días gracia y **borrado permanente**) | Sin backups ni PITR | **Descartado para producción o datos persistentes** | US\$6+/mes tras 30 días |
| **Cloudflare Pages + Workers Free** | **Cat. 3** | Ancho de banda ilimitado, `500` builds/mes, máx. `20,000` archivos, **máx. `25 MiB` por archivo**; Workers `100k req/día` (`10 ms` CPU/req) | Sin suspensión (*always-on* en edge) | Solo frontend estático o SSR ligero compatible con Workers; **no aloja `peru.pmtiles` si supera `25 MiB`** | TLS automático, dominio propio y **proxy/enrutamiento bajo mismo dominio** vía Workers | **No obligatoria** en Pages/Workers Free; Paid desde **US\$5/mes** |
| **Cloudflare R2** | **Cat. 4** | Cuota gratuita mensual: `10 GB` almacenamiento, `1 M` Class A, `10 M` Class B, **egress gratuito** | Sin suspensión | **Soporte nativo HTTP `Range` (`206 Partial Content`)** — óptimo para `peru.pmtiles` | Requiere dominio/bucket público configurado; **cobra excedentes automáticamente** | **Exige tarjeta obligatoria** (preautorización) |
| **Oracle Cloud (OCI) Always Free** | **Cat. 4** | Hasta `2–4` OCPUs ARM / `12–24 GB` RAM (según disponibilidad regional), `200 GB` disco, `10 TB/mes` | Sin suspensión por HTTP, pero riesgo documentado de **reclamación de instancias ociosas** en cuentas Free | VPS Linux completo: `Nginx/Caddy + Django + PostGIS + Nuxt + PMTiles + Cron` | Control total de mismo dominio, backups y `HTTP Range`; disponibilidad ARM en regiones puede agotarse | **Exige tarjeta válida + verificación telefónica** |
| **Koyeb Free** | **Cat. 4** | `1` servicio (`512 MB` RAM, `0.1` vCPU, `2 GB` SSD) + BD limitada a `5 h` compute/mes | Escala a cero tras `1 h` (despierta `1–5 s`) | BD gratuita inviable (`5 h/mes`) | Regiones limitadas (UE/EE. UU.) | **Exige tarjeta** (retención temporal ~US\$29) |
| **PythonAnywhere Beginner Free** | **Cat. 1 / 2** | `100` CPU-seg/día, `512 MB` disco | Sin tareas persistentes | **Allowlist saliente restrictiva** (bloquea portales peruanos) | Sin SSH ni `PostGIS` en Free; **descartado para SANVIA** | Sin tarjeta; pago desde US\$5/mes |
| **GitHub Actions (repo público)** | **Cat. 3** | Minutos gratuitos en repositorios públicos | N/A (ejecución batch programada) | Apto para `cron` mensual de verificación DCAT XML / ingesta hacia BD externa | Sin servidor persistente; secretos protegidos por GitHub Secrets | Sin tarjeta en repos públicos |

---

## 2. Comparación de topologías conceptuales

### Topología A — Servicios separados estrictamente sin tarjeta (`Cat. 3`, arranque US\$0 puro)
- **Componentes:** `Cloudflare Pages` (Frontend **estático `Vue 3 + Vite`** o `Nuxt` pre-renderizado/Workers) + `Cloudflare Workers` (proxy ligero bajo mismo dominio hacia `/api/v1/*`) + `Render Free Web Service` (`Django + DRF` + `/admin/*`) + `Neon Free` (`PostgreSQL + PostGIS`) + `GitHub Actions` (`cron` mensual de verificación/ingesta).
- **Realidad del archivo `PMTiles` (`peru.pmtiles`):** Como Cloudflare Pages limita archivos individuales a **`25 MiB`** y un extracto vectorial completo de Perú suele pesar `80–250 MiB`, en modo estrictamente sin tarjeta el mapa inicial debe: (a) usar un extracto `PMTiles` compacto (`zoom 0–10` `<25 MiB`) o enlace a mapa externo advertido hasta habilitar `Cloudflare R2` (`Cat. 4`) o VPS Linux (`Cat. 4`/pago mínimo).
- **Límite operativo clave:** Arranque en frío de `~50–60 s` en `Render Free` tras 15 min de inactividad y límite de `100 CU-hours/mes` en `Neon Free`. **Apta para validación/piloto público limitado sin tarjeta, no para tráfico alto ni urgencias continuas.**

### Topología B — VPS Linux único todo-en-uno (`Oracle Always Free` [`Cat. 4`] o micro-VPS ~US\$4–6/mes)
- **Componentes:** `Nginx`/`Caddy` (proxy inverso bajo **mismo dominio**, TLS automático, caché HTTP y **HTTP `Range` nativo para `peru.pmtiles`**) + `Django + DRF` (`WSGI/ASGI`) + `Nuxt 4 Nitro` (SSR híbrido) + `PostgreSQL + PostGIS` + `Cron` local + `pg_dump` cifrado.
- **Ventajas:** Cero arranques en frío de 60 s, soporte total para `Nuxt 4 SSR` + `PostGIS` + `peru.pmtiles` de cualquier tamaño, cero CORS y arquitectura idéntica al diagrama de [ARCHITECTURE.md](../../ARCHITECTURE.md).
- **Condición:** Exige tarjeta y verificación de identidad en `Oracle Always Free` (`Cat. 4`) o aprobar un micro-presupuesto futuro (~US\$4–6/mes).

### Topología C — Mismo dominio vía proxy vs. dominios separados
| Aspecto | Mismo dominio vía proxy inverso *(recomendado)* | Dominios separados (`sanvia.org` + `api.sanvia.org`) |
| :--- | :--- | :--- |
| **CORS** | **Innecesario en producción** (mismo origen para `/api/v1/*`) | Obligatorio configurar `CORS_ALLOWED_ORIGINS` estricta + *preflights* `OPTIONS` |
| **Cookies y CSRF (`/admin/*`)** | `SameSite=Lax/Strict` nativo sin fricción entre subdominios | Requiere gestionar dominio de cookie y `CSRF_TRUSTED_ORIGINS` con cuidado |
| **Caché HTTP y latencia** | Una única negociación TLS y caché compartida en el proxy | Doble conexión TLS/DNS en móviles lentos |
| **Complejidad** | Mínima en VPS (`Nginx`/`Caddy`) o moderada vía Worker proxy en Cloudflare | Más simple inicialmente en PaaS separados, pero peor ergonomía de seguridad/latencia |

---

## 3. Criterios que obligan a migrar de plan gratuito
El propietario deberá aprobar migración desde el nivel gratuito (`Cat. 3`) hacia `Topología B` (micro-VPS Linux o plan de pago) si se produce cualquiera de estas condiciones:
1. Arranques en frío de `Render Free` (`>15 s`) degradan la consulta ciudadana real.
2. El consumo de `Neon Free` supera `80%` de `1 GB` de almacenamiento o `80 CU-hours/mes`.
3. Se requiere alojar `peru.pmtiles` completo (`>25 MiB`) con `HTTP Range` sin depender de tarjeta en `R2`.
4. Se activa `Nuxt 4 SSR` continuo con tráfico estable que supera los límites de CPU (`10 ms/req`) de Cloudflare Workers Free.
