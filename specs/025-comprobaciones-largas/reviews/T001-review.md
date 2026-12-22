# Revisión · SPEC-025-T001

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T001, commit ca13674
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `core/sandbox.py`, `tests/test_core.py`, `tests/test_transport.py`, `docs/architecture/recovery.md`, `docs/integrations/coding-agents.md`
- Commit revisado: cd5a754acdb2

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en clones temporales del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `cd5a754acdb2…`, árbol limpio |
| `./custodia test` | 603 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_core test_transport`, en un clon | 98 pruebas, OK, con 1 omitida |
| Lectura del diff frente al apartado 1 del plan | Coincide. `profile`, `isolated` y `core/net.py` no cambian. Los lectores sin `waiting` y las sesiones sin `activity` no descuentan tiempo |
| OpenCode instalado, trabajo activo de 45 s en segundo plano, con los límites sin acciones y de herramienta reducidos a 15 s | Termina con `OK`. AC-001 y AC-003 |
| OpenCode instalado, trabajo activo con el límite de espera reducido a 20 s | Corte a los 21 s con el motivo de las 4 h. AC-003 |
| OpenCode instalado, recibo seguido de `background_wait` con un trabajo activo, límite sin acciones de 15 s | Corte a los 16 s por falta de acciones, sin descuento. AC-004 |
| OpenCode instalado, recibo con un proceso separado mediante `nohup` | OpenCode no emite `background_wait` y cierra en menos de 1 s. No queda una espera a la que aplicar la excepción de FR-001 |
| OpenCode instalado, `sleep` en segundo plano con el límite de inactividad reducido a 400 s | Corte a los 401 s por falta de actividad, pese a 4 picos de `opencode` de más de 5 tics en 39 muestras. AC-006 |
| 12 mutaciones de `core/sandbox.py`: exclusión de `opencode`, hijos terminados, `resumed`, recibo, relevo, descuento, límites, `jobs` vacío y `follow` | Las pruebas de la tarea detectan 11. La restante retira la exigencia de que el paso con el recibo haya terminado. En las sondas `background_wait` llegó siempre tras `step_finish`, así que no cambia el resultado |
| Documentación | La tabla del vigilante, la espera, el relevo y los eventos corresponden al código |

### Hallazgos

Sin hallazgos.

### Limitaciones

- Los límites de 40 minutos, 60 minutos, 2 horas y 4 horas se comprobaron con reloj simulado y con valores reducidos, no en tiempo real. No bloquea la aceptación.
- No se usó inferencia real ni cuota externa. El modelo de las sondas es simulado.
- Una búsqueda de texto en `docs/` mostró por error líneas sueltas de un informe excluido por `.gitignore`. No se han usado en esta revisión.

- Veredicto: APPROVED
