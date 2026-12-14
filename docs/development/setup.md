# Entorno de desarrollo

Esta guía prepara un clon de Custodia para modificarlo sin afectar al servicio que tengas activo. Las reglas del proceso están en [specs/](../../specs/README.md). La guía de pruebas está en [Pruebas](testing.md).

## Requisitos

| Herramienta | Para qué | Cómo comprobarla |
| --- | --- | --- |
| Linux o WSL2 | Custodia usa `fcntl`, Bubblewrap y systemd de usuario | `uname -a` |
| Python 3.11 o posterior | Supervisor y pruebas. Ruff apunta a `py311` en [pyproject.toml](../../pyproject.toml) | `python3 --version` |
| Git | Repositorios de las pruebas y actualización | `git --version` |
| Bubblewrap (`bwrap`) | Aísla los comandos de los proyectos gestionados y lo usan las pruebas de transporte | `bwrap --version` |
| OpenCode | Lo ejecutan las pruebas de transporte contra un modelo simulado | `opencode --version` |
| Node | Solo para `node --check web/app.js` y las pruebas de navegador | `node --version` |
| `uvx` | Opcional. Ejecuta Ruff sin instalarlo | `uvx --version` |

Custodia solo usa la biblioteca estándar de Python. No hay `requirements.txt` ni entorno virtual que crear. Las órdenes `claude` y `codex` solo se necesitan para los agentes de nube. `./custodia doctor` indica con una marca cuáles de `opencode`, `bwrap`, `git`, `python3`, `node`, `claude` y `codex` están en el `PATH`.

## Clonar y comprobar

```bash
git clone https://github.com/Zanwel/custodia.git
cd custodia
./custodia --help
./custodia doctor
```

`doctor` también intenta contactar con el motor local. Si no lo tienes, muestra `Sin conexión con el motor local`, y puedes desarrollar igualmente.

## Datos y raíz temporales

Dos variables separan tu desarrollo del servicio activo. Las lee [core/common.py](../../core/common.py) al importarse.

| Variable | Valor por defecto | Qué cambia |
| --- | --- | --- |
| `CUSTODIA_DATA` | `.local/` dentro del clon | Registro de proyectos, configuración, sesiones y bloqueos. Consulta [Datos](../architecture/state-and-persistence.md) |
| `CUSTODIA_ROOT` | Carpeta superior al clon | Raíz de los proyectos nuevos y de las rutas relativas. Debe existir |

Para arrancar el panel en primer plano con datos desechables, en otro puerto:

```bash
T=$(mktemp -d)
mkdir "$T/proyectos"
CUSTODIA_DATA="$T/data" CUSTODIA_ROOT="$T/proyectos" ./custodia serve --port 4400
```

En otra terminal, `./custodia status --port 4400` consulta ese panel. Sal con `Ctrl+C` y borra `$T` cuando termines.

- Elige un puerto distinto del 4317, que usa el servicio, y entre 1024 y 65535.
- Usa siempre `./custodia serve`. Las órdenes `./custodia`, `restart`, `stop`, `install`, `uninstall` y `update` actúan sobre la unidad `custodia-local.service` del usuario y pueden afectar al servicio activo. Consulta la [gestión del servicio](../operations/service-management.md).
- `serve` toma el bloqueo `server.lock` en `CUSTODIA_DATA`. Con un directorio distinto no compite con el servicio.
- La pantalla virtual de `./custodia display` se guarda siempre en `.local/x11` dentro del clon, aunque cambies `CUSTODIA_DATA`.

## Ejecutar las pruebas

```bash
./custodia test
```

La suite crea repositorios temporales y no necesita el motor de inferencia. Para repetir un archivo o una prueba, ejecuta `python3 -m unittest tests.test_docs` desde la raíz. [Pruebas](testing.md) explica la cobertura, las pruebas con inferencia real y sus límites. Si cambias `web/`, comprueba además los flujos afectados en navegador con un ancho móvil (principio [VIII.3](../../specs/constitution.md#viii-calidad-y-pruebas)). El [registro de validación](validation.md) muestra cómo se reprodujeron recorridos anteriores.

Para comprobar el estilo, si `uvx` puede descargar Ruff:

```bash
uvx ruff check core tests
```

Ruff descarga su paquete la primera vez. La configuración está en [pyproject.toml](../../pyproject.toml).

## Datos privados

`.local/`, `.private/`, `.custodia/` y los informes `docs/auditoria-*.md` están en `.gitignore` y contienen datos de tu instalación: proyectos, sesiones, registros y credenciales de agentes. Al desarrollar Custodia:

- No los leas, no los copies al repositorio ni los pegues en commits, issues o conversaciones.
- Usa `CUSTODIA_DATA` temporal en lugar de `.local/` para las pruebas manuales.
- No edites las aplicaciones gestionadas ni los supervisores anteriores. Este repositorio solo contiene el supervisor genérico.
- Antes de cada commit revisa `git status` y los archivos preparados, como exige la [constitución](../../specs/constitution.md#xi-git-y-publicación).
