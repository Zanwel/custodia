# Tareas · SPEC-021

## Orden y paralelismo

Secuenciales: T002 usa las familias de T001 y T003 documenta la herramienta de T002.

### [x] T001 — Crear las familias G a K con sus oráculos

- Estado: VERIFIED
- Requisitos: SPEC-021-FR-001, SPEC-021-FR-002, SPEC-021-FR-003, SPEC-021-NFR-001, SPEC-021-NFR-002
- Criterios asociados: SPEC-021-AC-001, SPEC-021-AC-004, SPEC-021-AC-005
- Dependencias: ninguna
- Archivos: `tests/review_hard_cases.py`, `tests/test_review_hard_cases.py`
- Implementación: contrato `HardInstance`, familias G a K con instancia de referencia y nueva, atributos fijados, `expected` y la interfaz de `review_cases.py` según el plan.
- Aceptación: `verify` se cumple en las diez instancias, con K aceptando sus dos entregas. Los atributos son iguales en las dos entregas de cada par. Ninguna copia construida contiene el oráculo ni su texto. Los recibos sintéticos y los nombres de G a K superan el saneado sin pistas.
- Validación: `python3 -m unittest discover -s tests -p test_review_hard_cases.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: 2741671ed5d9
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Crear el piloto del conjunto difícil

- Estado: VERIFIED
- Requisitos: SPEC-021-FR-004, SPEC-021-FR-005, SPEC-021-FR-006, SPEC-021-NFR-003
- Criterios asociados: SPEC-021-AC-002, SPEC-021-AC-003, SPEC-021-AC-006
- Dependencias: T001
- Archivos: `tests/review_trial.py`, `tests/hard_pilot.py`, `tests/test_hard_pilot.py`
- Implementación: `seed` con fuente de casos y `session` extraída de `review`, sin cambiar `review`. Piloto con calendario, puntuación, criterio, estado reanudable y modos simulado y local según el plan.
- Aceptación: las pruebas existentes del banco y `live_review.py --simulate` dan los mismos resultados. Los pilotos simulados se clasifican como apto, saturado o sin veredicto según el criterio, con el rechazo de K como error. Una reanudación no repite revisiones completas y otra huella se rechaza. Una entrada no temporal o un motor ocupado o no local cierran con código 1 sin reservar.
- Validación: `python3 -m unittest discover -s tests -p "test_*review*.py"`, `python3 -m unittest discover -s tests -p test_hard_pilot.py`, `PYTHONPATH=. python3 tests/live_review.py --simulate`, `PYTHONPATH=. python3 tests/hard_pilot.py --simulate`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: 6405fae8d4b8, c8df441e501c
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Documentar el conjunto difícil y su piloto

- Estado: VERIFIED
- Requisitos: SPEC-021-FR-006
- Criterios asociados: SPEC-021-AC-003
- Dependencias: T002
- Archivos: `docs/development/testing.md`, `specs/roadmap.md`
- Implementación: la guía de pruebas explica las familias, el piloto, sus modos, el criterio y su sesgo prudente, y que el conjunto no entra en el ensayo completo. El roadmap actualiza la propuesta.
- Aceptación: la guía coincide con las opciones, los códigos y el criterio implementados, y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: 3562674fb3f0
- QA: [revisión](reviews/T003-review.md)
