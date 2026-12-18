# Tareas · SPEC-012

## Orden y paralelismo

Una tarea obligatoria. Las tres entradas comparten la sonda y los diagnósticos.

## Implementación

### [x] T001 — Impedir que las pruebas arranquen con ocupación positiva o desconocida

- Estado: VERIFIED
- Requisitos: SPEC-012-FR-001, SPEC-012-FR-002, SPEC-012-FR-003, SPEC-012-FR-004, SPEC-012-NFR-001
- Criterios asociados: SPEC-012-AC-001, SPEC-012-AC-002, SPEC-012-AC-003, SPEC-012-AC-004, SPEC-012-AC-005
- Dependencias: ninguna
- Archivos: `tests/live_engine.py`, `tests/live.py`, `tests/live_queue.py`, `tests/live_review.py`, `tests/test_live_engine.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `docs/development/validation.md`, `README.md`, `README.en.md`
- Implementación: compartir bloqueos y sonda acotada, integrar el cierre preventivo y los diagnósticos del plan, cubrir cada entrada con dobles, documentar la condición de arranque y registrar los límites de la validación.
- Aceptación: las tres entradas distinguen los fallos sin generar ni sustituir informes. La reserva vuelve a comprobar la disponibilidad y libera la exclusión al cerrar. La simulación conserva su salida sin red.
- Validación: con `HOME`, `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, `python3 -m unittest discover -s tests -p test_live_engine.py`, `python3 -m unittest discover -s tests -p test_review_cost.py`, `python3 tests/live_review.py --simulate` y `./custodia test`. Comparar la simulación con la de la base `44d0d85`.
- Evidencias: resultados de las pruebas, comparación de la simulación y límites en el commit y en el registro de validación.
- Commit: 6a56a6f09026, a84aced85638
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Verificar el fin de las respuestas fragmentadas

- Estado: VERIFIED
- Requisitos: SPEC-012-FR-002, SPEC-012-FR-004, SPEC-012-NFR-001
- Criterios asociados: SPEC-012-AC-001, SPEC-012-AC-002, SPEC-012-AC-004
- Dependencias: T001
- Archivos: `tests/live_engine.py`, `tests/test_live_engine.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: corregir R1-01 de la [auditoría final](reviews/final-review.md). Verificar tamaños, delimitadores y final completo de la respuesta fragmentada de métricas con límites de lectura. Mantener el tratamiento de actividad y cola de T001. Documentar el alcance de la lectura.
- Aceptación: un cuerpo fragmentado completo con cola positiva da ocupado y uno libre supera la comprobación. El mismo cuerpo con corte en el primer cero del tamaño del segundo fragmento, o antes del delimitador final, cierra las tres entradas por ocupación desconocida. No se reserva trabajo ni se sustituyen informes.
- Validación: con hogar, raíz y datos temporales, `python3 -m unittest discover -s tests -p test_live_engine.py`, `python3 -m unittest discover -s tests -p test_review_cost.py`, `python3 tests/live_review.py --simulate` y `./custodia test`. Comparar la simulación con la base de T001.
- Evidencias: regresión del corte, control positivo y resultados de las pruebas en el commit y el registro.
- Commit: d48589d7ced8
- QA: [APPROVED](reviews/T002-review.md)
