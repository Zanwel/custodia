# Tareas · SPEC-027

## Orden y paralelismo

Una sola tarea, sin dependencias.

## Implementación

### [x] T001 — Retirar la opción y dejar la red siempre activa

- Estado: VERIFIED
- Requisitos: SPEC-027-FR-001, SPEC-027-FR-002, SPEC-027-FR-003, SPEC-027-FR-004, SPEC-027-FR-005, SPEC-027-NFR-001, SPEC-027-NFR-002
- Criterios asociados: SPEC-027-AC-001, SPEC-027-AC-002, SPEC-027-AC-003, SPEC-027-AC-004, SPEC-027-AC-005, SPEC-027-AC-006, SPEC-027-AC-007
- Dependencias: ninguna
- Archivos: `core/common.py`, `core/sandbox.py`, `core/office.py`, `web/app.js`, `tests/test_core.py`, `tests/test_net.py`, `tests/test_audit.py`, `tests/test_productivity.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, ambos README, `docs/reference/agent-environment.md`, `docs/reference/configuration.md`, `docs/reference/api.md`, `docs/reference/glossary.md`, `docs/architecture/sandbox-and-security.md`, `docs/architecture/frontend.md`, `docs/development/testing.md`
- Implementación: los cinco puntos del [diseño](plan.md#diseño-propuesto).
- Aceptación: una configuración antigua con la red desactivada produce sesiones con red, y ningún texto ni control ofrece desactivarla.
- Validación: `./custodia test`, `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py` (requiere Playwright en `NODE_PATH`), `git diff --stat 9ac3522 -- core/net.py` sin resultados y lectura de `git diff 9ac3522 -- core/sandbox.py`, que solo cambia los dos lectores del campo.
- Evidencias: resultados en el mensaje del commit.
- Commit: a6eeffe
- QA: [revisión](reviews/T001-review.md)
