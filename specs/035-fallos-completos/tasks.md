# Tareas · SPEC-035

## Orden y paralelismo

Cada tarea empieza cuando la anterior está verificada, porque las cuatro modifican `core/office.py` y su documentación. No hay tareas paralelas.

## Implementación

### [x] T001 — Enumerar y conservar todas las pruebas fallidas

- Estado: VERIFIED
- Requisitos: SPEC-035-FR-001, SPEC-035-FR-002, SPEC-035-FR-003, SPEC-035-FR-012, SPEC-035-FR-013, SPEC-035-NFR-001, SPEC-035-NFR-002
- Criterios asociados: SPEC-035-AC-001, SPEC-035-AC-002, SPEC-035-AC-010, SPEC-035-AC-011
- Dependencias: ninguna
- Archivos: `core/stream.py`, `core/sandbox.py`, `core/office.py`, `tests/test_check_report.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`, `docs/architecture/state-and-persistence.md`, `docs/guides/troubleshooting.md`
- Implementación: puntos 1 a 9 del diseño de `plan.md`.
- Aceptación: una comprobación con 35 fallos en 8 archivos llega completa a la corrección, también tras un relevo, y las pruebas nuevas fallan con el código anterior.
- Validación: `./custodia test`
- Evidencias: resultado en el mensaje del commit.
- Commit: cfab5fe, 546c631
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — No repetir un resultado claro y corregir los cortes por tiempo

- Estado: VERIFIED
- Requisitos: SPEC-035-FR-004, SPEC-035-FR-005, SPEC-035-FR-006, SPEC-035-FR-007, SPEC-035-FR-012, SPEC-035-NFR-001
- Criterios asociados: SPEC-035-AC-003, SPEC-035-AC-004, SPEC-035-AC-005, SPEC-035-AC-010, SPEC-035-AC-011
- Dependencias: T001
- Archivos: `core/sandbox.py`, `core/office.py`, `core/stream.py`, `core/authoring.py`, `tests/test_review_first.py`, `tests/test_core.py`, `tests/test_authoring.py`, `tests/test_check_report.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md`
- Implementación: puntos 10 a 15 del diseño de `plan.md` y apuntes R2-01 a R2-03 de la revisión de T001.
- Aceptación: una comprobación larga con 5 fallos o cortada por tiempo se ejecuta una vez y pasa a corrección, y en desarrollo el corte se comunica como fallo de la comprobación.
- Validación: `./custodia test`
- Evidencias: resultado en el mensaje del commit.
- Commit: 8e278e3
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Aclarar qué cubre el comando de comprobación

- Estado: VERIFIED
- Requisitos: SPEC-035-FR-001, SPEC-035-FR-003, SPEC-035-FR-008, SPEC-035-FR-009, SPEC-035-FR-012, SPEC-035-NFR-001
- Criterios asociados: SPEC-035-AC-006, SPEC-035-AC-007, SPEC-035-AC-010
- Dependencias: T002
- Archivos: `core/office.py`, `core/sandbox.py`, `core/stream.py`, `tests/test_review_first.py`, `tests/test_check_report.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/development/validation.md`, `specs/roadmap.md`
- Implementación: puntos 16 a 18 del diseño de `plan.md`, apuntes R1-01 a R1-05 de la revisión de T002, hallazgos de la revisión de T003 y propuesta sobre el código 143 en el roadmap.
- Aceptación: los textos aparecen solo donde corresponde y el ensayo cumple AC-007.
- Validación: `./custodia test` y el [ensayo sintético](quickstart.md)
- Evidencias: resultados en el mensaje del commit y en el registro de validación.
- Commit: 830edfa, df0bd79, 838fa6b
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Ajustar el aviso de tamaño y ampliar el historial

- Estado: VERIFIED
- Requisitos: SPEC-035-FR-010, SPEC-035-FR-011, SPEC-035-FR-012, SPEC-035-NFR-001
- Criterios asociados: SPEC-035-AC-008, SPEC-035-AC-009, SPEC-035-AC-010
- Dependencias: T003
- Archivos: `core/office.py`, `web/app.js`, `web/style.css`, `tests/test_qa_copies.py`, `tests/test_productivity.py`, `tests/panel_overview.py`, `tests/panel_overview.cjs`, `docs/architecture/orchestration.md`, `docs/architecture/frontend.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/guides/troubleshooting.md`, `docs/development/validation.md`
- Implementación: puntos 19 a 21 del diseño de `plan.md`.
- Aceptación: el aviso vuelve a funcionar tras compactar el almacén, y Actividad llega hasta el evento 1000 en escritorio y a 390 px.
- Validación: `./custodia test` y `python3 tests/panel_overview.py` en Chromium
- Evidencias: resultados en el mensaje del commit y en el registro de validación.
- Commit: 445c578, b44cf29
- QA: [revisión](reviews/T004-review.md)
