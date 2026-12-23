# Análisis · SPEC-034

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 7: 6 funcionales y 1 no funcional |
| Requisitos con criterio de aceptación | 7 de 7 |
| Requisitos con tarea | 7 de 7 |
| Criterios con tarea | 6 de 6 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- La condición del recibo es la misma en FR-001, el plan y AC-001: que `check_order` no esté vacío.
- La clasificación de FR-003 coincide con la de la copia de QA: solo el cambio de contenido de un archivo regular es de seguimiento.

## Dependencias

SPEC-032 está verificada y publicada en la 3.3.0.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | El encargo de QA con la ejecución pendiente tiene la misma contradicción | FR-001 cubre todas las sesiones que reciben el aviso |
| AN-02 | MEDIUM | Corregir solo el texto dejaría sin límite un modelo que no lo siga | FR-003 acota la cadena de relevos |
| AN-03 | LOW | Una cadena que crea un archivo en cada relevo no se detecta | Fuera de alcance declarado |

Ronda 1 de revisión, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R1-01, R1-02 | El aviso se guarda en la nota de la tarea en lugar de deducirse de `stalls`. FR-005, AC-004 y el punto 6 del plan |
| R1-03 | `docs/reference/configuration.md` se añade al plan y a T002 |
| R1-04 | El ensayo se describe en `quickstart.md`, con su proyecto, su guion y sus reglas de recuento. T001 y T002 lo ejecutan |
| R1-05 | El recibo admite `YIELD` si falta algo externo |
| R1-06 | La indicación se limita a los comandos de 10 minutos o más |
| R1-07 | `--ignore-submodules=none` en el punto 3 |
| R1-08 | Sin trabajo guardado, el aviso no menciona `OK` |
| R1-09 | O2 se ajusta al alcance |

Ronda 2, aprobada. R2-01 a R2-03 se corrigen al pasar a `READY`: el guion imprime toda la evidencia, el plan y las tareas precisan sus condiciones, y el aviso prevalece sobre el cambio de estrategia de la recuperación. No cambian requisitos ni criterios.
