# Revisión · SPEC-017

## Ronda 1 · 2026-12-21

- Especificación: SPEC-017
- Alcance: T001 (SPEC-017-FR-001, FR-002, FR-003, FR-004, FR-005, FR-007, NFR-001; SPEC-017-AC-001, AC-002, AC-003, AC-005). Commit de implementación 385b90608fd7
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/017-adaptativo-tres-niveles/spec.md`, `plan.md`, `tasks.md`, `contracts/lectura.md`, `core/reasoning.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/live_review.py`, `tests/review_trial.py`, `tests/test_review_cost.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/reasoning.md`, `docs/reference/api.md`, ambos README
- Commit revisado: 7edb22b1eb40

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 7edb22b1eb40 y el árbol está limpio. El diff con 385b90608fd7 solo toca `tasks.md` |
| `./custodia test` | 489 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 24 pruebas, OK |
| `node --check web/app.js` | OK |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` (con Playwright resuelto por `NODE_PATH`) | es y en a 320, 360, 390 y 1280 px: OK |
| Lectura de `core/reasoning.py` frente a FR-001 a FR-004 | La tabla, el mayor nivel aplicable, los contadores, la prioridad de la guía en Bajo, el respaldo `fallback`/`limited` y los límites 8192/16384/16384 coinciden con la especificación |
| Lectura de la referencia histórica en `tests/live_review.py` frente a `core/reasoning.py` de 385b906^ | `baseline`, `baseline_quality` y `baseline_intervene` reproducen la versión 2.6.0. Las tres políticas del banco delegan en ella y `decided()` restaura las funciones nuevas al salir (FR-007, AC-005) |
| Lectura de `web/app.js` y `contracts/lectura.md` | Los motivos nuevos y la ayuda por perfil existen en español e inglés y coinciden con el contrato |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/validation.md` | SPEC-017-AC-003 | El recorrido de navegador exige Playwright, que no está en el repositorio. Sin `NODE_PATH` la orden de la tarea falla con `Cannot find module 'playwright'`. No hay un límite documentado | Indicar en la validación o en `testing.md` cómo se resuelve Playwright. No bloquea la aceptación |

### Limitaciones

No se midió inferencia real ni la aplicación interna del nivel, fuera del alcance. El recorrido de navegador se repitió con un Playwright externo al repositorio. No se evaluó la telemetría por nivel (T002).

- Veredicto: APPROVED
