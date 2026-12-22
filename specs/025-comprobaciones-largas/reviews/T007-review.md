# Revisión · SPEC-025-T007

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T007, commit 570aba0
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/T001-review.md` a `T004-review.md`, `reviews/T006-review.md`, `core/office.py`, `core/sandbox.py`, `tests/test_long_checks.py`, `tests/test_core.py`, `tests/test_transport.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Commit revisado: 2b27423440f0

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en un clon temporal del commit revisado. No forman parte del repositorio. «Código anterior» es la base de la rama, `0cfcc3c4134d`.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `2b27423440f0…`, árbol limpio |
| `./custodia test` | 625 pruebas, OK, en 128 s |
| `PYTHONPATH=tests python3 -m unittest test_long_checks`, en el clon | 27 pruebas, OK |
| `git diff main -- core/net.py` | Sin diferencias. AC-014 |
| Comparación por función de `core/sandbox.py` con `main` | Solo cambian `Reply`, `cpu_ticks`, `Watchdog`, `run` y `check`. `profile` e `isolated` son idénticas. AC-014 |
| Lectura de `Complete` | Recorre desarrollo, QA y aprobación con `sandbox.check` real y cuenta las ejecuciones: una con evidencia y dos sin ella. AC-009 |
| Sonda con `sandbox.check` real y límites reducidos: salida periódica con código 0 y 3, CPU sin salida, salida sin fin y proceso parado | Los dos primeros terminan con su código. Los otros tres se cortan en su límite con su motivo. AC-007 |
| 6 mutaciones de `core/office.py`: no reutilizar, omitir la duración mínima, usar solo el comando del proyecto, anotar sin aprobar y omitir cada verificación de la base | Las pruebas detectan las seis. Queda corregido R1-01 de la revisión de T004 |
| OpenCode instalado, `sleep` de 18 min en segundo plano, código anterior | Termina a los 1081 s sin corte. 15 de 107 muestras superan el umbral. Coincide con el registro |
| El mismo trabajo con el código definitivo y los límites reales | Corte a los 901 s por falta de actividad. Ninguna muestra supera el umbral |
| OpenCode instalado, 280 procesos cortos, código definitivo | 28 de 28 muestras activas, un `background_wait` y recibo `OK` |
| El mismo trabajo con el código anterior | 6 de 28 muestras superan el umbral, incluidas las del arranque. El registro indica 1 de 23. La conclusión es la misma |
| Tabla de cobertura y límites registrados | Los enlaces llevan a las pruebas del área. El registro declara que no hubo inferencia real y qué plazos se simularon |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/025-comprobaciones-largas/tasks.md:103` y `:104`, mensaje de 570aba0 | SPEC-025-FR-005 | La tarea pide la salida de `./custodia test`, y las revisiones de T002 y T004 pidieron registrarla aquí. El mensaje solo recoge una ejecución por módulos en paralelo. El de 09f265f, de T005, hace lo mismo. No afecta a la aceptación: esta revisión ejecutó la orden y pasan las 625 pruebas | Ejecutar `./custodia test` en la convergencia y registrar su salida en ese commit |
| R1-02 | LOW | `docs/development/validation.md:355` y `:356` | SPEC-025-FR-005 | El corte a los 901 s se registra solo con un prototipo. La fila de los procesos cortos no aclara que «la medida nueva» también era la del prototipo, según `plan.md`. El código definitivo da el mismo resultado en las sondas de esta revisión | Indicar en las dos filas que la medida es del prototipo y añadir que la revisión de T007 la confirmó con el código definitivo |

### Limitaciones

- El límite de 15 minutos se comprobó en tiempo real en una sesión. Los de 60 minutos, 4 horas, 10 minutos y 24 horas, con valores reducidos, reloj simulado o evidencias modificadas. No bloquea la aceptación.
- Las cuatro sondas con OpenCode se ejecutaron a la vez, así que sus recuentos de CPU no son comparables con exactitud con los del registro.
- No se usó inferencia real ni cuota externa. El modelo de las sondas es simulado.

- Veredicto: APPROVED
