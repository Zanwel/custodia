# Análisis · SPEC-032

## Cobertura

Cruce de los identificadores de `spec.md` y `tasks.md`, que también comprueba `tests/test_docs.py`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 15: 13 funcionales y 2 no funcionales |
| Requisitos con criterio de aceptación | 15 de 15 |
| Requisitos con tarea | 15 de 15 |
| Criterios con tarea | 12 de 12 |
| Tareas sin requisitos o sin criterios | 0 de 4 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- El umbral de 10 minutos es `REUSE_MIN` en `spec.md`, `plan.md` y `data-model.md`.
- Los tres campos persistentes coinciden en el plan y en el modelo de datos.
- FR-002 no contradice SPEC-025-FR-006 a FR-008: sin comprobación previa no hay evidencia, y SPEC-025-FR-008 obliga entonces a ejecutarla.

## Dependencias

SPEC-025 está verificada. T002 y T003 dependen de T001.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | HIGH | Con la revisión siempre delante, una comprobación que falla tras el dictamen se repetiría en ciclos de QA y dos comprobaciones largas | FR-003 comprueba primero tras un fallo. La evidencia evita repetirla en QA |
| AN-02 | MEDIUM | Los criterios de los proyectos piden ejecutar la suite completa y el agente no sabría a qué atenerse | FR-006 y FR-007 aclaran que la ejecución de Custodia cubre esa parte |
| AN-03 | LOW | Un comando con el identificador de la tarea daría una duración distinta a cada tarea | FR-001 los iguala |

Ronda 1 de revisión, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 | FR-013 y AC-012: en una QA ordinaria, superar un límite cuenta como fallo, se repite una vez y pasa a corrección |
| R1-02 | `note_check` guarda el fallo al terminar cada intento. FR-003 y AC-004 cubren la interrupción y el reinicio |
| R1-03 | FR-006 y AC-006 citan la duración solo si se recuerda una de 10 minutos o más |
| R1-04 | FR-006, AC-006 y el plan incluyen la corrección de una auditoría |
| R1-05 | Los avisos aclaran que la petición de ejecutar la comprobación se cumple con pruebas focalizadas. AC-006 y AC-007 lo exigen |
| R1-06 | FR-008 se formula por su efecto y el plan cita los dos límites |
| R1-07 | El umbral total depende solo de `growth_total`. `kinds` queda definido y AC-009 cubre los casos señalados |
| R1-08 | Rendimiento y riesgos corregidos |
| R1-09 | `receipt` distingue el `FAIL` de una QA ordinaria y su límite prevalece. El aviso de `core/sandbox.py` se declara en el plan |
| R1-10 | Declarado fuera de alcance y propuesto en el roadmap |
| R1-11 | Efecto descrito y aceptado en el punto 10 del plan |
| R1-12 | `testing.md` pasa a T001 y `validation.md` a T002 |

Ronda 2 de revisión, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R2-01 | FR-013 depende de si el comando llegó a ejecutarse. `sandbox.check` lo indica con `CheckUnfinished`. Un prototipo con Bubblewrap real distinguió los códigos 124, 127, 134 y 137, los límites y los errores de preparación |
| R2-02 | `growth_total` se actualiza solo si el tamaño total es un motivo nuevo. AC-009 cubre el caso |
| R2-03 | El requisito y el plan definen los mismos casos, incluido `SubprocessError` |
| R2-04 | AC-008 y el plan dejan de citar una corrección de formato que no existe |

En la tabla de la ronda 1, R1-01 y R1-07 quedan corregidos por R2-01 y R2-02.

Ronda 3, aprobada. R3-01 se corrige con una precisión editorial en el punto 5 del plan.

Auditoría final, ronda 1, con cambios solicitados: R1-01 señaló que los README describían el orden anterior. Lo corrige T004.
