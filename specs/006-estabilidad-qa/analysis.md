# Análisis · SPEC-006

[Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

Análisis de solo lectura de la fase 6, repetido en la ronda 2 con todos los artefactos obligatorios presentes. El estado de cada momento figura en `spec.md` y en el índice.

## Cobertura

Orden: `./custodia test`, que ejecuta `tests/test_docs.py`, y el recuento de identificadores con `grep -c '^- \*\*SPEC-006-FR-' spec.md` (y `NFR`, `AC`) y `grep -c '^### \[ \] T' tasks.md`. La cobertura se calcula cruzando los identificadores citados en los criterios y en las tareas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 13: 10 funcionales (9 MUST, 1 SHOULD) y 3 no funcionales (3 MUST) |
| Requisitos con criterio de aceptación | 13 de 13 |
| Requisitos con tarea | 13 de 13. FR-010 (SHOULD) solo la cubre T006, que es opcional |
| Criterios con tarea | 15 de 15 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0. AC-010 y AC-012 usan umbrales reducidos por `patch` |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- `spec.md`, `plan.md` y `tasks.md` usan las mismas constantes: 1 GiB, 128 MiB, 2 GiB, profundidad 2, tres descartes y cinco rutas.
- FR-002 define las extensiones y el plan las concentra en `TRACKING`. T001 las cita.
- FR-004 y la lista de [fuera de alcance](spec.md#fuera-de-alcance) conservan DEC-001 de SPEC-003. El plan descarta trasladar el diff del revisor a corrección.
- La constitución no se contradice: III.7 se cumple porque no cambia ningún montaje, red ni permiso, y VI se cumple porque aprobar sigue exigiendo `OK` y la comprobación sobre una copia limpia.
- `data-model.md` describe `dirty` como un diccionario con `count` e `identity` (la `delivery_identity` existente) y `growth_warned` como una lista. El plan, NFR-001 y T004 los usan igual. Los elementos de `qa_changes` son `Change(path, kind)` en el plan, el modelo y T001.
- Las referencias a `core/office.py` de la especificación usan nombres de función. Las del plan usan números de línea y se contrastaron con el código en la ronda 2. Desplazan con cualquier edición, así que la revisión de cada tarea debe volver a localizarlas por el nombre.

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
| AN-07 | MEDIUM | La ronda 1 de revisión (R1-01 a R1-10) halló contradicciones entre la aclaración y AC-006, una invariante que no se cumple sin comando de comprobación, una copia ligera que perdía la configuración del original, reglas de reinicio del contador incoherentes y referencias de línea desplazadas | Corregidas en `spec.md`, `plan.md`, `data-model.md` y `tasks.md`. El análisis se repitió. Ver la tabla siguiente |
| AN-08 | LOW | El análisis de la ronda 0 afirmaba que los números de línea se habían comprobado, y `spec.md` tenía dos desplazados | La especificación usa nombres de función. El plan se recontrastó y lo declara la sección de consistencia |
| AN-09 | MEDIUM | La ronda 2 (APPROVED) señaló una ambigüedad en FR-008 sobre las sesiones sin recibo con cambios de producto (R2-01) y cinco incoherencias de texto (R2-02 a R2-06) | Resueltas como aclaraciones y correcciones de texto en `spec.md`, `plan.md`, `data-model.md`, `tasks.md` y este análisis, sin cambiar requisitos, criterios ni diseño. Ver las aclaraciones de `spec.md` |

Correspondencia con la ronda 1: R1-01 en FR-005, FR-007, AC-006 y plan (`dirty_event` y `dirty_hint`). R1-02 en FR-002, FR-003, la invariante, AC-015 y las aclaraciones (sin `.txt` y solo con comando). R1-03 en FR-009, AC-010, el plan y T005 (`config` del original y sin remotos). R1-04 en FR-008, AC-009, el modelo de datos y T004 (identidad y reinicios). R1-05 en el modelo de datos y NFR-001. R1-06 en Compatibilidad. R1-07 en FR-005, AC-006 y el plan (recorte a 50 caracteres). R1-08 en NFR-003, AC-010 y T005 (tolerancia del 5 %). R1-09 en `spec.md`. R1-10 en las aclaraciones.

## Resultado

No quedan hallazgos CRITICAL ni HIGH abiertos. La revisión independiente de la fase 7 emitió `APPROVED` en la ronda 2 sobre `93b8dcea96b5` y la especificación está en `READY`. Al ser de tipo Corrección y no ampliar permisos ni cambiar contratos, no necesita autorización del responsable (criterio 13 de la [Definition of Ready](../definition-of-ready.md)). Las correcciones posteriores a la aprobación son aclaraciones y cambios de texto que no alteran requisitos, criterios, plan ni tareas, así que no invalidan la aprobación según la [política de QA](../qa-policy.md#invalidación). El diff de esas correcciones queda en el commit siguiente al registro de la aprobación.
