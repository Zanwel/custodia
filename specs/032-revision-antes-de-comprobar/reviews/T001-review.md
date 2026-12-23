# Revisión · SPEC-032-T001

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T001, commit 5523b41, con FR-001 a FR-005, FR-013, NFR-001, NFR-002, AC-001 a AC-005, AC-011 y AC-012
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md`, `tasks.md` y `data-model.md` de `specs/032-revision-antes-de-comprobar/`, `core/office.py`, `core/sandbox.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md` y `docs/development/testing.md`
- Commit revisado: 151df4347bc3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| Suite completa por módulos en paralelo, en un worktree del commit revisado | 757 pruebas en 28 módulos, 0 fallos |
| `test_review_first.RealCheck` en el repositorio, con Bubblewrap y pantalla virtual reales | Pasan las 4 pruebas. La de la pantalla se omite en el worktree, que no la tiene preparada |
| `test_review_first` con el `core/office.py` anterior | Falla. Casi todos los errores son por funciones que no existían, así que el comportamiento se contrastó con las alteraciones de la fila siguiente |
| Ocho alteraciones propias, una a una: ignorar `check_first`, aplazar en auditoría, recordar cualquier fallo, tratar la auditoría sin resultado como fallida, recordar la duración sin resultado, conservar `check_first` al editar, cambiar el límite de 10 minutos y quitar la marca `started` | La suite nueva detecta las ocho |
| `test_review_first` con el `sandbox.check` anterior | Fallan las pruebas de clasificación y de límites |
| AC-001, sonda propia con `check_key` y con un turno completo de T001 | `npm test -- T001.spec.ts` y su equivalente en T002 comparten duración. `python3 -m unittest tests.T001` y `tests.T002` no: tras una comprobación superada de 51 minutos en T001, `review_first` devuelve `None` en T002 (R1-01) |
| AC-002 a AC-005, lectura del código y de sus pruebas | Cumplidos |
| AC-012, sonda propia con `sandbox.check` real y un programa inexistente | La entrega pasa a QA sin comprobar. Tras el dictamen se ejecuta dos veces y la tarea pasa a `FIX` con el código 127 en el motivo. La corrección se comprueba antes de la revisión |
| Pausa durante una comprobación real tras el dictamen, sonda propia | La tarea sigue en QA, sin `check_first` y con la misma duración recordada |
| AC-011, diff desde fa35741 | Sin cambios en `core/net.py`, `core/bridge.py` ni `core/agents.py`. En `core/sandbox.py` solo cambian `check`, `CheckUnfinished` y `check_mark` |
| `uvx ruff check core tests` | 14 avisos, los mismos que en la base |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:815` | SPEC-032-FR-001, SPEC-032-AC-001 | `check_key` no sustituye el identificador si lo precede un punto, porque la expresión excluye `.` además de letras y cifras. `python3 -m unittest tests.T001` y `python3 -m unittest tests.T002` solo se diferencian en el identificador y reciben huellas distintas. Lo mismo ocurre con `dotnet test --filter Suite.T001` o `mvn -Dtest=app.T001`. La primera entrega de cada tarea vuelve a esperar la suite, que es lo que FR-001 evita. No afecta a la garantía de aprobación. La exclusión no protege nada: `TASK_ID` solo admite cifras tras el punto, así que ningún identificador contiene otro precedido por un punto. También se aparta de `plan.md`, que pide sustituir las apariciones completas. Las pruebas no cubren este caso | Quitar el punto de la condición anterior al identificador y conservar la posterior, que distingue `T001` de `T001.02`. Añadir a `test_tasks_share_a_command_that_only_changes_its_identifier` un comando con el identificador tras un punto |

### Limitaciones

- No se ejecutó inferencia real ni una comprobación de más de 10 minutos. Las duraciones largas se inyectaron en el estado o en el reloj. No bloquea la aceptación.
- La suite completa se ejecutó por módulos en paralelo y no con `./custodia test`. Son las mismas pruebas. No bloquea la aceptación.
- No se verificó la cifra de 14 alteraciones que cita el commit. Se sustituyó por las ocho propias.
- Los encargos de FR-006 a FR-010 y los avisos de FR-011 y FR-012 corresponden a T002 y T003.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T001, commits 5523b41 y 447bfa5, con el estado de los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: el mismo subagente de Claude Code de la ronda 1, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `tasks.md` de `specs/032-revision-antes-de-comprobar/`, `core/office.py`, `tests/test_review_first.py` y el diff completo desde 151df4347bc3
- Commit revisado: d8c0c672375f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| Diff desde el commit de la ronda 1 | En el código solo cambia la condición anterior al identificador en `check_key`. El resto son casos de prueba, `tasks.md` y el informe |
| Suite completa por módulos en paralelo, en un worktree del commit revisado | 757 pruebas en 28 módulos, 0 fallos |
| AC-001, sonda propia con `check_key` | Comparten huella los comandos con `tests.T001`, `app.T001`, `Suite.T001`, `T001.spec.ts` y `./T001` y sus equivalentes en T002, y también `t.T018.01` y `t.T018.02`. `T001` y `T001.02` siguen siendo distintos |
| AC-001 y AC-002, sonda propia con dos tareas y `python3 -m unittest tests.T00N` | T001 supera una comprobación de 51 minutos. La entrega de T002 pasa a QA sin comprobar, con el evento que cita los 51 minutos, y la comprobación se ejecuta una vez tras el dictamen |
| Pruebas nuevas con la condición anterior restaurada | Fallan los dos casos con el identificador tras un punto |

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 | Corregido en 447bfa5, con pruebas de regresión |

Sin hallazgos nuevos.

### Limitaciones

- Las de la ronda 1 siguen vigentes: sin inferencia real, duraciones largas inyectadas y suite ejecutada por módulos en paralelo. No bloquean la aceptación.
- Las demás comprobaciones de la ronda 1 no se repitieron, salvo la suite, porque el código que cubren no ha cambiado.

- Veredicto: APPROVED
