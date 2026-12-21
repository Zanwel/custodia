# Tareas · SPEC-018

## Orden y paralelismo

Secuenciales: T002 usa el ejecutor de T001 y T003 necesita la herramienta completa. T003 requiere además la autorización expresa del responsable para usar el motor.

### [x] T001 — Ejecutar los escenarios con cada variante

- Estado: VERIFIED
- Requisitos: SPEC-018-FR-001, SPEC-018-FR-002, SPEC-018-FR-007, SPEC-018-NFR-001
- Criterios asociados: SPEC-018-AC-001
- Dependencias: ninguna
- Archivos: `tests/review_trial.py`, `tests/review_cases.py`, `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`
- Implementación: extraer `run_plan()` de `plan()` sin cambiar su comportamiento, añadir el plan `Exigente` con sus oráculos y las soluciones de referencia de los tres planes, y crear el ejecutor con variantes derivadas de la configuración base, escenarios, calendario rotado en tríos emparejados y modo simulado según el plan.
- Aceptación: el modo simulado recorre los 27 planes en copias independientes con el orden rotado y la configuración de cada variante. El banco de QA conserva sus resultados. Los oráculos pasan con las soluciones de referencia, y el de `Exigente` falla con la solución ingenua que supera las pruebas públicas.
- Validación: `python3 -m unittest discover -s tests -p test_adaptive_trial.py`, `python3 -m unittest discover -s tests -p test_review_trial.py`, `PYTHONPATH=. python3 tests/adaptive_trial.py --simulate`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: 81dc9eea8a6c
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Resumir, decidir y reanudar

- Estado: VERIFIED
- Requisitos: SPEC-018-FR-003, SPEC-018-FR-004, SPEC-018-FR-005, SPEC-018-FR-006
- Criterios asociados: SPEC-018-AC-002, SPEC-018-AC-003, SPEC-018-AC-005
- Dependencias: T001
- Archivos: `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`, `docs/development/testing.md`
- Implementación: agregados por plan con la unidad del plan, observador de decisiones degradadas y de subidas, resumen por escenario y variante, regla con tríos emparejados y sus cuatro resultados, informe de agregados, estado con huella y escritura atómica, comprobaciones de `--local` con los oráculos de referencia y los niveles `low`, `high` y `xhigh`, y guía de uso.
- Aceptación: matrices sintéticas dan los resultados de AC-002, con tríos de peso correcto 0 según el voto del plan. Un escenario sin subidas aparece como límite en el resumen y una primera subida por un rechazo se cuenta. Un entorno no temporal, un motor ocupado, un perfil sin `xhigh` o un oráculo que falla con la referencia se rechazan antes de reservar. Una reanudación no repite planes completos. El informe simulado no contiene rutas, sesiones, recibos ni código.
- Validación: `python3 -m unittest discover -s tests -p test_adaptive_trial.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: 7805fb8a6730, 7c17150293fd
- QA: [revisión](reviews/T002-review.md)

### [ ] T003 — Ejecutar el ensayo real y registrar el resultado

- Estado: BLOCKED
- Bloqueo: la ejecución real ocupa el motor local más de un día (27 planes con un plazo de dos horas cada uno) y requiere la autorización expresa del responsable, registrada en las aclaraciones. Estado previo PENDING.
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
