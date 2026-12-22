# Tareas · SPEC-025

## Orden y paralelismo

T001 no depende de ninguna tarea. T002 depende de T001 porque ambas cambian `run`. T003 no depende de otras tareas. T004 depende de T003 y T005 de T004. T006 no depende de otras tareas. T007 depende de T001, T002, T003, T004 y T006. T005 es opcional porque solo cubre un requisito SHOULD. T001 y T002 pueden avanzar en paralelo con T003 a T006 en otro worktree. T003 a T006 comparten `core/office.py` y se implementan en serie.

## Implementación

### [x] T001 — Vigilar las esperas activas sin cortarlas

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-001, SPEC-025-FR-002, SPEC-025-FR-003, SPEC-025-FR-004
- Criterios asociados: SPEC-025-AC-001, SPEC-025-AC-002, SPEC-025-AC-003, SPEC-025-AC-004, SPEC-025-AC-005, SPEC-025-AC-006
- Dependencias: ninguna
- Archivos: `core/sandbox.py`, `tests/test_core.py`, `tests/test_transport.py`, `docs/architecture/recovery.md`, `docs/integrations/coding-agents.md`
- Implementación: aplicar el apartado 1 del diseño de `plan.md` en `Reply`, `Watchdog` y `run`. Añadir una prueba de transporte con OpenCode instalado en la que el modelo simulado lanza una orden breve en segundo plano y termina con un recibo válido. Actualizar la tabla del vigilante, el párrafo de los 40 minutos y los eventos que se leen.
- Aceptación: con reloj simulado, una espera activa supera los límites de 40 y 60 minutos, una dormida con picos de `opencode` se corta a los 15 y la inferencia sin acciones y la espera tras un recibo se cortan a los 40. Un trabajo de procesos cortos cuenta como activo. La prueba de transporte comprueba que el consumo de OpenCode instalado queda fuera de la medida.
- Validación: `PYTHONPATH=tests python3 -m unittest test_core test_transport` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: ca13674
- QA: [reviews/T001-review.md](reviews/T001-review.md)

### [x] T002 — Separar los límites de silencio y duración de una comprobación

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-005
- Criterios asociados: SPEC-025-AC-007
- Dependencias: T001
- Archivos: `core/sandbox.py`, `tests/test_core.py`, `tests/test_audit.py`, `docs/architecture/recovery.md`
- Implementación: aplicar el apartado 2 del diseño. Las pruebas reducen `CHECK_SILENCE` y `CHECK_CAP` a pocos segundos. Añadir en `tests/test_audit.py` una prueba nueva del límite sin acciones de los agentes de nube, que hoy no tiene ninguna. Documentar los límites y recomendar comandos que escriban su avance, sin `tail` al final.
- Aceptación: los cuatro casos de AC-007 terminan con su resultado y su motivo. Un lector de nube sin acciones se corta con su propio límite aunque reciba eventos.
- Validación: `PYTHONPATH=tests python3 -m unittest test_core test_audit` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: bcb14c0
- QA: [reviews/T002-review.md](reviews/T002-review.md)

### [x] T003 — Guardar la evidencia de la comprobación superada

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-006, SPEC-025-FR-008, SPEC-025-NFR-003
- Criterios asociados: SPEC-025-AC-008, SPEC-025-AC-011, SPEC-025-AC-016
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_long_checks.py`, `tests/test_audit.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `docs/reference/glossary.md`
- Implementación: aplicar el apartado 3 del diseño y las transiciones de `data-model.md`, con `valid_checked`. Actualizar el orden que fija `test_lock_during_independent_check_qa_and_checkpoint`. Añadir a `Growth` un caso con una entrega `OK` con comando. Añadir una prueba del fallo del segundo checkpoint, otra de una excepción no prevista en `sandbox.check` y otra de una interrupción, todas con el turno siguiente. Documentar el nuevo orden de los pasos 3 y 4 y el significado de la etiqueta.
- Aceptación: DEV y FIX comprueban una copia limpia del checkpoint y guardan los siete campos. Un cambio durante la comprobación, la acción `edit` y una entrega posterior fallida dejan la tarea sin evidencia. Los avisos de crecimiento y de imágenes se conservan, y un corte durante la comprobación adopta el checkpoint. Tras un fallo posterior al primer checkpoint, el HEAD registrado coincide con el del repositorio y el turno siguiente llega a QA.
- Validación: `PYTHONPATH=tests python3 -m unittest test_long_checks test_audit test_qa_copies` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: e6db69b
- QA: [reviews/T003-review.md](reviews/T003-review.md)

### [x] T004 — Reutilizar la comprobación en la revisión ordinaria

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-007, SPEC-025-FR-008, SPEC-025-FR-009, SPEC-025-NFR-002
- Criterios asociados: SPEC-025-AC-009, SPEC-025-AC-010, SPEC-025-AC-015
- Dependencias: T003
- Archivos: `core/office.py`, `tests/test_long_checks.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`
- Implementación: aplicar el apartado 4 del diseño con `reusable_check`. Probar por separado cada condición: auditoría, modo vigilancia, commit, comando, pantalla, versión, duración, caducidad, fecha futura y evidencia mal formada. Documentar cuándo se reutiliza.
- Aceptación: con evidencia válida la tarea se aprueba sin llamar a `sandbox.check` y el historial cita el registro y la duración. En los demás casos la comprobación se ejecuta y decide.
- Validación: `PYTHONPATH=tests python3 -m unittest test_long_checks test_qa_recovery` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: ffd499b, bac9f62
- QA: [reviews/T004-review.md](reviews/T004-review.md)

### [x] T005 — Avisar al revisor de la comprobación ya superada

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-010
- Criterios asociados: SPEC-025-AC-012
- Dependencias: T004
- Archivos: `core/office.py`, `tests/test_long_checks.py`, `docs/architecture/orchestration.md`
- Implementación: añadir `reuse_order` a `brief` y `nudge`, según el apartado 5 del diseño.
- Aceptación: el aviso aparece en el encargo y en la continuación solo con una evidencia reutilizable.
- Validación: `PYTHONPATH=tests python3 -m unittest test_long_checks` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: 09f265f
- QA: [reviews/T005-review.md](reviews/T005-review.md)
- Obligatoria: no

### [x] T006 — Precisar las herramientas en el encargo

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-011, SPEC-025-FR-012
- Criterios asociados: SPEC-025-AC-013
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_core.py`, `tests/test_transport.py`, `docs/reference/agent-environment.md`
- Implementación: añadir `TOOLS_ORDER` y cambiar `QA_ORDER`, según el apartado 5 del diseño. La prueba de transporte comprueba que los seis nombres citados están entre las herramientas que anuncia OpenCode instalado.
- Aceptación: los encargos de DEV, FIX, QA y auditoría contienen las tres indicaciones y los nombres citados están entre los anunciados.
- Validación: `PYTHONPATH=tests python3 -m unittest test_core test_transport` y `./custodia test`
- Evidencias: salida de las dos órdenes en el mensaje del commit.
- Commit: 9059053
- QA: [reviews/T006-review.md](reviews/T006-review.md)

### [x] T007 — Validar el conjunto y registrar los límites

- Estado: VERIFIED
- Requisitos: SPEC-025-FR-005, SPEC-025-FR-007, SPEC-025-FR-009, SPEC-025-NFR-001
- Criterios asociados: SPEC-025-AC-007, SPEC-025-AC-009, SPEC-025-AC-014
- Dependencias: T001, T002, T003, T004, T006
- Archivos: `tests/test_long_checks.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: añadir una prueba que recorra DEV, QA y aprobación con `sandbox.check` real y `REUSE_MIN` reducido, y que cuente las ejecuciones del comando. Añadir el área a la tabla de cobertura y registrar resultados y límites, incluido que no se ha usado inferencia real.
- Aceptación: el comando completo se ejecuta una vez con evidencia y dos sin ella. `git diff` desde la base no muestra cambios en `profile`, `isolated` ni `core/net.py`.
- Validación: `PYTHONPATH=tests python3 -m unittest test_long_checks`, `git diff main -- core/net.py`, `git diff main -- core/sandbox.py` y `./custodia test`
- Evidencias: salida de las órdenes en el mensaje del commit.
- Commit: 570aba0
- QA: [reviews/T007-review.md](reviews/T007-review.md)
