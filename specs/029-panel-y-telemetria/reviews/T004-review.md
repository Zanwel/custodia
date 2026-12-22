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
