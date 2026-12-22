# Revisión · SPEC-026

## Ronda 1 · 2026-12-22

- Especificación: SPEC-026
- Alcance: T001 (commit e440086)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/026-reloj-reciente/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `docs/architecture/recovery.md`
- Commit revisado: 0b1fd3cbe5c4

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `0b1fd3cbe5c4…`, árbol limpio |
| `git show e440086` y `git show --stat e440086` | Solo cambian `core/sandbox.py` (una línea), `tests/test_core.py` (una prueba) y `tasks.md` de esta especificación. Cumple NFR-001 y coincide con el diseño de `plan.md` |
| `./custodia test` en el commit revisado | 626 pruebas, OK, sin omisiones |
| Lectura de `Activity`, `Watchdog` y `run`, y búsqueda de `resumed` en `core/` | `resumed` solo se usa en `__init__`, `follow` y `check`. Con menos infinito, `max` devuelve la última petición hasta que se cierra una espera |
| `LongWaits` en un worktree temporal, con el valor nuevo y con `0` | Con el nuevo, 7 pruebas, OK. Con `0` solo falla `test_a_recent_boot_does_not_hide_a_stuck_tool`, con `Fault not raised`. La prueba reproduce AC-001 |
| `test_watchdog_tool_is_alive` con el reloj en 300 s, mediante `unshare -U --map-current-user -T --monotonic=-N --fork` | Con `0` falla con `Fault not raised`. Con el valor nuevo pasa |
| `./custodia test` completo, en una sola ejecución que empieza con el reloj en 300 s | 626 pruebas, OK, 1 omitida (`test_display`) |
| `Watchdog.check` con reloj simulado entre 0 y 10⁹ s, sin esperas y con CPU | Con la última petición a 99.999 s corta en todos los instantes, salvo lo descrito en R1-01. A 3.600 s justos no corta, igual que antes |
| `LongWaits` con la asignación de `follow` anulada | Falla: el invariante posterior a una espera sigue protegido por las pruebas |
| `python3 tests/vigencia.py` | Único candidato: el cambio de `spec.md` en befbc1a. Solo precisa la motivación según R1-01 de la revisión de especificación, sin tocar requisitos ni criterios. No es sustancial |

Requisitos y criterios: FR-001, NFR-001, AC-001 y AC-002 se cumplen. No hay cambios de seguridad, contratos ni documentación descrita. Los mensajes de los commits no contienen rutas personales ni identificadores de sesión.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/sandbox.py:207` y `:817` | SPEC-026-FR-001 | `Activity.last_byte` empieza en `0.0`, con la misma ambigüedad que tenía `resumed`. Si el reloj marca menos de 8 s y no ha llegado ningún byte, `check` devuelve «generando» y no evalúa el límite. Solo lo retrasa hasta el segundo 8 y es anterior a T001. No altera desde cuándo se cuenta el límite ni es alcanzable en la práctica, porque exige una petición anterior al arranque | Ninguna obligatoria. El alcance aprobado se limita a `resumed`: si se quiere uniformidad, proponerlo en otra especificación |

R1-01 se acepta sin corrección: no tiene efecto en el uso real ni en la suite, y corregirlo aquí saldría del alcance.

### Limitaciones

- La integración continua solo se puede comprobar tras un envío autorizado, como recoge AN-01. No bloquea: el fallo y su corrección se reproducen en local con el reloj desplazado.
- `test_display` se omitió en la ejecución con el reloj desplazado, porque la pantalla virtual no está preparada en el worktree temporal. Pasó en la ejecución normal. No bloquea.

- Veredicto: APPROVED
