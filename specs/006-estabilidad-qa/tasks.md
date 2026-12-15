# Tareas · SPEC-006

## Orden y paralelismo

T001 no depende de ninguna tarea. T002 depende de T001. T003 y T004 dependen de T002. T005 y T006 no dependen de otras tareas, pero modifican `core/office.py` igual que T001 a T004. Se implementan después para evitar conflictos, salvo que se trabaje en ramas separadas. T006 es opcional porque solo cubre un requisito SHOULD. T007 depende de T002, T003, T004 y T005 y cierra con la documentación y el registro de validación. La documentación de T006 la aporta la propia T006.

## Implementación

### [x] T001 — Clasificar todas las diferencias de la copia de QA

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-001, SPEC-006-FR-002, SPEC-006-NFR-002
- Criterios asociados: SPEC-006-AC-001, SPEC-006-AC-002, SPEC-006-AC-014
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_session_integrity.py`
- Implementación: sustituir `changed_review_file` por `changed_review_files`, que recorre el índice con los mismos controles de ruta y de enlaces y devuelve todas las diferencias como pares `(ruta, clase)`. Devolver `Change(path, kind)`. Añadir la constante `TRACKING` con las extensiones de documentación e imagen, sin `.txt`. Con el parámetro `tolerate`, que es verdadero solo si la entrega tiene comando de comprobación, los cambios de contenido de archivos regulares con el mismo tipo y permiso de ejecución y una extensión de `TRACKING`, comparada sin distinguir mayúsculas, son de seguimiento. El resto, y todo si `tolerate` es falso, es de producto o pruebas. La ruta con `..` o absoluta sigue lanzando `Halt`. Ordenar las diferencias con las de producto o pruebas primero y limitar la lista conservada a 200 con su total.
- Aceptación: una prueba con `NOTAS.md`, `captura.png`, `requirements.txt` y `src/a.ts` modificados obtiene las cuatro rutas, con `.txt` y `src/a.ts` como producto o pruebas. El borrado, el enlace simbólico, el cambio de permiso y la carpeta enlazada de un documento son de producto o pruebas. El índice con `..` produce `Halt` y ninguna lectura sigue el enlace.
- Validación: `python3 -m unittest discover -s tests -p "test_session_integrity.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: 9874f87febac
- QA: [reviews/T001-review.md](reviews/T001-review.md)

### [x] T002 — Conservar el dictamen cuando solo cambia el seguimiento

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-003, SPEC-006-FR-004, SPEC-006-FR-005
- Criterios asociados: SPEC-006-AC-003, SPEC-006-AC-004, SPEC-006-AC-005, SPEC-006-AC-006, SPEC-006-AC-015
- Dependencias: T001
- Archivos: `core/office.py`, `tests/test_session_integrity.py`
- Implementación: en `Office.execute`, descartar el dictamen (`QA_DIRTY`) solo si alguna diferencia es de producto o pruebas y guardar en `out` la lista, el total y el dictamen descartado. Si todas son de seguimiento, conservar el resultado y anotar `qa_tracking`. Añadir `dirty_event`, que compone el dictamen, el total y hasta cinco rutas recortadas a 50 caracteres con las de producto o pruebas primero, y `dirty_hint`, que compone las rutas y la orden de no modificarlas para la nota de «Continuidad o defecto anterior», sin el dictamen. En `Office.finish`, registrar con `dirty_event` el descarte y el evento de los archivos de seguimiento modificados. Conservar la prueba existente de descarte por una prueba versionada.
- Aceptación: un `OK` con solo un documento y una imagen modificados aprueba la tarea tras la comprobación, sin cambiar el HEAD ni el original. Un `FAIL` en la misma situación pasa a corrección. Un `OK` con un archivo de pruebas modificado no ejecuta la comprobación y deja la tarea en QA sin sesión. Sin comando de comprobación, un documento modificado descarta el dictamen. El evento de un descarte con siete rutas, una de ellas larga, indica el dictamen, el total y cinco rutas recortadas, y cabe en 420 caracteres.
- Validación: `python3 -m unittest discover -s tests -p "test_session_integrity.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: b70b7005987d, a1143102a847
- QA: [reviews/T002-review.md](reviews/T002-review.md)

### [x] T003 — Endurecer el encargo de QA y trasladar las rutas modificadas

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-005, SPEC-006-FR-006, SPEC-006-FR-007
- Criterios asociados: SPEC-006-AC-006, SPEC-006-AC-007
- Dependencias: T002
- Archivos: `core/office.py`, `tests/test_session_integrity.py`
- Implementación: sustituir en `brief` la frase del bloque `memo` de QA por el párrafo definido en el plan y colocarlo antes de «Respeta las instrucciones locales». Debe aplicarse al encargo ordinario y a la auditoría final. Verificar que `dirty_hint` llega al encargo de la sesión siguiente con las cinco rutas y la orden de no modificarlas, y que no nombra el dictamen descartado.
- Aceptación: el encargo de una revisión ordinaria y el de una auditoría contienen la orden, nombran relevos, decisiones, evidencias y notas e indican que prevalece sobre las instrucciones del proyecto. Tras un descarte, el encargo siguiente contiene las rutas y la orden, y no el dictamen.
- Validación: `python3 -m unittest discover -s tests -p "test_session_integrity.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes y los fragmentos del encargo comprobados por la prueba, con datos sintéticos.
- Commit: 8374886cfec3
- QA: [reviews/T003-review.md](reviews/T003-review.md)

### [x] T004 — Contar los descartes consecutivos y bloquear al tercero

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-008, SPEC-006-NFR-001
- Criterios asociados: SPEC-006-AC-008, SPEC-006-AC-009, SPEC-006-AC-013
- Dependencias: T002
- Archivos: `core/office.py`, `tests/test_qa_recovery.py`
- Implementación: añadir `DIRTY_LIMIT = 3`, el campo opcional `dirty` (`count` e `identity`, con `delivery_identity`) y `dirty_count`, que lo lee con tolerancia. En `Office.finish`, sumar un descarte por cada `QA_DIRTY` y, al llegar al límite, convertir el resultado en `HALT` con `dirty_halt`, un motivo que nombra la causa y las rutas. Reiniciar el contador ante un dictamen utilizable (`OK`, `DONE`, `FAIL`, `GATE`, `QA_GATE`), una identidad distinta (HEAD, criterio o comando), **Desbloquear** y **Reanudar** sobre las tareas que reactiva. Los resultados sin dictamen ni suman ni reinician. No tocar `LIMITS`, `ROUNDS` ni `escalate`.
- Aceptación: tres descartes con rutas distintas bloquean la tarea sin programar ronda de recuperación y otra tarea elegible se puede elegir. Dos descartes y un dictamen utilizable reinician el contador, igual que editar el criterio, **Desbloquear** y **Reanudar** sobre una tarea bloqueada. Dos descartes con un `SILENT` sin cambios de producto entre ellos bloquean al tercero. Una sesión sin recibo que modificó un archivo de pruebas suma un descarte. El contador se conserva tras recargar el estado. Un estado sin los campos se carga y se completa una revisión.
- Validación: `python3 -m unittest discover -s tests -p "test_qa_recovery.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: 3fc9950c9c3c
- QA: [reviews/T004-review.md](reviews/T004-review.md)

### [x] T005 — Aligerar el `.git` de las copias de revisión y de comprobación

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-009, SPEC-006-NFR-003
- Criterios asociados: SPEC-006-AC-010, SPEC-006-AC-011
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_qa_copies.py`
- Implementación: añadir `copy_repository(work, dest, ignore)` y las constantes `LIGHT_LIMIT` (1 GiB) y `LIGHT_DEPTH` (2). Medir el almacén de objetos. Por encima del umbral y sin submódulos, `.git` que no sea carpeta, `alternates` ni `shallow`, copiar el árbol sin `.git` y construir una vez por ejecución un `.git` con `git clone --depth 2 --no-local --no-checkout file://…`, con el `config`, el índice y `info/exclude` del original y sin `refs/remotes`. Ante cualquier fallo, borrar lo parcial, registrar el motivo y usar `shutil.copytree`. Usar la función en las dos copias de `execute` y de `check_delivery`.
- Aceptación: con el umbral reducido por `patch`, un repositorio temporal con 5 commits da una copia cuyo `.git` tiene como máximo dos commits, `git status --porcelain` vacío y `git diff HEAD~1 --stat` operativo, y el tamaño de `.git` difiere en menos de un 5 % o 1 MiB con 25 commits anteriores de contenido aleatorio y no supera 2,5 veces los archivos versionados de HEAD más 5 MiB. Una ruta con espacios funciona, `packed-refs` no conserva referencias remotas y el índice de cada copia es el del original en ese momento. Con `core.fileMode=false` en el original, `git status --porcelain` sigue vacío. Un repositorio con submódulo o un fallo simulado de `git clone` usa la copia completa y la revisión continúa. Por debajo del umbral la copia es idéntica a la actual.
- Validación: `python3 -m unittest discover -s tests -p "test_qa_copies.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes y tamaño de `.git` de las copias de la prueba en el mensaje del commit.
- Commit: b4c5580ea9d1
- QA: [reviews/T005-review.md](reviews/T005-review.md)

### [x] T006 — Avisar del crecimiento del repositorio gestionado

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-010
- Criterios asociados: SPEC-006-AC-012
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`
- Implementación: medir en `execute` el aumento de bytes del almacén (`git count-objects -v` antes y después del `checkpoint` del turno, que conserva su firma), guardarlo en `out["growth"]` y registrar en `Office.finish` un evento `git` si supera `GROWTH_LIMIT` (128 MiB) o el total supera 2 GiB, una vez por tarea y umbral, anotado en el campo opcional `growth_warned`. El texto explica que lo causan los binarios que las pruebas del proyecto regeneran y versionan. Documentar el aviso en `docs/architecture/orchestration.md`.
- Aceptación: con los umbrales reducidos por `patch`, un checkpoint que añade más datos registra el aviso con el aumento y el total, y un segundo checkpoint de la misma tarea no lo repite.
- Validación: `python3 -m unittest discover -s tests -p "test_qa_copies.py" -v` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: ad351fe71b1c
- QA: [reviews/T006-review.md](reviews/T006-review.md)
- Obligatoria: no

### [x] T007 — Documentar el comportamiento y registrar la validación

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-003, SPEC-006-FR-008, SPEC-006-FR-009
- Criterios asociados: SPEC-006-AC-003, SPEC-006-AC-008, SPEC-006-AC-010
- Dependencias: T002, T003, T004, T005
- Archivos: `docs/architecture/recovery.md`, `docs/architecture/orchestration.md`, `docs/architecture/sandbox-and-security.md`, `docs/development/validation.md`, `CHANGELOG.md`
- Implementación: describir en `recovery.md` el descarte por cambios de producto o pruebas, el contador y el bloqueo al tercer descarte, y en `orchestration.md` el paso de `changed_review_files` y la copia ligera. Actualizar `sandbox-and-security.md` en lo relativo a las copias de revisión. Añadir a `validation.md` la validación de SPEC-006 con sus límites (sin inferencia real) y una línea al `CHANGELOG.md`. Cada dato queda en un solo documento y los demás lo enlazan.
- Aceptación: cada documento describe el comportamiento implementado, `./custodia test` pasa, incluida `tests/test_docs.py`, y ningún documento copia el texto de otro.
- Validación: `./custodia test`
- Evidencias: salida de la validación y la lista de documentos modificados en el mensaje del commit.
- Commit: 1f4efbe3b2ef, 51220bd770d7
- QA: [reviews/T007-review.md](reviews/T007-review.md)

### [x] T008 — Atender los hallazgos de la auditoría final

- Estado: VERIFIED
- Requisitos: SPEC-006-FR-005, SPEC-006-FR-008, SPEC-006-FR-010
- Criterios asociados: SPEC-006-AC-006, SPEC-006-AC-008, SPEC-006-AC-012
- Dependencias: T004, T006
- Archivos: `core/office.py`, `tests/test_qa_recovery.py`, `tests/test_qa_copies.py`, `specs/006-estabilidad-qa/plan.md`, `specs/006-estabilidad-qa/data-model.md`, `CHANGELOG.md`
- Implementación: R1-01 (HIGH): en `Office.finish`, al convertir el tercer `QA_DIRTY` en `HALT`, registrar también el evento `dirty_event` con el dictamen descartado, el total y las rutas, además del motivo del bloqueo. R1-02 (MEDIUM): evaluar por separado los umbrales `delta` y `total` y avisar de cada uno una vez por tarea, en el mismo evento si coinciden. R1-05 (LOW): proteger la medición de `store_bytes` de `execute` para que un fallo de Git no pierda el HEAD guardado. R1-03 y R1-04 (LOW): el plan y el modelo de datos citan tres rutas en el motivo del bloqueo, y el `CHANGELOG.md` incluye `6b2dfd7`.
- Aceptación: el tercer descarte deja en el historial el dictamen perdido (`OK` o `FAIL`), el total de archivos y las rutas, y el bloqueo con su motivo. Un checkpoint que supera a la vez el aumento y el total avisa de los dos umbrales y no repite ninguno en una segunda ejecución. Un fallo simulado de `git count-objects` no impide guardar el checkpoint ni continuar la tarea. Los documentos citan tres rutas.
- Validación: `python3 -m unittest discover -s tests -p "test_qa_recovery.py" -v`, `python3 -m unittest discover -s tests -p "test_qa_copies.py" -v` y `./custodia test`
- Evidencias: salida de las tres órdenes en el mensaje del commit.
- Commit: 92f9de0b9240
- QA: [reviews/T008-review.md](reviews/T008-review.md)
