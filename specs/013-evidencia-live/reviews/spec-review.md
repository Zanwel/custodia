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
