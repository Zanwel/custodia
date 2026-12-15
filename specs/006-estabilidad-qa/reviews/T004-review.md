# Revisión · SPEC-006 · T004

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T004 (commit 3fc9950c9c3c, sus pruebas y los criterios SPEC-006-AC-008, SPEC-006-AC-009 y SPEC-006-AC-013, con SPEC-006-FR-008 y SPEC-006-NFR-001). T001, T002 y T003 ya están verificadas y no forman parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_qa_recovery.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md`, `data-model.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 63b366e84190

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 63b366e84190 y el árbol está limpio: se revisa directamente |
| `git show 3fc9950c9c3c` y `git diff 3fc9950c9c3c HEAD --stat` | El commit toca `core/office.py` (+27), `tests/test_qa_recovery.py` (+157) y el estado de T004. Después solo cambia `tasks.md` (estado y commit). Sin cambios fuera de alcance |
| `./custodia test` | 231 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_qa_recovery.py"` | 18 pruebas, OK |
| Lectura de `Office.finish` (`core/office.py:1778-1786`) | `QA_DIRTY` con `qa_changes` suma sobre `dirty_count` con la identidad de `delivery_identity` (HEAD, fase, criterio y comando; `:1492`) y, al llegar a `DIRTY_LIMIT = 3`, el resultado pasa a `HALT` con `dirty_halt`. `HALT` reutiliza la rama existente: tarea `blocked`, sesión nueva y evento «Requiere revisión». La condición de `escalate` excluye las tareas bloqueadas, y el contador no toca `LIMITS`, `ROUNDS` ni `escalate`, así que no se programa ronda ni espera. Un dictamen utilizable (`OK`, `DONE`, `FAIL`, `GATE`, `QA_GATE`) borra el campo. Los demás resultados (`SILENT`, `RETRY`, `STOP`, `REFOCUS`, `QA_LIMIT`) no lo tocan |
| Lectura de `Office.execute` (`:1666-1675`) | Toda sesión de QA con diferencias de producto o pruebas llega como `QA_DIRTY` aunque no tuviera recibo (`SILENT`), salvo `STOP` si hay parada. Una sesión interrumpida por generación prolongada pasa a `REFOCUS` antes del recuento y no suma: coincide con FR-008 |
| Lectura de **Reanudar** (`:1214-1220`) y **Desbloquear** (`:1253-1260`) | Ambos hacen `t.pop("dirty", None)` solo sobre las tareas bloqueadas que reactivan. Una tarea pendiente conserva el contador, como pide el plan. La edición del criterio cambia `revision` o `fingerprint` y por tanto la identidad |
| Lectura de `dirty_count` (`:375`) | Devuelve cero si falta el campo, no es un diccionario, la identidad difiere, o `count` no es un entero positivo (excluye booleanos). Un `projects.json` sin el campo se carga sin migración (`migrate_task` no lo exige) |
| Sonda con datos sintéticos (fuera del repositorio) | Tras tres descartes con `a.txt`, `b.txt` y `c.txt`, la tarea queda `blocked` con `rounds=0` y `retry=0`, el motivo nombra la causa, el número y la ruta del último descarte, y el proyecto sigue con otras tareas elegibles (prueba `test_blocked_task_leaves_independent_tasks_eligible`) |
| Mutaciones sobre una copia exportada del commit (fuera del repositorio) | Ignorar la identidad en `dirty_count`: falla. Quitar el reinicio por dictamen: falla. Reiniciar también con `SILENT`: falla. Quitar el criterio de `delivery_identity`: **las pruebas pasan**. Quitar el HEAD de `delivery_identity`: **las pruebas pasan** (ver R1-01) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/test_qa_recovery.py:314` | SPEC-006-AC-009 | `test_changed_delivery_resets_the_counter` edita el criterio, pero después completa un `OK` de desarrollo, que ya borra `dirty` por dictamen utilizable. La prueba pasaría aunque la identidad no incluyera el criterio. Ninguna prueba cubre un cambio de HEAD. Las mutaciones que quitan el criterio o el HEAD de `delivery_identity` no hacen fallar la suite. El comportamiento es correcto por lectura (`:1492-1494` y `dirty_count`), pero AC-009 enumera «cambia el HEAD o se edita el criterio» como reinicio independiente y no queda protegido | Añadir una prueba que llegue a un descarte con la identidad cambiada sin pasar por un dictamen (por ejemplo, editar el criterio de una tarea de auditoría, que vuelve directamente a QA, o cambiar `p["head"]`) y compruebe que el contador vale uno. Puede hacerse antes del cierre de SPEC-006 sin invalidar esta aprobación, pues solo añade pruebas |
| R1-02 | LOW | `core/office.py:384` | SPEC-006-FR-008 | Tras el bloqueo, `t["note"]` conserva el motivo de `dirty_halt`, que se dirige a la persona («desbloquea la tarea cuando esté corregido»). **Desbloquear** y **Reanudar** no limpian la nota, de modo que la siguiente sesión de QA la recibe como «Continuidad o defecto anterior» en lugar de la nota de `dirty_hint` con la orden de no modificar. La orden general de `QA_ORDER` sigue presente en el encargo, y las demás causas de `HALT` ya se comportan igual. Además, con cinco rutas largas el evento «Requiere revisión · …» (420 caracteres como máximo en `record`) pierde la frase final | Opcional: guardar `dirty_hint` en `t["note"]` al bloquear y dejar el motivo largo solo en el evento, o acortar el motivo para que quepa. No afecta a la aceptación |
| R1-03 | LOW | `tests/test_qa_recovery.py:362` | SPEC-006-AC-013 | La prueba del estado sin campos crea un proyecto nuevo y comprueba que `dirty` no existe y que un descarte lo crea. No parte de un `projects.json` previo ni completa una revisión (`OK`) sobre ese estado. Se cubre por lectura: `finish` solo hace `pop` y `dirty_count` tolera la falta | Opcional: eliminar el campo de un estado guardado, recargar y completar una revisión `OK` |

### Limitaciones

- La documentación del contador y del bloqueo (`recovery.md`) queda para T007 y no forma parte del alcance.
- No se ejecutó inferencia real: no es necesaria. Las pruebas simulan `sandbox.invoke`, de modo que no se comprobó el comportamiento de un modelo concreto.
- No se verificó el panel en navegador: T004 no modifica `web/` ni la API. La identidad guardada en `dirty` solo contiene HEAD, fase, criterio y comando, que ya figuran en `handoff.delivery`.
- Las mutaciones se aplicaron a una copia exportada del commit fuera del repositorio. R1-01 y R1-03 no bloquean la aceptación: AC-008, AC-009 y AC-013 se cumplen por lectura del código y por las pruebas existentes, y falta solo reforzar la protección contra regresiones.

- Veredicto: APPROVED
