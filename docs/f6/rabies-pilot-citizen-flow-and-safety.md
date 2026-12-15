# F6 — Flujo Ciudadano Propuesto, Advertencias y Excepciones (Piloto Mordedura / Rabia)

- **Estado:** **`DISEÑADO — PENDIENTE DE REVISIÓN PROFESIONAL Y APROBACIÓN`** *(no implementado ni publicado)*.
- **Principio rector:** la orientación ciudadana puede simplificarse; la responsabilidad clínica **no** puede automatizarse ni presumirse.

---

## 1. Propuesta de flujo ciudadano — Etapas A a F (Entregable 4)

```mermaid
flowchart TD
    A["Etapa A — Entrada<br/>Aviso no clínico visible + Línea 113<br/>(Sin registro ni datos personales)"]
    B["Etapa B — Seguridad inmediata<br/>Tríada preventiva MINSA visible de inmediato<br/>(Sin cuestionarios previos bloqueantes)"]
    W{"¿Situación de alerta especial?<br/>(Herida grave/mucosas, murciélago,<br/>animal silvestre/muerto/no localizado)"}
    U["Advertencia destacada de atención sin demora<br/>+ Acceso directo a establecimientos F4 y Línea 113"]
    C["Etapa C — Datos útiles para el personal de salud<br/>Lista de verificación informativa (efímera en navegador)<br/>NO calcula riesgo ni tratamiento"]
    D["Etapa D — Acceso a atención sanitaria<br/>Buscador reutilizando API F4 (/api/v1/establishments)<br/>Aviso: SANVIA no garantiza stock de vacunas/suero"]
    E["Etapa E — Qué esperar en la atención<br/>Explicación general de evaluación por personal sanitario"]
    F["Etapa F — Continuidad y trazabilidad<br/>Seguir indicaciones médicas + enlace a normas F5"]

    A --> B
    B --> W
    W -->|"Sí"| U
    U --> D
    W -->|"Consulta general"| C
    C --> D
    D --> E
    E --> F
```

### Detalle funcional y límites por etapa

1. **Etapa A — Entrada:** El ciudadano accede directamente a la guía de mordedura/arañazo sin iniciar sesión ni ingresar datos personales. Se muestra un aviso permanente: *SANVIA brinda orientación informativa general, no diagnostica, no prescribe y no sustituye al personal sanitario ni a la Línea 113 Salud.*
2. **Etapa B — Seguridad inmediata (sin bloqueos):** **Antes de cualquier pregunta**, se muestran de forma prominente las tres acciones oficiales de la tríada preventiva del MINSA (lavar con abundante agua y jabón al menos 10 minutos, identificar al animal solo si es seguro, acudir de inmediato a un establecimiento de salud) y las señales de atención urgente.
3. **Etapa C — Información útil para comunicar al personal sanitario (no diagnóstica):** Lista opcional de apoyo para que el ciudadano recuerde qué informar al médico/enfermero (tipo de animal, si tiene dueño o es localizable, fecha aproximada del incidente, zona del cuerpo afectada, si ya inició atención previa). **Prohibido:** calcular categorías de exposición, asignar puntajes de riesgo, recomendar vacunas/inmunoglobulina o almacenar respuestas en servidor.
4. **Etapa D — Acceso a la atención (reutilización de F4):** Integra el directorio de establecimientos (`GET /api/v1/establishments` y `locations`) manteniendo `SANVIA_PUBLIC_CATALOG_ENABLED = False` hasta autorización expresa. **Aviso obligatorio:** *"La presencia de un establecimiento en RENIPRESS no garantiza disponibilidad actual de vacuna antirrábica, inmunoglobulina, horario de atención ni personal de turno."*
5. **Etapa E — Qué puede ocurrir durante la atención:** Explica en lenguaje llano que el personal sanitario evaluará la herida, el tipo de contacto y la situación del animal para decidir curación, observación del animal, referencia o profilaxis.
6. **Etapa F — Continuidad:** Recuerda seguir las indicaciones y controles del establecimiento, ofrece acceso trazable a la ficha normativa (`F5` `/normativa/:id`) y **prohíbe** calcular calendarios de dosis o sugerir suspender/modificar tratamientos.

---

## 2. Catálogo de advertencias y excepciones (Entregable 5)

Ninguna entrada de este catálogo constituye una regla clínica autónoma; todas son **advertencias informativas de orientación temprana** que requieren revisión profesional y aprobación editorial antes de publicarse.

| Código | Situación / Excepción | Razón sanitaria de la advertencia | Acción de interfaz permitida (sin triaje clínico) | Fuente de referencia | Estado de revisión |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **EXC-01** | **Animal desconocido, callejero o no localizado** | Impide la observación clínica veterinaria del animal agresor. | Destacar necesidad de acudir sin demora para evaluación sanitaria completa. | `NTS 131` / MINSA `gob.pe` | `PENDIENTE` |
| **EXC-02** | **Animal muerto o sacrificado tras el incidente** | No permite observación viva y puede requerir notificación/toma de muestra por autoridad sanitaria. | Advertir **no manipular el cadáver sin protección** e informar de inmediato al establecimiento de salud / autoridad sanitaria local. | `NTS 131` / CDC Perú | `PENDIENTE` |
| **EXC-03** | **Animal silvestre (mono, zorro, roedor silvestre, etc.)** | Riesgo epidemiológico distinto al de animales domésticos observables. | Mostrar aviso prioritario de acudir sin demora al establecimiento de salud. | `NTS 131` / CDC Perú | `PENDIENTE` |
| **EXC-04** | **Contacto o mordedura de murciélago** | Riesgo de rabia silvestre; las lesiones pueden ser mínimas o pasar desapercibidas. | Advertencia destacada de atención inmediata aun si la marca parece pequeña o superficial. | `NTS 131` / MINSA | `PENDIENTE` |
| **EXC-05** | **Lesiones profundas, múltiples o en zonas especiales (cara, cabeza, cuello, manos, genitales)** | Mayor riesgo de gravedad física y proximidad al sistema nervioso central. | Mostrar alerta de **atención urgente sin demoras**, saltando cualquier cuestionario informativo. | `NTS 131` / MINSA | `PENDIENTE` |
| **EXC-06** | **Contacto de saliva del animal con mucosas (ojos, boca, nariz) o heridas abiertas** | Posible exposición sin mordedura clásica. | Aclarar que el lavado inmediato y la evaluación sanitaria también aplican ante lamidas en mucosas o heridas previas. | `NTS 131` / MINSA | `PENDIENTE` |
| **EXC-07** | **Sospecha o confirmación de rabia en el animal o brote local** | Emergencia sanitaria que requiere evaluación inmediata y notificación epidemiológica. | Alerta prioritaria + derivación a establecimiento de salud y Línea 113 Salud. | `NTS 131` / CDC Perú | `PENDIENTE` |
| **EXC-08** | **Dificultad para acceder a atención sanitaria (zona rural / horario nocturno)** | Riesgo de abandono o demora crítica. | Indicar canales oficiales (Línea 113 Salud, red de establecimientos cercanos en directorio F4) sin ofrecer sustitutos caseros. | MINSA / Línea 113 | `PENDIENTE` |
| **EXC-09** | **Persona que ya inició atención o profilaxis** | Riesgo de interrumpir o alterar un esquema prescrito. | Indicar expresamente **no suspender ni modificar el esquema por cuenta propia** y consultar al establecimiento que indicó el tratamiento. | `NTS 131` + `RM 1176-2023-MINSA` | `PENDIENTE` |
