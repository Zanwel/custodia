# API local del panel

El panel de Custodia es un servidor HTTP que escucha **solo en loopback** (`127.0.0.1`), por defecto en el puerto 4317. No hay forma de configurarlo para que escuche en otra interfaz. Atiende la interfaz de `web/` y una API JSON cerrada: no ejecuta shell ni acepta rutas arbitrarias del equipo. La orden [`custodia`](cli.md) usa esta misma API para `add`, `queue` y `pause`.

Fuente de todo el documento: `core/httpd.py`, salvo que se indique otro archivo.

## Rutas

| Método | Ruta | Token | Respuesta | Fuente |
| --- | --- | --- | --- | --- |
| GET | `/`, `/index.html` | No | La página del panel (`web/index.html`) | `Handler.do_GET` |
| GET | `/app.js`, `/style.css`, `/logo.svg`, `/costa.svg` | No | El archivo de `web/` con su tipo de contenido | `Handler.do_GET` |
| GET | `/api/state` | No | Estado completo, con el token de la sesión. Consulta [Estado](#get-apistate) | `Handler.do_GET`; `core/office.py`, `Office.snapshot` |
| GET | `/api/session?id=ID` | No | Objeto con `lines`, `session`, `context`, `updated`, `reasoning` y `reasoning_stats` de la última sesión del proyecto `ID`. Un `ID` desconocido responde 400 con «Proyecto desconocido» | `Handler.do_GET`; `core/office.py`, `Office.feed`; `core/stream.py` |
| GET | `/api/telemetry` | No | Medidores del motor y sesiones activas. Consulta [Velocidad del momento](../architecture/telemetry.md#velocidad-del-momento) | `Handler.do_GET`; `core/office.py`, `Office.telemetry`; `core/telemetry.py`, `Meter.snapshot` |
| GET | `/api/ping` | No | `{"app": "custodia", "version", "pid", "update_lock": true}`. Lo usan `custodia start`, `status` y `update` para comprobar el panel | `Handler.do_GET` |
| POST | `/api/action` | Sí | Ejecuta una [acción](#acciones) | `Handler.do_POST`; `core/office.py`, `Office.change` |

Cualquier otra ruta de GET responde 404 con `{}`. Cualquier POST a otra ruta responde 403. No hay manejadores para otros métodos HTTP.

## Autenticación y validaciones

Cada petición pasa por `Handler.valid`. Si falla, responde 403 con `{}` y no ejecuta nada.

| Comprobación | Regla | Se aplica a |
| --- | --- | --- |
| Host | La cabecera `Host` debe ser exactamente `127.0.0.1:PUERTO` o `localhost:PUERTO`, con el puerto real del servidor | Todas las rutas |
| Sitio de origen | `Sec-Fetch-Site`, si existe, debe ser `none` o `same-origin` | Todas las rutas |
| Origen | `Origin`, si existe, debe ser `http://` más el valor de `Host` | Todas las rutas |
| Token | `X-Custodia` debe coincidir con el token del servidor. Se compara en tiempo constante | POST |
| Tipo de contenido | `Content-Type` debe ser `application/json` | POST |
| Tamaño | `Content-Length` entre 1 y 1.800.000 bytes. Si no, responde 413 con `{}` | POST |

El token se genera al arrancar el servidor (`secrets.token_urlsafe(32)`) y cambia con cada reinicio. Solo se entrega en la respuesta de `/api/state`. El HTML y los demás archivos estáticos no lo contienen. La interfaz lo envía en la cabecera `X-Custodia` de cada acción. Las conexiones tienen un tiempo de espera de 30 s.

Todas las respuestas incluyen estas cabeceras: `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cross-Origin-Resource-Policy: same-origin` y una `Content-Security-Policy` que solo permite recursos del propio origen (los estilos en línea están permitidos) y prohíbe marcos, `base` y objetos. Para el modelo de seguridad completo consulta el [entorno de los agentes](agent-environment.md).

## GET `/api/state`

Devuelve un objeto con el resultado de `Office.snapshot` más estos campos de `Handler.do_GET`:

| Campo | Contenido |
| --- | --- |
| `token` | Token de la sesión para las acciones |
| `version` | Versión de Custodia (`VERSION` en `core/common.py`) |
| `validation` | `{at, sessions, model}` del informe `live.json`, o `null` si no existe |
| `queueTest` | Número de sesiones de `live-queue.json`, o `null` |
| `panelTest` | Número de sesiones de `live-panel.json`, o `null` |

Campos de `Office.snapshot` (`core/office.py`):

| Campo | Contenido |
| --- | --- |
| `projects` | Proyectos gestionados, con `progress`, `retry`, `live` si tienen una sesión activa, y los supervisores externos detectados |
| `busy` | Identificadores de los proyectos con sesión activa |
| `waiting` | Motivo de la espera de la cola, si lo hay |
| `engine` | Estado de la comprobación del motor (`ok`, `detail`, y `ms` y `checked` cuando existen) |
| `config` | Configuración efectiva. Consulta [Configuración](configuration.md#motor-local-motorjson) |
| `reasoning_rejected` | Si el motor rechazó el parámetro de razonamiento |
| `reasoning_levels` | Niveles de razonamiento conocidos (`off`, `none`, `minimal`, `low`, `medium`, `high`, `xhigh`) |
| `root`, `home` | Raíz de proyectos y carpeta personal |
| `deps` | Ejecutables encontrados (`opencode`, `bwrap`, `git`, `python3`, `node`, `claude`, `codex`) |
| `agents` | Disponibilidad de `claude` y `codex` |
| `sources` | Repositorios de la raíz que se pueden copiar o adoptar |
| `context7` | `true` si hay credenciales de Context7. No incluye su valor |
| `display` | `true` si la pantalla virtual está preparada |
| `models` | Modelos locales detectados |
| `at` | Marca de tiempo en milisegundos |

Los campos de cada proyecto se guardan en `projects.json`. Consulta [Datos](../architecture/state-and-persistence.md).

En proyectos con sesiones medidas, `stats.productivity` incluye el inicio del periodo (`since_ms`), el recuento y peso de las aprobaciones y los totales por fase (`DEV`, `FIX`, `QA`). Los campos `known_in` y `known_out` cuentan las peticiones con uso conocido, sobre el total `requests` de la fase. `split_turns` cuenta los turnos con desglose completo de tiempo de agente.

`stats.productivity.ratios` ofrece peso aprobado por hora activa, minutos y tokens por aprobación, porcentaje aprobado en la primera QA, media de vueltas a corrección y porcentaje de salida QA descartada por cambios en la copia. Una base vacía o con cobertura insuficiente devuelve `null`. El [contrato de lectura](../../specs/007-productividad/contracts/state.md) define los cocientes y su cobertura.

`stats.adaptive_effort` es opcional y agrupa por nivel solicitado (`low`, `high`, `xhigh`, `auto`) los intentos locales cerrados con política adaptativa. Cada nivel usado guarda `turns`, `active_ms`, `generated`, `requests`, `measured`, `rejections` y `approved` (peso aprobado en una QA de ese nivel). Excluye el trabajo manual, la documentación y la nube. Un mapa inválido se omite de la respuesta. El [modelo de agregados](../../specs/017-adaptativo-tres-niveles/data-model.md) define las restricciones y la tasa por hora activa que calcula el panel.

`progress.milestones` lista los hitos con tareas: `id`, `title`, `done`, `total`, `weight_done`, `weight_total` y `percent`.

La decisión local incluye política, fase, nivel solicitado y motivo. Consulta los [valores de reason y su ubicación en cada respuesta](../../specs/017-adaptativo-tres-niveles/contracts/lectura.md). Las sesiones de nube pueden carecer de decisión.

## POST `/api/action`

El cuerpo es un objeto JSON con el campo `action` y los campos de esa acción. Una acción solo se ejecuta si el estado del proyecto lo permite. Si no, responde con el error «Acción no disponible para el estado actual.».

Respuesta correcta: `200` con `{"result": VALOR}`. Respuesta con error: `{"error": "mensaje"}`.

| Código | Causa |
| --- | --- |
| 200 | Acción aplicada |
| 400 | `Fault` con un mensaje para el usuario, o un valor no válido. Si el cuerpo no es un objeto responde «Datos no válidos.». Si faltan campos o tienen un tipo incorrecto responde «Comprueba los datos del formulario.» |
| 403 | Validación de host, origen, token o tipo de contenido fallida, o ruta distinta de `/api/action` |
| 413 | Tamaño de cuerpo fuera del intervalo permitido |
| 409 | Error local del sistema de archivos o de un subproceso, con los primeros 160 caracteres del detalle |
| 500 | Error inesperado. El detalle queda en el registro local |

Las acciones de `Office.change` se dividen en acciones globales y acciones de proyecto. Las de proyecto exigen un campo `id`. Con un `id` desconocido responden «Este proyecto no admite cambios desde este panel.».

## Acciones

### Globales

| Acción | Campos | Resultado | Fuente |
| --- | --- | --- | --- |
| `create` | Consulta [`create`](#create) | Identificador del proyecto | `Office.create` |
| `configure` | Consulta [`configure`](#configure) | `true` | `Office.change`; `core/common.py`, `validate` |
| `discover` | Ninguno | Número de modelos detectados | `Office.change`; `core/providers.py`, `discover` |
| `refresh` | Ninguno | `true`. Vuelve a comprobar el motor, los agentes de nube y los ejecutables | `Office.change` |
| `inspect` | `path`, o `id` de un proyecto gestionado | Vista previa de una carpeta. Consulta [`inspect`](#inspect) | `Office.inspect` |
| `launch` | `id` (`ext-CARPETA`) | El `id`. Lanza un supervisor externo heredado. Falla si hay una sesión de Custodia en curso | `Office.external`; `core/legacy.py`, `launch` |
| `halt` | `id` (`ext-CARPETA`) | `"stopped"` o `"stopping"`. Detiene un supervisor externo | `Office.external`; `core/legacy.py`, `halt` |

Consulta [Supervisores externos](../guides/managed-projects.md#supervisores-externos) para `launch` y `halt`.

### De proyecto

Todas devuelven el `id` del proyecto. Mientras el proyecto tiene una sesión activa, `forget`, `reload`, `document`, `edit`, `display`, `extend` y `discard` responden «Espera al cierre de la sesión de este proyecto.». En la fase de documentación, `append`, `edit`, `unblock` y `reload` responden «El plan no se puede cambiar durante la fase de documentación.».

| Acción | Campos | Condición | Efecto | Fuente |
| --- | --- | --- | --- | --- |
| `resume` | `id` | Estado En pausa, Bloqueado o Completado, y fase de implementación | Pone el proyecto en cola y reinicia los contadores de las tareas bloqueadas. Si hay algún bloqueo y el HEAD cambió fuera de Custodia, [adopta el actual](../architecture/recovery.md#recuperación). Sin tareas pendientes responde «No quedan tareas…». La CLI la usa en `custodia queue` | `Office.project_action` |
| `pause` | `id` | Estado En cola o En ejecución | Pausa el proyecto. Con una sesión activa solicita su cierre. La CLI la usa en `custodia pause` | `Office.project_action` |
| `abort` | `id` | Estado En ejecución | Igual que `pause` | `Office.project_action` |
| `document` | `id`, `agent` (opcional), `extra` (opcional, hasta 6000 caracteres) | Proyecto SDD en la fase de documentación | Pone la documentación en cola. `agent` es `claude`, `codex` u `opencode` y debe estar disponible | `Office.project_action`, `queue_docs` |
| `stopdocs` | `id` | Documentación en cola, en ejecución, no válida o con límite | Detiene la documentación. Si está en ejecución solicita su cierre | `Office.project_action` |
| `extend` | `id` y los campos de [`extend`](#extend) | Estado En pausa, Bloqueado o Completado, en la fase de implementación, sin sesión ni consulta de escalado pendiente | Pasa a la fase de documentación para ampliar el proyecto | `Office.extend` |
| `discard` | `id` | Ampliación de un proyecto gestionado, sin sesión en ejecución y sin commits ajenos a la documentación | Recupera el plan anterior. El borrador queda en `git stash` o en el historial | `Office.discard` |
| `reload` | `id` | Proyecto SDD en la fase de implementación y sin sesión | Vuelve a leer `spec/custodia.json` | `Office.project_action`, `import_spec` |
| `display` | `id` | Proyecto que no está en ejecución | Alterna la pantalla virtual | `Office.project_action` |
| `now` | `id` | Cualquier estado | Adelanta las esperas de reintento | `Office.project_action` |
| `first`, `up`, `down`, `last` | `id` | Proyecto en espera (en cola o con documentación en cola o no válida) y sin sesión | Reordena la cola de espera. Si no está en espera responde «El proyecto ya no está en espera.» | `Office.project_action` |
| `unblock` | `id`, `task` | La tarea indicada debe estar bloqueada | Devuelve la tarea a pendiente y reinicia sus contadores. Si todo el proyecto estaba bloqueado, queda en pausa | `Office.project_action` |
| `append` | `id`, `tasks` | Proyecto de plan manual | Añade tareas al plan. Consulta [Campos de tarea](#campos-de-tarea) | `Office.project_action`, `make_tasks` |
| `edit` | `id`, `task`, `revision`, `check`, `accept` | Plan manual en pausa o bloqueado. `task` debe ser la primera tarea pendiente o bloqueada y `revision` la actual | Reemplaza la prueba (`check`, hasta 1000 caracteres) y el criterio (`accept`, hasta 2800) y sube la revisión | `Office.project_action` |
| `forget` | `id` | Estado En pausa, Completado o Bloqueado, sin documentación en ejecución | Retira el proyecto del panel. No borra la carpeta | `Office.project_action` |

### `extend`

Documenta una ampliación de un proyecto gestionado. Conserva su plan, su modo y su estado hasta importar la documentación. Fuente: `Office.extend`.

| Campo | Regla |
| --- | --- |
| `agent` | `claude`, `codex` u `opencode`, disponible en el equipo |
| `prompt` | Lo que se quiere añadir, de 1 a 20000 caracteres |
| `stack`, `must`, `avoid`, `style` | Opcionales, hasta 4000 caracteres cada uno |
| `start` | Pone la documentación en cola. Predeterminado `true` |
| `baseline` | Guarda antes los cambios pendientes en un commit de partida |

En un proyecto SDD, la especificación del repositorio debe ser válida y coincidir con la de las tareas completadas. Si no, pide releerla.

### `create`

Añade un proyecto en pausa. Si el nombre ya existe (sin distinguir mayúsculas) responde «El nombre ya existe.».

| Campo | Tipo y regla | Fuente |
| --- | --- | --- |
| `name` | Texto de 1 a 70 caracteres | `Office.create` |
| `mode` | `spec`, `watch` o `plan`. Predeterminado `plan` | `Office.create` |
| `location` | `existing` para una carpeta existente. Cualquier otro valor crea una carpeta nueva | `Office.create` |
| `path` | Con `existing`, ruta absoluta de una carpeta existente. Debe estar dentro de la carpeta personal o de `/mnt`, `/media`, `/srv` o `/data`, o dentro de la raíz de proyectos. No puede contener enlaces simbólicos ni carpetas ocultas, ni estar dentro de Custodia ni solaparse con otro proyecto | `Office.create`; `core/office.py`, `safe_folder` |
| `folder` | Con carpeta nueva, nombre de hasta 72 caracteres con la forma `[a-zA-Z0-9][a-zA-Z0-9_.-]*`. Si falta se usa `path` | `Office.create` |
| `parent` | Con carpeta nueva, carpeta superior existente. Predeterminado: la raíz de proyectos | `Office.create` |
| `from` | Vacío, el nombre de un repositorio de `sources` para copiarlo, o `adopt:NOMBRE` para adoptarlo en su sitio | `Office.create`, `allowed_sources` |
| `goal` | Objetivo. En `plan` es obligatorio (hasta 4000 caracteres). En `watch`, las instrucciones (1 a 4000) pueden venir en `goal` o `prompt` | `Office.create` |
| `prompt` | Descripción para el agente de documentación, hasta 20000 caracteres. En `spec` puede venir en `goal` | `Office.create` |
| `check` | Comando de validación, hasta 1000 caracteres. Obligatorio en `plan` | `Office.create` |
| `tasks` | Lista de tareas. Obligatoria en `plan`. Consulta [Campos de tarea](#campos-de-tarea) | `Office.create`, `make_tasks` |
| `agent` | Solo `spec`: `claude`, `codex`, `opencode` o vacío para importar una especificación existente | `Office.create` |
| `start` | Solo `spec` con agente: si es verdadero, pone la documentación en cola al crear | `Office.create` |
| `stack`, `must`, `avoid`, `style` | Solo `spec` con agente: indicaciones opcionales de hasta 4000 caracteres cada una | `Office.create`, `authoring_details` |
| `progress` | Solo `watch`: ruta relativa y sin enlaces dentro del proyecto, hasta 300 caracteres | `Office.create` |
| `display` | Activa la pantalla virtual. Acepta `true`, `false`, `1`, `0`, `on`, `off` | `Office.blank`; `core/common.py`, `flag` |
| `init` | Inicializa Git si la carpeta existente no lo tiene. Mismos valores que `display` | `Office.prepare` |
| `baseline` | Guarda los cambios pendientes en un commit de partida. Mismos valores que `display` | `Office.prepare` |

Con agente, una carpeta existente que contiene código se documenta como ampliación, y las demás, como proyecto nuevo. Sin agente, `spec` exige que la carpeta contenga una especificación válida. Consulta el [contrato `custodia-sdd/1`](managed-sdd-contract.md) y la [guía SDD](../guides/spec-driven-development.md).

### Campos de tarea

`tasks` en `create` (modo `plan`) y en `append` es una lista de entre 1 y 400 objetos con estos campos. Fuente: `core/office.py`, `make_tasks`.

| Campo | Regla |
| --- | --- |
| `id` | Opcional. Con la forma `[A-Z][A-Z0-9]{0,7}` y, opcionalmente, un punto y de uno a tres dígitos. Sin él, `T001`, `T002`… No puede repetirse |
| `title` | Obligatorio, de 1 a 280 caracteres |
| `accept` | Criterio de aceptación, obligatorio, de 1 a 2800 caracteres |
| `check` | Opcional, hasta 1000 caracteres. Sustituye al comando del proyecto para esa tarea |
| `weight` | Entero de 1 a 8. Otro valor se sustituye por 1 |
| `deps`, `refs`, `files` | Listas de textos. Se conservan hasta 400, 60 y 30 elementos, respectivamente |
| `visual`, `audit` | Verdadero solo si el valor es exactamente `true` |
| `done` | Verdadero solo con `true`. Marca la tarea como completada antes de la adopción. Consulta [Importar una especificación existente](../guides/spec-driven-development.md#importar-una-especificación-existente) |

### `configure`

Guarda la configuración del motor y de la cola en `motor.json`. Los campos que no envíes conservan su valor actual. Si otra pestaña cambió la configuración mientras tanto, responde «La configuración cambió. Actualiza la página y vuelve a intentarlo.». Fuente: `Office.change` y `core/common.py`, `validate`.

| Campo | Regla |
| --- | --- |
| `model` | `proveedor/modelo`, con la forma `[a-zA-Z0-9._-]+(/[a-zA-Z0-9._:@-]+)+`. El proveedor termina en la primera barra |
| `endpoint` | URL de un servidor local (`127.0.0.1`, `localhost` o `[::1]`, con puerto, opcionalmente con `/v1`). Se normaliza a `http://127.0.0.1:PUERTO/v1` |
| `window` | Ventana de contexto, de 8192 a 2.000.000 de tokens |
| `output` | Salida máxima, de 1 a la ventana menos 1. Sin valor, el menor entre 32768 y un cuarto de la ventana |
| `reasoning_policy` | `configured` o `adaptive` |
| `reasoning_effort` | `auto` o uno de `off`, `none`, `minimal`, `low`, `medium`, `high`, `xhigh`. Si el perfil del modelo declara niveles y el elegido no figura en ellos, se rechaza. En la política adaptativa pasa a `auto` |
| `vision` | Booleano |
| `parallel` | Proyectos locales simultáneos, de 1 a 4 |
| `after_block` | `next` (seguir con el siguiente proyecto) o `stop` (pausar los demás, también los que están en ejecución) |
| `escalate` | Vacío, `claude` o `codex` |
| `auto` | Booleano. Con `true`, el modelo y la ventana se detectan del perfil y del servidor |

Los booleanos aceptan `true`, `false`, `1`, `0`, `on`, `off` y la cadena vacía como falso. Cualquier otro valor responde «Valor de opción no válido.».

### `inspect`

Solo lee. `path` debe cumplir las mismas reglas que en `create`. Con `id` examina la carpeta de un proyecto gestionado. El resultado es un objeto con `path` y `exists`. Si la carpeta no existe añade `parent`. Si existe añade `git`, con Git `head` (12 caracteres) y `dirty`, y sin Git `empty`, que indica si no contiene nada. Añade también `survey` (`files`, `code`, `tests` y `languages`, una lista de `[nombre, archivos]`), que cuenta los archivos versionados y los nuevos no ignorados, `docs`, con los de estos nombres que existan (`AGENTS.md`, `CLAUDE.md`, `README.md`, `docs`, `spec`), y `spec` (`valid`, `errors`, `tasks`) si hay un manifiesto. Fuente: `Office.inspect`.
