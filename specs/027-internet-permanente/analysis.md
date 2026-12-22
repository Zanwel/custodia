# Análisis · SPEC-027

## Cobertura

Medidas obtenidas con `python3 -m unittest tests.test_docs` y la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 7: cinco funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 7 de 7 |
| Requisitos con tarea | 7 de 7 |
| Criterios con tarea | 7 de 7 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El diseño cubre los tres lectores del campo y todos los textos que devuelve `grep -rn "nternet" docs README.md README.en.md web`. Los documentos históricos (`docs/development/validation.md` y las especificaciones cerradas) describen ensayos sin red y no se modifican. La guía de publicación y la constitución no mencionan la opción.

## Dependencias

T001 no depende de ninguna tarea ni la especificación de otra.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-02 | HIGH | El encargo de documentación con OpenCode y las continuaciones no mencionaban la red (R1-01 y R1-02) | Corregido: FR-001, AC-001, plan y tarea los cubren |
| AN-03 | MEDIUM | La ayuda no advertía del envío de contenido, faltaba probar el arranque del proxy y las órdenes de validación eran incompletas (R1-03 a R1-07) | Corregido en `spec.md`, `plan.md` y `tasks.md` |
| AN-04 | MEDIUM | La indicación de red de la documentación arrastraba una orden de implementación (R2-01) y FR-001 no recogía la excepción del recibo (R2-02) | Corregido en `spec.md` y `plan.md` |
| AN-01 | LOW | Los bancos de medición conservan `internet=False`, un nombre que ya no existe en el producto | Aceptado: es una vía de pruebas en memoria, documentada en `core/sandbox.py` y en Pruebas |

## Resultado

Análisis repetido tras la ronda 2. Sin hallazgos CRITICAL ni HIGH abiertos. Puede pasar a revisión de especificación.
