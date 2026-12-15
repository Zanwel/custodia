# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T002 (commit b70b7005987d, sus pruebas y los criterios SPEC-006-AC-003, SPEC-006-AC-004, SPEC-006-AC-005, SPEC-006-AC-006 y SPEC-006-AC-015, con SPEC-006-FR-003, SPEC-006-FR-004 y SPEC-006-FR-005). T001 ya está verificada y no forma parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_session_integrity.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 0b74c7c3a066

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 0b74c7c3a066 y el árbol está limpio: se revisa directamente |
| `git show b70b7005987d` | Tres archivos: `core/office.py`, `tests/test_session_integrity.py` y `tasks.md` (solo el estado de T002). Sin cambios fuera de alcance. Se retira `changed_review_file`, sin otros usos en el código |
| `./custodia test` | 219 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_session_integrity.py"` | 23 pruebas, OK |
| Lectura de `Office.execute` (`core/office.py:1636-1648`) y `Office.finish` (`:1762-1766`, `:1861-1870`) | `tolerate` solo con comando de la tarea o del proyecto, la misma expresión que decide la comprobación. Un cambio de producto o pruebas sustituye el resultado por `QA_DIRTY` (o `STOP` si hay parada), anula la sesión, no ejecuta la comprobación y conserva el dictamen y la lista para el evento. Si todo es de seguimiento, el resultado no cambia y se anota `qa_tracking`. `check_delivery` copia `work` (el original) a una carpeta nueva, de modo que la comprobación corre sobre una copia limpia y la del revisor se destruye con el temporal. El HEAD de QA es `p["head"]` y no hay checkpoint en QA |
| AC-003 | `test_ok_with_only_tracking_changes_is_approved_after_a_clean_check`: la tarea queda `done`, la comprobación ve `NOTAS.md` original, HEAD y archivos del original intactos, evento «2 archivos de seguimiento» y sin «descartado». Cumple |
| AC-004 | `test_fail_with_only_tracking_changes_goes_to_correction`: fase `FIX`, `qa` 1, nota del revisor, sin descarte, comprobación no ejecutada y original intacto. Cumple |
| AC-005 | `test_product_change_discards_even_with_tracking_changes` y la prueba existente de descarte por una prueba versionada: sin comprobación, fase `QA`, `retries` 1, sesión `None`, original intacto. La copia siguiente se crea de nuevo con `copytree(work)`. Cumple |
| AC-006 | `test_discard_reports_verdict_total_and_trimmed_paths_but_the_next_brief_omits_the_verdict`: siete rutas, una larga recortada con `…`, evento `FAIL · 7 archivos · …(y 2 más)` de 420 caracteres o menos, las de producto antes que `NOTAS.md`, nota con las rutas y «No los modifiques» sin el dictamen, y el encargo siguiente contiene la nota. Con la ruta más larga el evento ronda los 350 caracteres incluidos identificador y etiqueta. Cumple. La prueba usa tres rutas de producto, no dos, lo que no altera la verificación |
| AC-015 | `test_no_check_command_discards_any_change`: sin comando, `NOTAS.md` descarta el dictamen, sin comprobación, con el evento «Dictamen descartado». Cumple |
| Mutaciones en un worktree temporal (retirado después) | Detectadas por las pruebas: tolerar siempre, descartar con cualquier cambio, no ordenar producto primero, omitir el dictamen del evento, no recortar rutas, no registrar el evento de seguimiento, poner el dictamen en la nota y mostrar seis rutas |
| Sonda con datos sintéticos (`SILENT` con un documento modificado) | El historial recibe «La revisión modificó 1 archivo de seguimiento en su copia. Se descartan.» además de «Sin recibo, se pide continuar». Ver R1-02 |
| `short_path` con una ruta de 508 caracteres | Devuelve el comienzo de la ruta, no el final. Ver R1-01 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `core/office.py:283` | SPEC-006-FR-005 | `short_path` llama a `stream.clean(path, 400)` antes de recortar. `clean` conserva los primeros 400 caracteres, así que en una ruta de más de 400 caracteres el recorte por la izquierda a 50 conserva un tramo intermedio y no el final (con una ruta de 508 caracteres el resultado termina en `/d/d/`, sin el nombre del archivo). FR-005 (MUST) exige conservar el final de cada ruta. Ningún criterio de aceptación ni prueba lo cubre, y el caso es poco frecuente | Limpiar sin truncar y recortar después (por ejemplo `stream.clean(path, len(path))` y luego `text[-(limit - 1):]`), de modo que el recorte conserve siempre el final. Añadir una prueba con una ruta de más de 400 caracteres cuyo nombre final aparezca en el evento |
| R1-02 | LOW | `core/office.py:1762-1766`, `tests/test_session_integrity.py` (`test_receipt_missing_with_tracking_changes_keeps_the_silent_treatment`) | SPEC-006-FR-003 | Con un dictamen sin recibo (`SILENT`) y cambios de seguimiento, el evento «La revisión modificó N archivos de seguimiento… Se descartan.» se registra igualmente, aunque no hay dictamen conservado y la especificación dice que en ese caso el cambio de seguimiento se ignora. La frase «Se descartan» es además ambigua, porque puede leerse como descarte del dictamen. La prueba solo comprueba que no aparece «Dictamen descartado» | Registrar el evento solo si el resultado es `OK`, `DONE`, `FAIL` o `QA_GATE`, o aclarar el texto («La copia se descarta»), y ajustar la prueba para fijar el comportamiento elegido |
| R1-03 | LOW | `docs/architecture/orchestration.md:48` | SPEC-006-FR-003 | El diagrama nombra `changed_review_file`, que este commit elimina. La función ya no existe. Queda cubierto por T007, que actualiza `orchestration.md` | Confirmar que T007 sustituye el nombre por `changed_review_files`. No bloquea esta tarea |

### Limitaciones

- La cuenta de descartes consecutivos y el bloqueo (T004), el encargo de QA y la nota completa de «Continuidad o defecto anterior» (T003) y la documentación (T007) no pertenecen a T002. Solo se comprobó que la nota con rutas llega al encargo siguiente.
- No se ejecutó inferencia real: no es necesaria para T002.
- R1-02 y R1-03 son LOW y no bloquean por sí solos. R1-01 incumple un requisito MUST en un caso límite no cubierto por los criterios de aceptación, por lo que la política (`specs/qa-policy.md`, «Veredictos y severidades») impide aprobar hasta corregirlo.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T002 (commits b70b7005987d y a1143102a847, sus pruebas y los criterios SPEC-006-AC-003, SPEC-006-AC-004, SPEC-006-AC-005, SPEC-006-AC-006 y SPEC-006-AC-015, con SPEC-006-FR-003, SPEC-006-FR-004 y SPEC-006-FR-005). T001 ya está verificada y no forma parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_session_integrity.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 14963d51aac3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 14963d51aac3 y el árbol está limpio: se revisa directamente |
| `git show a1143102a847` y `git diff a1143102a847 HEAD --stat` | El commit de corrección toca `core/office.py` (tres líneas), `tests/test_session_integrity.py` y el estado de T002 en `tasks.md`. Después solo cambia `tasks.md` (estado y registro de la ronda). Sin cambios fuera de alcance |
| `./custodia test` | 221 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_session_integrity.py"` | 25 pruebas, OK |
| `short_path` con datos sintéticos | Ruta de 502 caracteres (`a/` repetido y `final-unico.ts`): 50 caracteres, empieza por `…` y termina en `final-unico.ts`. Ruta de 600 caracteres con `nombre.md` al final: conserva `…/nombre.md`. Saltos de línea y tabuladores colapsan a un espacio. Ruta vacía y ruta corta: sin cambios. Un nombre con `token=…` queda reducido a `token=[oculto]` por la redacción de `stream.clean`, comportamiento heredado que prevalece sobre la conservación del final |
| Lectura del evento de seguimiento (`core/office.py:1762-1766`) | Solo se registra con `OK`, `DONE`, `FAIL`, `GATE` o `QA_GATE`, es decir, cuando hay dictamen conservado. `QA_DIRTY` y `STOP` no pueden llevar `qa_tracking` (la rama de producto no lo asigna) y `SILENT`, `RETRY` y similares quedan fuera. El texto pasa a «Los cambios se descartan y el dictamen se conserva», sin la ambigüedad anterior |
| Comprobación de que `GATE` y `QA_GATE` son resultados reales | `GATE` se asigna en `core/office.py:1493` y se convierte en `QA_GATE` en `:1530`, de modo que la lista es coherente con los resultados posibles de QA |
| Criterios AC-003, AC-004, AC-005, AC-006 y AC-015 | Sus pruebas de la ronda 1 siguen pasando en la suite completa y el commit de corrección no modifica la lógica que las sostiene (solo `short_path` y la condición del evento). Se confirman por lectura del código y por la suite |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Estado |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `core/office.py:281-284` | SPEC-006-FR-005 | `short_path` limpia sin truncar (`stream.clean(path, len(path))`) y recorta después por la izquierda | Resuelto. La prueba `test_very_long_paths_keep_their_end` fija que una ruta de más de 400 caracteres conserva su nombre final, la longitud de 50 y el colapso de saltos de línea |
| R1-02 | LOW | `core/office.py:1762-1766`, `tests/test_session_integrity.py` | SPEC-006-FR-003 | El evento de seguimiento se registraba también sin dictamen y su texto era ambiguo | Resuelto. El evento exige un resultado con dictamen y el texto aclara qué se descarta. La prueba `test_tracking_event_needs_a_verdict` cubre el caso `SILENT` |
| R1-03 | LOW | `docs/architecture/orchestration.md:48` | SPEC-006-FR-003 | El diagrama nombraba `changed_review_file`, que ya no existe | Pendiente de T007, que actualiza `orchestration.md`. No bloquea esta tarea |

No hay hallazgos nuevos.

### Limitaciones

- La cuenta de descartes consecutivos y el bloqueo (T004), el encargo de QA y la nota completa de «Continuidad o defecto anterior» (T003) y la documentación (T007) no pertenecen a T002.
- No se ejecutó inferencia real: no es necesaria para T002.
- La prueba de rutas largas comprueba `short_path` directamente y no el evento completo con una ruta de más de 400 caracteres. Basta porque el evento compone sus rutas con esa función.
- R1-03 queda como deuda asignada a T007 y no afecta a la aceptación de T002.

- Veredicto: APPROVED
