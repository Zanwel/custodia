# Revisión · SPEC-013

## Ronda 1 · 2026-12-18

- Especificación: SPEC-013
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y Definition of Ready
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/` completo, `specs/012-disponibilidad-motor/spec.md` (estado VERIFIED), `tests/live.py`, `tests/live_queue.py`, `tests/live_engine.py`, `core/office.py`, `core/sandbox.py`
- Commit revisado: de2ff05b4a9c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `de2ff05b4a9c`, árbol limpio |
| `./custodia test` con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales | 394 pruebas, OK |
| Lectura de `Office.finish`, `execute`, `check_delivery`, `_finishing` | `finish` recibe `out["result"]` (`FAIL`, `OK`, `DONE`, `QA_GATE`, `QA_DIRTY`) y `snapshot["head"]`. En QA `out["head"]` es el checkpoint revisado. Tras `finish`, la fase pasa a FIX e incrementa `qa` con `FAIL` o `QA_GATE`. Los datos bastan para el primer dictamen, el checkpoint y la transición (viable sin tocar `core/`). `QA_GATE` solo se fija tras dos comprobaciones fallidas, de modo que implica dictamen favorable |
| Subclase de `Office.finish` | Viable: se llama desde los trabajadores y el bloqueo `self.mu` se libera al volver. Con `parallel=1` leer la fase siguiente después de delegar es consistente |
| Falso positivo 1 (lectura de `tests/live_queue.py`) | Confirmado por código: solo se exige la secuencia de fases `QA, FIX, QA` y ambos caminos (`FAIL` y `QA_GATE`) producen esa secuencia. No se reprodujo con motor simulado completo |
| Falso positivo 2 (lectura de `tests/live.py`) | Confirmado por código: `read_text().count("def test_") >= 4` cuenta funciones libres |
| Recuento en Bubblewrap | `bwrap` está instalado. Un `sandbox.check` con un `TextTestResult` propio sobre un repositorio sintético con un método `TestCase` y dos funciones libres devolvió `CASOS_OK=["test_resumen.A.test_a"]` en el registro: el mecanismo es realizable |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md` (Diseño propuesto, T001; Estrategia de pruebas), `tasks.md` T001 y T003 | SPEC-013-AC-001, SPEC-013-AC-002, SPEC-013-AC-005 | Los criterios exigen salida distinta de cero, informe no escrito, fallo si se comparte sesión y causas de cierre con reloj simulado, pero `live_queue.main()` y `live.run()` son funciones monolíticas que llaman a `available`, `reservation`, `settings` y al planificador real. El plan solo prevé inyectar reloj y espera en `diagnose` y probar con «llamadas sintéticas a `finish`». Eso verifica las funciones de evidencia, no el código de salida, la no escritura del informe ni la comprobación de sesiones. No se indica cómo se obtiene un «modelo simulado que siempre devuelve OK» ni dónde se aísla la parte evaluable | Declarar en el plan la costura de pruebas: extraer de ambos ejecutores una función pura de evaluación (eventos, sesiones, estados, reloj) que devuelva informe y código, y un `Office` con ejecución simulada que alimente `finish` con resultados sintéticos. Citarla en las tareas y en la estrategia de pruebas para cada criterio |
| R1-02 | MEDIUM | `plan.md` T002; `spec.md` FR-003 y NFR-001; `tests/live.py` (comprobación `git status --porcelain == ""`) | SPEC-013-NFR-001, SPEC-013-FR-003 | `sandbox.check` monta el directorio de trabajo en escritura. Reproducido: tras el recuento, el repositorio sintético queda con `__pycache__/` sin seguimiento, lo que haría fallar la aserción de repositorio limpio de `live` o ensuciaría la entrega. Además el marcador `CASOS_OK=` se lee de la salida del mismo proceso que ejecuta el código del proyecto: una prueba del proyecto puede imprimirlo, y FR-003 y el escenario de error piden no deducir éxitos de texto controlado por el agente | Ejecutar el recuento sobre una copia (como `check_delivery`) o con `PYTHONDONTWRITEBYTECODE` y comprobar el repositorio después. Exigir un único marcador con un valor no predecible generado por el ejecutor, o escribirlo en un archivo fuera del proyecto, y tratar varios marcadores como resultado inconcluso |
| R1-03 | MEDIUM | `spec.md` Aclaraciones (Decisiones de diseño); `plan.md` T001 | SPEC-013-FR-001 | Se define el primer dictamen válido como el primer `FAIL`, `OK`, `DONE` o `QA_GATE` leído de `out["result"]` antes de delegar en `finish`. Pero `finish` puede cambiar el resultado (`STOP`, `HALT`, `REFOCUS`) o ignorarlo si `_finishing` devuelve `None` por una sesión tardía. FR-001 exige un `FAIL` válido «conservado» sobre esa entrega. El plan lee la fase siguiente, pero no establece que un `FAIL` solo acredita rechazo si la transición efectiva es FIX con el contador `qa` incrementado y `finish` lo aplicó | Añadir a la definición que un dictamen solo cuenta si `finish` lo aplicó (la fase posterior es FIX para `FAIL` y `QA_GATE`, o el proyecto termina para `OK`) y que un resultado tardío, `STOP`, `HALT` o `REFOCUS` no es dictamen. Añadir un caso límite y una prueba |
| R1-04 | LOW | `spec.md` FR-004, Aclaraciones; `plan.md` T003 | SPEC-013-FR-004, SPEC-013-AC-005 | La taxonomía no indica la fuente de cada señal. `live.py` no tiene plazo propio (solo cinco turnos), así que «plazo» solo existe en la cola. No se dice de dónde sale «comprobación fallida» (`out["check"]` solo conserva la última) ni cómo se distingue «bloqueo» de «rechazo de aceptación» en `live`. Las dos categorías son tan próximas que dos implementaciones razonables podrían discrepar | Tabular, por recorrido, la señal observable que produce cada causa (estado, `out["result"]`, eventos de comprobación, contador de turnos, reloj) y confirmar que `plazo` aplica solo a la cola |
| R1-05 | LOW | `spec.md` Aclaraciones (Autorización) | Definition of Ready, criterio 13 | La autorización cita palabras del responsable que proceden de la conversación y añade «extendiéndolo al resto de las especificaciones» como paráfrasis, no como cita. Se trata de un cambio solo de pruebas y documentación, sin ningún caso reservado a la constitución (X.2, III, V.3), de modo que no hace falta autorización específica y el criterio 13 se cumple con la constancia de que no se necesita. Es correcto que la aclaración no amplíe permisos ni active X.2. La frase «El responsable excluyó su motor local» no se puede comprobar en los artefactos | Separar la cita literal de la paráfrasis, declarar expresamente que no se requiere autorización según el criterio 13 y sustituir la afirmación sobre el motor por una referencia verificable o retirarla |

### Limitaciones

- No se reprodujeron los dos falsos positivos de extremo a extremo: requieren OpenCode, un modelo simulado en loopback y el planificador. Se confirmaron por lectura del código de los ejecutores.
- La viabilidad de la subclase de `finish` se evaluó por lectura. No se ejecutó un `Office` con llamadas sintéticas.
- El recuento en Bubblewrap se probó con un script representativo sobre un repositorio sintético, no con el script definitivo.
- Ninguna limitación impide una nueva ronda tras corregir los hallazgos.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-013
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y Definition of Ready, con comprobación de R1-01 a R1-05 y de la viabilidad de la costura de pruebas
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/` completo, `tests/live.py`, `tests/live_queue.py`, `tests/live_engine.py`, `core/office.py`, `core/sandbox.py`
- Commit revisado: d7fb78fc5ccc

### Estado de los hallazgos de la ronda 1

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido con residuo | El plan declara ahora `main(office, clock, sleep, limit)`, `watch`, `evaluate` pura y una subclase que anota `finish`. Persisten lagunas de la costura (R2-02) |
| R1-02 | Corregido | El recuento se ejecuta sobre una copia sin `.git`, con `PYTHONDONTWRITEBYTECODE=1`, marcador aleatorio por ejecución y lectura de una sola línea. Un marcador ausente o ilegible es inconcluso. El límite del proceso compartido se declara |
| R1-03 | Corregido con residuo | La definición exige que `finish` aplicase el dictamen y excluye `STOP`, `HALT`, `REFOCUS` y resultados tardíos. El criterio «la tarea deja la fase QA» no vale para `OK` y `DONE` (R2-01) |
| R1-04 | Corregido | La aclaración y T003 tabulan la señal de cada causa y limitan el plazo a la cola y los turnos a `live` |
| R1-05 | Pendiente en parte | Se separó la cita literal y se retiró la afirmación sobre el motor propio, pero falta la constancia explícita del criterio 13 (R2-03) |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `d7fb78fc5ccc`, árbol limpio |
| `./custodia test` con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales | 394 pruebas, OK |
| Lectura de `Office.finish` (`core/office.py`) | Con `OK` o `DONE` en QA la tarea queda con `status=done` y conserva `phase="QA"`. Solo `FAIL` y `QA_GATE` pasan a FIX. `STOP`, `HALT`, `REFOCUS`, `SILENT` y `RETRY` mantienen la fase QA. Un resultado tardío vuelve sin cambios |
| Lectura de `check_delivery` | La primera comprobación fallida deja un evento de error `Comprobación` y la repetición un evento `Repetición` o un `QA_GATE`. Los eventos son fuente viable para «dos comprobaciones fallidas» sin tocar `core/` |
| Lectura de `tests/live_queue.py`, `tests/live.py` y `tests/live_engine.py` | `main` y `run` llaman directamente a `reservation()`, `available(conf)` (comprobación HTTP del motor) y `settings()`. `live_queue.main` guarda en `DATA / "live-queue.json"`. `live.run` recrea `Office` en cada turno |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `plan.md` T001 («la fase anterior era QA y la posterior ya no lo es»); `spec.md` Aclaraciones (Decisiones de diseño) | SPEC-013-FR-001, SPEC-013-AC-002 | Con `OK` o `DONE` aplicado, `finish` deja `status=done` y no cambia `phase`, que sigue en QA. La definición «la tarea deja la fase QA» solo se cumple para `FAIL` y `QA_GATE`. Un primer dictamen favorable aplicado no se reconocería como válido, y un `HALT` o `STOP` tampoco puede distinguirse de un aplicado por la fase sola. Si el primer dictamen favorable cae fuera de la definición, el recorrido «dictamen favorable sin rechazo» (AC-001) dependería de otra señal no declarada | Definir «aplicado» por la transición observable de cada resultado: `FAIL` y `QA_GATE` con fase posterior FIX y contador `qa` incrementado, `OK` y `DONE` con estado `done`. Añadir una prueba por resultado, incluido un `STOP` o `HALT` que mantiene QA |
| R2-02 | MEDIUM | `plan.md` T001 y T003 (costura de pruebas); `tests/live_queue.py` `main`; `tests/live.py` `run` | SPEC-013-AC-001, SPEC-013-AC-002, SPEC-013-AC-005 | La costura inyecta `office`, reloj, espera y límite, pero `main` y `run` seguirían llamando a `reservation()` (bloqueos de `DATA` y `ROOT`), a `available(conf)` (HTTP al motor, que lanza `Unavailable` sin servidor) y a `save(DATA / ...)`. Una prueba de `main` con un `Office` simulado fallaría por `Unavailable`, no por la causa evaluada, o necesitaría parchear módulos sin que el plan lo diga. El plan tampoco describe cómo el `Office` simulado produce resultados sintéticos: `execute` real invoca el motor y `finish` exige un `busy` con actividad. Además `live.run` recrea `Office` en cada turno, de modo que el registro de la subclase debe vivir fuera de la instancia | Declarar los puntos inyectables adicionales (comprobación de motor, reserva, destino del informe) o la separación entre `main` y una función `run_scenario` sin motor. Describir el doble de `execute` que alimenta `finish` y dónde reside el registro compartido de `live`. Citarlo en las pruebas de AC-001, AC-002 y AC-005 |
| R2-03 | LOW | `spec.md` Aclaraciones (Autorización) | Definition of Ready, criterio 13 | La aclaración cita el mensaje literal, pero añade una paráfrasis («delega en el agente la continuación de las especificaciones pendientes») sin marcarla como tal y no declara que el cambio, limitado a pruebas y documentación, no requiere autorización específica según el criterio 13. «Mantiene excluido el motor del responsable» sigue sin referencia comprobable en los artefactos | Declarar expresamente que no se requiere autorización según el criterio 13, marcar la paráfrasis como interpretación y retirar o referenciar la afirmación sobre el motor |

### Limitaciones

- No se ejecutó un `Office` con llamadas sintéticas a `finish`: la viabilidad se evaluó por lectura de `core/office.py`.
- No se reprodujo de nuevo el recuento en Bubblewrap. Se mantiene la evidencia de la ronda 1.
- Ninguna limitación impide una nueva ronda tras corregir los hallazgos.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-18

- Especificación: SPEC-013
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y Definition of Ready, con comprobación de R2-01 a R2-03 (y R1 anteriores) y de la viabilidad del diseño corregido
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/` completo, `specs/012-disponibilidad-motor/spec.md`, `tests/live.py`, `tests/live_queue.py`, `tests/live_engine.py`, `core/office.py`
- Commit revisado: 829a3b61ef89

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 a R1-04 | Corregidos | Confirmado en la ronda 2 y sin regresión en `plan.md` (costura `main`/`watch`/`evaluate`, recuento sobre copia con marcador, taxonomía tabulada) |
| R2-01 | Corregido | `spec.md` y `plan.md` definen «aplicado» por la transición de cada resultado: FIX para `FAIL` y `QA_GATE`, tarea `done` para `OK` y `DONE`, y exigen una prueba por resultado. Coincide con `Office.finish` (ver comprobaciones) |
| R2-02 | Corregido | El plan declara `guard`, `check` y `store` además de `office`, reloj, espera y límite, sustituye `Office.execute` como `test_live_engine` y sitúa el registro en un objeto `Evidence` compartido que sobrevive a las instancias nuevas de `live.run` |
| R2-03 | Corregido con residuo | La cita literal, la paráfrasis marcada y la constancia de que el criterio 13 no exige autorización están presentes. Persiste una referencia no comprobable (R3-01) |
| R1-05 | Corregido con residuo | Igual que R2-03 |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `829a3b61ef89`, árbol limpio |
| `./custodia test` con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales | 394 pruebas, OK |
| Lectura de `Office.finish` tras cada resultado en fase QA | `FAIL` y `QA_GATE`: `qa` se incrementa y `phase="FIX"`. `OK` y `DONE`: `status="done"`, `phase` sigue en QA y, si todas las tareas están `done`, `settle` deja el proyecto `done`. `STOP`, `HALT` (`blocked`) y `REFOCUS` mantienen QA. Un resultado tardío vuelve sin cambios. Por tanto las señales declaradas en el plan distinguen un dictamen aplicado de uno convertido o ignorado |
| Lectura de `check_delivery` y `finish` | Las dos comprobaciones fallidas dejan eventos `Comprobación` y `Repetición` (`check_event`) y `QA_GATE` se produce en `execute` antes de `finish`, que registra `out["check"]`. Son fuente viable sin tocar `core/` |
| Lectura de `live_queue.main`, `live.run` y `live_engine` | Las llamadas que impedían las pruebas (`reservation`, `available`, `save`, `Office` recreado por turno) quedan cubiertas por las costuras del plan. El informe de sesiones de la cola procede de los `.jsonl` de ejecución, pero `evaluate` recibe `sessions` como argumento, de modo que la comprobación de sesiones compartidas es probable sin motor |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `spec.md` Aclaraciones (primera y de autorización) | Definition of Ready, criterio 13 | «El responsable excluyó su motor local» y «conforme a la aclaración anterior» siguen sin referencia comprobable dentro de SPEC-013. La afirmación solo consta en la aclaración de `specs/012-disponibilidad-motor/spec.md`. No afecta al diseño ni a permisos | Enlazar esa aclaración de SPEC-012 o retirar la frase al implementar. No bloquea |
| R3-02 | LOW | `plan.md` T001 (definición de «aplicado»); `tests/live_queue.py` | SPEC-013-FR-001 | Para `OK` y `DONE` exige «la tarea y el proyecto `done`». El proyecto solo queda `done` si es la última tarea. Es cierto en Intervalos (una tarea) pero la condición necesaria es la tarea `done` | Al implementar, comprobar la tarea `done` (o documentar que el proyecto lo es por ser de una tarea). No bloquea |
| R3-03 | LOW | `plan.md` T001 y T003 | SPEC-013-AC-001, SPEC-013-AC-005 | El plan no concreta cómo `rejection` cuenta las «comprobaciones fallidas» a partir de los eventos (tipos y textos de `Comprobación` y `Repetición`), ni que el doble de `execute` debe emitir `out["check"]` y los `.jsonl` de sesión. Es deducible de `check_event` pero depende de texto de eventos | Fijar en la implementación la señal estructurada (p. ej. `out["check"]` anotado en `finish`) en lugar de analizar texto. No bloquea |

### Limitaciones

- No se ejecutó un `Office` con llamadas sintéticas a `finish`: la viabilidad se evaluó por lectura de `core/office.py`.
- No se reprodujeron los falsos positivos de extremo a extremo ni el recuento en Bubblewrap (evidencia de la ronda 1).
- Ninguna limitación impide la aprobación.

- Veredicto: APPROVED
