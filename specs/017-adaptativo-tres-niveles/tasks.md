# Tareas · SPEC-017

## Orden y paralelismo

Secuenciales por archivos compartidos.

### [x] T001 — Aplicar la escala por intento y explicar la decisión

- Estado: VERIFIED
- Requisitos: SPEC-017-FR-001, SPEC-017-FR-002, SPEC-017-FR-003, SPEC-017-FR-004, SPEC-017-FR-005, SPEC-017-FR-007, SPEC-017-NFR-001
- Criterios asociados: SPEC-017-AC-001, SPEC-017-AC-002, SPEC-017-AC-003, SPEC-017-AC-005
- Dependencias: ninguna
- Archivos: `core/reasoning.py`, `core/office.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/test_transport.py`, `tests/live_review.py`, `tests/review_trial.py`, `tests/test_review_cost.py`, `tests/test_review_trial.py`, `tests/panel_reasoning.cjs`, `tests/panel_reasoning.py`, ambos README, `docs/architecture/reasoning.md`, `docs/reference/api.md`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: aplicar la tabla y los contadores del plan, preservar la referencia de ensayo, actualizar ayuda y motivos en ambos idiomas y documentar el cambio.
- Aceptación: decisiones y transporte coinciden con la matriz de casos, el banco conserva sus políticas y el recorrido funciona en móvil y escritorio.
- Validación: `python3 -m unittest discover -s tests -p test_reasoning.py`, `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py`, `./custodia test`
- Evidencias: resultados en el commit y validación de navegador en el registro.
- Commit: 385b90608fd7
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Medir y publicar el coste por nivel en el panel

- Estado: VERIFIED
- Requisitos: SPEC-017-FR-006, SPEC-017-NFR-001
- Criterios asociados: SPEC-017-AC-004
- Dependencias: T001
- Archivos: `core/office.py`, `core/reasoning.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/reference/api.md`, `docs/architecture/telemetry.md`, `docs/development/validation.md`, ambos README
- Implementación: acumular y validar los agregados del modelo, exponer en estado y detalle y comprobar persistencia y cobertura.
- Aceptación: las cifras se conservan al reiniciar, con separación de niveles y de políticas, y se distinguen cero, ausencia y cobertura parcial. El panel no desborda en los anchos probados.
- Validación: `python3 -m unittest discover -s tests -p test_reasoning.py`, `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py`, `./custodia test`
- Evidencias: pruebas en el commit y navegador en el registro.
- Commit: 857ad2526917
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Atender los hallazgos de la auditoría final

- Estado: VERIFIED
- Requisitos: SPEC-017-FR-005
- Criterios asociados: SPEC-017-AC-003
- Dependencias: T001, T002
- Archivos: `web/app.js`, `tests/panel_reasoning.cjs`, `docs/reference/glossary.md`, `docs/development/validation.md`
- Implementación: R1-01 (MEDIUM): la tarjeta «Ajustar el razonamiento local» de la guía del panel describe en español y en inglés la escala de tres niveles y remite a la ayuda de Configuración. R1-02 (MEDIUM): la entrada «Adaptativo (modo)» del glosario resume la política vigente y enlaza la escala de `docs/architecture/reasoning.md` sin copiar la tabla.
- Aceptación: ningún texto del panel ni de `docs/` describe la política de 2.6.0 como vigente. El recorrido de navegador comprueba la tarjeta en ambos idiomas sin desbordamiento.
- Validación: `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py`, `./custodia test`
- Evidencias: salida de las órdenes en el mensaje del commit.
- Commit: 4f6d7fffbb8d
- QA: [revisión](reviews/T003-review.md)
