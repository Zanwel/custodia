# Definition of Ready

Una especificación pasa a `READY` solo cuando se cumplen los 13 criterios con su evidencia. Que existan los archivos no basta: cada criterio exige su contenido y la aprobación del revisor. El coordinador comprueba la lista antes de cambiar el estado y el revisor de la fase 7 la tiene en cuenta en su veredicto.

| # | Criterio | Evidencia | Fase |
| --- | --- | --- | --- |
| 1 | Los objetivos están claros | Sección de objetivos de `spec.md`, con resultados observables | [1. Specify](workflow.md#fases) |
| 2 | El alcance está delimitado | Secciones de alcance y de fuera de alcance de `spec.md` | 1. Specify |
| 3 | Los requisitos son verificables | Cada requisito tiene prioridad MUST, SHOULD o MAY y al menos un criterio. `./custodia test` no informa de requisitos sin criterio | 1. Specify y 4. Checklist |
| 4 | Los criterios de aceptación están definidos | Criterios Given/When/Then con una observación concreta. `checklists/requirements.md` verifica su calidad | 1. Specify y 4. Checklist |
| 5 | No quedan incertidumbres críticas | Sección de aclaraciones sin preguntas abiertas que afecten al diseño. Las suposiciones están documentadas | 2. Clarify |
| 6 | Existe un plan técnico | `plan.md` con sus apartados completos o marcados como no aplicables | 3. Plan |
| 7 | Las tareas están descompuestas | `tasks.md` con todos los campos de cada tarea. `./custodia test` no informa de tareas sin requisitos ni de criterios sin tarea | 5. Tasks |
| 8 | Las dependencias están identificadas | Cabecera de `spec.md` y campo de dependencias de cada tarea. `./custodia test` no detecta dependencias inexistentes ni ciclos | 1. Specify y 5. Tasks |
| 9 | Los riesgos están evaluados | Sección de riesgos de `plan.md` con su mitigación | 3. Plan |
| 10 | Se cumple la constitución | Comprobación de la constitución en `plan.md`, principio por principio | 3. Plan |
| 11 | El análisis de consistencia es satisfactorio | `analysis.md` sin hallazgos CRITICAL ni HIGH abiertos | 6. Analyze |
| 12 | Un revisor QA independiente aprobó los artefactos | Último veredicto `APPROVED` en `reviews/spec-review.md` sobre un commit que contiene los artefactos actuales | 7. Spec Review |
| 13 | Se han obtenido las autorizaciones necesarias | Aclaraciones de `spec.md` con cada autorización del responsable del proyecto y su fecha, o la constancia de que no se necesita ninguna. Requieren autorización todos los casos que la [constitución](constitution.md) reserva al responsable: las decisiones de X.2 que afecten a la especificación (producto no prevista, seguridad, operación destructiva, ampliación de permisos o cambio funcional fuera de alcance), la escucha fuera de loopback (III.1), la retirada de exclusiones de `.gitignore` (III.6), la ampliación de permisos de los agentes (III.7), el cambio del turno único de inferencia por pasarela (V.3), y las enmiendas y excepciones de la constitución | 2. Clarify o 7. Spec Review |

Si un cambio posterior altera una de estas evidencias de forma sustancial, la especificación vuelve a `IN_SPEC_REVIEW` según la [gestión de cambios](workflow.md#gestión-de-cambios).
