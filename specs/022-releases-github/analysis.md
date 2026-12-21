# Análisis · SPEC-022

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py` y la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 8: seis funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 8 de 8 |
| Requisitos con tarea | 8 de 8 |
| Criterios con tarea | 5 de 5 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan aplica las decisiones de la investigación. Las aclaraciones fijan cómo se autoriza la publicación según XI.4. La regla de commits de FR-002 es la misma que usan `versiones` y `comprobar`.

## Dependencias

T002 depende de T001, T003 de ambas y T004 de las tres. SPEC-022 depende de SPEC-019 por las acciones fijadas y el flujo existente. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | La validación real del flujo solo puede hacerse con una etiqueta autorizada | T002 se acepta por lectura y ejecución local de sus pasos. T004 y AC-005 validan la publicación real con la orden `publicar`. La primera ejecución real del flujo es la de la etiqueta `v2.8.2`, tras la verificación |
| AN-02 | LOW | Las versiones retroactivas no tienen commit con su `VERSION` | FR-002 usa el commit de verificación de sus especificaciones o, si la sección no las nombra o alguna no tiene `spec.md`, el commit citado; una especificación con `spec.md` sin verificar da error. AC-002 lo comprueba |

Ronda 1 de revisión. R1-01: la regla de commits usa la verificación de las especificaciones, posterior a la auditoría final. R1-02: la ejecución real pasa a T004 y AC-005; T002 se valida en local. R1-03: las notas salen siempre del registro de `main`. R1-04: la ejecución manual se limita a `main` y la etiqueta se valida y llega por `env`. R1-05: cada ejecución marca al final la mayor versión, y la autorización nombra las ejecuciones manuales.

Ronda 2 de revisión. R2-01: los enlaces cuyo destino no existe en el commit de la versión apuntan a `main`. R2-02: las etiquetas publicadas no se mueven sin autorización; la creación comprueba el commit y la edición no. R2-03: AC-003 queda solo en T002, que lo prueba en la suite con `tests/test_release_workflow.py` y la orden `publicar`.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
