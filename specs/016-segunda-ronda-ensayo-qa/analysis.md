# Análisis · SPEC-016

## Cobertura

Desde esta carpeta, `grep -E '^- \*\*SPEC-016-' spec.md` y `grep -E '^- (Requisitos|Criterios|Dependencias)' tasks.md` permiten reconstruir la cobertura. Desde la raíz se contrasta con `python3 -m unittest discover -s tests -p test_docs.py`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 10 funcionales y 1 no funcional |
| Requisitos con criterio | 11 de 11 |
| Requisitos con tarea | 11 de 11 |
| Criterios con tarea | 7 de 7 |
| Tareas sin requisitos o criterios | 0 de 6 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

El plan reutiliza `conduct`, `canonical`, `sanitize`, `classify`, `metrics` y `recommend` de SPEC-010 y SPEC-014. El cambio de contrato de SPEC-008 y SPEC-014 consta en las aclaraciones y en T004.

## Dependencias

SPEC-008, SPEC-010, SPEC-012, SPEC-013 y SPEC-014 están verificadas. SPEC-004 está cancelada y no depende de esta especificación.

## Hallazgos

La autorización del motor y la disponibilidad de la persona clasificadora no están registradas todavía: bloquean T005 y T006, no T001 a T004. Los seis pares actuales probablemente no discriminan, por lo que el resultado esperado es un empate, declarado como suposición y como límite.

## Resultado

Sin hallazgos críticos o altos abiertos. FR-008 y AC-005 cubren el sesgo en T002. FR-009 y FR-010 se verifican en T003 mediante AC-006 y AC-007.

Ronda 1. AC-007 exige comprobar la vista pendiente antes de aceptar respuestas. La [guía manual](quickstart.md) cubre T005 y T006. Se han reconciliado los recuentos del plan.
