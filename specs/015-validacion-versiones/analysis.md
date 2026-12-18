# Análisis · SPEC-015

## Cobertura

Desde esta carpeta, `grep -E '^- \*\*SPEC-015-' spec.md` y `grep -E '^- (Requisitos|Criterios|Dependencias)' tasks.md` permiten reconstruir la cobertura. Desde la raíz se contrasta con `python3 -m unittest discover -s tests -p test_docs.py`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 3 funcionales y 1 no funcional |
| Requisitos con criterio | 4 de 4 |
| Requisitos con tarea | 4 de 4 |
| Criterios con tarea | 4 de 4 |
| Tareas sin requisitos o criterios | 0 de 1 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La tabla histórica del plan coincide con SPEC-011-FR-016 y con las secciones 2.1.0 y 2.2.0 del registro. El flujo de trabajo no cambia.

## Dependencias

SPEC-011 está verificada. T001 no tiene prerrequisitos internos.

## Hallazgos

Los registros sintéticos de las pruebas citan SPEC-002 en 2.1.0. Por eso la tabla es una constante que esas pruebas sustituyen, y las regresiones nuevas usan una fixture derivada.

## Resultado

Sin hallazgos críticos o altos abiertos. Procede la revisión de especificación.
