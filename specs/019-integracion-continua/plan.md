# Plan · SPEC-019

## Resumen técnico

Un flujo de GitHub Actions, `.github/workflows/suite.yml`, con un trabajo de suite en matriz de Python 3.11 y 3.14, y un trabajo de navegador. Prepara Bubblewrap y una versión fijada de OpenCode, ejecuta `./custodia test` con datos temporales y comprueba el panel. Las decisiones técnicas están en la [investigación](research.md).

## Contexto arquitectónico

`./custodia test` ejecuta `unittest discover` sobre `tests/`. Las pruebas de transporte lanzan OpenCode en Bubblewrap contra un modelo simulado en loopback. `tests/panel_reasoning.py` arranca un servidor temporal y ejecuta `tests/panel_reasoning.cjs` con Playwright para Node.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Tres tareas con QA propia |
| II. Simplicidad arquitectónica | Un archivo de flujo, sin dependencias en el producto |
| III. Seguridad y privacidad | Permisos de solo lectura, acciones fijadas por SHA, sin secretos ni datos de `.local/` |
| IV. Aislamiento de proyectos | Bubblewrap se ejecuta igual que en local. El ajuste de `sysctl` solo afecta al ejecutor efímero |
| V. Resiliencia e integridad | Una herramienta ausente hace fallar el trabajo en lugar de omitir pruebas |
| VI. Verificación independiente | El flujo no sustituye la QA independiente del flujo SDD |
| VII. Compatibilidad | Sin cambios en la CLI, la API ni el estado |
| VIII. Calidad y pruebas | Suite completa en un entorno limpio |
| IX. Trazabilidad | El registro del flujo muestra las versiones usadas |
| X. Autonomía controlada | Exigir el flujo para integrar queda en manos del responsable |
| XI. Git y publicación | Cada push para probarlo necesita autorización expresa |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `.github/workflows/suite.yml` | Flujo nuevo |
| `.github/ci/package.json`, `.github/ci/package-lock.json` | Versión e integridad de Playwright, solo para el ejecutor |
| `docs/development/testing.md` | Qué comprueba el flujo y cómo reproducirlo |
| `docs/development/release-process.md` | Consultar el resultado antes de publicar |
| `docs/development/validation.md` | Primera ejecución y límites |

## Diseño propuesto

1. **Disparadores.** `push` a `main`, `pull_request` contra `main` y `workflow_dispatch`. Nunca `pull_request_target`. `concurrency` con el grupo `${{ github.workflow }}-${{ github.ref }}` en las propuestas de cambio, que cancelan su ejecución anterior, y con un grupo propio por ejecución (`github.run_id`) en los envíos a `main` y las ejecuciones manuales. GitHub solo mantiene una ejecución pendiente por grupo y cancela la anterior aunque `cancel-in-progress` sea falso: un grupo compartido por `main` cancelaría envíos seguidos.
2. **Permisos.** `permissions: contents: read` en el flujo. Cada acción se fija por SHA de commit con un comentario de su versión.
3. **Trabajo `suite`.** `runs-on: ubuntu-24.04`, matriz de Python `3.11` (mínima admitida) y `3.14` (la del entorno de desarrollo). La segunda se actualiza en un cambio aparte cuando el entorno de desarrollo adopte otra versión estable. Pasos:
   - `actions/checkout` con `fetch-depth: 0`, porque `test_evidence` de `tests/test_docs.py` necesita el historial completo y se omite en un clon superficial;
   - instalar `bubblewrap` y `git` con `apt-get`;
   - ejecutar `sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` y comprobar `bwrap --unshare-user --ro-bind / / true`;
   - descargar el archivo del lanzamiento 2.6.3 de OpenCode, la misma versión del entorno de desarrollo, comprobar su SHA-256 y añadirlo al `PATH`;
   - imprimir las versiones de Python, Git, Bubblewrap y OpenCode;
   - ejecutar `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` en `$RUNNER_TEMP`;
   - ejecutar `node --check web/app.js` con el Node preinstalado del ejecutor.
4. **Trabajo `browser`.** Depende de `suite`. Instala Playwright con `npm ci` desde `.github/ci/package.json` y `.github/ci/package-lock.json`, que fijan la versión y la suma de integridad del paquete, en un directorio de `$RUNNER_TEMP`. Después instala Chromium con `npx playwright install --with-deps chromium`, la revisión que fija esa versión de Playwright, y ejecuta `NODE_PATH=… PYTHONPATH=. python3 tests/panel_reasoning.py`. Chromium se descarga por HTTPS sin una suma propia en el flujo: es una desviación aceptada, porque el trabajo no tiene secretos ni permisos de escritura y solo afecta a su propio resultado.
5. **Fallos.** Cada paso usa `set -euo pipefail`. Si falta una herramienta o falla la comprobación de Bubblewrap, el paso termina con un mensaje que nombra la herramienta.

## Flujo de datos

Envío → GitHub Actions → preparación del ejecutor → suite → comprobación del panel → navegador → resultado en el commit o la propuesta.

## Interfaces y contratos

No cambian. El flujo usa las órdenes documentadas de la suite.

## Archivos relevantes

- `custodia`: orden `test`.
- `tests/panel_reasoning.py` y `tests/panel_reasoning.cjs`: recorrido de navegador.
- `docs/development/setup.md`: requisitos del entorno.
- `tests/test_review_cost.py`: prueba que depende del límite de recursión del intérprete (T004).

## Dependencias

Acciones `actions/checkout` y `actions/setup-python`, fijadas por SHA. OpenCode, Playwright y Chromium solo en el ejecutor, con versión fijada. Ninguna en el producto.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Instalador remoto de OpenCode con `curl \| bash` | El contenido del script no está fijado |
| Omitir las pruebas de transporte sin Bubblewrap | Daría por buena una suite incompleta |
| Contenedor propio con las herramientas | Añade una imagen que mantener y publicar |
| Ejecutar en cada rama | Exigiría autorizar un push por cada checkpoint para ver el resultado |

## Estrategia de implementación

T001 crea el trabajo `suite`. T002 añade el trabajo `browser`. T003 documenta. T004 hace que `test_unexpected_structures_close_with_a_controlled_error` acepte los dos cierres controlados del `motor.json` muy anidado, por análisis completo o por `RecursionError`, y añade un caso que fuerza `RecursionError` con un doble de `json.loads` para que esa rama se compruebe siempre. La validación real de T001 y T002 necesita enviar una rama de prueba y abrir con ella una propuesta de cambio contra `main`, que es lo que dispara el flujo. Ambas acciones requieren la autorización del responsable. La propuesta se cierra sin integrar y la rama se elimina después, también con autorización.

## Estrategia de pruebas

Primera ejecución en la propuesta de prueba contra `main`. Después, dos commits en esa propuesta, uno con una prueba que falla a propósito y otro que quita OpenCode del `PATH`, que deben hacer fallar el trabajo. Se revierten antes de cerrar. Comprobación del archivo con una lectura de permisos, SHA, integridad, ausencia de `secrets` y de `pull_request_target`.

## Seguridad

El flujo no usa `pull_request_target` ni secretos. Las propuestas desde forks se ejecutan con el token de solo lectura. El ajuste de `sysctl` reduce el aislamiento del ejecutor efímero, no el de los equipos de los usuarios.

## Privacidad

Los registros solo contienen la salida de la suite, que usa datos sintéticos y rutas temporales del ejecutor.

## Rendimiento

La suite tardó 95 segundos en local el 2026-12-21 con Python 3.14. Con la preparación, cada trabajo debería durar menos de diez minutos. Se medirá en la primera ejecución y se registrará en la validación.

## Concurrencia

`concurrency` cancela las ejecuciones anteriores de la misma propuesta de cambio. Las de `main` y las manuales tienen cada una su grupo y se ejecutan todas.

## Persistencia

No aplica: los ejecutores son efímeros y no se guardan artefactos.

## Recuperación

Volver a lanzar la ejecución desde GitHub o con `workflow_dispatch`.

## Compatibilidad

La suite local no cambia.

## Migraciones

No aplica.

## Rollback

Eliminar el archivo del flujo.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Cambio de imagen del ejecutor | Versión de Ubuntu fijada y versiones impresas |
| Pruebas dependientes del tiempo en un ejecutor lento | Se registran y se corrigen en la suite, no se omiten |
| Cambio en los archivos de OpenCode | Versión y suma en un único lugar |
| El ajuste de `sysctl` no basta en la imagen del ejecutor | T001 lo comprueba en la primera ejecución. La alternativa es el perfil `bwrap-userns-restrict` de la investigación |
| Chromium sin suma propia | Versión fijada por Playwright, trabajo sin secretos ni escritura |
