# Análisis · SPEC-021

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 9: seis funcionales y tres no funcionales |
| Requisitos con criterio de aceptación | 9 de 9 |
| Requisitos con tarea | 9 de 9 |
| Criterios con tarea | 6 de 6 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

FR-006 y el plan fijan el criterio de saturación antes de medir. La decisión de no usar el conjunto en SPEC-016 ni en el ensayo completo consta en las aclaraciones y coincide con el fuera de alcance. El contrato del ensayo de SPEC-008 no cambia, porque el piloto es una herramienta aparte.

## Dependencias

T001, T002 y T003 son secuenciales. La especificación depende de SPEC-008 y SPEC-010, verificadas. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | LOW | El umbral del 20 % es una decisión previa sin datos | Se fija antes del piloto para evitar ajustarlo a los resultados. Una especificación posterior puede revisarlo |
| AN-02 | LOW | Parametrizar la sesión cambia la huella del ensayo de SPEC-016 | SPEC-016 no tiene estado guardado. El plan fija integrar antes o después de su ejecución, nunca durante |

Ronda 1 de revisión. R1-01, R1-03, R1-04 y R1-05: el conjunto nuevo no entra en la matriz; tiene su propio piloto con la interfaz de `review_cases.py`, `expected` para K y una sesión parametrizada, sin tocar `live_review.py`. R1-02: el plan fija `visual`, `qa`, `audit` y `mode`. R1-06: FR-005, FR-006 y el plan definen el piloto, las inconclusas, la puntuación por oráculo y su sesgo. R1-07: FR-006 habla de tasa de errores con 40 revisiones, y el riesgo de ruido consta en el plan. R1-08: AC-005 comprueba la invariante. R1-09: AN-02 y la compatibilidad del plan tratan la integración con SPEC-016.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
