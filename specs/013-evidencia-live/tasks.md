# Tareas · SPEC-013

## Orden y paralelismo

T001, T002 y T003 son secuenciales: comparten `tests/live_evidence.py` y las pruebas.

## Implementación

### [x] T001 — Acreditar por separado el rechazo del revisor en live-queue

- Estado: VERIFIED
- Requisitos: SPEC-013-FR-001, SPEC-013-FR-002
- Criterios asociados: SPEC-013-AC-001, SPEC-013-AC-002
- Dependencias: ninguna
- Archivos: `tests/live_evidence.py`, `tests/live_queue.py`, `tests/test_live_evidence.py`
- Implementación: registrar los dictámenes de `finish`, calcular el primer dictamen válido sobre el checkpoint sembrado, exigir `FAIL` para el éxito y conservar los controles existentes.
- Aceptación: un primer dictamen favorable seguido de dos comprobaciones fallidas informa del falso OK y sale con error aunque ambos proyectos terminen. Un intento sin dictamen seguido de `FAIL` acredita el rechazo.
- Validación: `python3 -m unittest discover -s tests -p test_live_evidence.py`, `python3 -m unittest discover -s tests -p test_live_engine.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: 5a789ab7333d
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Exigir cuatro casos distintos ejecutados en live

- Estado: VERIFIED
- Requisitos: SPEC-013-FR-003, SPEC-013-NFR-001
- Criterios asociados: SPEC-013-AC-003, SPEC-013-AC-004
- Dependencias: T001
- Archivos: `tests/live_evidence.py`, `tests/live.py`, `tests/test_live_evidence.py`
- Implementación: recuento de casos en Bubblewrap con un resultado propio de `unittest`, exigencia de cuatro distintos con éxito y registro del total.
- Aceptación: un método con tres funciones libres cuenta uno y tres casos válidos con uno omitido cuenta tres, y ambos fallan. Cuatro casos distintos con el control externo satisfecho pasan y registran el total.
- Validación: `python3 -m unittest discover -s tests -p test_live_evidence.py` y `./custodia test`
- Evidencias: resultados de las pruebas, incluido el recuento real en Bubblewrap.
- Commit: 2bc69fc49fae
- QA: [APPROVED](reviews/T002-review.md)

### [x] T003 — Distinguir la causa de cierre de los dos recorridos

- Estado: VERIFIED
- Requisitos: SPEC-013-FR-004, SPEC-013-NFR-001
- Criterios asociados: SPEC-013-AC-005
- Dependencias: T001, T002
- Archivos: `tests/live_evidence.py`, `tests/live.py`, `tests/live_queue.py`, `tests/test_live_evidence.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: diagnóstico de cierre con reloj y espera inyectables, salida con código 1 sin escribir el informe de éxito y documentación de las condiciones de éxito y de la diferencia entre fallo de aceptación y protección del supervisor.
- Aceptación: plazo, turnos, bloqueo, dictamen ausente, rechazo de aceptación y error técnico producen causas distintas, conservan el informe anterior y no publican contenido de sesión.
- Validación: `python3 -m unittest discover -s tests -p test_live_evidence.py`, `python3 -m unittest discover -s tests -p test_live_engine.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit y límites en el registro de validación.
- Commit: 69c7aaff1039, 85c4bd81db32
- QA: [APPROVED](reviews/T003-review.md)
