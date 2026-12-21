# Análisis · SPEC-018

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 9: siete funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 9 de 9 |
| Requisitos con tarea | 9 de 9 |
| Criterios con tarea | 4 de 4 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan concreta la regla de FR-004 con umbrales y las variantes de las aclaraciones. La exclusión del trabajo visual y de Predeterminado del motor consta en el fuera de alcance. La regla de decisión aplica el protocolo de SPEC-001 comparando con cada variante fija por separado.

## Dependencias

T001, T002 y T003 son secuenciales. T003 necesita la autorización del responsable. La especificación depende de SPEC-012, SPEC-013 y SPEC-017, verificadas. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | La ejecución real puede superar un día de motor | El plan fija plazos y presupuesto. La autorización se pedirá con la estimación |
| AN-02 | LOW | Los umbrales del 10 % se fijan sin datos previos | Se fijan antes de medir para no ajustarlos a los resultados |
| AN-03 | LOW | Extraer el bucle de `plan()` toca el banco de QA, que SPEC-016 también modifica | Las pruebas del banco deben pasar sin cambios. Al integrar se resolverán los conflictos con SPEC-016 en `main` |

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
