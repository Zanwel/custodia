# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T004 (ejecución de los planes manual y SDD y peso correcto aprobado)
- Fecha: 2026-12-18
- Revisor: Claude Code, agente de QA independiente con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/010-ensayo-real-revision/spec.md`, `plan.md`, `tasks.md`, `reviews/`, `tests/review_trial.py`, `tests/review_cases.py`, `tests/test_review_trial.py`, `core/office.py`, `core/spec.py`
- Commit revisado: 646d367b0b35

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git diff 646d367b0b35 HEAD` | HEAD 0272b90ac8ca solo cambia `tasks.md` (estado y solicitud de revisión). Árbol limpio, revisión en el propio árbol |
| `python3 -m unittest discover -s tests -p test_review_trial.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 39 pruebas OK |
| `./custodia test` (entorno temporal) | 451 pruebas OK |
| Plan manual con `PlanOffice` real y un trabajador doble sin fallos | Termina con T001 a T003 aprobadas y pesos 10. La auditoría no entra en `approved` |
| Plan manual con `PlanOffice` real y un trabajador doble que devuelve `RETRY` una vez en la primera sesión de T001 | Cierra con `closed="turnos"`, `approved=()` y 1 sesión: ver R1-01 |
| `spec.validate` sobre `plan_repo(..., "SDD", new)` para los dos casos | Sin errores ni avisos. El manifiesto es válido |
| Búsqueda del texto de cada oráculo en toda la documentación SDD y el repositorio generados | Sin coincidencias. El oráculo solo se escribe en una copia temporal (`plan_oracle`), y la prueba existente verifica que el proyecto queda intacto |
| Lectura de `seed_plan`, `plan`, `PlanOffice`, `plan_oracle`, `make_tasks`, `import_spec`, `eligible`, `claim`, `finish` | Ver análisis siguiente |

Análisis de los puntos pedidos:

- Punto de partida común: manual y SDD parten de `plan_repo` (README y commit inicial). El SDD añade `AGENTS.md` y `spec/`, con los mismos criterios de aceptación de las tareas manuales, y Custodia añade la auditoría final generada (`spec.tasks`). Es la diferencia que SPEC-010 pretende medir: su coste de sesiones y tokens entra en el gasto y su peso no entra en el peso correcto (el filtro `ids` la excluye). No se considera un defecto de comparabilidad.
- Peso: solo suman las tareas con estado `done` e identificador del plan que superan el oráculo, con el peso de `PLANS`. Correcto. El peso cero informa del gasto total (prueba existente y revisada).
- Plazo: el vigilante se arma con el tiempo restante antes de cada sesión y `approved` no se actualiza tras el plazo. Correcto y probado.
- Política de la variante: llega a `busy[...]["decision"]` en las sesiones reales (prueba existente, tres variantes).
- Rechazos antes de cualquier sesión: política no adaptativa, servicio ocupado y tipo desconocido cierran sin sesión.
- Pausa de `TrialOffice`: `PlanOffice.pause = False` evita pausar el proyecto tras un dictamen, de modo que FIX y las tareas siguientes se ejecutan.
- Bucle: está acotado por `turns=300`, pero la espera entre turnos es incorrecta (R1-01).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/review_trial.py:299` | SPEC-010-FR-003, SPEC-010-FR-004, SPEC-010-AC-003 | Cuando `claim` no devuelve trabajo, la espera es `min(retry de todas las tareas) / 1000 - clock()`. El mínimo incluye las tareas hechas y las posteriores, cuyo `retry` es 0, de modo que casi siempre vale 0 y `sleep` no espera. Un único fallo técnico (`RETRY`, con espera de 10 s o más) o una ronda de recuperación hace que el bucle gire sin pausa los 300 turnos y cierre con `closed="turnos"` tras una sesión. Reproducido con el `Office` real y un doble que devuelve `RETRY` una vez: `closed="turnos"`, `approved=()`, 1 sesión. Con motor real, un fallo transitorio invalida un plan de cuatro horas y falsea el peso y el cierre. En sentido contrario, si la tarea pendiente es la única con `retry`, `sleep` puede durar hasta 2 horas o 24 horas (`escalate`) sin respetar el plazo de cuatro horas | Esperar según las tareas elegibles (en manual, la primera no hecha; en SDD, las pendientes con dependencias hechas) y no según todas, acotar la espera al tiempo restante hasta el plazo (`limit - (clock() - start)`) y cerrar con `plazo` si se agota. Añadir pruebas con un `RETRY` transitorio (el plan debe continuar y terminar) y con una espera mayor que el plazo |
| R1-02 | MEDIUM | `tests/test_review_trial.py:472-535` | SPEC-010-AC-005, SPEC-010-FR-003 | Las pruebas de T004 no cubren la rama de espera ni el cierre por `turnos` y `bloqueo`, que son las que fallan en R1-01. Tampoco comprueban que el manifiesto del plan SDD es válido con `spec.validate`, que la documentación no filtra el oráculo ni que la auditoría final se reclama y termina (solo se deduce de que el cierre sea `terminó`). Tampoco ejercitan el vigilante activado de verdad: `Idle` nunca interrumpe | Añadir pruebas de `plan_repo(..., "SDD")` con `spec.validate` sin errores y sin el texto del oráculo en ningún archivo, un caso con `RETRY` y otro con una tarea bloqueada (`closed="bloqueo"`), y una comprobación de que la auditoría aparece entre las sesiones |
| R1-03 | LOW | `tests/review_trial.py:293-297` | SPEC-010-FR-004 | Cuando el servicio deja de estar disponible a mitad del plan, `check(conf)` propaga `Unavailable` y se pierde el gasto medido de las sesiones anteriores. Es coherente con el contrato de «servicio ocupado» de `review`, pero T005 debe tratar la interrupción como cierre sin veredicto y no como plan de peso cero | Documentar en T005 que `Unavailable` a mitad de plan cierra sin veredicto, con prueba |

### Limitaciones

No se usó el motor local ni la nube, de acuerdo con el encargo. El comportamiento con inferencia real (sesiones largas, vigilante activo, esperas de verdad) solo se cubrió con dobles de `Office.execute`. El defecto R1-01 se demostró con el `Office` real y un doble, y no depende del motor. No se leyeron `.local/` ni archivos ignorados por Git. La primera ejecución completa de `./custodia test` se hizo sin entorno temporal por descuido y se repitió con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. Ambas pasaron y el árbol quedó limpio.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T004, tras CHANGES_REQUESTED de la ronda 1 (R1-01 a R1-03)
- Fecha: 2026-12-18
- Revisor: Claude Code, agente de QA independiente con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/010-ensayo-real-revision/tasks.md`, la ronda 1, el diff desde 646d367b0b35, `tests/review_trial.py`, `tests/test_review_trial.py`, `core/office.py`
- Commit revisado: b74569c3d735

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD b74569c3d735, árbol limpio |
| `python3 -m unittest discover -s tests -p test_review_trial.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 44 pruebas OK |
| `./custodia test` (entorno temporal) | 456 pruebas OK |
| Plan manual con `PlanOffice` real, reloj real, un `RETRY` en la primera sesión | Espera 20 s al reintento, continúa y cierra `terminó` con T001 a T003 aprobadas en 7 sesiones. R1-01 resuelto: antes cerraba `turnos` con 1 sesión |
| Espera frente al plazo | Se espera `min(waits)` acotado por `limit - (clock() - start)`, y el bucle cierra `plazo` al volver. Nunca supera el plazo |
| Sin nada que esperar | Tres turnos ociosos seguidos cierran `bloqueo`. Prueba con `claim` que siempre devuelve `None` |
| Vigilante real (`threading.Timer`) con sesión colgada y `limit=1` | Interrumpe y cierra `plazo` con peso 0 en menos de 8 s |
| Reversión del arreglo en un worktree temporal (`review_trial.py` de 646d367b0b35 con las pruebas nuevas) | Fallan 2 pruebas (espera sin pasar del plazo, bloqueo sin nada que esperar). La prueba del `RETRY` transitorio y la del vigilante real pasan igualmente: ver R2-01 |
| `spec.validate` y fuga del oráculo en `plan_repo(..., "SDD")` | Sin errores y sin el texto de ningún oráculo (prueba nueva); la auditoría se reclama en una sesión QA |

### Estado de los hallazgos de la ronda 1

- R1-01: resuelto en el código (ver comprobaciones).
- R1-02: resuelto en cobertura de ramas (espera, plazo, bloqueo, turnos, manifiesto, fuga, auditoría, vigilante real), con la salvedad de R2-01.
- R1-03: no recogido. `tasks.md` T005 no menciona que `Unavailable` a mitad de plan cierre sin veredicto: ver R2-02.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `tests/test_review_trial.py` (`test_a_transient_retry_waits_...`) | SPEC-010-AC-005 | La prueba del `RETRY` transitorio no detecta la regresión de R1-01: el `sleep` simulado pone `retry=0` en todas las tareas, así que el código antiguo (espera 0) también termina. `Ticker` no puede avanzar el `now()` de `Office`, por eso se enmascara el reintento. Revertido el arreglo, la prueba sigue en verde. La corrección es correcta (verificada con reloj real) | Hacer que la prueba no reinicie `retry`, por ejemplo inyectando el reloj de `Office` o usando un reintento corto con reloj real, y que afirme que hubo una espera positiva acotada y que el plan termina |
| R2-02 | LOW | `specs/010-ensayo-real-revision/tasks.md` T005 | SPEC-010-FR-004 | El traslado de R1-03 no está registrado: la implementación y la aceptación de T005 no dicen que una `Unavailable` a mitad de plan cierra sin veredicto, conservando el gasto medido, ni exigen su prueba | Añadir a T005 ese comportamiento y su prueba |
| R2-03 | LOW | `tests/review_trial.py:299-307` | SPEC-010-FR-003 | `claim` devuelve `None` también por causas transitorias (reserva del repositorio ocupada, actualizador, motor no listo); tres turnos de 1 s las declaran `bloqueo`. Es acotado y conservador, pero puede cerrar un plan por una causa pasajera. La prueba de turnos acepta cualquiera de tres cierres | Aceptable como deuda o con un margen mayor antes de cerrar; si se acepta, anotarlo y afinar la aserción de la prueba de turnos |

### Evaluación por dimensiones

Corrección: buena, el plan ya espera, respeta el plazo y cierra como bloqueo. Seguridad y privacidad: sin fugas del oráculo, sin rutas ni datos privados. Pruebas: amplias, con el punto débil de R2-01. Mantenibilidad y documentación: sin cambios de comportamiento documentado; R2-02 pendiente en T005. Alcance: se limita a T004.

### Limitaciones

No se usó el motor local ni la nube. El comportamiento con inferencia real solo se cubrió con dobles de `Office.execute` y un `Office` real con reloj real. No se leyeron `.local/` ni archivos ignorados por Git. El árbol quedó limpio tras retirar el worktree temporal.

- Veredicto: APPROVED
