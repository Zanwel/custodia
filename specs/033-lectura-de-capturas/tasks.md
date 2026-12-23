# Tareas · SPEC-033

## Orden y paralelismo

Una sola tarea. Empieza cuando SPEC-032 está verificada.

## Implementación

### [x] T001 — Permitir la lectura de la carpeta de capturas

- Estado: VERIFIED
- Requisitos: SPEC-033-FR-001, SPEC-033-FR-002, SPEC-033-FR-003, SPEC-033-FR-004, SPEC-033-FR-005, SPEC-033-NFR-001
- Criterios asociados: SPEC-033-AC-001, SPEC-033-AC-002, SPEC-033-AC-003, SPEC-033-AC-004
- Dependencias: ninguna
- Archivos: `core/sandbox.py`, `core/office.py`, `tests/test_transport.py`, `tests/test_core.py`, `docs/architecture/sandbox-and-security.md`, `docs/reference/agent-environment.md`, `docs/architecture/orchestration.md`, `docs/development/testing.md`, `tests/test_review_first.py`
- Implementación: diseño de `plan.md`.
- Aceptación: la prueba con OpenCode real falla con el perfil anterior y pasa con el nuevo.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: 7dd5248
- QA: [revisión](reviews/T001-review.md)
