# Tareas · SPEC-029

## Orden y paralelismo

T001 → T002 → T003 → T004. T003 usa la telemetría de T002, y T004 rehace vistas que toca T003. Comparten `web/app.js` y los documentos, así que no avanzan en paralelo.

## Implementación

### [x] T001 — Encontrar los agentes instalados

- Estado: VERIFIED
- Requisitos: SPEC-029-FR-001, SPEC-029-FR-002, SPEC-029-FR-003, SPEC-029-NFR-003
- Criterios asociados: SPEC-029-AC-001, SPEC-029-AC-002, SPEC-029-AC-003, SPEC-029-AC-021
- Dependencias: ninguna
- Archivos: `core/common.py`, `core/agents.py`, `core/sandbox.py`, `web/app.js`, `tests/test_tools.py`, `tests/panel_overview.py`, `tests/panel_overview.cjs`, `.github/workflows/suite.yml`, `docs/integrations/coding-agents.md`, `docs/operations/service-management.md`, `docs/reference/configuration.md`, `docs/reference/cli.md`, `docs/development/testing.md`
- Implementación: [Detección](plan.md#1-detección).
- Aceptación: con el `PATH` de la unidad antigua, Claude Code instalado en `~/.local/bin` aparece disponible.
- Validación: `./custodia test`, `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_overview.py` con Playwright en `NODE_PATH`.
- Evidencias: resultados en el mensaje del commit.
- Commit: 005a4aa, 988810e, bfadedf
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Medir la velocidad del momento

- Estado: VERIFIED
- Requisitos: SPEC-029-FR-007, SPEC-029-FR-008, SPEC-029-FR-009, SPEC-029-FR-010, SPEC-029-FR-011, SPEC-029-FR-012, SPEC-029-FR-013, SPEC-029-NFR-003, SPEC-029-NFR-004
- Criterios asociados: SPEC-029-AC-007, SPEC-029-AC-008, SPEC-029-AC-009, SPEC-029-AC-010, SPEC-029-AC-011, SPEC-029-AC-012, SPEC-029-AC-013, SPEC-029-AC-021
- Dependencias: T001
- Archivos: `core/telemetry.py`, `core/sandbox.py`, `web/app.js`, `tests/test_speed.py`, `tests/test_core.py`, `tests/test_productivity.py`, `tests/test_transport.py`, `docs/architecture/telemetry.md`, `docs/architecture/sandbox-and-security.md`, `docs/integrations/inference-engines.md`, `docs/reference/api.md`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: [Velocidades](plan.md#2-velocidades). La parte visible de AC-012 y AC-013 se comprueba en T003.
- Aceptación: con un servidor que solo actualiza `/metrics` al terminar, la API da la velocidad viva durante la generación.
- Validación: `./custodia test`.
- Evidencias: resultados y coste medido del análisis en el mensaje del commit.
- Commit: a2bd077, ea12378
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Controlar el proyecto y leer los medidores

- Estado: VERIFIED
- Requisitos: SPEC-029-FR-004, SPEC-029-FR-005, SPEC-029-FR-006, SPEC-029-FR-010, SPEC-029-FR-012, SPEC-029-FR-013, SPEC-029-FR-014, SPEC-029-NFR-001
- Criterios asociados: SPEC-029-AC-004, SPEC-029-AC-005, SPEC-029-AC-006, SPEC-029-AC-010, SPEC-029-AC-012, SPEC-029-AC-013, SPEC-029-AC-014, SPEC-029-AC-020
- Dependencias: T002
- Archivos: `core/office.py`, `web/app.js`, `web/style.css`, `tests/test_extend.py`, `tests/panel_overview.py`, `tests/panel_overview.cjs`, `docs/architecture/telemetry.md`, `docs/architecture/frontend.md`, `docs/architecture/state-and-persistence.md`, `docs/architecture/recovery.md`, ambos README
- Implementación: `begun`, `mainAction`, `onScreen`, `alerts` y los medidores de [Panel](plan.md#3-panel).
- Aceptación: pausar y reanudar desde Resumen, con el proyecto fijo en pantalla.
- Validación: `./custodia test`, `node --check web/app.js` y los tres recorridos `tests/panel_*.py` con Playwright en `NODE_PATH`.
- Evidencias: resultados en el mensaje del commit.
- Commit: 8c26cb4, 05ebb11
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Rediseñar las vistas

- Estado: VERIFIED
- Requisitos: SPEC-029-FR-015, SPEC-029-FR-016, SPEC-029-FR-017, SPEC-029-FR-018, SPEC-029-FR-019, SPEC-029-NFR-001, SPEC-029-NFR-002
- Criterios asociados: SPEC-029-AC-015, SPEC-029-AC-016, SPEC-029-AC-017, SPEC-029-AC-018, SPEC-029-AC-019, SPEC-029-AC-020
- Dependencias: T003
- Archivos: `web/app.js`, `web/style.css`, `web/index.html`, `tests/panel_overview.py`, `tests/panel_overview.cjs`, `tests/panel_reasoning.cjs`, `tests/panel_creation.cjs`, `tests/test_speed.py`, `core/telemetry.py`, `specs/029-panel-y-telemetria/plan.md`, `docs/architecture/frontend.md`, `docs/architecture/telemetry.md`, `docs/development/validation.md`, `docs/panel.png`, `docs/panel.en.png`, ambos README
- Implementación: `keepView`, tareas, Telemetría, Actividad, Configuración y los hallazgos A-01 a A-12, según [Panel](plan.md#3-panel). Las capturas de los README se rehacen con datos sintéticos.
- Aceptación: cada fila de la [auditoría](research.md#auditoría-del-panel) está resuelta.
- Validación: la de T003 y la comprobación de contraste de `tests/panel_overview.cjs`.
- Evidencias: resultados en el mensaje del commit.
- Commit: dd315b0, 1ed3bee, 03f396e
- QA: [revisión](reviews/T004-review.md)
