# Revisión · SPEC-025-T006

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T006, commit 9059053
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `core/office.py`, `core/sandbox.py`, `tests/test_core.py`, `tests/test_transport.py`, `docs/reference/agent-environment.md`
- Commit revisado: cd5a754acdb2

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en clones temporales del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `cd5a754acdb2…`, árbol limpio |
| `./custodia test` | 603 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_core test_transport`, en un clon | 98 pruebas, OK, con 1 omitida |
| Lectura del diff frente al apartado 5 del plan | `TOOLS_ORDER` y `QA_ORDER` tienen el texto aprobado. `brief` incluye `TOOLS_ORDER` en todas las fases y modos. Una sesión continuada conserva ese encargo en su historial |
| OpenCode instalado con modelo simulado: herramientas anunciadas | `read`, `write`, `edit`, `grep`, `glob` y `shell` están en la lista. AC-013 |
| Las mismas herramientas sobre `/tmp` | `shell` escribe y lee. Las cinco de archivos se rechazan por `external_directory`. `read` funciona en `/work`. El encargo y `docs/reference/agent-environment.md` son exactos |
| Llamada a `read.read` | OpenCode responde que la herramienta no existe, como describe la especificación |
| 2 mutaciones: retirar `TOOLS_ORDER` de `brief` y citar un nombre inexistente | Las pruebas detectan ambas |
| Permisos | `sandbox.profile` no cambia |

### Hallazgos

Sin hallazgos.

### Limitaciones

- No se puede medir sin inferencia real si el encargo reduce las llamadas con nombres inexistentes. No bloquea: la especificación aplaza esa medida a los registros de uso y FR-012 es SHOULD.
- No se usó inferencia real ni cuota externa. El modelo de las sondas es simulado.
- Una búsqueda de texto en `docs/` mostró por error líneas sueltas de un informe excluido por `.gitignore`. No se han usado en esta revisión.

- Veredicto: APPROVED
