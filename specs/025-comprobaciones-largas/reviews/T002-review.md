# Revisión · SPEC-025-T002

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T002, commit bcb14c0
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `core/sandbox.py`, `core/agents.py`, `core/office.py`, `tests/test_core.py`, `tests/test_audit.py`, `docs/architecture/recovery.md`, `docs/integrations/coding-agents.md`
- Commit revisado: 83d044db1bae

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en un clon temporal del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `83d044db1bae…`, árbol limpio |
| `./custodia test` | 618 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_core test_audit`, en el clon | 120 pruebas, OK, con 1 omitida |
| Lectura del diff frente al apartado 2 del plan | Coincide. Sin lector, cada bloque de salida avanza la marca. Con lector, el avance no cambia. `check` conserva `idle=900` |
| Sonda con `sandbox.check` real en Bubblewrap: salida periódica durante 8 s, con y sin código de error, y límite de silencio de 3 s | Termina con su propio código, también si la salida no tiene saltos de línea. AC-007, caso 1 |
| Sonda: bucle con CPU y sin salida, solo y con `\| tail -1`, límite de silencio de 4 s | Corte a los 4 s con «sin salida nueva». AC-007, caso 2 |
| Sonda: salida sin fin, periódica y continua con `yes`, límites totales de 5 y 4 s | Corte en el límite con el motivo del total. AC-007, caso 3 |
| Sonda: `sleep` sin salida ni CPU, inactividad reducida a 12 s | Corte a los 12 s con «Sin actividad». AC-007, caso 4 |
| Procesos tras los cortes | No queda ninguno, tampoco los que el comando dejó en segundo plano |
| Sonda: entrega de desarrollo cuya comprobación supera el total | Fallo técnico con reintento, checkpoint guardado y sin evidencia |
| 9 mutaciones de `core/sandbox.py` y `core/agents.py`: avance de la marca, total, inactividad, cifras de los motivos y límite de la nube | Las pruebas de la tarea detectan 8. La restante escribe «4 h» como texto fijo, igual al valor vigente, y no cambia el resultado |
| Documentación | La tabla de límites y la recomendación sobre `tail` corresponden al código |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/025-comprobaciones-largas/tasks.md:33`, mensaje de bcb14c0 | SPEC-025-FR-005 | La tarea pide como evidencia la salida de las dos órdenes de validación. El mensaje solo afirma que los módulos pasan dentro de una ejecución por módulos en paralelo, sin salida ni número de pruebas. No afecta a la aceptación: esta revisión ejecutó las dos órdenes y pasan | Registrar en T007 la salida de `./custodia test` ejecutado como indica la tarea |

### Limitaciones

- Los límites de 15 minutos, 60 minutos y 4 horas se comprobaron con valores reducidos y con reloj simulado, no en tiempo real. No bloquea la aceptación.
- Los agentes de nube se evaluaron con un proceso simulado. No se usó inferencia real ni cuota externa.

- Veredicto: APPROVED
