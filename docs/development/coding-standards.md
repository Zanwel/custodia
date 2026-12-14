# Convenciones de código

Este documento recoge cómo está escrito Custodia hoy, para que un cambio nuevo encaje en el código existente. No define reglas: las obligatorias están en la [constitución](../../specs/constitution.md) y en el [flujo de trabajo](../../specs/workflow.md). Para preparar el entorno, consulta [Entorno de desarrollo](setup.md).

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `custodia` | Punto de entrada con la línea de órdenes. Sin extensión, con `argparse` |
| `core/` | Supervisor en Python. [common.py](../../core/common.py) contiene `BASE`, `ROOT`, `DATA`, `VERSION`, `Fault` y la lectura y escritura de datos. Cada módulo tiene una responsabilidad, descrita en [Arquitectura](../architecture/overview.md) |
| `web/` | Panel servido tal cual: `index.html`, `app.js`, `style.css` y SVG. Sin paquetes ni paso de compilación |
| `tests/` | Pruebas con `unittest`. Los scripts `live*.py` son las pruebas con inferencia real |

El supervisor usa solo la biblioteca estándar de Python 3.11 o posterior. No añadas dependencias externas. La constitución explica el criterio de [simplicidad](../../specs/constitution.md#ii-simplicidad-arquitectónica).

## Estilo de Python

Ruff aplica la configuración de [pyproject.toml](../../pyproject.toml).

| Ajuste | Valor |
| --- | --- |
| Longitud de línea | 108 |
| Versión de destino | `py311` |
| Reglas activas | `E4`, `E7`, `E9`, `F` e `I` (orden de las importaciones) |
| Reglas ignoradas | `E701` y `E702`, que permiten una instrucción tras los dos puntos o el punto y coma |
| Excepción por archivo | `E402` en `tests/live*.py` |

Para comprobarlo, ejecuta `uvx ruff check core tests`. Ruff no formatea el código: no reformates archivos enteros en un cambio funcional.

Lo que se observa en `core/`:

- Los nombres de módulos, funciones, variables y clases están en inglés. Las funciones y las variables usan `snake_case` y las clases `PascalCase`. Las constantes están en mayúsculas (`VERSION`, `MAIN`).
- Los módulos y las funciones que lo necesitan llevan una docstring corta en español, como las de [update.py](../../core/update.py) y [sandbox.py](../../core/sandbox.py). Los comentarios explican el motivo, no repiten el código.
- No hay anotaciones de tipos.
- Las rutas son `pathlib.Path`. Los archivos de estado se escriben con `save` y se leen con `read` de [common.py](../../core/common.py), que reemplazan el archivo de forma atómica.
- Los bloqueos entre procesos usan `lock` de `common.py`. No inventes otro mecanismo.
- Las órdenes de Git pasan por `git()` de `common.py`, que no hereda credenciales ni reglas globales del anfitrión.

## Idioma

El español es el idioma de la documentación, los mensajes al usuario, las docstrings y los comentarios. Los identificadores, las órdenes y los nombres de archivo no se traducen. El panel traduce al inglés con el diccionario `EN` de [web/app.js](../../web/app.js) y la función `t()`, cuyas claves son los textos en español. Si añades un texto visible, añade su traducción.

## Errores

- `Fault` ([common.py](../../core/common.py)) representa una incidencia recuperable que se puede mostrar en el panel. Su mensaje está en español y dice qué ocurrió y qué hacer, como en [update.py](../../core/update.py). `Occupied` es un `Fault` para un bloqueo ocupado.
- El punto de entrada convierte `Fault`, `OSError` y `ValueError` en un mensaje de salida. No muestres trazas al usuario.
- Un mensaje no debe incluir credenciales, URL privadas ni extractos de registros. `update.py` sustituye los errores del transporte de Git por mensajes fijos por este motivo.
- No ocultes errores: un `except Exception` en una frontera de proceso registra la traza con `traceback.print_exc()` y reporta el fallo a quien invoca, como `Handler.do_GET` y `do_POST` en [httpd.py](../../core/httpd.py) u `Office.loop` y `cycle` en [office.py](../../core/office.py). No silencies fallos para que una prueba pase. Lo exige el principio [VIII.4](../../specs/constitution.md#viii-calidad-y-pruebas).

## Seguridad

Las garantías están en los principios [III](../../specs/constitution.md#iii-seguridad-y-privacidad) y [IV](../../specs/constitution.md#iv-aislamiento-de-proyectos) de la constitución. En el código se concretan así:

| Garantía | Dónde mirar |
| --- | --- |
| El panel solo escucha en `127.0.0.1` y valida `Host`, `Origin` y `Sec-Fetch-Site`. Las acciones que escriben exigen la cabecera `X-Custodia` y `application/json` | `valid()` y `LocalServer` en [httpd.py](../../core/httpd.py) |
| Las respuestas llevan una política de contenido restrictiva y `no-store` | `send()` en [httpd.py](../../core/httpd.py) |
| Todo texto dinámico del panel, incluidas las respuestas del modelo, se escapa con `esc()` antes de insertarse en el HTML | [web/app.js](../../web/app.js) |
| Los comandos de proyectos gestionados se ejecutan en Bubblewrap, con red privada, entorno limpio y `/usr` en solo lectura y solo las carpetas de trabajo enlazadas | [sandbox.py](../../core/sandbox.py) |
| Los directorios de datos se crean con modo `0700` y los archivos de bloqueo con `0600`. El punto de entrada fija `umask` a `0077` | [common.py](../../core/common.py) y `custodia` |

No pongas secretos en el HTML ni en las respuestas de la API. Antes de añadir una acción nueva al panel, valida su origen, su objeto y su destino, como las existentes.

## Pruebas

- Cada cambio incluye pruebas proporcionales y cada defecto corregido tiene una prueba de regresión cuando es viable ([VIII.1](../../specs/constitution.md#viii-calidad-y-pruebas)).
- Los archivos son `tests/test_*.py` con `unittest`. Las pruebas usan directorios temporales (`tempfile`), repositorios Git creados al vuelo y `unittest.mock.patch` para redirigir `DATA`, como en [test_core.py](../../tests/test_core.py) y [test_update.py](../../tests/test_update.py).
- No toques `.local/` ni servicios reales. Las pruebas no deben consumir cuotas externas.
- La documentación y los artefactos SDD los comprueba [test_docs.py](../../tests/test_docs.py), que interpreta los formatos del flujo de trabajo.
- `./custodia test` debe pasar antes de cerrar un cambio. Consulta [Pruebas](testing.md).

## Commits

El formato de los mensajes, los checkpoints y la coautoría están en [Commits e integración](../../specs/workflow.md#commits-e-integración). Este documento no los repite.
