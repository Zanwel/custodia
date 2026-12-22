# Análisis · SPEC-025

## Cobertura

Medidas obtenidas al extraer los identificadores de `spec.md` y `tasks.md` y cruzarlos, y con `python3 -m unittest discover -s tests -p "test_docs.py"`, que comprueba las mismas relaciones.

| Medida | Resultado |
| --- | --- |
| Requisitos | 15: 12 funcionales y 3 no funcionales |
| Requisitos con criterio de aceptación | 15 de 15 |
| Requisitos con tarea | 15 de 15 |
| Criterios con tarea | 16 de 16 |
| Tareas sin requisitos o sin criterios | 0 de 7 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- Las cinco condiciones de la evidencia reutilizable de `spec.md` coinciden con `reusable_check` en `plan.md` y con los campos de `data-model.md`.
- Los límites coinciden en los requisitos, las constantes del plan y las tareas.
- El plan no toca `profile`, `isolated` ni `core/net.py`, como exige NFR-001.
- La revisión independiente se conserva (VI.4). No hay contradicciones con la constitución.

## Dependencias

T002 depende de T001, T004 de T003, T005 de T004 y T007 de T001, T002, T003, T004 y T006. No hay ciclos. T005 es opcional y solo cubre FR-010, que es SHOULD. La especificación no depende de otras.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | Al terminar una espera de más de 60 minutos, el vigilante podía cortar la sesión antes de la siguiente petición | FR-002 y AC-003 lo cubren. El plan cuenta el límite desde `resumed` |
| AN-02 | MEDIUM | FR-005 no decía si se conserva el corte de 15 minutos sin salida ni CPU | Añadido a FR-005 |
| AN-03 | LOW | T003 y T007 citaban criterios sin citar todos sus requisitos | Corregido en `tasks.md` |
| AN-04 | LOW | Los archivos ignorados por Git no forman parte de la identidad del contenido | Aceptado en las suposiciones y en los riesgos del plan |

Ronda 1 de revisión:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 | El checkpoint se guarda antes de comprobar y la medida del almacén, antes del checkpoint. Desaparece `tree_id`. NFR-003 y AC-016 exigen conservar los avisos |
| R1-02 | Dos medidas nuevas de 18 minutos confirmaron el hallazgo y atribuyeron los picos al proceso `opencode`. FR-004 y el plan lo excluyen de la medida y cuentan los hijos ya terminados. AC-006 incluye los picos |
| R1-03 | Con un recibo emitido no se amplía ningún límite. Lo recogen FR-001, AC-004 y los casos límite. Cerrar antes la sesión queda fuera de alcance |
| R1-04 | FR-012, AC-013 y `TOOLS_ORDER` piden el nombre con que se anuncia cada herramienta |
| R1-05 | Alternativas evaluadas de nuevo. Se elige comprobar después del checkpoint, con un prototipo |
| R1-06 | Resuelto: desarrollo y QA comprueban el mismo commit con el árbol limpio |
| R1-07 | `/api/state` declarado en la compatibilidad, el plan y el modelo de datos |
| R1-08 | AC-007 incluye el corte a los 15 minutos. T002 añade la prueba de los agentes de nube en `tests/test_audit.py` |

Ronda 2 de revisión:

| Hallazgo | Corrección |
| --- | --- |
| R2-01 | El turno anota el primer checkpoint y `finish` lo usa si falta `out["head"]`. Lo recogen NFR-003, AC-016, los escenarios de error, el plan y T003. Se comprobó con un prototipo y tres fallos distintos |
| R2-02 | FR-002 y FR-003 incluyen la excepción del recibo emitido |
| R2-03 | «Fuera de alcance» aclara que la documentación con OpenCode comparte el vigilante |

Ronda 3 de revisión, aprobada con tres hallazgos que no bloquean:

| Hallazgo | Corrección |
| --- | --- |
| R3-01 | T003 guarda las medidas junto al primer checkpoint. El plan registra la pérdida de los avisos tras un corte abrupto |
| R3-02 | FR-001 y FR-002 aclaran que la excepción dura mientras el recibo sea lo último emitido |
| R3-03 | Los dos archivos figuran en la tabla de componentes del plan |

En la ronda 1 se corrigieron además las órdenes de validación de `tasks.md`, que no encontraban los módulos de apoyo de las pruebas.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
