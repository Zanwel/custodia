# Análisis · SPEC-006

[Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

Análisis de solo lectura de la fase 6, con la especificación en `DRAFT` y todos los artefactos obligatorios presentes.

## Cobertura

Orden: `./custodia test`, que ejecuta `tests/test_docs.py`, y el recuento de identificadores con `grep -c '^- \*\*SPEC-006-FR-' spec.md` (y `NFR`, `AC`) y `grep -c '^### \[ \] T' tasks.md`. La cobertura se calcula cruzando los identificadores citados en los criterios y en las tareas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 13: 10 funcionales (9 MUST, 1 SHOULD) y 3 no funcionales (3 MUST) |
| Requisitos con criterio de aceptación | 13 de 13 |
| Requisitos con tarea | 13 de 13. FR-010 (SHOULD) solo la cubre T006, que es opcional |
| Criterios con tarea | 14 de 14 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0. AC-010 y AC-012 usan umbrales reducidos por `patch` |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- `spec.md`, `plan.md` y `tasks.md` usan las mismas constantes: 1 GiB, 128 MiB, 2 GiB, profundidad 2, tres descartes y cinco rutas.
- FR-002 define las extensiones y el plan las concentra en `TRACKING`. T001 las cita.
- FR-004 y la lista de [fuera de alcance](spec.md#fuera-de-alcance) conservan DEC-001 de SPEC-003. El plan descarta trasladar el diff del revisor a corrección.
- La constitución no se contradice: III.7 se cumple porque no cambia ningún montaje, red ni permiso, y VI se cumple porque aprobar sigue exigiendo `OK` y la comprobación sobre una copia limpia.
- `data-model.md` describe `dirty` como un diccionario con `count` y `head`, y el plan y T004 lo usan igual.
- Los números de línea de `core/office.py` del plan y de la especificación se comprobaron contra el código del commit de partida.

## Dependencias

- SPEC-003 es `LEGACY`, con la evidencia del [registro de validación](../../docs/development/validation.md) y de la [prueba existente](../../tests/test_session_integrity.py).
- T002 depende de T001. T003 y T004 dependen de T002. T007 depende de T002 a T005. T001, T005 y T006 no dependen de otras tareas, pero tocan el mismo archivo que T002 a T004.
- No hay ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | Las cifras de la primera versión de la investigación (sesiones con escritura, aprobaciones previas) se habían estimado de memoria | Se recalcularon contra los registros y el repositorio. La investigación recoge los valores medidos y su método |
| AN-02 | MEDIUM | Dos de las 21 sesiones descartadas también editaron código o una prueba, así que la corrección no recupera todas | `spec.md` lo declara en el problema 1 y FR-004 las sigue descartando. El contador acota su coste |
| AN-03 | LOW | El umbral de aviso de crecimiento (256 MiB) quedaba por encima de la mitad de los checkpoints observados (217 a 282 MiB) | Se fija en 128 MiB, con total de 2 GiB |
| AN-04 | LOW | El clon superficial usa el plazo por defecto de 90 s de `git` | El plan exige un plazo mayor para esa llamada |
| AN-05 | LOW | La documentación afectada es de `docs/` y debe actualizarse en el mismo cambio que el comportamiento (AGENTS.md) | T007 la cubre y T006 documenta su aviso. La revisión de cada tarea comprueba que los documentos coinciden con el código |
| AN-06 | LOW | Proponer revisores que añaden criterios que la tarea no pide como corrección sería ampliar el alcance | Se registra en el [roadmap](../roadmap.md) y queda fuera de alcance |

## Resultado

No quedan hallazgos CRITICAL ni HIGH abiertos. La especificación está lista para pedir la revisión independiente de la fase 7. Al ser de tipo Corrección y no necesitar autorización del responsable, la [Definition of Ready](../definition-of-ready.md) solo espera el veredicto `APPROVED` del revisor (criterio 12). El estado sigue en `DRAFT` hasta que se pida esa revisión.
