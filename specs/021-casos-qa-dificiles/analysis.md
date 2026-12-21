# Análisis · SPEC-021

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 7: cinco funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 7 de 7 |
| Requisitos con tarea | 7 de 7 |
| Criterios con tarea | 4 de 4 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan fija el umbral de saturación que FR-005 exige definir antes de medir. La decisión de no usar el conjunto en SPEC-016 consta en las aclaraciones y coincide con el fuera de alcance. T003 amplía el contrato del ensayo de SPEC-008, ya cerrada, desde esta especificación vinculada, como prevé la política de QA.

## Dependencias

T001, T002 y T003 son secuenciales. La especificación depende de SPEC-008 y SPEC-010, verificadas. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | LOW | El umbral del 20 % es una decisión previa sin datos | Se fija antes del piloto para evitar ajustarlo a los resultados. Una especificación posterior puede revisarlo |

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
