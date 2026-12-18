# Tareas · SPEC-014

## Orden y paralelismo

T002 depende de T001. Ambas modifican `tests/live_review.py` y `tests/test_review_cost.py`, de modo que no se ejecutan en paralelo.

## Implementación

### [x] T001 — Aislar la evidencia que recibe la persona clasificadora

- Estado: VERIFIED
- Requisitos: SPEC-014-FR-001, SPEC-014-NFR-001
- Criterios asociados: SPEC-014-AC-001
- Dependencias: ninguna
- Archivos: `tests/live_review.py`, `tests/test_review_cost.py`, `docs/development/testing.md`
- Implementación: documentar la vista ciega y su límite, segmentar el recibo con etiquetas autorizadas, conservar las expresiones funcionales, invalidar los casos ambiguos sin citar el texto y mantener el vínculo privado con la permutación.
- Aceptación: los tres textos del problema, sus variantes en mayúsculas y los casos ambiguos no llegan al clasificador. El paso sobre un límite bajo se conserva y el resultado no depende del orden de los datos.
- Validación: `python3 -m unittest discover -s tests -p test_review_cost.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: d1ab1b995f26, effacc8afd35
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Decidir entre alternativas elegibles con una regla reproducible

- Estado: VERIFIED
- Requisitos: SPEC-014-FR-002, SPEC-014-FR-003, SPEC-014-FR-004, SPEC-014-FR-005, SPEC-014-NFR-001
- Criterios asociados: SPEC-014-AC-002, SPEC-014-AC-003, SPEC-014-AC-004, SPEC-014-AC-005, SPEC-014-AC-006
- Dependencias: T001
- Archivos: `tests/live_review.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: comparar las elegibles por calidad, tiempo y tokens con aritmética exacta, validar los tokens, publicar la cobertura de planes y la razón de decisión, y documentar las reglas vigentes.
- Aceptación: la matriz de falsos OK la gana uniforme, los conflictos conservan la vigente, la ausencia de un dato no favorece a nadie y la simulación original mantiene su recomendación y su advertencia.
- Validación: `python3 -m unittest discover -s tests -p test_review_cost.py`, `python3 tests/live_review.py --simulate` y `./custodia test`
- Evidencias: resultados de las pruebas y de la simulación en el commit y en el registro de validación.
- Commit: 1a3695ae1305
- QA: [APPROVED](reviews/T002-review.md)
