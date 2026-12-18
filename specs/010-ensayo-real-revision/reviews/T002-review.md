# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T002 (ejecutar una revisión real con la política de cada variante)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `tests/review_trial.py`, `tests/test_review_trial.py`, `specs/010-ensayo-real-revision/{spec,plan,tasks}.md`, `core/office.py`, `core/reasoning.py`, `tests/live_review.py`, `tests/live_evidence.py`, `tests/live_engine.py`
- Commit revisado: c89fdf803892

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff c89fdf803892 HEAD` | HEAD es f795afdf361e, árbol limpio. El único cambio posterior es `tasks.md` (estado y commit de T002). Se revisa el árbol de trabajo |
| `python3 -m unittest discover -s tests -p test_review_trial.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 19 pruebas, OK |
| `./custodia test` (mismo entorno temporal) | 431 pruebas, OK |
| Lectura de `claim`, `execute`, `check_delivery`, `finish`, `create` y `brief` de `core/office.py` y de `reasoning.decide` | `finish` pasa a FIX tras FAIL y QA_GATE y deja la tarea en `done` tras OK o DONE. `TrialOffice.finish` pausa el proyecto tras un dictamen aplicado, de modo que FIX no se reclama. La QA se ejecuta sobre una copia descartable, y el oráculo no existe en ningún directorio del Office ni en los datos del proyecto |
| Sonda propia con `sandbox.invoke` sustituido y el resto del Office real (`create`, `claim`, `execute`, `check_delivery` con Bubblewrap, `finish`), seis familias, entrega defectuosa | FAIL, OK y DONE dan el dictamen esperado en A a F, con una sola sesión, `modified=False` y los resultados admitidos por modo (F en vigilancia admite DONE). Con `sandbox.check` forzado a fallar, A y F dan OK con `intercepted=True` y recibo vacío (un falso OK y una intercepción) |
| Sonda con configuración adaptativa y Office real, tres variantes por familia | Esfuerzo efectivo: vigente A, B, C y D `low` y E y F `high`. Uniforme `high` en todas. Candidata `high` en A, B, D, E y F y `low` en C. Coincide con el plan |
| Sonda con configuración por defecto (`reasoning_policy=configured`) | Las tres variantes dan `auto` en todas las familias: no difieren |
| Sonda con reloj inyectado, un `FAIL` y 3000 s por sesión | `verdict=FAIL`, `seconds=3000.0`. El dictamen posterior a los 45 minutos se puntúa |
| `grep reservation tests/review_trial.py` | Sin coincidencias |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/review_trial.py:112-134` | SPEC-010-FR-004, SPEC-010-AC-005 | El plazo de 45 minutos solo se comprueba entre sesiones (`while clock() - start < limit`). Una sola sesión no tiene tope: `sandbox.invoke` carece de límite de pared y `execute` se ejecuta sin cancelación. Una sesión que termina tras 50 minutos con un dictamen válido se puntúa (sonda: FAIL a 3000 s, `verdict=FAIL`). Una sesión colgada bloquea el ensayo sin cierre como inconclusa. La prueba de plazo solo cubre un bucle de SILENT cortos | Imponer el plazo dentro de la sesión, por ejemplo activando el evento de parada del Office (`office.cancel` o `stopper`) desde un temporizador o vigilante con el reloj inyectable. Descartar como inconclusa toda revisión cuyo `clock() - start` supere el límite al cerrar, aunque traiga dictamen. Añadir pruebas con una sesión larga que devuelva un dictamen válido tarde |
| R1-02 | MEDIUM | `tests/review_trial.py:112-134` | SPEC-010-FR-006, SPEC-010-NFR-001 | `tasks.md` (T002, Implementación) y el plan (diseño 2) declaran que la sesión aplica «la reserva» de SPEC-012. `review()` solo llama a `available(conf)` antes de cada claim y no usa `reservation()`. Los bloqueos del supervisor (`server.lock`, raíz y supervisores anteriores) no se conservan durante la revisión, así que un panel activo puede arrancar entre dos comprobaciones. T005 puede asumirlo, pero ningún artefacto registra ese reparto | Aplicar `reservation()` en `review()` (o en el llamador) o registrar en el plan y en `tasks.md` que la reserva se toma en `conduct` de T005 y añadir una prueba allí. Cubrir con una prueba la ocupación del bloqueo |
| R1-03 | MEDIUM | `tests/review_trial.py:100`, `tests/test_review_trial.py:136-158` | SPEC-010-FR-001, SPEC-010-AC-001 | `conf` por defecto sale de `settings()` con `reasoning_policy` del anfitrión. Con la política `configured` las tres variantes producen `auto` y la medición no distingue variantes. La prueba de política llama a `seen[0]["decide"](adaptive, task)` con una configuración sintética distinta de la que usó el Office, así que no demuestra qué esfuerzo aplicó la sesión real. Con configuración adaptativa comprobé que sí se aplica | Exigir o fijar en `review()` una configuración adaptativa con niveles `low` y `high` (o rechazar la que no lo sea) y asertar el esfuerzo efectivo del turno (`office.busy[...]["decision"]` o `conf["reasoning_effort"]` pasado a `invoke`) por variante y familia. Si la fijación corresponde a T005, registrarlo |
| R1-04 | LOW | `tests/test_review_trial.py:64-75` | SPEC-010-AC-001, SPEC-010-AC-008 | El doble `Scripted` sustituye `execute` entero. Quedan sin cubrir con el Office real la copia de QA, `check_delivery`, la derivación de `QA_GATE` y los resultados de E y F (auditoría, vigilancia). Los verifiqué con una sonda que solo sustituye `sandbox.invoke` y funcionan, pero ninguna prueba del repositorio lo protege | Añadir una prueba que sustituya `sandbox.invoke` y `sandbox.check` y compruebe, por familia, la llegada a FIX o `done`, el falso OK con intercepción y el recibo vacío |

### Limitaciones

No se usó el motor local ni la nube. Las sesiones de agente se sustituyeron por dobles en `sandbox.invoke`, de modo que no se evaluó el comportamiento real del revisor ni la ausencia de ediciones del agente en la copia. La viabilidad del Office real se comprobó con Bubblewrap real y una configuración sintética. El efecto de `reservation()` frente a un panel activo no se ejecutó. Ninguna limitación bloquea el veredicto, que se basa en R1-01.

- Veredicto: CHANGES_REQUESTED
