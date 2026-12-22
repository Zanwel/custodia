# Tareas · SPEC-031

## Orden y paralelismo

T001 no depende de ninguna tarea. T003 depende de T002, que crea `tests/test_general_audit.py`. No hay tareas en paralelo, porque T002 y T003 comparten también documentos.

## Implementación

### [x] T001 — Mostrar todas las tareas y ajustar las acciones y cifras del panel

- Estado: VERIFIED
- Requisitos: SPEC-031-FR-001, SPEC-031-FR-002, SPEC-031-FR-003, SPEC-031-FR-004, SPEC-031-NFR-001, SPEC-031-NFR-002
- Criterios asociados: SPEC-031-AC-001, SPEC-031-AC-002, SPEC-031-AC-003, SPEC-031-AC-004, SPEC-031-AC-010
- Dependencias: ninguna
- Archivos: `web/app.js`, `tests/panel_overview.cjs`, `tests/panel_overview.py`, `docs/architecture/frontend.md`, `docs/development/validation.md`, `README.md`, `README.en.md`
- Implementación: puntos 1 a 4 del diseño de `plan.md`.
- Aceptación: el recorrido ampliado falla con el `web/app.js` anterior y pasa con el nuevo.
- Validación: `./custodia test`, `node --check web/app.js` y los tres recorridos del panel.
- Evidencias: resultados en el mensaje del commit.
- Commit: 5b00f91, 9dd13d2
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Corregir el reintento, el escalado retirado y la pausa de los demás proyectos

- Estado: VERIFIED
- Requisitos: SPEC-031-FR-005, SPEC-031-FR-007, SPEC-031-FR-008, SPEC-031-NFR-001
- Criterios asociados: SPEC-031-AC-005, SPEC-031-AC-007, SPEC-031-AC-008, SPEC-031-AC-010
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_general_audit.py`, `tests/test_core.py`, `tests/test_extend.py`, `docs/architecture/recovery.md`, `docs/architecture/scheduling-and-concurrency.md`, `docs/reference/api.md`, `docs/reference/configuration.md`, `docs/reference/agent-environment.md`
- Implementación: puntos 5, 7 y 8 del diseño de `plan.md`.
- Aceptación: las pruebas nuevas fallan con el `core/office.py` anterior y pasan con el nuevo.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: 9a55842, fb25d37
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Validar los títulos de los hitos y admitir modelos con varias barras

- Estado: VERIFIED
- Requisitos: SPEC-031-FR-006, SPEC-031-FR-009, SPEC-031-NFR-001
- Criterios asociados: SPEC-031-AC-006, SPEC-031-AC-009, SPEC-031-AC-010
- Dependencias: T002
- Archivos: `core/spec.py`, `core/common.py`, `tests/test_general_audit.py`, `docs/reference/api.md`, `docs/reference/configuration.md`, `docs/reference/managed-sdd-contract.md`
- Implementación: puntos 6 y 9 del diseño de `plan.md`.
- Aceptación: las pruebas nuevas fallan con el código anterior y pasan con el nuevo.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: 8a7701f
- QA: [revisión](reviews/T003-review.md)
