# Tareas · SPEC-018

## Orden y paralelismo

Secuenciales: T002 usa el ejecutor de T001 y T003 necesita la herramienta completa. T003 requiere además la autorización expresa del responsable para usar el motor.

### [ ] T001 — Ejecutar los escenarios con cada variante

- Estado: PENDING
- Requisitos: SPEC-018-FR-001, SPEC-018-FR-002, SPEC-018-FR-007, SPEC-018-NFR-001
- Criterios asociados: SPEC-018-AC-001
- Dependencias: ninguna
- Archivos: `tests/review_trial.py`, `tests/review_cases.py`, `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`
- Implementación: extraer `run_plan()` de `plan()` sin cambiar su comportamiento, añadir el plan `Exigente` con sus oráculos y crear el ejecutor con variantes, escenarios, calendario rotado y modo simulado según el plan.
- Aceptación: el modo simulado recorre los 27 planes en copias independientes con el orden rotado, el banco de QA conserva sus resultados y el oráculo del plan `Exigente` distingue una solución correcta de otra defectuosa.
- Validación: `python3 -m unittest discover -s tests -p test_adaptive_trial.py`, `python3 -m unittest discover -s tests -p test_review_trial.py`, `PYTHONPATH=. python3 tests/adaptive_trial.py --simulate`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Resumir, decidir y reanudar

- Estado: PENDING
- Requisitos: SPEC-018-FR-003, SPEC-018-FR-004, SPEC-018-FR-005
- Criterios asociados: SPEC-018-AC-002, SPEC-018-AC-003
- Dependencias: T001
- Archivos: `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`, `docs/development/testing.md`
- Implementación: agregados por plan, resumen por escenario y variante, regla del plan con sus cuatro resultados, estado con huella y escritura atómica, comprobaciones de `--local` con los niveles `low`, `high` y `xhigh`, y guía de uso.
- Aceptación: matrices sintéticas dan ventaja, sin ventaja, veto y sin veredicto según la regla. Un entorno no temporal o un motor ocupado se rechazan antes de reservar. Una reanudación no repite planes completos.
- Validación: `python3 -m unittest discover -s tests -p test_adaptive_trial.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Ejecutar el ensayo real y registrar el resultado

- Estado: PENDING
- Requisitos: SPEC-018-FR-006, SPEC-018-NFR-002
- Criterios asociados: SPEC-018-AC-004
- Dependencias: T002
- Archivos: `docs/development/validation.md`
- Implementación: con la autorización expresa registrada en las aclaraciones, ejecutar `--local --run` con datos temporales y publicar los agregados, los veredictos o el cierre y sus límites.
- Aceptación: el registro contiene solo agregados por escenario y variante, los dos veredictos o la causa del cierre, sin sesiones, código ni rutas.
- Validación: comprobaciones del propio ensayo y `./custodia test`
- Evidencias: agregados en el registro de validación.
- Commit: pendiente
- QA: pendiente
