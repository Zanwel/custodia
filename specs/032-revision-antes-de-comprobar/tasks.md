# Tareas · SPEC-032

## Orden y paralelismo

T002, T003 y T004 dependen de T001. Las tres primeras modifican `core/office.py`, así que se hacen en serie. T004 corrige el hallazgo de la auditoría final.

## Implementación

### [x] T001 — Revisar antes de ejecutar una comprobación larga

- Estado: VERIFIED
- Requisitos: SPEC-032-FR-001, SPEC-032-FR-002, SPEC-032-FR-003, SPEC-032-FR-004, SPEC-032-FR-005, SPEC-032-FR-013, SPEC-032-NFR-001, SPEC-032-NFR-002
- Criterios asociados: SPEC-032-AC-001, SPEC-032-AC-002, SPEC-032-AC-003, SPEC-032-AC-004, SPEC-032-AC-005, SPEC-032-AC-011, SPEC-032-AC-012
- Dependencias: ninguna
- Archivos: `core/office.py`, `core/sandbox.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/development/testing.md`
- Implementación: puntos 1 a 6 y 10 del diseño de `plan.md`.
- Aceptación: las pruebas nuevas de orden fallan con el `core/office.py` anterior y pasan con el nuevo.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: 5523b41, 447bfa5
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Explicar el reparto de pruebas y exigir revisiones completas en los encargos

- Estado: VERIFIED
- Requisitos: SPEC-032-FR-006, SPEC-032-FR-007, SPEC-032-FR-008, SPEC-032-FR-009, SPEC-032-FR-010, SPEC-032-NFR-001
- Criterios asociados: SPEC-032-AC-006, SPEC-032-AC-007, SPEC-032-AC-008, SPEC-032-AC-011
- Dependencias: T001
- Archivos: `core/office.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/development/validation.md`, `docs/guides/troubleshooting.md`
- Implementación: punto 7 del diseño de `plan.md`.
- Aceptación: el registro de validación declara que no hubo inferencia real. Los encargos y las continuaciones de cada fase contienen los textos que les corresponden y ninguno más.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: df15552, 9ce57ca
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Evitar avisos repetidos o causados por la pausa

- Estado: VERIFIED
- Requisitos: SPEC-032-FR-011, SPEC-032-FR-012, SPEC-032-NFR-002
- Criterios asociados: SPEC-032-AC-009, SPEC-032-AC-010, SPEC-032-AC-011
- Dependencias: T001
- Archivos: `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`
- Implementación: puntos 8 y 9 del diseño de `plan.md`.
- Aceptación: las pruebas nuevas fallan con el código anterior y pasan con el nuevo.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: abfd0af
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Describir el orden nuevo en los README

- Estado: VERIFIED
- Requisitos: SPEC-032-FR-002, SPEC-032-FR-003
- Criterios asociados: SPEC-032-AC-002, SPEC-032-AC-004
- Dependencias: T001
- Archivos: `README.md`, `README.en.md`
- Implementación: corregir el párrafo que explica la comprobación y la revisión (R1-01 de la auditoría final).
- Aceptación: los dos README describen el mismo orden y coinciden con el [ciclo de una tarea](../../docs/architecture/orchestration.md).
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: 531a955
- QA: [revisión](reviews/T004-review.md)
