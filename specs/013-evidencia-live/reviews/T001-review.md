# Revisión · SPEC-013 · T001

## Ronda 1 · 2026-12-18

- Especificación: SPEC-013
- Alcance: T001 (SPEC-013-FR-001, SPEC-013-FR-002, SPEC-013-AC-001, SPEC-013-AC-002)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/spec.md`, `plan.md`, `tasks.md`, `tests/live_evidence.py`, `tests/live_queue.py`, `tests/test_live_evidence.py`, `core/office.py` (`Office.finish`)
- Commit revisado: 5a789ab7333d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git diff 5a789ab7333d HEAD` | Solo cambia `tasks.md` (estado y commit de T001). Revisión sobre el árbol de trabajo limpio |
| `python3 -m unittest discover -s tests -p test_live_evidence.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 7 pruebas OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` (entorno temporal) | 12 pruebas OK |
| `./custodia test` (entorno temporal) | 401 pruebas OK |
| Lectura de `Office.finish` | `QA_GATE` solo se produce tras dos comprobaciones fallidas (repetición en `attempt == 2`), así que `checks_failed=2` es coherente con el contrato. `FAIL` y `QA_GATE` pasan a FIX y `OK`/`DONE` dejan la tarea en `done`, igual que `applied()` |
| Dobles propios sobre `Office` real | QA_GATE primero: no acredita rechazo, dos comprobaciones, transición FIX, y tras FIX y QA OK la tarea queda `done` sin acreditar rechazo (AC-001). Intento `SILENT` y después `FAIL`: sin dictamen y luego rechazo acreditado (AC-002). `STOP` no cuenta. Un `FAIL` aplicado cuenta una sola vez. `OK` primero: no acredita rechazo |
| Entrada `main` con Office simulado | `FAIL` y sesiones separadas: escribe informe con `review.rejected=True`. `QA_GATE`: lanza `Failure` «Falso OK» y no escribe informe. Sesión compartida: lanza `Failure` «compartieron» y no escribe informe. `__main__` convierte `Failure` en `sys.exit(str)`, es decir, código 1 |
| Controles previos de la cola | Conservados en `queue_problems`: estado `done`, primera sesión QA de Intervalos, separación de sesiones por fase, secuencias QA-FIX-QA y DEV-QA y cola vacía. Se mantienen la comprobación de repositorios limpios, `check(conf)` (SPEC-012) y la reserva |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/live_evidence.py:describe`, `rejection` | SPEC-013-FR-001 | Si el primer dictamen aplicado es `OK` o `DONE` (sin `QA_GATE`), `describe` afirma que Custodia interceptó la entrega «tras 0 comprobaciones fallidas», lo cual es falso: nadie la interceptó. La cola falla igualmente (por secuencia de fases y por no acreditar rechazo), pero el texto publicado es engañoso | Distinguir el texto de `OK`/`DONE` («dictamen favorable sin intercepción») del de `QA_GATE`. Puede hacerse en T003 junto al diagnóstico de cierre |
| R1-02 | LOW | `tests/live_evidence.py:rejection` | SPEC-013-FR-001 | El número de comprobaciones fallidas no se observa: se deduce del dictamen (`2` si `QA_GATE`). Es correcto con el comportamiento actual de `Office.finish`, pero acopla el informe a esa invariante sin una prueba que la fije | Opcional: cubrir con una prueba sobre `Office` que `QA_GATE` implica dos fallos, o registrar el recuento al observar los eventos de comprobación |
| R1-03 | LOW | `tests/test_live_evidence.py` (`Entry`) | SPEC-013-AC-001 | La prueba de `main` inyecta los eventos de evidencia en un Office simulado, y los escenarios con el `Office.finish` real se prueban a nivel de unidad. No hay una prueba del bucle de la cola con el planificador real, ni de que `__main__` salga con código 1. Se verificó por lectura y con dobles propios | Aceptable como deuda. Podría añadirse una prueba de `sys.exit` en T003 |

### Limitaciones

No se ejecutó la cola real con inferencia ni Bubblewrap (fuera del alcance de T001 y de la política de cuotas). La salida distinta de cero se comprobó por lectura de `__main__` y por la excepción `Failure`, no ejecutando el proceso completo. Los hallazgos son LOW y no afectan a la aceptación de T001.

- Veredicto: APPROVED
