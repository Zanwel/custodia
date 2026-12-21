# Revisión · SPEC-017

## Ronda 1 · 2026-12-21

- Especificación: SPEC-017
- Alcance: T002 (SPEC-017-FR-006, SPEC-017-NFR-001; SPEC-017-AC-004). Commit de implementación 857ad2526917
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/017-adaptativo-tres-niveles/spec.md`, `tasks.md`, `data-model.md`, `core/reasoning.py`, `core/office.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/reference/api.md`, `docs/architecture/telemetry.md`, `docs/development/validation.md`, ambos README
- Commit revisado: 0467feb85c83

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 0467feb85c83 y el árbol está limpio. El diff con 857ad2526917 solo toca `tasks.md` |
| `./custodia test` | 491 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 26 pruebas, OK |
| `node --check web/app.js` | OK |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` (Playwright externo por `NODE_PATH`) | es y en a 320, 360, 390 y 1280 px: OK |
| Lectura de `core/office.py` y `core/reasoning.py` | El nivel se toma de la decisión reservada con la que se abrió el intento, en el mismo cierre y con los mismos intervalos que `stats.evaluation`. `effort_level` excluye manual, documentación y nube. El peso aprobado se suma solo en la QA aprobada de ese nivel. Un mapa inválido se omite del estado y empieza limpio al cerrar el siguiente intento, sin perder las demás estadísticas (FR-006, NFR-001) |
| Lectura de `test_cost_by_requested_level` y `test_invalid_level_costs_are_ignored` | Cubren varios niveles y fases, cierre repetido, reinicio, igualdad de sumas con `stats.evaluation` y `sessions`, exclusión de manual, documentación y nube, y mapas inválidos (AC-004) |
| Lectura de `web/app.js` | El bloque distingue ausencia («Sin mediciones»), cero, «Sin peticiones», cobertura parcial y tiempo cero (tasa «—»). Escapa los textos con `esc` y las cadenas nuevas tienen traducción al inglés |
| Lectura de la documentación | `api.md`, `telemetry.md`, README y `validation.md` describen el comportamiento y corrigen R1-01 de T001. No añaden dependencias ni datos de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/017-adaptativo-tres-niveles/tasks.md:27` | SPEC-017-FR-006 | El campo Archivos de T002 incluye `web/style.css`, pero el commit no lo modifica. Los recorridos no muestran desbordamiento, por lo que no afecta a la aceptación | Retirar `web/style.css` de la lista o anotar que no hizo falta |

### Limitaciones

No se midió inferencia real. Los datos del navegador son sintéticos. Playwright se resolvió desde una instalación externa al repositorio. No se evaluó la auditoría final de la especificación.

- Veredicto: APPROVED
