# Arquitectura

El supervisor usa la biblioteca estándar de Python y ejecuta procesos externos para Git, el aislamiento, los agentes y las comprobaciones. Puede funcionar en primer plano o como servicio de usuario de systemd (`custodia-local.service`). Consulta el [inicio rápido](../../README.md#inicio-rápido) para elegir cómo arrancarlo.

| Módulo | Función |
| --- | --- |
| `custodia` | Orden de línea de comandos e instalación del servicio |
| `core/update.py` | Consulta de la rama principal, actualización de la instalación y reinicio del servicio |
| `core/httpd.py` | Panel en loopback. Rutas permitidas, token por proceso, validación de origen y host |
| `core/office.py` | Proyectos, cola, carriles de trabajo, ciclo de tareas, recuperación y checkpoints |
| `core/reasoning.py` | Selección de esfuerzo por intento, detección de generación prolongada y cobertura de las mediciones |
| `core/spec.py` | Contrato SDD: validación, importación, contexto por tarea y encargo de documentación |
| `core/agents.py` | Claude Code y Codex: órdenes, análisis de eventos y límites de uso |
| `core/sandbox.py`, `core/bridge.py` | Bubblewrap, pasarela de inferencia, vigilante de sesión y pantalla virtual |
| `core/net.py` | Proxy hacia destinos públicos y pasarela de Context7 |
| `core/providers.py` | Detección de modelos locales: perfil de OpenCode, Codex y puertos habituales |
| `core/telemetry.py` | Medición de prefill y decode con `/metrics` o con los tiempos de cada petición |
| `core/stream.py` | Lectura acotada de registros de sesión para el panel |
| `core/legacy.py` | Supervisores externos heredados con `.watch` |
| `web/` | Panel sin dependencias ni servicios remotos |

Los **carriles locales** ejecutan las sesiones de OpenCode, incluida la documentación. El **carril de nube** se ocupa de la documentación con Claude Code o Codex y de las consultas al supervisor de escalado. Puede trabajar en otro proyecto mientras el motor local está ocupado o apagado. El **monitor** comprueba el estado del motor, detecta cambios de configuración, recoge telemetría y mide las esperas.
