# Análisis · SPEC-032

## Cobertura

Cruce de los identificadores de `spec.md` y `tasks.md`, que también comprueba `tests/test_docs.py`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 14: 12 funcionales y 2 no funcionales |
| Requisitos con criterio de aceptación | 14 de 14 |
| Requisitos con tarea | 14 de 14 |
| Criterios con tarea | 11 de 11 |
| Tareas sin requisitos o sin criterios | 0 de 3 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- El umbral de 10 minutos es `REUSE_MIN` en `spec.md`, `plan.md` y `data-model.md`.
- Los tres campos persistentes coinciden en el plan y en el modelo de datos.
- FR-002 no contradice SPEC-025-FR-006 a FR-008: sin comprobación previa no hay evidencia, y SPEC-025-FR-008 obliga entonces a ejecutarla.

## Dependencias

SPEC-025 está verificada. T002 y T003 dependen de T001.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | HIGH | Con la revisión siempre delante, una comprobación que falla tras el dictamen se repetiría en ciclos de QA y dos comprobaciones largas | FR-003 comprueba primero tras un fallo. La evidencia evita repetirla en QA |
| AN-02 | MEDIUM | Los criterios de los proyectos piden ejecutar la suite completa y el agente no sabría a qué atenerse | FR-006 y FR-007 aclaran que la ejecución de Custodia cubre esa parte |
| AN-03 | LOW | Un comando con el identificador de la tarea daría una duración distinta a cada tarea | FR-001 los iguala |
