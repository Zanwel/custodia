# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: T003, documentar la integración continua (SPEC-019-FR-006, AC-005)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `docs/development/testing.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `specs/roadmap.md`, `.github/workflows/suite.yml`, `specs/019-integracion-continua/spec.md` y `tasks.md`
- Commit revisado: fe92283dd390

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | fe92283dd390; árbol limpio |
| Diff de fb4370d | Solo los cuatro archivos del alcance; el producto y el flujo no cambian |
| Comparación de las órdenes de `testing.md` con `suite.yml` | Coinciden: `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales, `node --check web/app.js`, `npm ci --ignore-scripts --no-audit --no-fund` con los mismos archivos de bloqueo, `playwright install chromium` y `tests/panel_reasoning.py` con `NODE_PATH` y `PYTHONPATH=.` |
| Descripción de disparadores, permisos, matriz 3.11/3.14, dependencia `needs`, omisiones y desviación de Chromium | Coincide con el flujo y con la spec |
| `./custodia test` con datos y raíz temporales (Python 3.14, Node 24) | 527 pruebas OK, 1 omitida; incluye `test_docs.py` |
| Enlaces y ancla `testing.md#integración-continua` | Resuelven; cubiertos por `test_docs.py` |
| Retirada de la fila de integración continua en `roadmap.md` | Correcta; no quedan otras referencias a esa propuesta |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/testing.md` (órdenes de reproducción) | SPEC-019-FR-006 | Las órdenes dan por supuestos Bubblewrap, OpenCode y Node instalados en local y no lo dicen en el apartado, aunque el flujo los instala y exige. Es coherente con `setup.md` y no afecta a AC-005. | Ninguna obligatoria; opcionalmente, enlazar los requisitos de `setup.md`. |

### Limitaciones

No se repitió la ejecución del recorrido de Chromium (no hay Playwright instalado en este entorno) ni se consultó GitHub; el enlace a la propuesta de prueba y los tiempos de `validation.md` se aceptan como los registra la revisión de T001/T002. No bloquea la aceptación, porque AC-005 exige la coincidencia de órdenes, verificada por lectura.

- Veredicto: APPROVED
