# Revisión · SPEC-021

## Ronda 1 · 2026-12-21

- Especificación: SPEC-021
- Alcance: T002 (parametrización de la sesión en `tests/review_trial.py`, piloto `tests/hard_pilot.py` y `tests/test_hard_pilot.py`)
- Fecha: 2026-12-21
- Revisor: Claude Code, agente de revisión QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/spec.md`, `plan.md`, `tasks.md`, `tests/review_trial.py`, `tests/hard_pilot.py`, `tests/test_hard_pilot.py`, diff 2741671ed5d9..29ac0037ba75
- Commit revisado: 29ac0037ba75

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | 29ac0037ba75, árbol limpio |
| `python3 -m unittest discover -s tests -p "test_*review*.py"` | 141 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_hard_pilot.py` | 13 pruebas, OK |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` | Sin cambios de comportamiento: A a F, recomendación y cobertura coherentes |
| `PYTHONPATH=. python3 tests/hard_pilot.py --simulate` | Código 0, saturado (5 errores de 40, K con 1 error), informe sin recibos ni rutas |
| `./custodia test` | 512 pruebas, OK (1 omitida) |
| Revisión del diff de `review_trial.py` | `review` conserva firma, orden de contexto y `Run`; `session` es una extracción literal. Criterio, umbrales (20 %, 2 familias) y puntuación coinciden con FR-005/FR-006 |
| Reproducción manual: sesión que lanza `live_engine.Unavailable` dentro de `conduct` | Traza sin capturar |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/hard_pilot.py:conduct`, `run_local`, `main` | SPEC-021-NFR-003, plan (Estado, Modos: código 1 si se interrumpe) | `live_engine.Unavailable` (de `reservation()` y del `check=available` de cada sesión) no es `Interrupted`, así que un bloqueo ocupado al reservar o un motor que deja de estar libre a mitad de las 40 revisiones termina con traza en lugar del cierre limpio con código 1. `review_trial.conduct` sí la convierte en `Interrupted` conservando lo medido. El estado se conserva, pero el contrato de códigos y el mensaje se incumplen. | Capturar `Unavailable` en `run_local`/`conduct` y relanzarla como `Interrupted` con el recuento conservado; añadir una prueba con sesión y reserva que lancen `Unavailable`. |
| R1-02 | LOW | `tests/test_hard_pilot.py` | SPEC-021-AC-006 | `run_local` (reserva, comprobación de modelo, sesión de producción con `nullcontext`) no tiene ninguna prueba: las pruebas de la entrada local lo sustituyen por un simulacro. | Probar `run_local` con `reservation` y `review_session` simulados (modelo distinto y camino correcto). |
| R1-03 | LOW | `tests/hard_pilot.py:conduct` | SPEC-021-FR-006 | Un estado con la huella correcta pero sin `rows` o con filas mal formadas produce `KeyError`/`TypeError` en lugar de `Interrupted`. | Validar la forma de `state["rows"]` al cargar. |

### Limitaciones

No se ejecutó el piloto con el motor real, por quedar fuera del alcance y requerir autorización. La puntuación sin clasificar el fundamento del rechazo es el sesgo prudente ya documentado en la especificación. T003 (documentación) queda fuera de esta revisión.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-021
- Alcance: T002 (corrección de los hallazgos de la ronda 1)
- Fecha: 2026-12-21
- Revisor: Claude Code, agente de revisión QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/tasks.md`, `tests/hard_pilot.py`, `tests/test_hard_pilot.py`, diff 29ac0037ba75..648f018f9267
- Commit revisado: 648f018f9267

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | 648f018f9267, árbol limpio |
| `python3 -m unittest discover -s tests -p "test_*review*.py"` | 141 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_hard_pilot.py` | 15 pruebas, OK |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` | Sin cambios de comportamiento, recomendación y cobertura coherentes |
| `PYTHONPATH=. python3 tests/hard_pilot.py --simulate` | Código 0, saturado (5 errores de 40), informe sin recibos ni rutas |
| `./custodia test` | 514 pruebas, OK (1 omitida) |
| Lectura del diff de código 29ac003..c8df441 | `run_local` convierte `Unavailable` (al reservar y durante `conduct`) en `Interrupted`; `valid_rows` valida forma, claves del calendario, duplicados, familia y entrega, etiqueta e `intercepted` |

### Hallazgos

Estado de los anteriores:

- R1-01: corregido. `run_local` captura `Unavailable` y cierra con `Interrupted` (código 1); la prueba cubre el fallo al reservar y a mitad del piloto, y la reanudación posterior hasta 40 revisiones.
- R1-02: corregido. `run_local` se prueba con `reserve` y sesión inyectados, incluido el modelo distinto.
- R1-03: corregido. Un estado con la huella correcta y filas ausentes, mal formadas, repetidas o ajenas cierra con «dañado» sin revisar, y un estado válido parcial reanuda con 39 revisiones.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| Ninguno | | | | Sin hallazgos nuevos | |

### Limitaciones

No se ejecutó el piloto con el motor real, por quedar fuera del alcance y requerir autorización. T003 queda fuera de esta revisión.

- Veredicto: APPROVED
