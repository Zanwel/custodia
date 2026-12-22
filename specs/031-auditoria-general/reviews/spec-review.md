# Revisión · SPEC-031

## Ronda 1 · 2026-12-22

- Especificación: SPEC-031
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: los cinco del alcance, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/029-panel-y-telemetria/spec.md` y la documentación de `docs/` que cita el plan
- Commit revisado: a609f9ff7979

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 721 pruebas, `OK` |
| Apartados de los artefactos frente a las plantillas | Coinciden |
| Lectura de `web/app.js`, `core/office.py`, `core/spec.py`, `core/common.py`, `core/authoring.py`, `core/legacy.py` y los consumidores de `model` | Las causas de los nueve fallos están donde indica la especificación. Todos los consumidores separan el proveedor en la primera barra |
| Prototipo del diseño en un clon temporal, con `./custodia test` | Solo falla `test_pause_stops_queued_escalation`, como anticipa AN-02 |
| Escenarios de FR-005 a FR-009 con Git real, contra el código actual y el prototipo | Los cinco fallos se reproducen con el código actual. El prototipo cumple AC-005 a AC-009 en lo comprobado, incluidos el repositorio ausente, el rechazo sin cambios de una especificación no válida y la segunda consulta con otro agente. Excepción: R1-02 |
| Chromium con el panel sintético a 1280 px, contra el código actual y el prototipo | **Todas** desde otro filtro muestra 225 filas. Pulsada al abrir la ficha no cambia nada: R1-01. Un supervisor externo ofrece **Desbloquear**: R1-03 |
| Suposición sobre OpenCode en su documentación de modelos | Confirmada: el proveedor termina en la primera barra, el modelo admite más y no admite `#` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/031-auditoria-general/plan.md:38`, `specs/031-auditoria-general/spec.md:103` | SPEC-031-FR-001 | El diseño no cumple «Al pulsar **Todas** se muestran todas las tareas» en el caso más directo. Al abrir la ficha, **Todas** ya es el filtro activo. Pulsarla pone `showAll` a verdadero y llama a `render()`, pero el HTML no cambia, `swap()` sale en su primera línea (`web/app.js:414`) y `sift()` no se ejecuta. En el prototipo, un plan de 225 tareas sigue con 142 filas y el botón del resto, también después de un refresco sin cambios. AC-001 solo prueba **Todas** «desde otro filtro», así que no lo detectaría | Indicar en el plan que la acción del filtro aplica `sift()` aunque el HTML sea el mismo, como ya hace el botón del resto, y añadir a AC-001 el caso de pulsar **Todas** recién abierta la ficha |
| R1-02 | MEDIUM | `specs/031-auditoria-general/plan.md:45`, `specs/031-auditoria-general/spec.md:76` | SPEC-031-FR-008 | FR-008 se aplica «al bloquearse un proyecto», pero el diseño solo cambia `settle`. `claim` también bloquea un proyecto cuando no puede reservar el repositorio (`core/office.py`, rama `except (Fault, OSError)`) y no llama a `settle`. Con `stop` y la carpeta de un proyecto borrada, los demás no se pausan: el que está en ejecución sigue sin marca y el que espera recibe turno | Aplicar la política también en ese camino, con su caso en AC-008, o acotar FR-008 y justificar la exclusión |
| R1-03 | MEDIUM | `specs/031-auditoria-general/spec.md:39`, `specs/031-auditoria-general/spec.md:70` | SPEC-031-FR-002 | O2 promete que el panel solo ofrece acciones que el servidor admite, pero FR-002 solo cubre la fase de documentación. `inspect()` también muestra **Desbloquear** en las tareas bloqueadas de un supervisor externo, que `legacy.snapshot` puede devolver, y el servidor responde «Este proyecto no admite cambios desde este panel.» Comprobado en Chromium | Incluir los proyectos externos en FR-002, AC-002 y el punto 2 del diseño, o acotar O2 y registrar el caso como pendiente |
| R1-04 | MEDIUM | `specs/031-auditoria-general/plan.md:45` | SPEC-031-FR-008 | Marcar `pause` sin activar la señal de parada deja la ficha en «Pausando…» y retira el botón principal (`mainAction` devuelve `null` con `p.pause`). Hoy esa marca siempre va con la señal. Con el cambio, el turno puede durar mucho y el usuario pierde en el panel el control para interrumpirlo, aunque la API lo admite. Los artefactos no lo mencionan | Decidir y documentar el comportamiento: conservar **Pausar** mientras no se haya enviado la señal, o aceptar la limitación en las aclaraciones con su motivo |
| R1-05 | LOW | `specs/031-auditoria-general/plan.md:21`, `specs/031-auditoria-general/spec.md:116` | SPEC-031-FR-006 | FR-006 endurece la validación de `custodia-sdd/1` y T003 cambia su documento de referencia, que hoy no exige `title` en los hitos. La fila VII del plan solo dice «Se conservan los contratos» y no trata el principio VII.3. El análisis de fondo es correcto: `import_spec` ya fallaba siempre en ese caso | Citar VII.3 en el plan y en Compatibilidad, con el efecto sobre los manifiestos existentes, incluidos la ampliación y el escalado |
| R1-06 | LOW | `specs/031-auditoria-general/plan.md:60`, `specs/031-auditoria-general/tasks.md` | SPEC-031-NFR-002 | El plan incluye `docs/development/validation.md` entre los archivos afectados, pero ninguna tarea lo tiene en `Archivos`. Nadie queda encargado de actualizarlo y la comprobación de vigencia no lo cubriría | Asignarlo a una tarea o retirarlo del plan |
| R1-07 | LOW | `specs/031-auditoria-general/tasks.md:5`, `specs/031-auditoria-general/plan.md:79` | — | Ambos documentos dicen que las tres tareas son independientes, pero T003 declara la dependencia de T002 y `analysis.md` la explica | Corregir la frase: T001 es independiente y T003 depende de T002 |

### Limitaciones

- El prototipo es del revisor y solo sirve para evaluar la viabilidad del diseño. No sustituye las pruebas de las tareas.
- Las sondas de Chromium se hicieron a 1280 px. Los tres recorridos completos del panel no se ejecutaron porque el alcance no incluye código. No bloquea esta revisión.
- No se usaron el motor local, los agentes de nube ni proyectos reales.

- Veredicto: CHANGES_REQUESTED
