# Configuración

Custodia se configura con tres variables de entorno propias, el archivo de configuración del motor (`motor.json`) y constantes del código. Esta página reúne los valores. Para la ubicación y el contenido de los archivos de estado, consulta [Datos](../architecture/state-and-persistence.md). Para las órdenes y los puertos, consulta la [referencia de la CLI](cli.md).

## Variables de entorno

| Variable | Efecto | Valor predeterminado | Fuente |
| --- | --- | --- | --- |
| `CUSTODIA_ROOT` | Raíz de proyectos. Se usa en las altas nuevas y en las rutas relativas. Se expande (`~`) y se resuelve a una ruta absoluta | La carpeta superior a Custodia | `core/common.py`, `ROOT` |
| `CUSTODIA_DATA` | Carpeta de datos: registro, configuración del motor, sesiones y bloqueos. Se expande y se resuelve | `.local/` dentro de Custodia | `core/common.py`, `DATA` |
| `CONTEXT7_API_KEY` | Clave de Context7 para las sesiones de OpenCode con Internet. Tiene prioridad sobre las cabeceras del perfil de OpenCode. Solo vive en memoria y no se muestra en el panel, que solo indica si existe una credencial | Sin clave. Si el perfil de OpenCode declara cabeceras de Context7, se usan | `core/common.py`, `context7_secret`; `custodia`, `share_secrets` |

Consulta [Red](agent-environment.md#red) para el modo en que Custodia ofrece Context7 a los agentes.

`CUSTODIA_ROOT` y `CUSTODIA_DATA` se leen al importar el módulo, por lo que se aplican a cada proceso. `custodia install` y el arranque temporal con `systemd-run` fijan `CUSTODIA_ROOT` en la unidad del servicio, junto con un `PATH` que incluye los directorios de `opencode` y `node`. No guardan `CUSTODIA_DATA`: si lo usas con el servicio, defínelo en la unidad. Consulta la guía de [Copias de seguridad](../operations/backup-and-restore.md) antes de cambiar de carpeta.

Otras variables que Custodia lee de su propio entorno:

| Variable | Uso | Fuente |
| --- | --- | --- |
| `PATH` | Búsqueda de `opencode`, `node`, `bwrap`, `git`, `python3`, `claude`, `codex` y `systemd-run`. Los agentes y Node se buscan además en [otras ubicaciones](../integrations/coding-agents.md#disponibilidad) | `custodia`, `environment`; `core/common.py`, `tool` |
| `HOME` | Ubicación de `~/.config/opencode`, `~/.claude`, `~/.codex`, `~/.config/systemd/user`, `~/.local/bin` y las demás [ubicaciones de los agentes](../integrations/coding-agents.md#disponibilidad), mediante `Path.home()` | `core/common.py`; `core/providers.py`; `custodia` |
| `PATH`, `HOME`, `LANG`, `USER`, `XDG_RUNTIME_DIR`, `DBUS_SESSION_BUS_ADDRESS` | Variables que Custodia pasa al lanzar un supervisor externo heredado. El resto no se hereda | `core/legacy.py`, `launch` |
| `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY` | Se eliminan del entorno de Git durante `custodia update`. Se añaden `GIT_TERMINAL_PROMPT=0` y `GIT_NO_REPLACE_OBJECTS=1` | `core/update.py`, `_git` |

Los comandos de Git de Custodia sobre los proyectos usan un entorno propio y cerrado, con `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_TERMINAL_PROMPT=0` y `GIT_ALLOW_PROTOCOL=file`. Los agentes reciben otro entorno dentro de Bubblewrap, descrito en [Entorno de los agentes](agent-environment.md#qué-ve-el-agente).

## Motor local (`motor.json`)

`motor.json` se guarda en la carpeta de datos con permisos privados al aplicar la acción [`configure`](api.md#configure). Los campos y sus reglas son los de esa acción. Fuente: `core/common.py`, `validate`, `configured` y `settings`; `core/office.py`, `Office.change`.

| Campo | Valor predeterminado | Efecto |
| --- | --- | --- |
| `auto` | `true` si no hay `motor.json`. `false` si falta el campo en un archivo existente que incluye `model` | Detecta el modelo, el servidor y la ventana en el perfil de OpenCode y en el servidor |
| `model` | `ninfer/qwen4-35b-a3b` | Modelo con la forma `proveedor/modelo`. El modelo puede contener más barras |
| `endpoint` | `http://127.0.0.1:18080/v1` | Servidor local de inferencia |
| `window` | `262144` | Ventana de contexto en tokens. Intervalo de 8192 a 2.000.000 |
| `output` | `32768` en los valores predeterminados. Sin valor, el menor entre 32768 y un cuarto de la ventana | Salida máxima en tokens |
| `reasoning_policy` | `configured` | `configured` o `adaptive`. Consulta [Razonamiento](../architecture/reasoning.md) |
| `reasoning_effort` | `auto` | Nivel convencional de razonamiento |
| `vision` | `false` | Permite imágenes al modelo |
| `parallel` | `1` | Proyectos locales simultáneos, de 1 a 4. Consulta [Cola](../architecture/scheduling-and-concurrency.md) |
| `after_block` | `next` | `next` sigue con el siguiente proyecto. `stop` pausa los demás. Los que están en ejecución cierran su sesión y guardan el avance, como con **Pausar** |
| `escalate` | Vacío | `claude` o `codex` activan el supervisor de escalado. Consulta [Vigilancia y recuperación](../architecture/recovery.md#recuperación) |

Valores calculados que no se guardan: `rotate` (el 90 % de la ventana, umbral del relevo), `source` (`servidor`, `perfil de OpenCode`, `personalizada` o `predeterminada`) y `reasoning_levels` (niveles del perfil de OpenCode). Si `motor.json` no se puede interpretar, Custodia usa los valores predeterminados de la tabla y conserva las políticas guardadas que siguen siendo válidas (`parallel`, `after_block` y `escalate`). El panel muestra `predeterminada` como origen.

Un campo `internet` guardado por una versión anterior se ignora y desaparece al guardar la configuración: las sesiones locales [siempre tienen salida por el proxy](agent-environment.md#elegir-qué-puede-salir-del-equipo).

## Archivos de configuración ajenos

Custodia los lee o escribe, pero pertenecen a otras herramientas o al sistema.

| Archivo | Uso | Fuente |
| --- | --- | --- |
| `~/.config/opencode/opencode.json` | Perfil de OpenCode. Se lee para detectar modelos, niveles de razonamiento, ventana y cabeceras de Context7. No se modifica | `core/common.py`, `PROFILE`; `core/providers.py`, `OPENCODE` |
| `~/.codex/config.toml` | Perfil de Codex. Se lee para detectar modelos locales | `core/providers.py`, `CODEX` |
| `~/.claude` y `~/.codex` | Su existencia, junto con el ejecutable, indica que Claude Code o Codex están disponibles | `core/agents.py`, `available` |
| `~/.config/systemd/user/custodia-local.service` | Unidad del servicio. La crea `custodia install` y la retira `custodia uninstall` | `custodia`, `UNIT_FILE` |
| `~/.local/bin/custodia` | Enlace a `custodia`. Lo crea `install` y lo retira `uninstall` si apunta a esta instalación | `custodia`, `LINK` |

El sondeo de motores locales recorre estos puertos: 18080 (NInfer), 8080 (llama.cpp), 11434 (Ollama), 1234 (LM Studio) y 8000 (vLLM). Fuente: `core/providers.py`, `PORTS`.

## Archivos de estado

[Datos](../architecture/state-and-persistence.md) describe `projects.json`, `motor.json`, `reasoning-rejected.json`, `live.json`, `live-queue.json`, `runs/`, `agents/`, `x11` y las notas de cada proyecto. Estos archivos de la carpeta de datos no figuran allí:

| Archivo | Contenido | Fuente |
| --- | --- | --- |
| `server.lock` | Bloqueo exclusivo del panel. Impide que dos instancias usen los mismos datos y lo comprueba `custodia update` | `core/httpd.py`, `serve`; `core/update.py`, `_service` |
| `live-panel.json` | Informe opcional de la prueba del panel. `/api/state` solo cuenta sus sesiones en `panelTest` | `core/httpd.py`, `Handler.do_GET` |

Además, Custodia bloquea la carpeta de cada proyecto durante las operaciones y los turnos, y la carpeta `core/` de Custodia para la actualización. Fuente: `core/common.py`, `lock`; `core/office.py`, `Office.claim`.

## Valores por defecto y límites

| Valor | Predeterminado | Fuente |
| --- | --- | --- |
| Puerto del panel | `4317`. Admitido de 1024 a 65535 | `custodia`, `main` |
| Interfaz del panel | `127.0.0.1`. No es configurable | `core/httpd.py`, `LocalServer` |
| Versión | `3.3.3` | `core/common.py`, `VERSION` |
| Unidad de systemd | `custodia-local.service` | `custodia`, `UNIT` |
| Tamaño máximo de una acción | 1.800.000 bytes | `core/httpd.py`, `Handler.do_POST` |
| Tiempo de espera de una conexión | 30 s | `core/httpd.py`, `LocalServer.get_request` |
| Carpetas permitidas para proyectos | Carpeta personal, `/mnt`, `/media`, `/srv`, `/data` y la raíz de proyectos | `core/office.py`, `ALLOWED`, `safe_folder` |
| Tareas por plan | De 1 a 400 | `core/spec.py`, `LIMIT`; `core/office.py`, `make_tasks` |
| Límites de recuperación por tarea | 3 [relevos sin avance](../architecture/recovery.md#relevos-sin-avance), 4 fallos, 4 rechazos de QA, 10 reintentos técnicos y 4 errores repetidos | `core/office.py`, `LIMITS` |
| Esperas de las rondas de recuperación | 600 s, 1800 s y 7200 s. Después, bloqueo | `core/office.py`, `ROUNDS` |
| Espera de un trabajo en segundo plano de OpenCode | 4 h | `core/sandbox.py`, `WAIT_CAP` |
| Comprobación independiente | 15 min sin salida ni CPU, 60 min sin salida nueva y 8 h en total | `core/sandbox.py`, `CHECK_IDLE`, `CHECK_SILENCE` y `CHECK_CAP` |
| Comprobación larga que no se repite tras un dictamen favorable | 5 pruebas fallidas en 10 min o más, o un límite de tiempo superado | `core/office.py`, `CLEAR_FAILURES` y `REUSE_MIN` |
| Revisión antes de la comprobación | Última duración del comando de 10 min o más. Se recuerdan 20 comandos por proyecto | `core/office.py`, `REUSE_MIN` y `CHECK_TIMES` |
| Reutilización de una comprobación en QA | Duración mínima de 10 min y antigüedad máxima de 24 h | `core/office.py`, `REUSE_MIN` y `REUSE_AGE` |
| Avisos de tamaño del repositorio | Aumento de 128 MiB en un punto de control, almacén de 2 GiB y cada GiB adicional | `core/office.py`, `GROWTH_LIMIT`, `GROWTH_TOTAL` y `GROWTH_STEP` |
| Intentos de documentación | 8 | `core/office.py`, `DOC_ATTEMPTS` |
| Eventos del historial de un proyecto | Los últimos 1000 | `core/office.py`, `EVENTS` |
| Nombres de archivo rechazados al guardar un checkpoint | `.env` y `.env.*`, `id_rsa`, `id_ed25519`, `credentials.json`, `.npmrc`, `*.key` y `*.pem` | `core/office.py`, `RISK` |
| Exclusiones de un repositorio nuevo | `node_modules/`, `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `.env.*` (salvo `.env.example`), `*.pem`, `*.key`, `dist/`, `coverage/`, `test-results/` y `.custodia/` | `core/office.py`, `IGNORE` |

Los límites y las esperas de recuperación se explican en [Vigilancia y recuperación](../architecture/recovery.md#recuperación). Los puertos internos 18531, 18532 y 18533 de las sesiones están en [Red](agent-environment.md#red).
