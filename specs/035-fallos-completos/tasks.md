# Tareas · SPEC-035

## Orden y paralelismo

Cada tarea empieza cuando la anterior está verificada, porque las tres modifican `core/office.py` y su documentación. No hay tareas paralelas.

## Implementación

### [ ] T001 — Enumerar todas las pruebas fallidas

- Estado: PENDING
- Requisitos: SPEC-035-FR-001, SPEC-035-FR-002, SPEC-035-FR-003, SPEC-035-FR-012, SPEC-035-NFR-001, SPEC-035-NFR-002
- Criterios asociados: SPEC-035-AC-001, SPEC-035-AC-002, SPEC-035-AC-010
- Dependencias: ninguna
- Archivos: `core/stream.py`, `core/sandbox.py`, `tests/test_check_report.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`
- Implementación: puntos 1 a 6 del diseño de `plan.md` y `failures` en `CheckFailed`.
- Aceptación: una comprobación con 35 fallos en 8 archivos llega completa a la corrección, y las pruebas nuevas fallan con el código anterior.
- Validación: `./custodia test`
- Evidencias: resultado en el mensaje del commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — No repetir un resultado claro y corregir los cortes por tiempo

- Estado: PENDING
- Requisitos: SPEC-035-FR-004, SPEC-035-FR-005, SPEC-035-FR-006, SPEC-035-FR-007, SPEC-035-FR-012, SPEC-035-NFR-001
- Criterios asociados: SPEC-035-AC-003, SPEC-035-AC-004, SPEC-035-AC-005, SPEC-035-AC-010
- Dependencias: T001
- Archivos: `core/sandbox.py`, `core/office.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md`
- Implementación: puntos 7 a 12 del diseño de `plan.md`.
- Aceptación: una comprobación larga con 5 fallos o cortada por tiempo se ejecuta una vez y pasa a corrección, y en desarrollo el corte se comunica como fallo de la comprobación.
- Validación: `./custodia test`
- Evidencias: resultado en el mensaje del commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Aclarar el alcance del comando y ajustar los avisos

- Estado: PENDING
- Requisitos: SPEC-035-FR-001, SPEC-035-FR-003, SPEC-035-FR-008, SPEC-035-FR-009, SPEC-035-FR-010, SPEC-035-FR-011, SPEC-035-FR-012, SPEC-035-NFR-001
- Criterios asociados: SPEC-035-AC-006, SPEC-035-AC-007, SPEC-035-AC-008, SPEC-035-AC-009, SPEC-035-AC-010
- Dependencias: T002
- Archivos: `core/office.py`, `tests/test_review_first.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `docs/architecture/state-and-persistence.md`, `docs/guides/troubleshooting.md`, `docs/reference/configuration.md`, `docs/development/validation.md`
- Implementación: puntos 13 a 16 del diseño de `plan.md`.
- Aceptación: los textos aparecen solo donde corresponde y el ensayo cumple AC-007.
- Validación: `./custodia test` y el [ensayo sintético](quickstart.md)
- Evidencias: resultados en el mensaje del commit y en el registro de validación.
- Commit: pendiente
- QA: pendiente
