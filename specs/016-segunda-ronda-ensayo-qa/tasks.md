# Tareas · SPEC-016

## Orden y paralelismo

T001 a T004 son secuenciales: comparten `tests/review_trial.py`, `tests/live_review.py` y las pruebas. T005 y T006 son operativas: T005 exige el motor libre y la autorización del responsable, T006 exige a la persona clasificadora.

## Implementación

### [ ] T001 — Recibo estructurado y saneado tolerante

- Estado: PENDING
- Requisitos: SPEC-016-FR-001, SPEC-016-FR-002
- Criterios asociados: SPEC-016-AC-001
- Dependencias: ninguna
- Archivos: `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `tests/test_review_cost.py`
- Implementación: ajustar el encargo y el recibo canónico, y hacer que `sanitize` descarte los segmentos con pistas o sin etiqueta y declare presentable un recibo que conserve Criterio y Pasos.
- Aceptación: con notas simuladas, el recibo solo contiene la primera frase de cada campo, los segmentos con pistas se descartan, el resultado es igual para las tres variantes y un recibo sin Criterio o sin Pasos no es presentable.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Rechazo no presentable inconcluso y cota de simetría

- Estado: PENDING
- Requisitos: SPEC-016-FR-003, SPEC-016-FR-004
- Criterios asociados: SPEC-016-AC-002
- Dependencias: T001
- Archivos: `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `tests/test_review_cost.py`
- Implementación: contar el rechazo no presentable como revisión inconclusa en el denominador, calcular la proporción de presentables por variante y cerrar sin veredicto si no llega a dos tercios o la diferencia supera diez puntos.
- Aceptación: con matrices simuladas, la comparación es válida con menos de un tercio de no presentables y diferencia de hasta diez puntos, cierra sin veredicto en los otros casos con la causa y las proporciones, y el resultado no cambia al permutar datos y variantes.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py`, `python3 -m unittest discover -s tests -p test_review_cost.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Parar y reanudar en la clasificación

- Estado: PENDING
- Requisitos: SPEC-016-FR-005, SPEC-016-FR-006
- Criterios asociados: SPEC-016-AC-003
- Dependencias: T002
- Archivos: `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`
- Implementación: detener el ensayo antes del veredicto con código 1 y el número de recibos pendientes cuando falta la clasificación, reanudar leyendo las respuestas por entrada estándar sin repetir mediciones y declarar no citable la clasificación provisional.
- Aceptación: con un `Office` simulado, un ensayo completo sin entrada cierra con código 1, informa de los pendientes y conserva el estado; con las respuestas se reanuda sin ninguna medición nueva y emite el veredicto, y con clasificación provisional se declara no citable.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T004 — Documentar el tratamiento y el contrato

- Estado: PENDING
- Requisitos: SPEC-016-FR-006, SPEC-016-FR-007
- Criterios asociados: SPEC-016-AC-003, SPEC-016-AC-004
- Dependencias: T003
- Archivos: `docs/development/testing.md`, `docs/development/validation.md`, `specs/008-revision-eficiente/contracts/ensayo.md`
- Implementación: describir el recibo estructurado, la cota de simetría, la parada y reanudación y el cambio del contrato de SPEC-008, sin copiar su texto.
- Aceptación: la documentación coincide con el comportamiento y `./custodia test` pasa, incluida la suite de documentos.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: pendiente
- QA: pendiente

## Operativas

### [ ] T005 — Ejecutar la medición real hasta la clasificación

- Estado: PENDING
- Requisitos: SPEC-016-FR-007, SPEC-016-NFR-001
- Criterios asociados: SPEC-016-AC-004
- Dependencias: T004
- Archivos: `docs/development/validation.md`
- Implementación: con la autorización expresa registrada en las aclaraciones, hacer un piloto de recibos, ejecutar la medición completa con el motor libre y detenerla en la clasificación.
- Aceptación: cobertura completa de 360 revisiones y 24 planes, la proporción de presentables por variante cumple la cota o el ensayo cierra con su causa, y el estado queda esperando clasificación.
- Validación: comprobaciones de cobertura del propio ensayo y `./custodia test`
- Evidencias: agregados de cobertura y proporciones en el registro de validación, sin recibos ni sesiones.
- Commit: pendiente
- QA: pendiente

### [ ] T006 — Clasificar y registrar el resultado

- Estado: PENDING
- Requisitos: SPEC-016-FR-005, SPEC-016-FR-006, SPEC-016-FR-007
- Criterios asociados: SPEC-016-AC-003, SPEC-016-AC-004
- Dependencias: T005
- Archivos: `docs/development/validation.md`
- Implementación: reanudar con las respuestas de la persona por entrada estándar, obtener el veredicto o el cierre sin veredicto y registrarlo con la cobertura, los agregados, las proporciones y los límites.
- Aceptación: el registro contiene el resultado citable o el cierre con su causa, sin contenidos de sesión, y una revisión independiente lo aprueba.
- Validación: `./custodia test`
- Evidencias: registro de validación actualizado.
- Commit: pendiente
- QA: pendiente
