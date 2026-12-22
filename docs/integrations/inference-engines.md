# Motores de inferencia

Custodia usa un motor local compatible con la API de OpenAI para los agentes de OpenCode. Este documento describe cómo detecta motores y modelos, cómo los conecta con la sesión y qué mide. Se deriva de `core/providers.py`, `core/common.py`, `core/sandbox.py` y `core/telemetry.py`. La [telemetría](../architecture/telemetry.md) describe cómo se presentan las lecturas y el [razonamiento](../architecture/reasoning.md) cómo se elige el esfuerzo.

## Detección

`providers.discover` reúne candidatos sin escribir en ninguna configuración ajena. Solo contacta con direcciones de este equipo.

| Orden | Fuente | Función | Qué toma |
| --- | --- | --- | --- |
| 1 | Perfil de OpenCode (`~/.config/opencode/opencode.json`) | `providers._opencode` | Modelo, dirección, ventana y salida máximas, niveles de razonamiento conocidos, entrada de imágenes y modelo predeterminado |
| 2 | Proveedores locales de Codex (`~/.codex/config.toml`) | `providers._codex` | Dirección del proveedor. El modelo se pregunta al servidor |
| 3 | Puertos habituales | `providers.PORTS` | 18080 (NInfer), 8080 (llama.cpp), 11434 (Ollama), 1234 (LM Studio) y 8000 (vLLM) |

- `providers.local_url` acepta solo `127.0.0.1`, `localhost` o `[::1]` con un puerto válido. Otra dirección se descarta.
- `providers.models` consulta `/v1/models` con un límite de 2 MiB y 0,5 s por servidor. Lee el contexto de `context_length`, `context_window`, `max_model_len`, `max_context_length` o `meta.n_ctx`, y la visión de `architecture.input_modalities` o `modalities.vision`.
- Del perfil solo se importan los niveles de razonamiento conocidos (`providers.EFFORTS`). No se leen cuerpos ni cabeceras de las variantes.
- **Detectar modelos** (`action: discover`) ejecuta la consulta fuera del cerrojo del supervisor. Si llega otra detección antes, la más antigua se descarta.

### Elección del modelo

Con la detección automática, `common.detected` elige el modelo predeterminado del perfil de OpenCode o el primero disponible. Toma la ventana que anuncia el servidor, si la hay, o la del perfil. Sin ninguna, usa el valor predeterminado. `common.settings` vuelve a calcularlo al cargar. Con la detección desactivada se usa lo que guardaste en **Inferencia local** (`motor.json`).

`providers.Watcher` revisa la fecha del perfil de OpenCode y relee los límites del servidor cada 60 s. `Office.watch_settings` aplica el cambio solo cuando no hay sesiones locales en curso.

### Estado del motor

`common.health` consulta `/v1/models` con un tiempo de espera de 1,8 s. Falla si el servidor no responde, si el modelo configurado no figura o si anuncia una ventana menor que la configurada. El monitor (`Office.monitor`) repite la comprobación cada 12 s mientras funciona. Si falla, espacia los intentos hasta dos minutos. Con el motor caído no se asignan turnos locales (`Office.claim`). La documentación y el escalado con agentes de nube no dependen de él.

## Pasarela

OpenCode no habla con el motor. Habla con la pasarela de Custodia, que atraviesa Bubblewrap por `core/bridge.py` (puerto 18531) y llega a `sandbox.Gateway` por un socket Unix.

| Aspecto | Comportamiento | Código |
| --- | --- | --- |
| Rutas | `GET /v1/models` y `POST /v1/chat/completions`. El resto, 403 | `Gateway.do_GET`, `do_POST` |
| Modelo | Solo el configurado. Otro `model` recibe 403 | `Gateway.do_POST` |
| Turno | Una petición a la vez por pasarela | `Tunnel.one` |
| Esfuerzo | Sustituye `reasoning_effort` si no es automático | `Gateway.do_POST` |
| Tiempos y progreso | Añade `timings_per_token` y `return_progress` a las peticiones con flujo. Si el servidor responde 400 o 422, repite la petición una vez sin ellos. Si así la acepta, no vuelve a pedirlos hasta que cambie el puerto o el modelo | `Gateway.do_POST`, `Gateway.answer`, `Tunnel.plain` |
| Interrupción | Cierra los sockets al pausar, incluso en prefill | `Tunnel.interrupt` |
| Destino | Solo `127.0.0.1` y el puerto del endpoint configurado | `gateway`, `Gateway.forward` |

Cada sesión usa su propia pasarela. Dos proyectos locales a la vez significan dos pasarelas y dos turnos. El motor decide cómo comparte sus recursos.

## Telemetría

`core/telemetry.py` mide dos velocidades: Prefill (entrada) y Decode (salida). Tiene dos fuentes. La pasarela da la velocidad del momento de las sesiones de Custodia. Los contadores dan los totales del motor y la actividad de otras aplicaciones. Si ninguna da datos, el panel lo indica y no estima.

| Fuente | Cómo funciona | Código |
| --- | --- | --- |
| `/metrics` del motor | `Meter.sample` lee los contadores Prometheus `llamacpp:prompt_tokens_total`, `llamacpp:prompt_seconds_total`, `llamacpp:tokens_predicted_total` y `llamacpp:tokens_predicted_seconds_total`. Calcula velocidades en ventanas de 2,5 s. Solo decide la velocidad del momento si Custodia no tiene peticiones abiertas ni recién terminadas, porque llama.cpp suma los tokens generados al terminar cada petición. Guarda hasta 900 muestras | `telemetry.scrape`, `Meter` |
| Peticiones que atraviesan la pasarela | `Stream` analiza el flujo SSE y `Speed` calcula la velocidad con los recuentos y tiempos acumulados de `prompt_progress` y `timings`. Si faltan, usa los instantes del primer y del último fragmento útil. Conserva las últimas 50 peticiones | `telemetry.Speed`, `telemetry.Stream.stats` |

Una petición con menos de 256 tokens nuevos de entrada no da lectura de Prefill, y con menos de 16 de salida no la da de Decode: la cifra mediría el coste fijo de la petición.

`Meter.target` reinicia las lecturas cuando cambia el puerto o el modelo. `valid_metric` descarta valores negativos o no finitos. `Office.telemetry` añade las sesiones en curso, y `GET /api/telemetry` lo entrega al panel.

Para medir el tiempo de una tarea ordinaria, la pasarela reúne las líneas `data:` de cada evento SSE y toma el primer fragmento con texto, razonamiento o contenido de una llamada a herramienta. Los metadatos de rol y los fragmentos vacíos no terminan la espera. El intervalo desde ese fragmento hasta el cierre incluye el transporte de la respuesta. El tiempo del agente fuera de petición incluye las herramientas y la orquestación. Los usos de herramienta observados se cuentan aparte. Si falta el primer fragmento útil, una petición queda abierta o los intervalos se solapan o salen del tiempo del agente, el desglose interior del turno queda incompleto. También queda incompleto si el búfer temporal de la medición supera 1 MiB antes del primer fragmento. El flujo sigue hacia el agente y la medición de velocidades sigue.

## Límites

- Custodia no gestiona los motores. No los instala, no los arranca ni cambia su configuración.
- La detección depende de `/v1/models`. Un servidor sin esa ruta no se descubre. Un servidor que omite el contexto obliga a usar el perfil o el ajuste manual.
- Los nombres de los contadores de `/metrics` son los de llama.cpp y NInfer. Otros servidores quedan con la fuente de peticiones.
- `/metrics` puede incluir trabajo de otras aplicaciones que usen el mismo motor.
- El esfuerzo de razonamiento solo se comprueba con las respuestas del servidor. Si el motor rechaza el parámetro, Custodia lo recuerda para ese perfil.
- Las visiones y los niveles de razonamiento proceden del perfil o del servidor. Custodia no los comprueba.
