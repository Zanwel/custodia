# Sandbox y seguridad

Este documento delimita en qué confía Custodia y qué impide en cada frontera. Explica los controles del código. Qué ve cada agente, qué credenciales monta y qué sale del equipo está en el [entorno de los agentes](../reference/agent-environment.md), que no se repite aquí.

## Límites de confianza

El diagrama separa las zonas por quién controla el código que se ejecuta. Se deriva de `core/httpd.py`, `core/sandbox.py`, `core/bridge.py` y `core/net.py`.

```mermaid
flowchart LR
    subgraph navegador["Zona del navegador"]
        web["web/<br/>panel estático"]
    end
    subgraph anfitrion["Zona del supervisor: tu usuario"]
        httpd["core/httpd.py<br/>loopback, Host, Origin y token"]
        office["core/office.py<br/>validación de acciones y rutas"]
        gateway["sandbox.Gateway<br/>un turno, rutas y modelo fijos"]
        egress["net.Proxy y net.Context7<br/>destinos públicos y credencial"]
        git["common.git y checkpoint<br/>sin ganchos ni configuración global"]
    end
    subgraph aislamiento["Zona aislada: Bubblewrap sin red"]
        bridge["core/bridge.py<br/>puertos 18531 a 18533"]
        agente["Agente o comprobación<br/>código no confiable"]
        work["/work<br/>proyecto, .git de solo lectura"]
    end
    subgraph exterior["Zona exterior"]
        motor["Motor local"]
        internet["Internet público"]
    end
    web -->|"HTTP + token"| httpd
    httpd --> office
    office -->|"bwrap"| agente
    agente --> work
    agente --> bridge
    bridge -->|"sockets Unix en /relay"| gateway
    bridge -->|"sockets Unix en /relay"| egress
    gateway --> motor
    egress --> internet
    office --> git
    git --> work
```

| Frontera | Quién la cruza | Control | Código |
| --- | --- | --- | --- |
| Navegador a supervisor | Peticiones del panel | Escucha solo en `127.0.0.1`. Valida `Host`, `Sec-Fetch-Site`, `Origin`, el token por proceso y el tipo de contenido | `Handler.valid`, `LocalServer` en `core/httpd.py` |
| Acción a estado | Datos del formulario | Validación del objeto, de la ruta y de los valores antes de modificar nada | `Office.change`, `safe_folder` en `core/office.py` |
| Supervisor a agente | Encargo y entorno | El agente corre en Bubblewrap con entorno vacío, sin red y con el repositorio montado | `sandbox.isolated` |
| Agente a motor local | Inferencia de OpenCode | Una sola ruta por puerto, modelo fijo y un turno a la vez | `sandbox.Gateway`, `sandbox.gateway` |
| Agente a Internet | Navegación y proveedores en la nube | Proxy que resuelve el destino, rechaza direcciones no públicas y conecta a la dirección comprobada | `net.public`, `net.Proxy` |
| Agente a Context7 | Consulta de documentación | Una ruta (`/mcp`) y un destino fijo. La credencial se añade fuera del entorno | `net.Context7` |
| Supervisor a Git | Commits y consultas | Sin ganchos, sin configuración del sistema ni del usuario y con protocolo `file` | `common.git`, `office.checkpoint` |
| Supervisor a GitHub | Actualización | Solo `git fetch` desde la terminal y solo a `origin` si es el repositorio esperado | `core/update.py` |

## Aislamiento con Bubblewrap

`sandbox.isolated` construye la orden de `bwrap`. Todas las ejecuciones que tocan un proyecto gestionado la usan, también las comprobaciones.

| Mecanismo | Efecto |
| --- | --- |
| `--unshare-pid`, `--unshare-ipc`, `--unshare-uts`, `--unshare-net` | Procesos, comunicación entre procesos, nombre de equipo y red propios. Sin interfaces externas |
| `--clearenv` y `--setenv` | Entorno vacío más un conjunto fijo de variables |
| `--die-with-parent` y `--new-session` | El entorno termina con el supervisor y no comparte terminal |
| `--ro-bind /usr`, utilidades y parte de `/etc` | Sistema en solo lectura |
| `--bind work /work` y `--ro-bind work/.git /work/.git` | El agente edita el proyecto pero no puede cambiar el historial. Los commits los crea Custodia desde fuera |
| `--tmpfs /tmp` y HOME propio por proyecto y función | Espacio temporal privado y sin acceso al HOME personal |
| `isolated` rechaza un repositorio que sea enlace o sin `.git` | Evita montar un destino inesperado |
| `nice -n 10` en `sandbox.run` | Un proceso desbocado no deja el equipo sin respuesta |
| `os.killpg` al terminar | Elimina todo el grupo de procesos de la sesión |

La [comprobación independiente](orchestration.md) usa `isolated` sin agente. No monta `core/bridge.py` ni los sockets de `/relay`, y la red sigue sin interfaces externas. Por tanto no llega al motor ni a Internet. Para la pantalla virtual y la GPU, consulta el [entorno](../reference/agent-environment.md#pantalla-virtual-y-gpu).

Límites que el código no cubre. Bubblewrap comparte el núcleo con el equipo. Custodia no configura `seccomp`, cuotas de memoria ni de CPU, salvo la prioridad con `nice`. Los agentes de nube reciben credenciales de tu cuenta con escritura, como detalla el [entorno](../reference/agent-environment.md#claude-code-y-codex). El aislamiento limita lo que el agente alcanza. No impide que use lo que se le monta.

## Copias de revisión y comprobación

La revisión de QA y la comprobación independiente trabajan sobre copias del proyecto en un directorio temporal, sin `.custodia`. Se crean con `office.copy_repository` y se eliminan al terminar. Lo que ocurre con las diferencias de la copia está en [Cambios en la copia de revisión](recovery.md#cambios-en-la-copia-de-revisión).

Cuando el almacén de objetos de Git supera 1 GiB, la copia lleva un `.git` superficial con los dos últimos commits. Así `git status` y `git diff HEAD~1` siguen funcionando y no se duplican gigabytes de historial en memoria por cada copia. Custodia lo construye una sola vez por ejecución con `git clone --depth 2 --no-local --no-checkout` sobre el URI `file` del proyecto, con el entorno restringido de `common.git`: sin ganchos, sin configuración del sistema ni del usuario y con protocolo `file`. Al `.git` resultante se le pone el `config` del original, se retiran las referencias remotas y cada copia recibe el índice, `info/exclude` e `info/attributes` del original en ese momento. La copia ligera no añade un remoto con la ruta del original.

Se usa la copia completa si el repositorio tiene submódulos, objetos alternos, un `.git` que no es una carpeta, un repositorio superficial, LFS o un índice dividido, o si cualquier paso falla. El motivo queda en el historial una vez por ejecución. Por debajo del umbral la copia es la de siempre. Las constantes son `LIGHT_LIMIT` y `LIGHT_DEPTH` en `core/office.py`.

## Pasarela de inferencia

`sandbox.Gateway` atiende el socket Unix `/relay/local`, al que llega el puerto 18531 del entorno mediante `core/bridge.py`.

- Solo admite `GET /v1/models` y `POST /v1/chat/completions`. Cualquier otra ruta recibe 403.
- Rechaza cuerpos con `Transfer-Encoding`, mayores de 64 MiB o con un `model` distinto del configurado.
- Un cerrojo (`Tunnel.one`) deja pasar una petición a la vez. La compactación en segundo plano espera a la petición en curso.
- Fuerza `reasoning_effort` cuando el ajuste no es automático y pide los [tiempos y el progreso](../integrations/inference-engines.md#pasarela) de cada petición con flujo.
- `Tunnel.interrupt` corta los sockets al pausar, aunque el motor aún esté en prefill.

## Proxy y red

`core/net.py` arranca dos servidores de socket Unix por sesión (`net.services`) y `core/bridge.py` los expone dentro del entorno.

| Servicio | Puerto interno | Control |
| --- | --- | --- |
| Proxy HTTP y CONNECT | 18532 | `PORTS = {80, 443}`. Valida el nombre con `HOST`, resuelve y rechaza el destino entero si alguna dirección no es pública. Conecta a la dirección ya comprobada, de modo que un nombre cambiante no alcanza loopback ni la red privada. Máximo de 48 conexiones. Registra cada destino en `<sesión>.net.log` |
| Context7 | 18533 | Solo `/mcp` hacia `https://mcp.context7.com/mcp`. Reenvía un conjunto fijo de cabeceras y añade la credencial desde `common.context7_secret`, que solo vive en memoria |

El proxy se crea en todas las sesiones de agente, ya sean de OpenCode, Claude Code o Codex. Las sesiones de comprobación no lo reciben.

## Permisos del agente

| Agente | Permisos | Código |
| --- | --- | --- |
| OpenCode | Perfil generado con `read`, `edit`, `write`, `glob`, `grep` y `shell` permitidos. `question`, `subagent`, `websearch`, `external_directory` y `execute` denegados, salvo la [lectura de las capturas](#lectura-de-las-capturas). `webfetch` y Context7 siempre permitidos. Actualizaciones y automatizaciones desactivadas. Las instantáneas también, aunque la configuración del proyecto las active | `sandbox.profile` y `sandbox.FORCED` |
| Claude Code | `--dangerously-skip-permissions`, apoyado en el aislamiento de Bubblewrap | `agents.command` |
| Codex | `-s workspace-write` | `agents.command` |

### Lectura de las capturas

`read`, `glob` y `grep` de OpenCode alcanzan también `/tmp/custodia-capturas` y sus subcarpetas, para que el modelo pueda examinar lo que ha dibujado. `write` y `edit` siguen denegadas ahí, y todas las herramientas de archivos, en el resto de las rutas externas a `/work`. OpenCode aplica la última regla que coincide, así que estas van al final del perfil.

- La carpeta es privada de cada ejecución: empieza vacía y desaparece al terminar.
- El límite de seguridad es Bubblewrap, no estos permisos. `shell` ya lee y escribe en todo lo que muestra el aislamiento, así que las herramientas de archivos no obtienen ningún dato nuevo.
- OpenCode comprueba la ruta que se le pide y sigue los enlaces simbólicos. Uno creado dentro de la carpeta puede llevar a `read` a otra ruta visible del aislamiento, como el directorio personal de la sesión. Uno creado dentro de `/work` permite leer y escribir en su destino, también en esta carpeta, como ya ocurría antes de este permiso. En las sesiones de OpenCode no hay montadas credenciales del usuario.
- La regla permite además que `shell` use la carpeta como directorio de trabajo.

Las [Garantías del supervisor](../../AGENTS.md#garantías-del-supervisor) y la [constitución](../../specs/constitution.md) exigen mantener estas barreras. El [integración con agentes](../integrations/coding-agents.md) detalla las órdenes.

## Secretos y texto no confiable

| Riesgo | Control | Código |
| --- | --- | --- |
| Token del panel en el HTML | El token llega solo en el JSON de `/api/state`. Los archivos estáticos no lo contienen | `core/httpd.py`, `web/index.html` |
| Credencial de Context7 en el entorno del agente | Se añade en `net.Context7` y no se monta en `/work`, ni se guarda en el perfil de OpenCode generado | `net.Context7.forward`, `sandbox.profile` |
| Historial de otros proyectos de Claude Code | Se cubren con directorios privados y se retiran `projects` y `githubRepoPaths` del estado copiado | `sandbox.agent_mounts` |
| Secretos en los commits | `verify_files` rechaza nombres como `.env`, `.pem` o `.key` antes de guardar. No inspecciona el contenido | `office.RISK`, `office.verify_files` |
| Texto del modelo o del proyecto en el panel | `esc()` antes de insertarlo y política de seguridad de contenido sin scripts en línea | `web/app.js`, `Handler.send` |
| Detalles internos en los errores | Los errores no previstos devuelven un mensaje genérico y el detalle va al registro | `Handler.do_POST` |
| Datos del proyecto fuera del equipo | Todos los agentes pueden enviarlos a destinos públicos. No existe un filtro de contenido | [Entorno](../reference/agent-environment.md#elegir-qué-puede-salir-del-equipo) |

El panel muestra rutas del equipo, ajustes y mensajes de los agentes. Revisa cualquier captura antes de compartirla.

## Qué no cubre

- Un proceso local con el mismo usuario puede leer el token del panel.
- La detección de secretos por nombre no revisa contenido ni registros.
- Los registros de sesión y las notas pueden contener datos del proyecto.
- El aislamiento no protege de un agente que use legítimamente las credenciales que se le montan.

## Capturas efímeras

Las capturas de diagnóstico usan el [directorio temporal del agente](../reference/agent-environment.md#qué-ve-el-agente). Si el modelo admite imágenes, el encargo pide examinar con `read`, en esa misma carpeta, las que necesite para comprobar el criterio, sin copiarlas al proyecto. En la QA visual, si falla la lectura, el revisor no puede dar por verificada la parte visual. La carpeta queda fuera del original, de la copia de revisión y de la de comprobación. Consulta su [permiso de lectura](#lectura-de-las-capturas).
