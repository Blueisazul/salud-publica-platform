# Especificación de Accesibilidad WCAG 2.2 AA — SANVIA (Fase F2 — Aprobado)

- **Estado:** **`Aprobado`** *(criterios normativos verificables aprobados el `2026-12-06` bajo [ADR-07](../decisions/ADR-07-frontend-architecture.md); todavía no ejecutados ni auditados sobre interfaz funcional hasta F6/F9).*
- **Estándar objetivo:** **W3C WCAG 2.2 Nivel AA** (con énfasis en navegación por teclado, contraste real, formularios seguros, alternativa no espacial para mapas y usabilidad en móviles económicos).

---

## 1. Requisitos verificables por dimensión

### 1.1 Teclado y foco (`2.1.1`, `2.1.2`, `2.4.3`, `2.4.7`, `2.4.11`)
- **Operación 100% sin ratón:** Toda búsqueda, filtro territorial, tab `Lista`/`Mapa`, paginación, acordeón, menú móvil, modal y enlace externo debe poder operarse usando `Tab`, `Shift+Tab`, `Enter`, `Espacio`, `Escape` y teclas de flecha donde corresponda.
- **Orden lógico:** El orden de tabulación sigue el orden visual de lectura (enlace *"Saltar al contenido principal"* como primer elemento enfocable).
- **Foco visible y no oculto (`WCAG 2.2 2.4.11`):** Anillo `2px solid #0E6B82` (derivado oscuro accesible del color principal aprobado `#4DC6E2`) con `offset: 2px` (`6.10:1` sobre `#FFFFFF`); ningún encabezado fijo ni banner puede tapar el elemento enfocado. Los botones con fondo `#4DC6E2` usan texto oscuro `#121212` (`9.36:1`, PASS AAA).
- **Cero trampas de teclado:** Modales y menús móviles implementan *focus trap* únicamente mientras están abiertos y se cierran siempre con `Escape`, devolviendo el foco al elemento disparador.
- **Activación semántica:** Usar `<button>` para acciones, `<a href>` para navegación y `<select>`/`<input>` nativos siempre que sea posible (prohibido `<div onClick>`).

### 1.2 Contraste y percepción no dependiente del color (`1.4.1`, `1.4.3`, `1.4.11`)
- **Texto normal (`<18pt` / `<24px`):** Ratio mínimo **`4.5:1`** (paleta SANVIA verificada entre `5.91:1` y `18.73:1` en [design-tokens.md](./design-tokens.md)).
- **Texto grande (`>=18pt` o `>=14pt` negrita):** Mínimo **`3.0:1`**.
- **Bordes de controles UI, iconos de estado y foco:** Mínimo **`3.0:1`** (paleta SANVIA verificada entre `4.10:1` y `7.56:1`).
- **Nunca solo color:** Todo estado de confianza geográfica (`VERIFICADA`, `DECLARADA`, `SIN_COORDENADAS`), vigencia normativa (`VIGENTE`, `MODIFICADA`, `DEROGADA`, `NO_VERIFICADA`) y error de formulario combina **texto explícito + icono + color**.

### 1.3 Formularios y mensajes de error (`3.3.1`, `3.3.2`, `3.3.3`)
- Etiquetas `<label>` visibles permanentemente (prohibido usar `placeholder` como única etiqueta).
- Errores vinculados programáticamente mediante `aria-invalid="true"` y `aria-describedby` hacia el mensaje concreto en lenguaje llano.
- Conservación íntegra de los filtros y texto escritos por el usuario ante cualquier error de validación o caída de API.
- Regiones `aria-live="polite"` para anunciar el recuento de resultados tras filtrar (*"Se encontraron 42 establecimientos"*) y `role="alert"` para errores bloqueantes.

### 1.4 Mapas y alternativa no espacial (`1.1.1`, `2.1.1`)
- **Principio de paridad:** Ninguna información sanitaria o territorial crítica puede existir **únicamente** dentro del lienzo del mapa.
- Todo establecimiento y su dirección, `UBIGEO`, categoría y estado de confianza deben ser consultables en la **vista de lista accesible** sin interactuar con el mapa.
- El contenedor del mapa incluye `role="region"` con `aria-label` descriptivo, aviso visible del número de resultados no mapeables (`unmapped_matching_count`), controles de zoom accesibles por teclado y un enlace previo para saltar el mapa hacia la lista de resultados.

### 1.5 Movimiento, objetivos táctiles, zoom y *reflow* (`1.4.4`, `1.4.10`, `2.3.3`, `2.5.8`)
- **Movimiento reducido:** Bajo `@media (prefers-reduced-motion: reduce)` se eliminan animaciones de transición, *scroll* animado y pulsaciones de *skeleton*.
- **Objetivos táctiles (`WCAG 2.2 2.5.8`):** Objetivo mínimo práctico **`44x44px`** (superando holgadamente el mínimo AA de `24x24px`), con separación mínima de `8px` (`space-2`) entre botones adyacentes.
- **Zoom y *reflow*:** Usable al `200%` de tamaño de texto y hasta `400%` en `1280px` (equivalente a `320px` de ancho CSS) **sin scroll horizontal bidimensional** ni solapamiento de texto (salvo el visor del mapa y tablas complejas contenidas con scroll propio accesible).

---

## 2. Matriz de pruebas de aceptación (Aprobado / Fallido)

*(Criterios verificables a ejecutar durante F6 y F9; actualmente no ejecutados sobre UI por no existir frontend implementado.)*

| ID | Prueba de aceptación | Método de verificación | Criterio de **APROBADO** | Criterio de **FALLIDO** |
| :---: | :--- | :--- | :--- | :--- |
| `ACC-01` | Recorrido completo solo con teclado (Inicio → Directorio → Ficha y Biblioteca → Ficha) | Prueba manual sin ratón (`Tab`/`Enter`/`Escape`) | 100% de acciones alcanzables, orden lógico, foco siempre visible, `0` trampas | Algún filtro, modal o ficha inaccesible o foco invisible |
| `ACC-02` | Contraste de todos los tokens en estados default/hover/focus/error | Fórmula WCAG + `axe-core` / DevTools | 100% texto normal `>=4.5:1`, texto grande y controles UI `>=3.0:1` | Cualquier par por debajo del umbral AA |
| `ACC-03` | Comprensión sin color (simulación acromatopsia / escala de grises) | Filtro escala de grises + revisión visual | Confianza geográfica, vigencia y errores comprensibles solo por texto + icono | Algún estado se distingue solo por tono de color |
| `ACC-04` | Consulta de Directorio sin usar el mapa | Desactivar mapa / navegar solo en vista Lista | Todos los establecimientos (mapeables y no mapeables) y direcciones accesibles | Información disponible solo haciendo clic en un pin |
| `ACC-05` | Formularios, errores y anuncios `aria-live` | Lector de pantalla (NVDA en Windows) + envío inválido / API 500 | Errores leídos junto al campo, valores preservados, resultados anunciados | Error silencioso, etiqueta faltante o pérdida de texto |
| `ACC-06` | *Reflow* `320px` y zoom `200%` | Viewport `320x568` + zoom navegador `200%` | Sin scroll horizontal en página, texto legible, sin texto cortado | Texto solapado, botones cortados o scroll horizontal global |
| `ACC-07` | Objetivos táctiles en móvil | Inspección DOM en viewport móvil (`360px`) | Controles principales `>=44x44px` y todos los interactivos `>=24x24px` | Botones/paginación/chips táctiles `<24px` o solapados |
| `ACC-08` | Preferencia de movimiento reducido | Emulación `prefers-reduced-motion: reduce` | Transiciones <= `0.01ms`, sin animaciones continuas ni parpadeos | Animaciones activas ignorando la preferencia |
| `ACC-09` | Auditoría automatizada base | `axe-core` + Lighthouse Accessibility | `0` violaciones críticas/serias WCAG 2.2 AA en todas las rutas MVP | Cualquier violación crítica o seria sin corregir |
