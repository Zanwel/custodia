# Revisión · SPEC-031-T002

## Ronda 1 · 2026-12-22

- Especificación: SPEC-031
- Alcance: T002 (cola), commit 9a55842
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md` y `tasks.md` de `specs/031-auditoria-general/`, `core/office.py`, `tests/test_general_audit.py`, `tests/test_core.py`, `docs/architecture/recovery.md`, `docs/architecture/scheduling-and-concurrency.md`, `docs/reference/api.md`, `docs/reference/configuration.md` y `docs/reference/agent-environment.md`
- Commit revisado: 839f60b9ebd7

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 733 pruebas, `OK` |
| Suite en un clon temporal del commit 9a55842 | 731 pruebas, sin fallos |
| `tests/test_general_audit.py` con el código anterior | Fallan las pruebas de reintento, de consulta retirada y de las dos vías de `stop`. Pasan las que comprueban lo que no debía cambiar |
| FR-005 con sondas propias y Git real | Un proyecto en pausa con una tarea bloqueada adopta el commit. Tras **Desbloquear** y reanudar, el commit ajeno vuelve a bloquear y el siguiente **Reintentar** lo adopta |
| Rechazos de FR-005 en `test_rejected_retry_changes_nothing` y lectura de `import_spec` | Con la especificación no válida o el repositorio ocupado, el proyecto no cambia. La validación precede a cualquier escritura |
| FR-007 con sondas propias | El carril local toma la tarea sin esperar al retirar la consulta, y con el código anterior no la toma. Una consulta en ejecución continúa al desactivar el escalado |
| FR-008 con sondas propias | Una pausa ya pedida no repite el evento y el reinicio deja el proyecto en pausa. Una consulta de escalado en ejecución de otro proyecto recibe la señal de parada |
| Asignaciones de `blocked` a un proyecto en `core/office.py` | Solo están en `claim` y `settle`, y las dos aplican la política |
| Nueve variantes de `core/office.py`, cada una con una condición revertida | La suite nueva detecta siete (R1-03) |
| Ajuste de `tests/test_core.py` | Es necesario: sin `escalate`, la consulta se retira en el primer turno. No rebaja lo que comprueba la prueba |
| AC-010: diff de la rama desde 2382c2d | No cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `docs/architecture/scheduling-and-concurrency.md:9` | SPEC-031-FR-008 | El documento que describe la cola dice que la política permite «pausar los demás proyectos en cola». Desde este cambio se pausan también los que están en ejecución, como ya indican `api.md` y `configuration.md`. `plan.md` cita este documento entre los que describen los flujos afectados, pero ninguna tarea lo incluye. `AGENTS.md` pide actualizar en el mismo cambio la documentación que describe el comportamiento | Corregir la frase y añadir el archivo al campo `Archivos` de T002 |
| R1-02 | LOW | `core/office.py:1795` | SPEC-031-FR-005 | Si la carpeta del proyecto pasa a ser un enlace simbólico, **Reintentar** ya no devuelve el proyecto a la cola: `adopt_head` llama a `path()` y la acción se rechaza con «Ruta de proyecto no válida». Antes volvía a la cola y se bloqueaba con su motivo, como describe el caso límite del repositorio que falta. El proyecto sigue bloqueado, no se pierden datos y el mensaje es comprensible | Devolver el proyecto a la cola en ese caso, o recoger el rechazo en los casos límite |
| R1-03 | LOW | `tests/test_general_audit.py:13` | SPEC-031-FR-005, SPEC-031-FR-008 | Dos condiciones correctas no tienen prueba: adoptar el HEAD con el proyecto en pausa y una tarea bloqueada, y no repetir una pausa ya pedida. Al retirarlas, `tests/test_general_audit.py` sigue pasando | Añadir un caso para cada una |

### Limitaciones

- Los agentes son simulados. No se usaron el motor local, Claude Code, Codex ni proyectos reales. No bloquea la aceptación.
- Las variantes se contrastaron con `tests/test_general_audit.py`, no con la suite completa.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-031
- Alcance: T002 (cola), commits 9a55842 y fb25d37, y los hallazgos de la ronda 1
- Fecha: 2026-12-22
- Revisor: el mismo subagente de Claude Code de la ronda 1, que no ha participado en las correcciones
- Modelo: Claude Opus 5.6
- Documentos evaluados: `core/office.py`, `tests/test_general_audit.py`, `docs/architecture/scheduling-and-concurrency.md`, los cambios de `plan.md` y `tasks.md` y el diff desde 839f60b9ebd7
- Commit revisado: 3878191c740b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 736 pruebas, `OK` |
| Sonda propia con la carpeta sustituida por un enlace y con la carpeta sin permisos | En los dos casos **Reintentar** devuelve el proyecto a la cola. Con la carpeta enlazada, la suite comprueba que el turno siguiente lo bloquea otra vez |
| `tests/test_general_audit.py` con tres variantes de `core/office.py`, cada una con una condición revertida | Las detecta todas: adoptar solo con el proyecto bloqueado, repetir la pausa ya pedida y no tratar la ruta no válida |
| Resto de las sondas de la ronda 1 | Mismos resultados |
| AC-010: diff de la rama desde 2382c2d | No cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py` |

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 | Corregido. El documento dice que se pausan tanto los que esperan como los que están en ejecución, y figura en `plan.md` y en `Archivos` de T002 |
| R1-02 | Corregido. Si la ruta no es válida, `adopt_head` no hace nada y el turno siguiente bloquea el proyecto con su motivo. No se oculta el error |
| R1-03 | Corregido. Hay una prueba para cada condición, y cada una falla al retirarla |

No hay hallazgos nuevos.

### Limitaciones

- Los agentes son simulados, como en la ronda 1. No bloquea la aceptación.
- `tests/vigencia.py` señala los cambios de `plan.md` y `tasks.md` como candidatos para la revisión de especificación. Solo añaden un documento a las listas de archivos y no cambian requisitos, criterios ni diseño. El coordinador debe dejar constancia de esa valoración.

- Veredicto: APPROVED
