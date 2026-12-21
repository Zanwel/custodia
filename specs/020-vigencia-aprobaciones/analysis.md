# Análisis · SPEC-020

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 7: seis funcionales y uno no funcional |
| Requisitos con criterio de aceptación | 7 de 7 |
| Requisitos con tarea | 7 de 7 |
| Criterios con tarea | 6 de 6 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan aplica la lista de cambios no invalidantes de la política de QA con los campos que el registro de QA del flujo permite actualizar, entre ellos `- Bloqueo:`. El estado de `spec.md` es el estado de la política y la versión es un ajuste de versionado. La decisión de informar sin bloquear consta en las aclaraciones y en las alternativas del plan. T002 modifica `specs/workflow.md`, documento normativo, dentro del alcance declarado por FR-005.

## Dependencias

T002 depende de T001. La especificación no depende de otras. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | LOW | El alcance de una tarea depende de que `Archivos` use comillas invertidas | El plan define la equivalencia de «ambos README», FR-006 trata el alcance vacío como error y T002 documenta el formato |

Ronda 1 de revisión. R1-01: FR-003, el plan y este análisis citan la política y el registro de QA. R1-02: el filtro de `tasks.md` cubre el archivo entero en las revisiones de especificación y auditoría, y FR-001 define el alcance de la auditoría. R1-03: FR-006 y AC-006 cubren los errores y el código 2, y T001 los incluye. R1-04: la suposición está confirmada con el historial. R1-05: FR-001 y el plan usan la última ronda si es `APPROVED`. R1-06: los casos límite y el plan cubren carpetas, borrados, renombrados, fusiones, alcance vacío y versionado. R1-07: la prueba sobre el repositorio real solo afirma duración e inmutabilidad.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
