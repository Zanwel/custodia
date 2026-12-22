# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T002, medir la velocidad del momento
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` (spec, plan, tasks, research), diff del commit, `core/telemetry.py`, `core/sandbox.py`, `web/app.js`, pruebas y documentación afectada
- Commit revisado: a2bd077f837b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | 1fff62e, árbol limpio antes de escribir este informe |
| Suite completa, todos los `tests/test_*.py` en procesos simultáneos con datos temporales (equivale a `./custodia test`) | 714 pruebas, 1 omitida, 0 fallos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, 320, 360, 390 y 1280 px en `es` y `en` | Las 24 combinaciones terminan con código 0 |
| Sonda: petición medida y después `Meter.target`, con `/metrics` simulado | `sample` y `snapshot` fallan de forma permanente (R1-01) |
| Sonda: fragmento con texto sin `timings`, con y sin progreso previo | El motor pasa a `decode`; la sesión sigue en `prefill` (R1-02) |
| Coste de `Stream.feed` con aviso a la sesión | Unos 11 microsegundos por fragmento, incluida su construcción; coherente con lo declarado |
| NFR-003 y AC-021 sobre el diff de T002 | Sin cambios en montajes, `PATH`, turno único (`Tunnel.one`) ni `core/httpd.py` |

### Criterios

| Criterio | Resultado |
| --- | --- |
| AC-007 | Cubierto por `tests/test_speed.py` para ventanas, progreso y suma; el cierre de la fase de lectura de FR-007 no se cumple en la sesión (R1-02) |
| AC-008, AC-009, AC-010, AC-011 | Cumplidos en el alcance probado |
| AC-012, AC-013 (parte de API) | Cumplidos, salvo el fallo de R1-01; la parte visible corresponde a T003 |
| AC-021 (parte de T002) | Cumplido |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/telemetry.py:355`, `:419`, `:422` | SPEC-029-FR-013, VII.1, V.1 | Regresión. `target()` pone `closed = None` pero no restablece `owned`. En la siguiente muestra con `/metrics`, `now - self.closed` lanza `TypeError` cuando `samples` ya está vacío y `base` ya está fijada. Desde entonces `sample` falla con `IndexError` en `self.samples[-1]`, y `snapshot` también, porque `source` quedó en `metrics`. `/api/telemetry` deja de responder y cada vuelta de `Office.monitor` se corta antes de sumar `wait_ms`, guardar cada 60 s y actualizar la espera. Sin `/metrics`, `owned` no se limpia nunca, así que basta una petición y un cambio posterior a un motor con `/metrics`, aunque pase una hora. Con `/metrics`, basta cambiar de modelo pocos segundos después de una petición. | Restablecer `owned` en `target()` y no depender de que `closed` tenga valor. Añadir una prueba de regresión con cambio de destino tras una petición, con y sin `/metrics`. |
| R1-02 | HIGH | `core/telemetry.py:569`, `core/sandbox.py:273` | SPEC-029-FR-007, FR-012 | El primer fragmento útil solo llama a `generating()` del `Speed` del flujo, no al de la sesión. Si el fragmento no trae `timings` (servidor sin tiempos, o que rechaza los campos, o que solo da progreso), `live[].speed.phase` sigue en `prefill` durante toda la generación, y con progreso reciente Prefill figura como lectura viva. El motor dice `decode` a la vez. | Avisar también a `Activity` del primer fragmento útil y probar la fase de la sesión con un flujo sin `timings`. |
| R1-03 | LOW | `core/sandbox.py:191`, `:254` | SPEC-029-FR-007 | `GET /v1/models` pasa por `activity.request()`, que llama a `speed.begin()`: la sesión anuncia `phase: prefill` mientras dura esa consulta, sin lectura de entrada. | Iniciar la fase solo cuando hay petición de inferencia. |
| R1-04 | LOW | `web/app.js:926`, `:939`, `:964`; `docs/architecture/telemetry.md:30` | SPEC-029-FR-012, FR-013 | Estado intermedio del panel: como `speed` ya no caduca y `now` conserva la última medida, los medidores pequeños y las filas de proyecto mantienen el efecto de fuego indefinidamente, contra la frase «El fuego se apaga a los cinco segundos»; la gráfica dibuja los huecos (`null`) como ceros. La tarea aplaza la parte visible a T003. | Resolverlo en T003 usando `fresh` y saltando los nulos, y ajustar la frase. |
| R1-05 | LOW | `specs/029-panel-y-telemetria/research.md:66`; `docs/development/validation.md` | VIII.6 | La investigación dice que el comportamiento de NInfer con `return_progress` figura como no verificado en el registro de validación; no figura, y T002 retiró ese documento de sus archivos. | Registrarlo (T004 ya incluye el documento) o hacerlo en la corrección. |
| R1-06 | LOW | `core/office.py:2873`, `core/telemetry.py:167` | SPEC-029-FR-012 | Sin sesiones se muestrea cada 3 s o más y la lectura de otra aplicación solo es viva 2,5 s: parpadea entre viva y atenuada en cada ciclo aunque la actividad sea continua. Cumple la aclaración de 2,5 s. | Aceptable como deuda, o usar un margen que cubra el intervalo de muestreo. |

### Limitaciones

- No se ha probado NInfer ni llama.cpp reales; el motor se simula. No se comprueba cómo trata OpenCode los eventos adicionales de progreso. No bloquea por sí solo.
- Los módulos de la suite se ejecutaron por separado y en paralelo, no con la orden `./custodia test`.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T002, medir la velocidad del momento, con las correcciones de la ronda 1
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 1
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: diff de ea12378 y 3b619e5 sobre lo revisado de a2bd077, `specs/029-panel-y-telemetria/` (spec y tasks), `core/telemetry.py`, `core/sandbox.py`, `tests/test_speed.py` y `docs/development/validation.md`
- Commit revisado: ea123788004b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | 3b619e5, que sobre ea12378 solo cambia `tasks.md`; árbol limpio antes de editar este informe |
| Suite completa, todos los `tests/test_*.py` en procesos simultáneos con datos temporales | 717 pruebas, 1 omitida y 1 fallo: `test_docs` rechazaba el campo «Commit revisado» de la ronda 1. Se ha dejado solo el SHA en ese campo, sin otro cambio en la ronda |
| `node --check web/app.js` | Correcto |
| Los tres recorridos del panel, 320, 360, 390 y 1280 px en `es` y `en` | Las 24 combinaciones terminan con código 0 |
| Sonda: 3000 secuencias aleatorias de peticiones, cambios de motor, muestras con y sin `/metrics` y reinicios de contadores | Ni `sample` ni `snapshot` lanzan excepciones |
| Sonda: pasarela real y servidor sin `timings`, consultada durante la generación | Motor y sesión en `decode` |
| Mutación en una copia temporal: `Gateway` sin `writing=activity.speed.generating` | `test_speed`, `test_core`, `test_transport` y `test_productivity` siguen pasando (R2-01) |
| Aclaración modificada de `spec.md` sobre otra aplicación | La lectura viva llega como máximo a 5 s con muestreo cada 3 s, dentro de la definición de FR-007; no cambia requisitos |

### Hallazgos

| Id anterior | Estado |
| --- | --- |
| R1-01 | Corregido: `target()` restablece `owned` y `end()` solo lo activa si ya había muestras. Con prueba de regresión |
| R1-02 | Corregido: el primer fragmento útil avisa a la sesión. Queda la falta de cobertura de R2-01 |
| R1-03 | Corregido: `GET /v1/models` ya no inicia una lectura. Con prueba |
| R1-04 | Pendiente, aceptado como deuda hasta T003: es la parte visible que la tarea aplaza, y T003 incluye `web/app.js`, FR-012 y FR-013 |
| R1-05 | Corregido: el registro de validación recoge que NInfer y llama.cpp reales no se han probado |
| R1-06 | Corregido: la última muestra con movimiento vale hasta la siguiente. Con prueba |

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `core/sandbox.py:188`, `tests/test_speed.py:55` | VIII.1, SPEC-029-FR-007 | La prueba de la fase de sesión construye el `Stream` con su propio `writing`. Si la pasarela dejara de pasarlo, R1-02 volvería sin que fallara ninguna prueba. El comportamiento actual es correcto. | Comprobar la fase de la sesión a través de `sandbox.gateway` con un servidor sin `timings`. |

Los criterios de T002 (AC-007 a AC-013 en la parte de la API y AC-021 en lo que toca a la tarea) se cumplen.

### Limitaciones

- No se ha probado NInfer ni llama.cpp reales, ni cómo trata OpenCode los eventos de progreso. No bloquea.
- No se ha reproducido la fila de `validation.md` sobre las versiones de Claude Code y Codex dentro del aislamiento, que corresponde a T001. No bloquea T002.
- Los módulos de la suite se ejecutaron por separado y en paralelo, no con la orden `./custodia test`.

- Veredicto: APPROVED
