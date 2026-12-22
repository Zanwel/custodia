# Revisión · SPEC-025-T004

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T004, commits ffd499b y bac9f62
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/T003-review.md`, `core/office.py`, `tests/test_long_checks.py`, `docs/architecture/orchestration.md`, `docs/README.md`, `README.md`, `README.en.md`
- Commit revisado: 83d044db1bae

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en un clon temporal del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `83d044db1bae…`, árbol limpio |
| `./custodia test` | 618 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_long_checks test_qa_recovery`, en el clon | 43 pruebas, OK |
| Lectura del diff frente al apartado 4 del plan y a la definición de evidencia reutilizable | Coincide. `reusable_check` comprueba las cinco condiciones y se evalúa después del dictamen. La base se verifica igual con y sin reutilización |
| Sonda con `sandbox.check` real y `REUSE_MIN` de 500 ms, comando de 1 s | Una ejecución entre desarrollo y QA. La tarea queda aprobada y el historial cita el registro de desarrollo. AC-009 |
| Sonda con `sandbox.check` real y el umbral de 10 minutos, comando corto | Dos ejecuciones y aprobación con el registro de QA. AC-010 |
| Sonda: comando del proyecto y de la tarea cambiado entre la entrega y la revisión | La comprobación se ejecuta |
| Sonda: fallo técnico de la revisión y turno siguiente | La evidencia se conserva y se reutiliza |
| Sonda: commit ajeno durante la revisión, con evidencia reutilizable | La tarea se bloquea, sin aprobación ni aviso de reutilización |
| Sonda: el revisor modifica el producto en su copia, con evidencia reutilizable | El dictamen se descarta y la tarea sigue en QA |
| 14 mutaciones de `core/office.py`: cada condición, la validación, el evento, su unidad y la verificación de la base | Las pruebas de la tarea detectan 11. Las otras tres figuran en R1-01 |
| Documentación | `orchestration.md`, los dos README y el índice de `docs/` describen el orden y las condiciones vigentes. Queda corregido R1-01 de la revisión de T003. Las pruebas que pidió su R1-02 están añadidas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_long_checks.py:203`, `:227` y `:277` | SPEC-025-FR-007, SPEC-025-FR-009 | El código es correcto, pero tres cambios no harían fallar ninguna prueba: comparar solo el comando del proyecto e ignorar el propio de la tarea, anotar la reutilización aunque el resultado final no sea favorable, y omitir la verificación de la base posterior a la reutilización. `test_an_external_change_still_blocks_the_approval` se detiene en la verificación anterior, la que sigue a la sesión | Añadir un caso con un comando propio de la tarea distinto del comando del proyecto y otro con un cambio posterior a `reusable_check`, que compruebe el bloqueo y la ausencia del aviso |
| R1-02 | LOW | `specs/025-comprobaciones-largas/tasks.md:61` y `:62` | SPEC-025-FR-007 | El campo Commit solo cita ffd499b y omite bac9f62, que forma parte de la entrega. El mensaje de ffd499b tampoco incluye la salida de las dos órdenes, que la tarea pide como evidencia. No afecta a la aceptación: esta revisión ejecutó las dos órdenes y pasan | Añadir bac9f62 al campo Commit al registrar esta revisión y anotar en T007 la salida de `./custodia test` |

### Limitaciones

- La duración de 10 minutos y la caducidad de 24 horas se comprobaron con valores reducidos, reloj simulado y evidencias modificadas, no en tiempo real. No bloquea la aceptación.
- El aviso al revisor pertenece a T005 y no se evalúa aquí.
- No se usó inferencia real ni cuota externa. El agente de las sondas es simulado.

- Veredicto: APPROVED
