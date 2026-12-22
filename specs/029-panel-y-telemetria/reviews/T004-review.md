# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T004
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `spec.md`, `plan.md`, `tasks.md`, `research.md` (auditoría), diff de `e1ed3e5` a `dd315b0`, `web/`, `tests/panel_*`, documentos y capturas modificados
- Commit revisado: dd315b086fb16ba9d886cf8549edd05da545c360

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | `ad70936`, que sobre `dd315b0` solo cambia `tasks.md`. Árbol limpio antes de escribir el informe |
| Módulos de `tests/` en procesos simultáneos, con datos temporales distintos | 719 pruebas, 1 omitida, sin fallos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, a 320, 360, 390 y 1280 px en es y en | Las 24 combinaciones pasan |
| Sonda propia en Chromium con datos sintéticos: foco por teclado en el diálogo de ampliación | «Importar JSON» recibe el foco sin ningún contorno visible (R1-01) |
| Sonda: foco en los filtros del plan, con captura ampliada | El contorno sale recortado (R1-02) |
| Sonda: foco en un evento o en una tarea y refresco con datos nuevos | El foco pasa a otro evento, o a `body` (R1-03) |
| Sonda: filas «Sin mediciones» de Telemetría, medidas en los cuatro anchos y dos idiomas | La píldora de estado y el texto se solapan a 320 y 360 px en español (R1-04) |
| Sonda: contraste de ficha con documentación fallida, diálogos de tarea, sesión y asistente, en los dos temas | Sin fallos propios de esas superficies |
| Capturas de Resumen, Cola, Configuración, ficha y `docs/panel*.png` | Datos sintéticos, sin rutas personales |
| Auditoría A-01 a A-17 contra código y capturas | Resueltas A-01, A-04 a A-10 y A-12 a A-17. A-02 y A-03 con restos menores (R1-05, R1-06). A-11 incompleta (R1-01, R1-02) |
| LOW pendientes de T002 y T003 (antigüedad larga, línea larga, `target` en el plan) | Corregidos |

Criterios: AC-015, AC-017 y AC-018 se cumplen. AC-016 se cumple en los casos que enumera, con el límite de R1-03 sobre FR-016. AC-019 y AC-020 no se cumplen del todo por R1-01.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `web/style.css:1004`; `web/app.js:1451`; `tests/panel_overview.cjs:551` | SPEC-029-NFR-002, AC-020, FR-019 (A-11) | El control «Importar JSON» es un `input type=file` de 1 px con `opacity: 0` y su etiqueta no tiene estilo de foco. Al llegar con el tabulador no se ve dónde está el foco. El recorrido excluye expresamente `[type=file]`, así que no lo detecta. El defecto es anterior a la tarea, pero la tarea debe cumplir NFR-002. | Dar contorno a `.file:focus-within` (o a `.file:has(input:focus-visible)`) y hacer que la prueba mida ese control. |
| R1-02 | MEDIUM | `web/style.css:848`, `:1698`; `tests/panel_overview.cjs:563` | SPEC-029-NFR-002, FR-019 (A-11) | `.tabs` usa `overflow: auto` y el contorno, con 2 px de separación, queda recortado: en los filtros del plan (con `padding-bottom: 0`, añadido en esta tarea) solo se ven arcos laterales en parte del perímetro. La medición toma el percentil 25 de cuatro lados, que tolera un lado entero perdido. | Reservar relleno en `.tabs` o usar un `outline-offset` negativo en sus botones, y exigir cada lado en la prueba. |
| R1-03 | MEDIUM | `web/app.js:405`, `:413`, `:710` | SPEC-029-FR-016 | Los eventos comparten `data-do` y `data-id`, y el foco se restaura por posición: al llegar un evento nuevo del mismo proyecto, el foco pasa del evento enfocado a otro (comprobado: de «Uno» a «Nuevo»). Afecta a Actividad, Resumen y al Historial de la ficha. Además, una tarea enfocada que pasa a aprobada entra en un desplegable cerrado y el foco cae en `body`. | Identificar cada evento (por ejemplo con `data-at`) y, si el control queda oculto, llevar el foco a su desplegable. Añadir la prueba. |
| R1-04 | MEDIUM | `web/style.css:1438`, `:1448`, `:1648` | SPEC-029-FR-017, NFR-001 | `.report.bare` conserva dos columnas en móvil y la primera es más estrecha que la píldora: a 320 px «En ejecución» y «Sin mediciones» se solapan 16 px, y a 360 px, 5 px. | Usar una columna en el ancho móvil, o permitir que la primera columna respete el ancho de la píldora. |
| R1-05 | LOW | `web/app.js:839`, `:849` | SPEC-029-FR-019 (A-03) | Los porcentajes de Productividad siguen con dos decimales (por ejemplo «66,67 %»). La captura de la auditoría se refería al porcentaje de avance, que sí está corregido. | Usar `percentage()` o un decimal como máximo. |
| R1-06 | LOW | `web/app.js:931` | SPEC-029-FR-019 (A-02) | El recuento «n / total» del plan se concatena sin `num()`: con mil tareas o más no lleva separador. | Aplicar `num()`. |
| R1-07 | LOW | `web/app.js:1741` | SPEC-029-FR-019 (A-08) | Con cambios sin guardar, cambiar el tema vuelve a componer la vista. Si entretanto cambió el estado (por ejemplo la hora de la comprobación del motor), el formulario se sustituye y los cambios se pierden sin aviso, junto con «Cambios sin guardar». El comportamiento es anterior a la tarea. | No sustituir `#page` mientras `dirty` sea cierto al cambiar el tema. |

### Limitaciones

- Solo se ha usado Chromium, sin lector de pantalla ni motor o agentes reales.
- La composición de texto se comprobó con los eventos sintéticos del recorrido, no con un método de entrada real.
- Ninguna limitación bloquea la evaluación.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T004
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo (el de la ronda 1)
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `tasks.md`, diff de `ad70936` a `866ee30` (`web/`, `tests/panel_overview.*`, `docs/architecture/frontend.md`), junto con `dd315b0`
- Commit revisado: 1ed3bee742034c8acb1a791538fee2bc67794a40

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | `866ee30`, que sobre `1ed3bee` solo registra la solicitud. Árbol limpio antes de escribir |
| Módulos de `tests/` en procesos simultáneos | 719 pruebas, 1 omitida, sin fallos |
| `node --check web/app.js` | Correcto |
| Los tres recorridos del panel, a 320, 360, 390 y 1280 px en es y en | Las 24 combinaciones pasan |
| Sonda: foco en «Importar JSON» y en los filtros del plan, con captura | Contorno completo y visible |
| Sonda: filas «Sin mediciones» a 320, 360, 390, 745, 746, 960 y 1280 px en los dos idiomas | Sin solapes |
| Sonda: elegir otro modelo y un nivel de razonamiento, cambiar el estado del motor y el tema | El nivel elegido se pierde (R2-01) |
| Sonda: guardar un servidor que el backend normaliza, sin monitor del motor | El campo sigue con el texto escrito hasta que cambia la vista (R2-01) |
| Recorrido de vistas en una copia temporal, con el umbral del contorno en el percentil 25 por lado | Las 8 combinaciones pasan (R2-02) |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R1-01 | Corregido: `.file:focus-within`, y el recorrido mide el control |
| R1-02 | Corregido: contorno interior en las pestañas, medición por lado y comprobación de recorte |
| R1-03 | Corregido: `data-at` en los eventos y foco al desplegable o al filtro, con pruebas |
| R1-04 | Corregido: una sola columna en móvil, con prueba |
| R1-05 | Corregido |
| R1-06 | Corregido |
| R1-07 | Corregido en el caso descrito. Queda un caso límite, en R2-01 |

### Hallazgos

Con las correcciones, AC-015 a AC-020 se cumplen.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `web/app.js:1875` (`refill`) | SPEC-029-FR-019 (A-08) | `refill()` llama a `syncReasoning(form, false)`, que no rehace las opciones: tras elegir otro modelo con «Usar» y un nivel que el modelo configurado no admite, cambiar el tema deja «auto» sin avisar. Además, al guardar, `refill()` repone lo escrito sobre la respuesta del servidor hasta el siguiente cambio de la vista, que en el servicio llega al comprobar el motor. | Rehacer las opciones del modelo antes de reponer el nivel y marcar `dirty` como falso al enviar la configuración (restaurándolo si falla). Puede quedar como deuda: requiere una secuencia poco habitual y el segundo efecto es pasajero. |
| R2-02 | LOW | `tests/panel_overview.cjs:604` | VIII.4 | El contorno se mide ahora por lado, pero con el percentil 50, que admite la mitad de los puntos de cada lado sin contraste, frente al 25 % global de antes. El recorrido pasa también con el percentil 25 por lado, así que la holgura no hace falta. | Usar `rank: 0.25` por lado. |

### Limitaciones

- Solo se ha usado Chromium, sin lector de pantalla ni motor o agentes reales.
- Los dos casos de R2-01 se reprodujeron con respuestas de estado sintéticas y sin monitor del motor.
- Ninguna limitación bloquea la aceptación. Los dos hallazgos LOW no la afectan.

- Veredicto: APPROVED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T004
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo (el de las rondas anteriores)
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `tasks.md`, diff de `866ee30` a `a09d23f` (`web/app.js`, `tests/panel_overview.*`), junto con `dd315b0` y `1ed3bee`
- Commit revisado: 03f396e4babd03b25ae2478d5063541b7c6bd0ca

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | `a09d23f`, que sobre `03f396e` solo registra la solicitud. Árbol limpio antes de escribir |
| Módulos de `tests/` en procesos simultáneos | 719 pruebas, 1 omitida, sin fallos |
| `node --check web/app.js` | Correcto |
| Los tres recorridos del panel, a 320, 360, 390 y 1280 px en es y en | Las 24 combinaciones pasan |
| `panel_overview` a 390 px en es, en una copia temporal con el `web/app.js` de `866ee30` | Falla con «auto» en lugar del nivel elegido: la prueba detecta la regresión |
| Sonda de la ronda 2: otro modelo, nivel propio, cambio de estado y de tema | El nivel y sus opciones se conservan |
| Diff de las rondas anteriores del informe | Sin líneas eliminadas |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R1-01 a R1-07 | Corregidos |
| R2-01 | Corregido: `refill()` rehace las opciones del modelo antes de reponer el nivel, y al guardar `dirty` se retira antes de volver a componer la vista |
| R2-02 | Corregido: percentil 25 por lado, y el recorrido pasa en las ocho combinaciones |

### Hallazgos

Sin hallazgos nuevos. AC-015 a AC-020 se cumplen.

### Limitaciones

- Solo se ha usado Chromium, sin lector de pantalla ni motor o agentes reales.
- Ninguna limitación bloquea la aceptación.

- Veredicto: APPROVED
