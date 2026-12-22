# Arquitectura

El supervisor usa la biblioteca estándar de Python y ejecuta procesos externos para Git, el aislamiento, los agentes y las comprobaciones. Puede funcionar en primer plano o como servicio de usuario de systemd (`custodia-local.service`). Consulta el [inicio rápido](../../README.md#inicio-rápido) para elegir cómo arrancarlo.

| Módulo | Función |
| --- | --- |
| `custodia` | Orden de línea de comandos e instalación del servicio |
| `core/update.py` | Consulta de la rama principal, actualización de la instalación y reinicio del servicio |
| `core/httpd.py` | Panel en loopback. Rutas permitidas, token por proceso, validación de origen y host |
| `core/office.py` | Proyectos, cola, carriles de trabajo, ciclo de tareas, recuperación y checkpoints |
| `core/reasoning.py` | Selección de esfuerzo por intento, detección de generación prolongada y cobertura de las mediciones |
| `core/spec.py` | Contrato SDD: validación, importación y contexto por tarea |
| `core/authoring.py` | Documentación generada: encargo del agente, mapa del repositorio y comprobación de huecos de decisión |
| `core/agents.py` | Claude Code y Codex: órdenes, análisis de eventos y límites de uso |
| `core/sandbox.py`, `core/bridge.py` | Bubblewrap, pasarela de inferencia, vigilante de sesión y pantalla virtual |
| `core/net.py` | Proxy hacia destinos públicos y pasarela de Context7 |
| `core/providers.py` | Detección de modelos locales: perfil de OpenCode, Codex y puertos habituales |
| `core/telemetry.py` | Medición de prefill y decode con `/metrics` o con los tiempos de cada petición |
| `core/stream.py` | Lectura acotada de registros de sesión para el panel |
| `core/legacy.py` | Supervisores externos heredados con `.watch` |
| `web/` | Panel sin dependencias ni servicios remotos |
| `core/common.py` | Contratos comunes: rutas y versión, ajustes y su validación, comprobación del motor, bloqueos de carpeta y Git sin configuración del anfitrión |
| `core/artifacts.py` | Adjuntos de Playwright (`trace.zip`, `error-context.md`) de una comprobación fallida, con límites de tamaño y sin seguir enlaces |

Los **carriles locales** ejecutan las sesiones de OpenCode, incluida la documentación. El **carril de nube** se ocupa de la documentación con Claude Code o Codex y de las consultas al supervisor de escalado. Puede trabajar en otro proyecto mientras el motor local está ocupado o apagado. El **monitor** comprueba el estado del motor, detecta cambios de configuración, recoge telemetría y mide las esperas.

## Contexto

El diagrama muestra qué rodea al supervisor. Todo lo que ejecuta código de un agente pasa por Bubblewrap. Las flechas discontinuas son opcionales o puntuales. Se deriva de `core/httpd.py`, `core/office.py`, `core/sandbox.py`, `core/net.py`, `core/update.py` y `core/providers.py`.

```mermaid
flowchart LR
    persona["Persona"] --> panel["Panel web<br/>web/ en 127.0.0.1"]
    panel -->|"HTTP con token"| supervisor["Supervisor Custodia<br/>core/httpd.py y core/office.py"]
    supervisor -->|"git sin configuración del anfitrión"| git["Git"]
    git --> proyectos["Proyectos gestionados<br/>repositorios locales"]
    supervisor -->|"bwrap"| bwrap["Bubblewrap"]
    bwrap --> agentes["Agentes<br/>OpenCode, Claude Code y Codex"]
    bwrap --> comprobacion["Comprobación independiente<br/>sin red"]
    agentes -->|"lee y escribe /work"| proyectos
    agentes -->|"puerto 18531"| pasarela["Pasarela de inferencia<br/>core/sandbox.py"]
    pasarela --> motor["Motor de inferencia local<br/>NInfer, llama.cpp, Ollama, LM Studio o vLLM"]
    supervisor -->|"/v1/models y /metrics"| motor
    agentes -->|"puerto 18532"| proxy["Proxy a destinos públicos<br/>core/net.py"]
    agentes -->|"puerto 18533"| context7["Pasarela de Context7<br/>core/net.py"]
    proxy --> internet["Internet público"]
    context7 --> internet
    supervisor -.->|"git fetch, solo desde la terminal"| github["GitHub<br/>rama main"]
```

Claude Code y Codex llegan a su servicio de inferencia a través del proxy (puerto 18532). OpenCode usa la pasarela local. El [entorno de los agentes](../reference/agent-environment.md) describe qué ve cada uno y [Sandbox y seguridad](sandbox-and-security.md) delimita la confianza.

## Componentes

El diagrama muestra los módulos de `core/` y las importaciones entre ellos. Una flecha de A a B significa que A importa B. `core/common.py` lo importan casi todos los módulos y no se dibujan todas sus flechas. `core/common.py` importa `core/providers.py` dentro de una función (`detected`), no al cargar el módulo.

```mermaid
flowchart TB
    cli["custodia<br/>línea de comandos"] --> httpd["core/httpd.py"]
    cli --> update["core/update.py"]
    cli --> common["core/common.py"]
    httpd --> office["core/office.py"]
    httpd --> web["web/<br/>panel estático"]
    office --> agents["core/agents.py"]
    office --> artifacts["core/artifacts.py"]
    office --> legacy["core/legacy.py"]
    office --> reasoning["core/reasoning.py"]
    office --> sandbox["core/sandbox.py"]
    office --> spec["core/spec.py"]
    office --> stream["core/stream.py"]
    office --> providers["core/providers.py"]
    office --> telemetry["core/telemetry.py"]
    agents --> sandbox
    agents --> net["core/net.py"]
    agents --> stream
    sandbox --> net
    sandbox --> reasoning
    sandbox --> stream
    sandbox --> telemetry
    sandbox -.->|"se monta en /tools"| bridge["core/bridge.py<br/>dentro de Bubblewrap"]
    legacy --> stream
    stream --> reasoning
    common -.->|"importación local"| providers
    office --> common
    sandbox --> common
    update --> common
```

`core/bridge.py` no se importa. Bubblewrap lo monta en solo lectura y lo ejecuta dentro del entorno. `core/spec.py` y `core/reasoning.py` solo usan la biblioteca estándar. `core/office.py` incorpora los ajustes y la comprobación del motor desde `core/common.py`.
