# Análisis · SPEC-028

## Cobertura

Medidas obtenidas con `python3 -m unittest tests.test_docs`, que falla si un requisito carece de criterio o de tarea, y la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 25: 19 funcionales y seis no funcionales |
| Requisitos con criterio de aceptación | 25 de 25 |
| Requisitos con tarea | 25 de 25 |
| Criterios con tarea | 25 de 25 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- Cada apartado del diseño corresponde a requisitos de `spec.md` y a una tarea. Los campos de `data-model.md` son los que usa el diseño.
- `validate`, `SCHEMA` y `fingerprints` quedan fuera de los cambios en los tres documentos.

## Dependencias

SPEC-028 depende de SPEC-027. Entre tareas: T001 → T002 → T003 → T004, sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | Las huellas conservan la extracción que corta en una almohadilla dentro de un bloque de código: un cambio posterior al bloque en una tarea aprobada no se detecta | Aceptado: corregirlo invalidaría aprobaciones de proyectos en marcha. Se registra en el roadmap (T004) |
| AN-02 | LOW | La eficacia del encargo con Claude Code o Codex reales no se mide | Aceptado: exige cuota externa (VIII.5). Se documenta como límite de la validación |

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
