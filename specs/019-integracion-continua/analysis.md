# Análisis · SPEC-019

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 9: siete funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 9 de 9 |
| Requisitos con tarea | 9 de 9 |
| Criterios con tarea | 6 de 6 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan aplica las decisiones de la investigación. Las aclaraciones fijan los disparadores y dejan fuera la protección de ramas. La validación de T001 y T002 depende de pushes autorizados, coherente con la regla XI y con el fuera de alcance.

## Dependencias

T002 depende de T001 y T003 de ambas. La especificación no depende de otras. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | La validación real no puede hacerse sin un push y una propuesta de cambio autorizados | Las tareas lo indican. El coordinador pedirá la autorización con el resumen de la regla XI antes de cada envío |
| AN-02 | LOW | El nombre del archivo de OpenCode puede cambiar | La investigación y el plan concentran versión y suma en un solo lugar |
| AN-03 | MEDIUM | La primera ejecución en GitHub mostró que una prueba depende del límite de recursión del intérprete | FR-007, AC-006 y T004 la corrigen sin tocar el producto. Otras pruebas con la misma dependencia se corregirán igual si aparecen |

Ronda 1 de revisión. R1-01: AC-001, T001 y la estrategia de pruebas usan una propuesta de cambio contra `main`. R1-02: la cancelación solo afecta a las propuestas. R1-03: el checkout usa el historial completo. R1-04: la matriz fija Python 3.11 y 3.14 y cómo se actualiza. R1-05: Playwright se instala desde un archivo de bloqueo con integridad, Chromium queda como desviación aceptada y AC-003 comprueba la ausencia de `pull_request_target`. R1-06: el coste está confirmado, la versión de OpenCode fijada y la duración local medida. El ajuste de `sysctl` sigue como riesgo con su alternativa. R1-07: este análisis y el plan recogen los riesgos.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
