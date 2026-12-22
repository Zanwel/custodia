# Plan · SPEC-029

## Resumen técnico

Una función amplía el `PATH` del proceso. Una clase `Speed` convierte los contadores acumulados de cada petición en velocidades del momento y la usan la sesión (`Activity`) y el motor (`Meter`). El panel añade una única función de control que comparten Resumen, la ficha y la Cola, y conserva el estado de la vista entre refrescos.

## Contexto arquitectónico

- `shutil.which` lee `os.environ["PATH"]` en cada llamada. Lo usan `dependencies`, `agents.available`, `agent_mounts` e `isolated`.
- `Gateway.forward` crea un `Stream` por petición, que analiza el SSE y avisa a `Activity.observe`. `Meter.begin` y `end` marcan la petición.
- `Office.monitor` llama a `Meter.sample` cada segundo con sesiones y cada tres sin ellas.
- `render()` compara el HTML completo y lo sustituye.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Se revisa antes de implementar |
| II. Simplicidad arquitectónica | Sin dependencias. Una función de control sustituye a tres variantes |
| III. Seguridad y privacidad | Loopback, origen y `esc()` sin cambios. Los directorios añadidos van al final y se descartan los modificables por otros |
| IV. Aislamiento de proyectos | Montajes y `PATH` de los agentes sin cambios |
| V. Resiliencia e integridad | Turno único intacto: la repetición ocurre dentro del mismo turno. Campos nuevos opcionales en `projects.json` |
| VI. Verificación independiente | Sin cambios en QA |
| VII. Compatibilidad | Solo se añaden campos. Los acumulados antiguos se leen |
| VIII. Calidad y pruebas | Prueba por criterio, servidor simulado y recorrido en navegador |
| IX. Trazabilidad | Requisitos, criterios, hallazgos y tareas enlazados |
| X. Autonomía controlada | El diseño está delegado. La autorización inicial para implementar se conserva |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/common.py` | `extend_path` |
| `custodia` | Llama a `extend_path` al empezar. `environment` incluye Claude Code y Codex |
| `core/telemetry.py` | `Speed`, `Stream` y `Meter` |
| `core/sandbox.py` | Campos adicionales con repetición y `Activity` |
| `core/office.py` | `refresh` llama a `extend_path` |
| `web/app.js`, `web/style.css`, `web/index.html` | Control, avisos, medidores y vistas |
| `tests/` | `test_tools.py`, `test_speed.py` y `panel_overview.py/.cjs` nuevos. Ajustes en los existentes |
| `.github/workflows/suite.yml` | Ejecuta el recorrido nuevo |
| `docs/`, README | Comportamiento descrito |

## Diseño propuesto

### 1. Detección

`extend_path(home=Path.home(), env=os.environ)` calcula los candidatos en el orden de FR-001. Para `~/.nvm/versions/node/*/bin` ordena por la tupla numérica de la versión, de mayor a menor. Añade al final los que no están ya en el `PATH`, son directorios sin permiso de escritura para otros (`st_mode & 0o002`) y contienen un archivo ejecutable llamado como alguno de `dependencies()`. `Office.change("refresh")` la llama antes de `agents.available()`. El panel deduce el estado de `deps[agente]` y `agents[agente]`: sin ejecutable, «No instalado»; con ejecutable y sin carpeta, «Sin sesión iniciada · ejecuta `claude`».

### 2. Velocidades

- `MIN = dict(prefill=256, decode=16)`. `rate(kind, tokens, ms)` devuelve tokens por segundo o `None` si no llega al mínimo o `ms` no es positivo.
- `Speed` tiene su propio cerrojo, los puntos `(ms, tokens)` de cada fase, la fase y la última lectura con su instante.
  - `begin()` vacía los puntos y pone la fase en `prefill`.
  - `progress(p)` añade `(time_ms, processed - cache)` a `prefill`.
  - `observe(timings)` añade `(predicted_ms, predicted_n)` a `decode`, y `(prompt_ms, prompt_n)` cierra `prefill`. Sin `*_ms`, los deduce del recuento y la velocidad. Sin recuento, acepta la velocidad.
  - Un punto menor que el anterior vacía la serie.
  - La lectura usa el último punto y el primero dentro de los 2000 ms de cómputo anteriores. Si la ventana no llega al mínimo, usa el acumulado de la petición. Si tampoco llega, conserva la anterior.
  - `finish(stats)` fija como última lectura la media de la petición, si es válida, y quita la fase.
  - `read(now)` devuelve `prefill`, `decode`, `fresh`, `age` y `phase`. `fresh` exige que la fase sea la suya y un punto en los últimos 3 s.
- `Stream` analiza todos los eventos `data:`. Llama a `progress` y `observe` de su `Speed`, y del de la sesión mediante los avisos `observe` y `progress`. El primer fragmento útil (`useful_delta`) fija `first`, pasa la fase a `decode` y cada uno actualiza `latest`. `stats()` añade `prefill_tokens`, `prefill_ms`, `decode_tokens` y `decode_ms`, y aplica `MIN`. Sin tiempos del servidor, usa `first` y `latest` (FR-011).
- `Meter.begin(period, stream)` registra el flujo y `end` lo retira. `snapshot` y `sample` usan `_now()`: la suma de las lecturas vivas de los flujos. Si no hay ninguna, y la última de la pasarela tiene más de 2,5 s, la del contador, si se movió en la última ventana. En otro caso, la última medida. `sample` añade a la gráfica las lecturas vivas o `None`, también sin `/metrics`. El pico toma lecturas del contador, medias de petición y ventanas vivas de Decode de al menos 1000 ms.
- `Activity` usa `Speed` en lugar de `rates` y `measured_at`. `count` acumula `count`, `total`, `peak`, `tokens` y `ms` solo de lecturas válidas. `telemetry()["speed"]` es `None` si nunca hubo lectura ni petición.
- `Gateway.do_POST` prepara el cuerpo con y sin los campos `timings_per_token` y `return_progress`, que solo se añaden con `stream` verdadero y si el agente no los envía. `forward` recibe los dos. Ante 400 o 422 con campos añadidos, lee como máximo 64 KiB del error, cierra la conexión, comprueba la interrupción y repite con el cuerpo simple. Si la segunda respuesta es 200, `meter.plain` guarda el período para no volver a pedirlos. `Meter.target` cambia el período. `stream_timings` desaparece. Sin `Meter`, el recuerdo vive en la pasarela.

### 3. Panel

- `mainAction(p)` devuelve `[acción, etiqueta, icono, estilo]` o nada. La usan `hero`, `controls` y `queue`. `launch` y `halt` conservan su confirmación actual.
- `onScreen()` elige el proyecto: `homeId` guardado en `custodia.home`, el fijado en memoria al actuar, o el criterio actual. Sin elección, el selector muestra **Automático**.
- `alerts()` compone los avisos de FR-006 en una lista encima de la tarjeta.
- `keepView()` guarda antes de sustituir el HTML los desplegables con `data-key`, el elemento con el foco (por `data-do`, `data-id`, `data-task` o `name`) y la búsqueda, y los restaura después. Un desplegable que el usuario no ha tocado sigue el valor de la plantilla.
- La ficha ordena en curso, bloqueadas, pendientes y aprobadas. En planes con hitos, cada hito mantiene su grupo y recoge sus aprobadas en un desplegable, y un hito completado aparece cerrado. La búsqueda y el límite se aplican sobre el DOM con `hidden`, sin volver a componer la vista.
- Medidores: `scales = { prefill: [1000, 2500, 5000, 10000, 20000, 50000], decode: [60, 150, 300, 600, 1200, 3000] }`. El tope es el primero que cumple `pico <= 0,9 × tope`, y solo crece mientras no cambien el modelo o el servidor. El fuego conserva sus umbrales absolutos de 8000 y 480 tok/s.
- Una velocidad no viva se atenúa y muestra «hace 40 s». La fase en curso se resalta con texto y color.
- Telemetría, Actividad, Configuración y Resumen se rehacen según FR-006, FR-017, FR-018 y los hallazgos. La ilustración, los colores de marca y la barra lateral se conservan.

## Flujo de datos

Servidor → SSE con tiempos y progreso → `Stream` → `Speed` de la sesión y del flujo → `Office.telemetry` → `/api/telemetry` → `paintGauges`.

## Interfaces y contratos

`/api/telemetry`: `fresh` y `age` son objetos con `prefill` y `decode`; `phase` es `prefill`, `decode` o nulo. Existen en la raíz y en cada `live[].speed`. `history` admite nulos.

## Archivos relevantes

- `core/net.py` y `core/httpd.py` no cambian.

## Dependencias

Ninguna nueva.

## Alternativas consideradas

En la [investigación](research.md#alternativas). Además, se descarta guardar el proyecto en pantalla en el servidor: es una preferencia de cada navegador.

## Estrategia de implementación

Cuatro tareas en serie: detección, medición, control y medidores en el panel, y rediseño. Cada una actualiza sus documentos.

## Estrategia de pruebas

- `tests/test_tools.py`: hogar temporal, prioridad, permisos, orden y `refresh`.
- `tests/test_speed.py`: `Speed`, `Stream`, `Meter` y `Activity` con reloj simulado. Pasarela real contra un servidor local simulado que acepta, rechaza una vez o rechaza siempre.
- `tests/panel_overview.py/.cjs`: control en cada estado, elección, avisos, medidores vivos y atenuados, plan de 225 tareas, estado tras refrescar, actividad, diagnóstico y contraste en los dos temas.
- Los dos recorridos existentes y `./custodia test`.

## Seguridad

- Un directorio que otro usuario puede modificar no se añade. Los añadidos van al final: no sustituyen a `git`, `bwrap` ni `python3` del sistema.
- El cuerpo del primer rechazo se descarta y no se registra.
- Los nombres de proyecto del selector, los avisos y los filtros pasan por `esc()`.

## Privacidad

El navegador guarda solo el identificador interno del proyecto elegido.

## Rendimiento

Se analiza cada evento SSE. A 1000 fragmentos por segundo son unos milisegundos por segundo, medidos en la tarea. Pedir el progreso añade un evento por lote de entrada.

## Concurrencia

`Speed` se escribe desde el hilo de la pasarela y se lee desde el del panel, con cerrojo propio y sin tomar otro dentro. `Meter` llama a `read` con su cerrojo tomado y nunca al revés.

## Persistencia

`projects.json` gana `tokens` y `ms` en `stats.inference`. Se escribe como hasta ahora.

## Recuperación

Si la repetición falla por red, la petición se cierra como cualquier otra. Las lecturas viven en memoria.

## Compatibilidad

Descrita en [spec.md](spec.md#compatibilidad).

## Migraciones

Ninguna.

## Rollback

Volver a la versión anterior ignora los campos nuevos.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Un servidor acepta los campos y responde distinto | Son opcionales en llama.cpp y no cambian `choices`. Prueba con un evento de progreso y la política adaptativa |
| Un servidor tarda en rechazar y se duplica la espera | Solo se repite ante 400 o 422, que llegan antes de generar |
| El rediseño rompe un flujo existente | Los tres recorridos en ocho combinaciones |
| La cifra viva oscila | Ventana de 2 s de cómputo y mínimos |
