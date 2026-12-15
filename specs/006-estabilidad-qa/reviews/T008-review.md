# Revisión · SPEC-006 · T008

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T008 (commit `92f9de0b9240`, sus pruebas y los criterios SPEC-006-AC-006, AC-008 y AC-012, con los requisitos SPEC-006-FR-005, FR-008 y FR-010). Comprueba que los hallazgos R1-01 a R1-05 de `reviews/final-review.md` quedan resueltos en el código, las pruebas y los documentos, y que no hay regresiones en lo verificado en T001 a T007
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_qa_recovery.py`, `tests/test_qa_copies.py`, `tests/test_docs.py`, `specs/006-estabilidad-qa/` (`spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/final-review.md`), `docs/architecture/recovery.md`, `CHANGELOG.md` y `specs/index.md`, en la versión del commit revisado
- Commit revisado: eda6800f8d4d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es eda6800f8d4d y el árbol está limpio. El único cambio entre `92f9de0` y HEAD es `tasks.md` (estado `IN_QA`, campo `Commit`). Las mutaciones se aplicaron en un worktree temporal desechable, ya retirado |
| `./custodia test` | 253 pruebas, OK (38 s, código 0). Incluye `tests/test_docs.py` |
| `test_qa_recovery.py` y `test_qa_copies.py` por separado | 20 pruebas cada uno, OK |
| `git show 92f9de0` (código, pruebas, plan, modelo de datos, CHANGELOG, tareas, índice) | Lectura completa. Solo toca `core/office.py` en `execute` y `finish`. Sin cambios en `web/`, la API, la CLI ni la configuración |
| R1-01 (HIGH): lectura de `Office.finish` | En la rama `count >= DIRTY_LIMIT` se registra, antes de convertir el resultado en `HALT`, un evento `error` con `dirty_event(out.get('qa_verdict'), out['qa_changes'])` (dictamen, total y hasta cinco rutas con las de producto primero, recortadas). La rama `HALT` registra después «Requiere revisión · <motivo>». Con prefijo y tarea el evento sigue por debajo de 420 caracteres (el prefijo es más corto que el de los dos primeros descartes). El resto del flujo (`t["dirty"]`, `dirty_halt`, la ausencia de `escalate`) no cambia. Resuelto |
| R1-01: prueba `test_the_third_discard_still_records_the_lost_verdict_and_paths` | Comprueba un único evento «Dictamen descartado · FAIL», «2 archivos», `c.txt` y `tests/camera.test`, la presencia del motivo con «3 revisiones de QA seguidas» y que el evento del dictamen precede al de bloqueo |
| R1-02 (MEDIUM): lectura del bloque `growth` | `kinds` evalúa `delta` y `total` por separado. Se avisan los que superan su umbral y aún no figuran en `growth_warned` (ya normalizado). Un solo evento si coinciden. El total superado en un checkpoint posterior avisa aunque `delta` ya constara. `growth_warned` se retira al aprobar (sin cambios). Resuelto |
| R1-02: pruebas `test_both_thresholds_are_evaluated_and_each_warns_once` y `test_both_thresholds_in_one_checkpoint_give_one_event_and_two_marks` | Cubren el patrón de la auditoría (delta primero, total después, sin reaviso) y la coincidencia en un checkpoint (un evento, dos marcas) |
| R1-05 (LOW): lectura de `Office.execute` | Las dos mediciones de `store_bytes` están envueltas en `try/except (OSError, Fault, subprocess.SubprocessError, ValueError)`. Si falla la anterior o la posterior no se escribe `out["growth"]`. `checkpoint` se ejecuta en cualquier caso y `out["head"]` se asigna. `Halt` hereda de `Fault`, pero `store_bytes` no lo lanza. Resuelto |
| R1-05: prueba `test_a_failing_measurement_does_not_lose_the_checkpoint` | Con fallo antes y fallo después: el HEAD avanza, `out["head"]` coincide, no hay `growth` y no se registra aviso |
| Mutaciones propias en un worktree temporal | M1 quitar el evento del tercer descarte: falla `test_the_third_discard_still_records_the_lost_verdict_and_paths`. M2 un solo umbral (`kinds[:1]`): fallan las dos pruebas nuevas de umbrales. M3 reaviso (sin filtrar `warned`): fallan 4 pruebas, entre ellas las anteriores a T008. M4 medición anterior sin protección y M5 medición posterior sin protección: falla `test_a_failing_measurement_does_not_lose_the_checkpoint` (en ambos subcasos). M6 restaurar la selección de un solo umbral original (`delta` o `total` con `elif`): fallan las dos pruebas nuevas. Cada corrección tiene al menos una prueba que falla al revertirla. El código quedó restaurado y el worktree retirado |
| R1-03 (LOW): `plan.md`, `data-model.md` y búsqueda de «cinco» en `specs/006-estabilidad-qa`, `docs/` y `CHANGELOG.md` | `plan.md:105` y `data-model.md:22` citan tres rutas en el motivo del bloqueo. Las apariciones de «cinco rutas» que quedan (`spec.md` FR-005, FR-007 y AC-006, `plan.md:75-76`, `tasks.md:30-31 y 44`, `recovery.md:45`) se refieren al evento y al encargo, que sí citan cinco (`dirty_event`, `dirty_hint`), y son correctas. `recovery.md:47` dice «las últimas rutas» sin cifra. Resuelto en lo esencial. El motivo del cambio no se anota (R1-01 de esta ronda) |
| R1-04 (LOW): `CHANGELOG.md` y campos `Commit` de T004, T005 y T006 | `CHANGELOG.md:16` incluye `6b2dfd7`, y las otras dos correcciones ya constaban. Los campos `Commit` no se amplían. Verifiqué la razón que da el commit: `check_evidence` de `tests/test_docs.py` exige que cada SHA citado en una tarea `VERIFIED` sea ancestro del commit revisado de su última ronda, y las correcciones son posteriores a esas rondas. La razón es correcta. Resuelto en parte, ver R1-01 de esta ronda |
| Regresiones sobre T001 a T007 | La suite completa pasa, incluidas las pruebas de `changed_review_files`, el contador `dirty`, las copias ligeras y el aviso de crecimiento. El diff no toca ninguna otra función. Los dos primeros descartes siguen con su evento de siempre (`dirty_event` en la rama `QA_DIRTY` del `else`), y los eventos que no son el tercero no cambian |
| Criterios AC-006, AC-008 y AC-012 | AC-006 (evento del dictamen, total y rutas) se cumple ahora también en el tercer descarte. AC-008 (bloqueo al tercero sin rondas ni espera) se mantiene: el evento extra no pasa por `LIMITS` ni por `escalate`. AC-012 (aviso informativo de crecimiento, una vez por umbral) se cumple con los dos umbrales y sin pérdida del checkpoint |
| Seguridad y privacidad | El evento nuevo usa `dirty_event`, que recorta rutas y pasa por `record` (`stream.clean`, 420). Sin rutas personales, correos, tokens ni identificadores de sesión en el diff. Sin cambios de montajes, red ni permisos |
| Estado de la tarea | `tasks.md` T008 en `IN_QA`, campo `Commit` con `92f9de0b9240` (contenido en HEAD) y casilla sin marcar, como corresponde antes de esta revisión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/006-estabilidad-qa/spec.md` (Aclaraciones), `specs/006-estabilidad-qa/plan.md:105` y `specs/006-estabilidad-qa/tasks.md` (campo `Commit` de T004, T005 y T006) | SPEC-006-FR-008, DoD 11 (trazabilidad) | Dos decisiones de T008 solo constan en el mensaje del commit y no en los artefactos, aunque AGENTS.md pide registrar las decisiones en `spec.md` o `plan.md`. Una es que el bloqueo cita tres rutas y no cinco para que el evento conserve su frase final dentro de 420 caracteres (R1-03 pedía anotar el motivo). La otra es que los campos `Commit` de T004 a T006 no citan `0605f27`, `1d4b603` y `6b2dfd7` porque `tests/test_docs.py` lo impide (R1-04 pedía que figuraran). Un lector que parta de la tarea no ve que esas correcciones existen ni por qué faltan. El `CHANGELOG.md` sí las cita, así que es una carencia menor y de trazabilidad, no de comportamiento | Añadir en las aclaraciones de `spec.md` o en `plan.md` una línea con ambos motivos y, si se quiere, citar las tres correcciones en el cuerpo de T004, T005 y T006 fuera del campo `Commit` (por ejemplo, en `Evidencias`). Es un cambio administrativo: no invalida esta aprobación |

### Limitaciones

- No se ejecutaron pruebas con inferencia real ni se probó un repositorio de más de 1 GiB: los umbrales se reducen con `patch` en las pruebas, como en las rondas anteriores. No bloquea.
- No se comprobó con un `git count-objects` realmente fallido: el fallo se simula con `patch` sobre `store_bytes` (lo que pide la aceptación de T008). No bloquea.
- No se revisó el servicio instalado, que ejecuta código anterior hasta que se actualice. No bloquea.
- Las mutaciones se aplicaron en un worktree temporal y no se conservan. Los números de línea de `core/office.py` son los del commit revisado.
- Tras aprobar T008, la auditoría final necesita una ronda nueva, porque la ronda 1 de `final-review.md` quedó en `CHANGES_REQUESTED` sobre `4bd071f3bb0e`. Esta revisión no la sustituye.

- Veredicto: APPROVED
