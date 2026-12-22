# Análisis · SPEC-028

## Cobertura

Medidas obtenidas con `python3 -m unittest tests.test_docs`, que falla si un requisito carece de criterio o de tarea, y la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 28: 22 funcionales y seis no funcionales |
| Requisitos con criterio de aceptación | 28 de 28 |
| Requisitos con tarea | 28 de 28 |
| Criterios con tarea | 28 de 28 |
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
| AN-03 | HIGH | Requisitos sustituidos en `AUDIT`, tareas de planes manuales, huellas de referencia y cancelación con commit (R1-01 a R1-04) | Corregido: FR-005, FR-006, FR-020 y FR-021, sus criterios y los apartados 2, 5 y 6 del diseño |
| AN-04 | MEDIUM | Marcas `done`, estados del repaso, recursos, carpetas sin Git y tamaño del encargo (R1-05 a R1-09) | Corregido: huecos detectables, FR-013, FR-014 y FR-022, y tablas de estados del plan |
| AN-05 | LOW | R1-10 a R1-13 | Corregido en el encargo, el mapa, los supuestos y AC-016 |
| AN-06 | MEDIUM | Alcance de la regla sobre `"done": true`, `discard` tras un corte y `extend` con un escalado pendiente (R2-01 a R2-03) | Corregido en los tres artefactos y en AC-003, AC-006 y AC-012 |
| AN-02 | LOW | La eficacia del encargo con Claude Code o Codex reales no se mide | Aceptado: exige cuota externa (VIII.5). Se documenta como límite de la validación |

## Resultado

Análisis repetido tras la ronda 2. Sin hallazgos CRITICAL ni HIGH abiertos. Puede pasar a revisión de especificación.
