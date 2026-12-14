# Orden `custodia`

`custodia` es el punto de entrada para WSL y Linux. Es un script de Python que usa `argparse`. Esta página es la referencia completa de la línea de comandos. Si un README resume una orden de forma distinta, prevalece este documento.

Ejecuta las órdenes desde la carpeta de Custodia con `./custodia`. Si instalaste el servicio, el enlace `~/.local/bin/custodia` permite usar `custodia` desde cualquier carpeta. La orden aplica `umask 077` a los archivos que crea.

## Sintaxis

```text
custodia [ORDEN] [CARPETA] [--port PUERTO] [opciones de add]
```

| Argumento | Valores | Descripción | Fuente |
| --- | --- | --- | --- |
| `ORDEN` | `start`, `serve`, `stop`, `status`, `doctor`, `test`, `live`, `live-queue`, `install`, `uninstall`, `adopt`, `add`, `display`, `restart`, `queue`, `pause`, `update` | Orden que se ejecuta. Es opcional y su valor predeterminado es `start` | `custodia`, `main` |
| `CARPETA` | Texto | Ruta del proyecto en `add` y `adopt`. Identificador del proyecto en `queue` y `pause`. Se ignora en las demás órdenes, salvo `update`, que la rechaza | `custodia`, `main` |

`custodia --help` y `custodia -h` muestran la ayuda generada por `argparse`. El script no define subórdenes: cada orden usa las mismas opciones y la ayuda es única.

## Órdenes

Las órdenes que contactan con el panel usan `--port`. Todas las que muestran un error terminan con un código distinto de cero.

| Orden | Qué hace | Fuente |
| --- | --- | --- |
| `start` | Orden predeterminada. Si el panel responde, lo indica. Si no, arranca la unidad `custodia-local.service` si está instalada o crea una unidad temporal con `systemd-run`. Espera hasta 6 s a que el panel responda. Sin `systemd-run` indica que uses `./custodia serve` | `custodia`, `main` |
| `serve` | Ejecuta el panel y la cola en primer plano. Se detiene con `Ctrl+C` o `SIGTERM`. Exige que exista la raíz de proyectos y reserva en exclusiva los datos y la raíz, por lo que una segunda instancia falla | `custodia`, `main`; `core/httpd.py`, `serve` |
| `stop` | Detiene la unidad con `systemctl --user stop` | `custodia`, `main` |
| `restart` | Detiene la unidad y ejecuta `start` | `custodia`, `main` |
| `status` | Indica si el panel responde. Sin respuesta, escribe «Sin respuesta» y termina con el código 1. No arranca nada | `custodia`, `main` |
| `doctor` | Muestra la raíz de proyectos, qué ejecutables se encuentran en el `PATH` (`opencode`, `bwrap`, `git`, `python3`, `node`, `claude`, `codex`), el modelo configurado y la comprobación del motor | `custodia`, `main`; `core/common.py`, `dependencies`, `health` |
| `test` | Ejecuta `python -m unittest discover -s tests -v` en la carpeta de Custodia. Consulta [Pruebas](../development/testing.md) | `custodia`, `main` |
| `live` | Ejecuta `tests/live.py`, la prueba con inferencia real. Consulta [Pruebas con inferencia real](../development/testing.md#pruebas-con-inferencia-real) | `custodia`, `main` |
| `live-queue` | Ejecuta `tests/live_queue.py`, la prueba con inferencia real de la cola | `custodia`, `main` |
| `install` | Escribe la unidad de usuario `~/.config/systemd/user/custodia-local.service`, la activa y crea el enlace `~/.local/bin/custodia` salvo que ya exista allí un archivo que no sea un enlace. Antes detiene la unidad anterior. Consulta [Gestión del servicio](../operations/service-management.md) | `custodia`, `install` |
| `uninstall` | Desactiva y detiene la unidad, borra su archivo y el enlace si apunta a esta instalación. Conserva los proyectos y su registro | `custodia`, `uninstall` |
| `display` | Descarga con `apt-get download` los paquetes de Xvfb y los extrae con `dpkg-deb` en `.local/x11`, sin instalar nada en el sistema. Si ya está preparada, lo indica | `custodia`, `prepare_display` |
| `add` | Añade un proyecto en pausa mediante la acción `create` del [panel](api.md#acciones). Consulta [Opciones de `add`](#opciones-de-add) | `custodia`, `adopt` |
| `adopt` | Alias de `add` | `custodia`, `main` |
| `queue ID` | Pone el proyecto en cola con la acción `resume` | `custodia`, `main` |
| `pause ID` | Pausa el proyecto con la acción `pause` | `custodia`, `main` |
| `update` | Actualiza la instalación desde `main` en GitHub. Con `--check` solo consulta. Consulta [Actualizar Custodia](../operations/service-management.md#actualizar-custodia) | `custodia`, `main`; `core/update.py`, `update` |

`start`, `restart`, `install` y `serve` pueden recibir el puerto con `--port`. `install` y el arranque temporal guardan el puerto, `CUSTODIA_ROOT` y el `PATH` en la unidad. El servicio ejecuta `custodia serve --port PUERTO`. `install` y `start`, cuando arranca el panel (también a través de `restart`), pasan `CONTEXT7_API_KEY` de la terminal al gestor de systemd del usuario, solo en memoria, si la variable existe y `systemctl` está disponible.

## Opciones generales

| Opción | Valor | Descripción | Fuente |
| --- | --- | --- | --- |
| `-h`, `--help` | Ninguno | Muestra la ayuda y termina | `custodia`, `main` |
| `--port` | Entero. Predeterminado `4317` | Puerto del panel en `127.0.0.1`. Debe estar entre 1024 y 65535. Fuera de ese intervalo la orden termina con «Puerto entre 1024 y 65535.» | `custodia`, `main` |

## Opciones de `add`

Estas opciones tienen efecto solo en `add` y `adopt`, salvo `--check`, que `update` también usa. La ayuda las muestra con el prefijo `add:`. Las demás órdenes las ignoran. `custodia update` rechaza cualquiera de ellas, junto con `CARPETA`, con el mensaje «Uso: custodia update [--check] [--port PUERTO]».

| Opción | Valor | Descripción | Fuente |
| --- | --- | --- | --- |
| `CARPETA` | Ruta | Obligatoria. Una ruta absoluta o `~/…` se usa tal cual. Una ruta relativa se resuelve dentro de la raíz de proyectos. Si la carpeta no existe, se crea un proyecto nuevo | `custodia`, `adopt` |
| `--name` | Texto | Nombre en el panel. Predeterminado: el nombre de la carpeta | `custodia`, `adopt` |
| `--mode` | `spec`, `watch` o `plan` | Forma de trabajo. Sin esta opción, `spec` si indicas `--agent` o la carpeta contiene `spec/custodia.json`, `plan` si indicas `--plan` y `watch` en los demás casos | `custodia`, `adopt` |
| `--agent` | `claude`, `codex` u `opencode` | Agente que documenta en el modo `spec`. Al indicarlo, la documentación se pone en cola al crear el proyecto. La implementación sigue en pausa | `custodia`, `adopt` |
| `--prompt` | Texto | Descripción del proyecto para el agente de documentación. Predeterminado: el valor de `--goal` | `custodia`, `adopt` |
| `--goal` | Texto | Objetivo del proyecto. En `watch` actúa como instrucciones | `custodia`, `adopt` |
| `--check` | Orden de validación | Comando de validación del proyecto. Sin valor termina con «--check requiere un comando de validación para add o adopt.» | `custodia`, `main` |
| `--plan` | Ruta de un JSON | Archivo con una lista de tareas o con un objeto con `goal`, `check` y `tasks`. Los valores de `--goal` y `--check` prevalecen sobre los del archivo. Consulta [plan-ejemplo.json](../plan-ejemplo.json) | `custodia`, `adopt` |
| `--progress` | Ruta | En `watch`, archivo Markdown con casillas de progreso, relativo al proyecto | `custodia`, `adopt` |
| `--display` | Ninguno | Activa la pantalla virtual y la GPU para navegadores | `custodia`, `adopt` |
| `--init` | Ninguno | Inicializa Git si la carpeta existente no lo tiene | `custodia`, `adopt` |
| `--baseline` | Ninguno | Guarda los cambios pendientes en un commit de partida | `custodia`, `adopt` |

El panel debe estar en marcha para `add`, `queue` y `pause`: estas órdenes envían la acción al [panel](api.md#autenticación-y-validaciones) y, si no responde, terminan con «El panel no responde. Arráncalo con ./custodia». El proyecto añadido queda en pausa. Las validaciones y las respuestas son las de la acción [`create`](api.md#create).

## `update`

| Forma | Efecto |
| --- | --- |
| `custodia update` | Descarga `main`, aplica un avance directo y reinicia el servicio si el panel pertenece a esta instalación |
| `custodia update --check` | Descarga `main` y compara las versiones sin aplicar nada |
| `custodia update --port PUERTO` | Indica el puerto del panel que debe comprobar y reiniciar |

Solo acepta `--check` y `--port`. Exige un clon Git de Custodia en la rama `main` y el remoto `origin` apuntando al repositorio oficial. Se niega a actuar si hay cambios locales, una operación de Git en curso o si la actualización toca `.local` o `.private`. Fuente: `core/update.py`, `update` y `_apply`.

## Códigos de salida

| Código | Cuándo | Fuente |
| --- | --- | --- |
| 0 | La orden terminó bien | `custodia`, `main` |
| 1 | `status` sin respuesta del panel | `custodia`, `main` |
| 2 | Error de uso: puerto, orden sin `CARPETA` o combinación de opciones no válida (`argparse`) | `custodia`, `main` |
| Texto | Cualquier `Fault`, `OSError` o `ValueError` termina con su mensaje en stderr y código 1 | `custodia`, final del archivo |
| Del subproceso | `stop`, `test`, `live` y `live-queue` devuelven el código de la orden que ejecutan | `custodia`, `main` |
