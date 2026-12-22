# Revisión · SPEC-026

## Ronda 1 · 2026-12-22

- Especificación: SPEC-026
- Alcance: especificación completa, commits de d5b8125 (sin incluirlo) a fb6c003, y Definition of Done
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/026-reloj-reciente/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `CHANGELOG.md`, `docs/reference/configuration.md`, `docs/architecture/recovery.md`
- Commit revisado: fb6c00331f33

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `fb6c00331f33…`, árbol limpio |
| `git diff d5b8125 fb6c003` y `git show --stat` de T001 y de la convergencia | En código solo cambian el valor inicial de `Watchdog.resumed`, una prueba y `VERSION`. T001 (e440086) se limita a los archivos que admite NFR-001 |
| `./custodia test` en el commit revisado | 626 pruebas, OK, sin omisiones |
| `./custodia test` en un worktree temporal, en una sola ejecución con el reloj monótono en 300 s mediante `unshare -U --map-current-user -T --monotonic=-N --fork` | 626 pruebas, OK, 1 omitida (`test_display`) |
| `LongWaits` y `test_watchdog_tool_is_alive` con el reloj en 300 s y `resumed` devuelto a `0` | Fallan la prueba nueva y `test_watchdog_tool_is_alive`, ambas con `Fault not raised`. Las otras seis pasan |
| Lectura de `Activity`, `Watchdog` y `run`, y búsqueda de `resumed` y `last_request` | `resumed` solo se usa en `__init__`, `follow` y `check`. `last_request` solo recibe valores de `time.monotonic()`, así que el límite no cambia en el uso real |
| `python3 tests/vigencia.py` | T001 vigente. Único candidato: `spec.md` en befbc1a, que precisa la motivación según R1-01 de la revisión de especificación. No toca requisitos, criterios, plan ni tareas: no es sustancial |
| Versionado en fb6c003 | `PATCH`, el mínimo de una Corrección: de 2.10.0 a 2.10.1. `main` sigue en d5b8125. Coinciden `VERSION`, la cabecera, `CHANGELOG.md` y Configuración |
| `gh run list` para d5b8125 | La ejecución de la suite en `main` terminó en fallo, como describe el problema |
| Búsqueda de rutas personales, correos e identificadores de sesión en el diff y en los mensajes | Sin datos privados. Los commits solo declaran `Co-Authored-By` |

Requisitos y criterios:

| Elemento | Resultado |
| --- | --- |
| FR-001, AC-001 | Cumplen: con menos infinito, `max` devuelve la última petición hasta que se cierra una espera, con cualquier valor del reloj. La prueba nueva reproduce el criterio y falla con el valor anterior |
| NFR-001, AC-002 | Cumplen: `git show --stat e440086` solo muestra los archivos permitidos y la suite pasa |
| Invariante de SPEC-025 | Se conserva: `follow` no cambia y `test_a_background_wait_lasts_four_hours` pasa |

Definition of Done:

| Criterio | Resultado |
| --- | --- |
| 1, 3, 4, 10 | Requisitos MUST satisfechos, suite en verde con los dos relojes, sin regresiones detectadas y resultados reproducidos. No hay `quickstart.md` |
| 2, 5 | T001 está `[x]` con revisión `APPROVED`. Ninguna revisión deja hallazgos CRITICAL ni HIGH |
| 6 | Principios III y IV sin cambios: no se tocan permisos, montajes, red ni credenciales |
| 7 | Sin contratos afectados ni migraciones |
| 8 | `CHANGELOG.md` y Configuración están actualizados. El límite que describe `docs/architecture/recovery.md` no cambia |
| 9 | La acredita el veredicto de esta ronda |
| 11 | El commit de T001 existe y el commit revisado lo contiene. Árbol sin trabajo pendiente |
| 12 | Límites registrados en AN-01, en las revisiones y en esta ronda |
| 13 | Versión asignada en el commit que pide la auditoría y coherente con el registro |

### Hallazgos

Ninguno nuevo. El hallazgo LOW de la revisión de T001 sobre `Activity.last_byte` sigue aceptado sin corrección: es anterior a esta especificación, queda fuera de su alcance y no afecta al uso real ni a la suite.

### Limitaciones

- El criterio de éxito, la integración continua en verde, solo se puede comprobar tras un envío autorizado. No bloquea: no es un criterio de aceptación, y el fallo y su corrección se reproducen en local con el reloj desplazado.
- `test_display` se omitió con el reloj desplazado, porque la pantalla virtual no está preparada en el worktree temporal. Pasó en la ejecución normal. No bloquea.
- Las pruebas se ejecutaron con el Python del entorno local, no con la matriz de 3.11 y 3.14 de la integración continua. No bloquea.
- Sin cambios en `web/`, no procede la comprobación en navegador.

- Veredicto: APPROVED
