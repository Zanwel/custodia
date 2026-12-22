# Análisis · SPEC-030

## Cobertura

Medidas obtenidas con `./custodia test`, que incluye `tests/test_docs.py`, y la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 12: once funcionales y uno no funcional |
| Requisitos con criterio de aceptación | 12 de 12 |
| Requisitos con tarea | 12 de 12 |
| Criterios con tarea | 11 de 11 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

Los puntos 1 a 7 del diseño corresponden a T001 y cubren FR-001 a FR-007, FR-010 y FR-011. Los puntos 8 y 9 corresponden a T002 y cubren FR-008 y FR-009. La Definition of Done no cambia: su criterio 13 compara la versión de cada cabecera con su sección, que sigue siendo única.

## Dependencias

T001 y T002 no dependen entre sí. SPEC-030 no depende de otras especificaciones.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | LOW | La suite no puede saber el incremento de una especificación legada sin cabecera | Aceptado: en ese caso solo comprueba que ninguna cabecera supere el de la sección, como recogen FR-005 y los casos límite |
| AN-02 | LOW | La suite no comprueba si una versión está publicada, porque depende del remoto | Aceptado: es una regla del flujo que el coordinador aplica y el auditor contrasta |
| AN-03 | LOW | `tests/vigencia.py` no distingue los ajustes administrativos de una sección compartida | Aceptado: los muestra como candidatos y decide el coordinador. Consta en los riesgos del plan |
| AN-04 | LOW | Si una cancelación baja el número de una sección, `tests/release_notes.py` no propone commit para una especificación verificada con una `VERSION` mayor | Aceptado: ya ocurre con el recálculo vigente y `versiones` lo detecta antes de publicar. Consta en los riesgos del plan |

Ronda 1 de revisión. R1-01: FR-010, AC-010 y el párrafo de integración del plan. R1-02: FR-004 y el apartado nuevo distinguen peticiones pequeñas y cambios grandes. R1-03: FR-011 y AC-011. R1-04: FR-002 fija la fecha. R1-05: AN-03. R1-06: FR-005, AC-004 y el punto 7 del diseño. R1-07: cabecera de `spec.md`. El análisis se repitió después de las correcciones.

Ronda 2 de revisión. R2-01: FR-010, AC-010 y el párrafo de integración separan las especificaciones pendientes de auditoría de las ya verificadas, y las verificaciones de una sección forman una cadena. R2-02: FR-006, AC-005 y el punto 4 del diseño incluyen la integración. El análisis se repitió: la cobertura no cambia.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
