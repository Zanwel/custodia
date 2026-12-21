# Investigación · SPEC-019

## Preguntas investigadas

1. ¿Puede Bubblewrap crear espacios de nombres en los ejecutores Ubuntu de GitHub?
2. ¿Cómo instalar una versión fijada de OpenCode sin ejecutar un script remoto sin verificar?
3. ¿Qué necesita el resto de la suite?

## Hallazgos

| Pregunta | Hallazgo | Fuente |
| --- | --- | --- |
| 1 | Ubuntu 24.04 restringe con AppArmor la creación de espacios de nombres sin privilegios, y `bwrap` falla con `setting up uid map: Permission denied`. Los proyectos que usan Bubblewrap en GitHub Actions ejecutan `sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` antes de las pruebas. La alternativa es cargar el perfil `bwrap-userns-restrict` de AppArmor | [Ubuntu 24.04 and Bubblewrap](https://etbe.coker.com.au/2024/04/24/ubuntu-24-04-bubblewrap/), [cambio de CI de BuildStream](https://apache.googlesource.com/buildstream-plugins/+/7a66f81e9bcfabb8c170e10c4a8f595bba501b1f%5E%21), [restricción de AppArmor](https://discourse.ubuntu.com/t/understanding-apparmor-user-namespace-restriction/58007) |
| 2 | El instalador de `opencode.ai/install` admite `--version`, pero ejecutarlo con `curl | bash` no fija el contenido del script. Las versiones se publican como archivos de cada lanzamiento en GitHub, que se pueden descargar por URL fija y comprobar con una suma SHA-256 | [Repositorio de OpenCode](https://github.com/anomalyco/opencode), [instalador](https://opencode.ai/install) |
| 3 | La suite necesita Python 3.11 o posterior, Git, Bubblewrap y OpenCode. `test_display` se omite sin Xvfb preparado. `node --check` necesita Node. El recorrido de navegador necesita Playwright para Node y Chromium | [Entorno de desarrollo](../../docs/development/setup.md), [Pruebas](../../docs/development/testing.md) |

## Decisiones

- Desactivar la restricción con `sysctl` en el ejecutor, que es efímero. El perfil de AppArmor es más fino, pero depende de un paquete adicional y de su versión. Si el ajuste falla, el trabajo falla con la orden y el error.
- Descargar OpenCode desde el lanzamiento fijado de GitHub y comprobar su suma SHA-256 escrita en el flujo. No se ejecuta el instalador remoto.
- Instalar Playwright y Chromium solo en el trabajo del navegador, con versión fijada y sin añadirlos al repositorio.

## Riesgos

- Los ejecutores pueden cambiar su imagen. El flujo fija `ubuntu-24.04` y registra las versiones de las herramientas en cada ejecución.
- El nombre del archivo de lanzamiento de OpenCode puede cambiar entre versiones. La versión y la suma se actualizan juntas en un solo lugar del flujo.
