# Tareas · SPEC-021

## Orden y paralelismo

Secuenciales: T002 usa las familias de T001 y T003 comparte `tests/review_trial.py` con T002.

### [ ] T001 — Crear las familias G a K con sus oráculos

- Estado: PENDING
- Requisitos: SPEC-021-FR-001, SPEC-021-FR-002, SPEC-021-FR-003, SPEC-021-NFR-001
- Criterios asociados: SPEC-021-AC-001
- Dependencias: ninguna
- Archivos: `tests/review_hard_cases.py`, `tests/test_review_trial.py`
- Implementación: contrato `HardInstance`, familias G a K con instancia de referencia y nueva, atributos fijados y verificación del par según el plan.
- Aceptación: `verify` se cumple en las diez instancias, con K aprobando ambas entregas, y los atributos son iguales en las dos entregas de cada par.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Seleccionar el conjunto en el banco

- Estado: PENDING
- Requisitos: SPEC-021-FR-004, SPEC-021-NFR-002
- Criterios asociados: SPEC-021-AC-002, SPEC-021-AC-004
- Dependencias: T001
- Archivos: `tests/live_review.py`, `tests/review_trial.py`, `tests/test_review_trial.py`, `tests/test_review_cost.py`
- Implementación: opción `--set`, conjunto en la huella del estado y en los resultados, puntuación de la entrega alternativa y saneado de los recibos de G a K.
- Aceptación: el modo simulado da los mismos resultados que antes con el conjunto original, los estados no se reanudan con otro conjunto y los recibos sintéticos de G a K no revelan variante ni oráculo.
- Validación: `PYTHONPATH=. python3 tests/live_review.py --simulate`, `PYTHONPATH=. python3 tests/live_review.py --simulate --set dificil`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Fijar el criterio de saturación y documentar los conjuntos

- Estado: PENDING
- Requisitos: SPEC-021-FR-005
- Criterios asociados: SPEC-021-AC-003
- Dependencias: T002
- Archivos: `tests/review_trial.py`, `tests/test_review_trial.py`, `specs/008-revision-eficiente/contracts/ensayo.md`, `docs/development/testing.md`, `specs/roadmap.md`
- Implementación: función del criterio del plan aplicada a los resultados del piloto, contrato del ensayo con el conjunto y la saturación, guía de pruebas y estado de la propuesta en el roadmap.
- Aceptación: pilotos sintéticos saturados y aptos se clasifican según el umbral del plan, y la documentación coincide con las opciones.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente
