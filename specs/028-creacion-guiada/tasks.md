# Tareas · SPEC-028

## Orden y paralelismo

T001 → T002 → T003 → T004 → T005. T003 usa la API de T002 y T004 describe el resultado. Todas comparten archivos con la anterior, así que no avanzan en paralelo.

## Implementación

### [x] T001 — Encargo, mapa y comprobación de la documentación

- Estado: VERIFIED
- Requisitos: SPEC-028-FR-007, SPEC-028-FR-008, SPEC-028-FR-009, SPEC-028-FR-010, SPEC-028-FR-011, SPEC-028-FR-012, SPEC-028-FR-013, SPEC-028-FR-015, SPEC-028-FR-022, SPEC-028-NFR-001, SPEC-028-NFR-003, SPEC-028-NFR-006
- Criterios asociados: SPEC-028-AC-007, SPEC-028-AC-008, SPEC-028-AC-009, SPEC-028-AC-010, SPEC-028-AC-011, SPEC-028-AC-012, SPEC-028-AC-013, SPEC-028-AC-015, SPEC-028-AC-020, SPEC-028-AC-022, SPEC-028-AC-025, SPEC-028-AC-028
- Dependencias: ninguna
- Archivos: `core/authoring.py`, `core/spec.py`, `core/office.py`, `tests/test_authoring.py`, `tests/test_core.py`, `tests/test_audit.py`, `docs/integrations/coding-agents.md`
- Implementación: apartados 1 a 4 y 7 del [diseño](plan.md#diseño-propuesto). `Office.document` usa el encargo y la comprobación nuevos con una sola pasada, y `Office.execute` el límite nuevo.
- Aceptación: cada hueco introducido por separado se detecta y el ejemplo del encargo no contiene ninguno.
- Validación: `./custodia test`.
- Evidencias: resultado en el mensaje del commit.
- Commit: 577e4d8, 457ca39
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Ampliaciones, repaso, cancelación e hitos

- Estado: VERIFIED
- Requisitos: SPEC-028-FR-002, SPEC-028-FR-003, SPEC-028-FR-004, SPEC-028-FR-005, SPEC-028-FR-006, SPEC-028-FR-007, SPEC-028-FR-014, SPEC-028-FR-016, SPEC-028-FR-017, SPEC-028-FR-018, SPEC-028-FR-020, SPEC-028-FR-021, SPEC-028-NFR-002, SPEC-028-NFR-005
- Criterios asociados: SPEC-028-AC-002, SPEC-028-AC-003, SPEC-028-AC-004, SPEC-028-AC-005, SPEC-028-AC-006, SPEC-028-AC-007, SPEC-028-AC-014, SPEC-028-AC-016, SPEC-028-AC-017, SPEC-028-AC-018, SPEC-028-AC-021, SPEC-028-AC-024, SPEC-028-AC-026, SPEC-028-AC-027
- Dependencias: T001
- Archivos: `core/office.py`, `core/authoring.py`, `core/spec.py`, `tests/test_extend.py`, `tests/test_authoring.py`, `tests/test_audit.py`, `tests/test_core.py`
- Implementación: apartados 5, 6 y 8 del diseño y los datos de [data-model.md](data-model.md).
- Aceptación: una ampliación simulada conserva las tareas aprobadas, pasa por el repaso y queda en pausa. Su cancelación recupera el estado anterior, también con la documentación ya confirmada.
- Validación: `./custodia test`.
- Evidencias: resultado en el mensaje del commit.
- Commit: 8241e31, cc7b37a, 39393af
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Asistente de alta y ficha del proyecto

- Estado: VERIFIED
- Requisitos: SPEC-028-FR-001, SPEC-028-FR-016, SPEC-028-FR-017, SPEC-028-FR-018, SPEC-028-FR-019, SPEC-028-FR-020, SPEC-028-NFR-003, SPEC-028-NFR-004
- Criterios asociados: SPEC-028-AC-001, SPEC-028-AC-016, SPEC-028-AC-017, SPEC-028-AC-018, SPEC-028-AC-019, SPEC-028-AC-022, SPEC-028-AC-023, SPEC-028-AC-026
- Dependencias: T002
- Archivos: `web/app.js`, `web/style.css`, `tests/panel_creation.py`, `tests/panel_creation.cjs`, `tests/panel_reasoning.cjs`, `.github/workflows/suite.yml`
- Implementación: apartado 9 del diseño y la ayuda del panel en los dos idiomas.
- Aceptación: el recorrido crea un proyecto nuevo y una ampliación desde el navegador en todos los anchos e idiomas.
- Validación: `./custodia test`, `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_creation.py` y `PYTHONPATH=. python3 tests/panel_reasoning.py`, estas dos con Playwright en `NODE_PATH`.
- Evidencias: resultados en el mensaje del commit.
- Commit: b288fdc, 043ce8e
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Guía, referencia y README

- Estado: VERIFIED
- Requisitos: SPEC-028-FR-019
- Criterios asociados: SPEC-028-AC-019
- Dependencias: T003
- Archivos: ambos README, `docs/guides/spec-driven-development.md`, `docs/guides/managed-projects.md`, `docs/reference/api.md`, `docs/reference/managed-sdd-contract.md`, `docs/reference/glossary.md`, `docs/architecture/orchestration.md`, `docs/architecture/overview.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/architecture/frontend.md`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/integrations/coding-agents.md`, `specs/roadmap.md`, `web/app.js`, `tests/panel_creation.cjs`
- Implementación: corregir la observación R2-01 de T003 y describir el comportamiento de T001 a T003 en el documento responsable de cada tema y registrar la validación en navegador. El roadmap recoge la limitación de las huellas con bloques de código.
- Aceptación: ningún documento describe el alta anterior.
- Validación: `./custodia test`.
- Evidencias: resultado en el mensaje del commit.
- Commit: 1591ddf
- QA: [revisión](reviews/T004-review.md)

### [x] T005 — Hallazgos de la auditoría final

- Estado: VERIFIED
- Requisitos: SPEC-028-FR-018, SPEC-028-FR-020, SPEC-028-NFR-003
- Criterios asociados: SPEC-028-AC-018, SPEC-028-AC-026
- Dependencias: T004
- Archivos: `core/authoring.py`, `core/office.py`, `core/spec.py`, `web/app.js`, `tests/test_authoring.py`, `tests/test_extend.py`, `tests/panel_creation.py`, `tests/panel_creation.cjs`, `docs/reference/api.md`, `docs/architecture/state-and-persistence.md`, `docs/development/validation.md`, `specs/028-creacion-guiada/data-model.md`
- Implementación: reservar en toda ampliación posterior los identificadores de un plan manual sustituido (R1-01), leer los archivos del proyecto sin esperar a un FIFO (R1-02) y pedir la inicialización de Git solo en carpetas con contenido (R1-03).
- Aceptación: las tres sondas de la [auditoría](reviews/final-review.md) dan el resultado correcto.
- Validación: `./custodia test`, `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_creation.py` y `PYTHONPATH=. python3 tests/panel_reasoning.py`, estas dos con Playwright en `NODE_PATH`.
- Evidencias: resultados en el mensaje del commit.
- Commit: 16753f1
- QA: [revisión](reviews/T005-review.md)
