# Análisis · SPEC-020

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 6: cinco funcionales y uno no funcional |
| Requisitos con criterio de aceptación | 6 de 6 |
| Requisitos con tarea | 6 de 6 |
| Criterios con tarea | 5 de 5 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan aplica la lista de cambios no invalidantes de la política de QA sin ampliarla. La decisión de informar sin bloquear consta en las aclaraciones y en las alternativas del plan. T002 modifica `specs/workflow.md`, documento normativo, dentro del alcance declarado por FR-005.

## Dependencias

T002 depende de T001. La especificación no depende de otras. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | LOW | El alcance de una tarea depende de que `Archivos` use comillas invertidas | El plan define la equivalencia de «ambos README» y T002 documenta el formato |

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
