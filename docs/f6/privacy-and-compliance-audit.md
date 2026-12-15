# F6 — Auditoría de Privacidad, Minimización de Datos y Riesgos Residuales

- **Fase / Bloque:** `F6` — Piloto de orientación ante mordedura de animal y rabia
- **Fecha de auditoría:** `2026-12-15`
- **Marco jurídico de referencia:** `Ley N.° 29733` (Ley de Protección de Datos Personales del Perú) y su Reglamento aprobado por **`D.S. N.° 016-2024-JUS`** (publicado `2024-11-30`, vigente desde `2025-03-30`).
- **Advertencia legal:** Esta es una auditoría técnica de diseño; **no constituye opinión jurídica ni declara cumplimiento legal integral** hasta completar el Expediente 4 de [professional-validation-dossiers.md](./professional-validation-dossiers.md).

---

## 1. Matriz de auditoría de privacidad por diseño (Objetivo 3)

| Control de privacidad | Estado en el diseño F6 | Mecanismo técnico exigido | Evidencia / Verificación |
| :--- | :---: | :--- | :--- |
| **Sin cuentas ciudadanas ni registro** | `DISEÑADO` | Acceso 100% anónimo sin login, DNI, correo ni teléfono (`ADR-07` / `security-privacy-model.md`). | Coherente con `F4-05` y `F5` (API solo lectura anónima). |
| **Cero persistencia de respuestas sanitarias en servidor** | `DISEÑADO` | La lista informativa de Etapa C (tipo de animal, zona afectada, fecha aproximada) se mantiene **solo en estado reactivo efímero en memoria del navegador**; se destruye al cerrar/recargar la pestaña y nunca se envía vía `POST`/`PUT` al backend. | Evita crear un banco de datos personales/sensibles de salud. |
| **Cero datos de salud en URLs, query strings y logs HTTP** | `DISEÑADO` | Prohibido codificar respuestas de mordedura/síntomas en parámetros `GET` (ej. `?murcielago=1`), rutas o cabeceras; las únicas consultas al backend son búsquedas territoriales del directorio F4 (`/api/v1/establishments?ubigeo=...`) y metadatos de normas F5 (`/api/v1/documents/{id}`). | Previene fuga accidental en logs de Nginx/Cloudflare/Django o historial del navegador. |
| **Cero telemetría externa, analítica ni píxeles de terceros** | `DISEÑADO` | Prohibido incorporar Google Analytics, Meta Pixel, Hotjar, mapas comerciales o CDN de terceros que reciban IP + contexto de consulta de rabia. | Alineado con `ADR-10` (tiles estáticos propios `PMTiles`) y `ADR-07`. |
| **Cero cookies o identificadores de seguimiento** | `DISEÑADO` | Sin cookies ciudadanas, sin `localStorage` persistente de respuestas sanitarias ni *fingerprinting*. | Evita convertir listas efímeras en historiales de usuario. |
| **Sin geolocalización GPS obligatoria** | `DISEÑADO` | Búsqueda manual por departamento/provincia/distrito (`UBIGEO`) sobre el directorio F4. | Minimiza precisión de ubicación personal. |

---

## 2. Riesgos residuales que requieren validación jurídica externa

1. **Dirección IP + acceso a ruta `/orientacion/mordedura-rabia` en logs de infraestructura (Cloudflare / proxy inverso):** aunque SANVIA no almacene respuestas del usuario, el registro estándar de acceso HTTP en un proveedor edge contiene `IP + URL visitada + timestamp`. Se debe validar jurídicamente con abogado especialista (Expediente 4) la política de retención mínima o anonimización de logs de acceso bajo `D.S. N.° 016-2024-JUS`.
2. **Captura de pantalla o uso en dispositivos compartidos:** si el ciudadano marca elementos en la lista de apoyo de Etapa C en un teléfono compartido, un tercero podría verlos en pantalla. **Mitigación propuesta:** incluir botón visible *"Limpiar pantalla"* y no guardar estado en `localStorage`/`sessionStorage`.
3. **Aplicación del régimen de Oficial de Datos Personales (ODP) y notificación en 48 horas:** el revisor legal (Expediente 4) deberá confirmar si la arquitectura 100% anónima y sin banco de datos sensibles exime a SANVIA de obligaciones propias de titulares de bancos de datos de salud bajo `D.S. N.° 016-2024-JUS`.
4. **Compuerta de publicación:** `SANVIA_PUBLIC_CATALOG_ENABLED = False` permanece desactivada; ningún flujo ciudadano se expone ni recopila datos durante F6.
