# Entorno de los agentes

Cada sesión de OpenCode, Claude Code o Codex y cada comprobación independiente se ejecutan dentro de [Bubblewrap](https://github.com/containers/bubblewrap). El proceso tiene su propia vista del sistema de archivos, la red y los procesos. Comparte con el equipo el núcleo, los recursos de cómputo y el almacenamiento que Custodia monta en el entorno.

## Elegir qué puede salir del equipo

| Trabajo | Dónde se realiza la inferencia | Acceso a Internet |
| --- | --- | --- |
| Documentación con OpenCode, desarrollo, correcciones y QA | Motor local configurado en Custodia | Siempre disponen del proxy, Context7 y `webfetch`. No se puede desactivar |
| Documentación o escalado con Claude Code o Codex | Servicio del proveedor elegido | Siempre disponen del proxy. Pueden enviar datos del proyecto y consumir cuota |
| Comando de comprobación independiente | Sin inferencia | Sin puente de red, proxy ni acceso al motor |

Si quieres que **la inferencia sea solo local**, elige OpenCode para documentar y deja **Supervisor de escalado** desactivado. Guarda los ajustes antes de iniciar el trabajo y revisa que no haya documentación de nube pendiente. Al guardar, las consultas de escalado en cola se retiran. La que ya está en ejecución termina. El modelo local seguirá pudiendo consultar sitios públicos durante sus sesiones.

El proxy limita los destinos de las conexiones. Todos los agentes, incluido el modelo local, pueden enviar texto del proyecto a un sitio público. Antes de trabajar, revisa los archivos que estarán disponibles, incluidos los ignorados por Git. Custodia rechaza determinados nombres de archivo del índice antes de guardar commits, como `.env` o las extensiones `.pem` y `.key`. Este control por nombre puede pasar por alto secretos en otros archivos o en los registros. Los checkpoints de Custodia son commits locales. El supervisor no ejecuta un push al guardarlos.

## Qué ve el agente

| Ruta interna | Contenido y acceso |
| --- | --- |
| `/work` | Carpeta del proyecto en desarrollo y documentación. En QA y en las comprobaciones se usa una copia temporal que excluye `.custodia` y puede incluir archivos ignorados. Admite lectura y escritura |
| `/work/.git` | Metadatos de Git en solo lectura. Custodia crea los commits desde fuera del entorno |
| `/work/.custodia/notas` | Notas de trabajo excluidas de Git. Se omiten al crear las copias temporales |
| `/home/local` | Directorio persistente por proyecto y función bajo `agents/<id>/` en la carpeta de datos. En las comprobaciones se usa un directorio temporal |
| `/home/local/.cache` | Caché compartida por los roles de OpenCode del proyecto. Las sesiones pueden escribir en ella y las comprobaciones la reciben en solo lectura |
| `/usr`, `/node`, `/tools` | Utilidades del sistema, instalación de Node cuando corresponde y ejecutables seleccionados, en solo lectura |
| `/etc` | Archivos seleccionados del sistema, entre ellos certificados, fuentes, zona horaria, `hosts` y `nsswitch.conf` |
| `/tmp` | Espacio temporal privado de cada ejecución. En OpenCode se usa con `shell`: de `/tmp`, sus herramientas de archivos solo leen la carpeta de la fila siguiente |
| `$CUSTODIA_SCREENSHOTS_DIR` | Directorio de diagnóstico en `/tmp/custodia-capturas`, creado en cada sesión y comprobación. Las sesiones de OpenCode pueden leerlo con `read`, `glob` y `grep` |

Bubblewrap parte de un entorno vacío con `--clearenv`. Custodia establece el directorio personal, rutas de ejecutables, idioma, terminal, variables de Git y de automatización. Añade las variables de proxy, pantalla o agente que correspondan. OpenCode recibe un perfil generado para el proyecto. El supervisor puede leer el perfil personal para detectar el modelo y configurar Context7.

## Claude Code y Codex

Estos agentes usan una sesión de cuenta iniciada en el equipo. La configuración seleccionada se monta en solo lectura y **las credenciales se exponen con permiso de escritura para poder renovarlas**. Los archivos de configuración visibles también pueden contener datos sensibles.

| Agente | Archivos compartidos con el equipo | Estado privado del proyecto |
| --- | --- | --- |
| Claude Code | Monta `~/.claude` con escritura para renovar `.credentials.json`. La caché permanece compartida. Los archivos de configuración seleccionados y directorios de herramientas, como `settings.json`, `CLAUDE.md`, `plugins` y `skills`, se montan en solo lectura | Custodia cubre las entradas existentes ajenas a la lista permitida, incluidos `projects`, `sessions` e `history.jsonl`, con archivos o directorios privados |
| Codex | Monta `auth.json` y `.credentials.json` si existen. Los archivos seleccionados de configuración y herramientas, como `config.toml`, `hooks.json`, `AGENTS.md`, `plugins` y `skills`, se montan en solo lectura | Usa un `CODEX_HOME` por proyecto. Los hilos y las bases de datos del perfil personal quedan fuera de ese montaje |

Para Claude Code, Custodia descarta la copia de estado de la sesión anterior antes de preparar otra. Lee `~/.claude.json` solo si es un archivo regular sin enlace simbólico. Elimina `projects` y `githubRepoPaths` del objeto JSON y guarda el resto mediante reemplazo atómico. Si falta el archivo o es un enlace, se omite la copia. Si la lectura, el formato o la escritura fallan, la preparación se detiene con un aviso que omite el contenido privado.

Custodia invoca Claude Code con `--dangerously-skip-permissions` dentro de Bubblewrap y Codex con `workspace-write`. En documentación con Codex, solicita que las imágenes generadas se copien del entorno privado a `assets/` y se registren en el manifiesto.

## Red

El puente de `core/bridge.py` conecta puertos de loopback internos con los servicios que Custodia habilita para cada sesión.

| Puerto interno | Servicio | Alcance |
| --- | --- | --- |
| 18531 | Inferencia para OpenCode | `/v1/models` y `/v1/chat/completions` con el modelo configurado. Cada pasarela atiende una petición a la vez |
| 18532 | Proxy HTTP y HTTPS | Destinos públicos en los puertos 80 y 443 |
| 18533 | Context7 | Pasarela MCP para documentación de bibliotecas |

El proxy resuelve cada nombre y comprueba las direcciones devueltas antes de conectar. Rechaza destinos como loopback y redes privadas. Los programas que usan el proxy reciben `HTTP_PROXY`, `HTTPS_PROXY` y sus equivalentes en minúsculas. Custodia también define `NODE_USE_ENV_PROXY=1`. Las conexiones directas al exterior, como Git por SSH, carecen de ruta. Los destinos del proxy se registran en `runs/<id>/<sesión>.net.log` dentro del directorio de datos.

OpenCode recibe Context7 en `http://127.0.0.1:18533/mcp`. Custodia reenvía las peticiones a `https://mcp.context7.com/mcp` y añade las cabeceras desde el supervisor. Usa `CONTEXT7_API_KEY` del proceso o las cabeceras de Context7 del perfil de OpenCode. Sin clave, el acceso es anónimo y puede tener límites de uso. Al instalar o iniciar el servicio desde la terminal, Custodia puede importar la variable al gestor de systemd del usuario. La configuración que ya tenga un agente de nube para sus propias herramientas es independiente.

En las sesiones de OpenCode, el perfil autoriza lectura, edición, búsqueda de archivos y shell. Restringe las preguntas al usuario, los subagentes, `websearch`, Code Mode y el acceso de `read`, `write`, `edit`, `grep` y `glob` fuera de `/work`, salvo la [lectura de las capturas](../architecture/sandbox-and-security.md#lectura-de-las-capturas). El encargo recuerda ese límite y pide llamar a cada herramienta con el nombre exacto con que se anuncia. La comprobación independiente ejecuta el comando mediante `/bin/bash -euo pipefail -c` en una copia separada, sin el puente del agente. Las dependencias deben estar disponibles localmente.

## Pantalla virtual y GPU

Cuando se activa **Pantalla virtual y GPU para navegadores con WebGL**, las ejecuciones que requieren pantalla usan Xvfb a 1920 × 1080 en `DISPLAY=:112`, con una cookie propia y sin TCP. Custodia monta `/dev/dxg` o `/dev/dri` si están disponibles. En WSL con `/dev/dxg` selecciona D3D12 para el renderizado. `./custodia display` descarga y extrae Xvfb y sus utilidades en `.local/x11` dentro de Custodia.

## Sesiones, notas y recuperación

El [detector de razonamiento](../architecture/reasoning.md#generación-prolongada) usa contadores y señales de actividad. Los campos de telemetría y los eventos de decisión guardan cifras, niveles y motivos predefinidos. Los registros de sesión y las notas pueden contener comandos, mensajes del agente y datos del proyecto. Revisa cualquier extracto antes de compartirlo.

OpenCode puede compactar una conversación y continuar en la misma sesión. Custodia estima las compactaciones a partir del tamaño de contexto informado entre pasos. Consulta [Contexto](../architecture/recovery.md#contexto) para conocer los umbrales y límites de esa estimación.

Al abrir otra sesión de desarrollo o corrección, Custodia incluye, si existen, las notas de `.custodia/notas/<tarea>.md` y un resumen del registro anterior con archivos, comandos y último mensaje. QA tiene su propio directorio personal y recibe la entrega sin esas notas ni el resumen de desarrollo. Consulta [Recuperación](../architecture/recovery.md#recuperación) para ver cómo se gestionan los reintentos, relevos, escalados y bloqueos.
