# Proceso de publicación

Custodia no genera paquetes ni etiquetas. Una versión se publica integrando commits en `main` y enviándolos al remoto oficial. Este documento explica ese recorrido. Las reglas viven en la [constitución](../../specs/constitution.md#xi-git-y-publicación), el [flujo de trabajo](../../specs/workflow.md) y la [definición de terminado](../../specs/definition-of-done.md).

## Qué distribuye una versión

`custodia update` solo avanza desde `origin/main`. Descarga esa referencia y aplica un avance directo ([core/update.py](../../core/update.py)). Por eso:

- Integrar commits en `main` y publicarlos los distribuye a quien ejecute `custodia update`.
- Publicar cualquier otra rama no distribuye nada.
- Los commits locales sin publicar no llegan a nadie.

Los usuarios ven el resultado en [Actualizar Custodia](../operations/service-management.md#actualizar-custodia). La actualización se niega si cambiaría datos privados de la instalación.

## Autorización

Cada `git push` requiere la autorización expresa del responsable para ese envío ([XI.2](../../specs/constitution.md#xi-git-y-publicación)). Una petición explícita de publicar esos cambios la concede. No se extiende a envíos posteriores ni a otra rama o remoto.

- La aprobación de QA y los modos de aprobación automática de las herramientas no autorizan publicar ([XI.3](../../specs/constitution.md#xi-git-y-publicación)).
- Los commits locales no necesitan autorización individual.
- El force push, la reescritura de historial compartido, el borrado de ramas remotas y la publicación de releases o etiquetas remotas requieren autorización expresa ([XI.4](../../specs/constitution.md#xi-git-y-publicación)).

Antes de pedirla, indica el repositorio, el remoto, la rama, los commits, un resumen de los cambios, el estado de las pruebas y de las revisiones, y los riesgos.

## Pasos

1. Cierra el trabajo en local. Cada tarea está verificada por una revisión independiente `APPROVED`, y la especificación cumple la [definición de terminado](../../specs/definition-of-done.md). Esa definición no incluye el push.
2. Ejecuta `./custodia test`. Si cambiaste `web/`, comprueba también los flujos afectados en navegador, con un ancho móvil, y registra los resultados y los límites. Anota las pruebas que no pudiste ejecutar, con su motivo ([VIII.6](../../specs/constitution.md#viii-calidad-y-pruebas)).
3. Comprueba la documentación afectada, incluidos `docs/`, los README y [CHANGELOG.md](../../CHANGELOG.md). La versión auditada debe coincidir con su sección del registro.
4. Revisa `git status`, el diff y los archivos preparados. No deben incluir datos privados.
   Si los cambios pasaron por una propuesta de cambio, comprueba que el flujo de [integración continua](testing.md#integración-continua) terminó en verde en su último commit.
5. Integra en `main` conservando los commits citados en las revisiones: avance rápido o commit de merge. Nunca squash ni rebase de commits revisados ([Commits e integración](../../specs/workflow.md#commits-e-integración)).
6. Pide la autorización del responsable con los datos del apartado anterior.
7. Con la autorización, ejecuta `git push origin main`. No uses la API ni la CLI de GitHub para publicar por otra vía.
8. Desde otro clon o carpeta, ejecuta `git fetch origin` y comprueba con `git branch -r --contains COMMIT` que `origin/main` contiene los commits publicados. `custodia update --check` confirma desde la instalación que hay novedades, sin aplicar nada. Comprueba también con `gh run list --branch main` que el flujo de integración continua de ese envío termina en verde. Si falla, la versión ya está publicada: corrígela con una especificación nueva o con el procedimiento que corresponda.
9. Si el envío trae una versión nueva, publica su release según [Releases en GitHub](#releases-en-github).

La actualización de un servicio ya instalado se prueba en clones temporales, como hace [test_update.py](../../tests/test_update.py). No pruebes `custodia update` sobre tu servicio activo antes de publicar.

## Versión

La constante `VERSION` de [core/common.py](../../core/common.py) se muestra en el panel y en la orden `serve`. Cada especificación declara el incremento y recibe su versión SemVer en el commit de primera convergencia. Las que aún no se han publicado comparten versión, sección del registro y release, como explica [Versiones compartidas](../../specs/workflow.md#versiones-compartidas). Si `main` avanzó antes de integrar, aplica el procedimiento de [versionado](../../specs/workflow.md#versionado) y vuelve a comprobar la coherencia.

`custodia update` sigue la referencia de `main` e identifica el commit instalado con sus diez primeros caracteres.

## Releases en GitHub

Cada versión del [registro de cambios](../../CHANGELOG.md) se publica como una release de GitHub titulada «Custodia X.Y.Z», con su sección del registro como notas, en la [página de releases](https://github.com/Zanwel/custodia/releases). Su etiqueta `vX.Y.Z` apunta al commit que verificó las especificaciones de la versión. Las versiones anteriores a las especificaciones con `spec.md` usan el commit más reciente que cita su sección. Lo define [SPEC-022](../../specs/022-releases-github/spec.md).

1. Con `main` ya publicado, comprueba la tabla de versiones en un clon con el historial completo:

   ```bash
   git fetch origin --tags
   python3 tests/release_notes.py --ref origin/main versiones
   python3 tests/release_notes.py --ref origin/main notas X.Y.Z
   ```

   La versión nueva debe aparecer con la regla `verificada` y en estado `sin etiqueta`. El código 1 señala una versión sin commit determinable o una etiqueta en otro commit: resuélvelo antes de seguir.
2. Crea la etiqueta anotada en el commit de la tabla: `git tag -a vX.Y.Z COMMIT -m "Custodia X.Y.Z"`.
3. Pide la autorización del responsable ([XI.4](../../specs/constitution.md#xi-git-y-publicación)). Nombra cada etiqueta, su commit, la release que el flujo creará al recibirla y, si las hay, las ejecuciones manuales del flujo.
4. Con la autorización, ejecuta `git push origin vX.Y.Z`. El flujo [Release](../../.github/workflows/release.yml) comprueba que la etiqueta apunta al commit propuesto, crea la release y marca como la más reciente la mayor versión publicada. Comprueba el resultado con `gh run list --workflow release.yml` y `gh release view vX.Y.Z`.

Una etiqueta cuyo commit no contiene el flujo no lo dispara. Para publicar su release, o para sincronizar las notas de una release después de corregir el registro, ejecuta el flujo a mano desde `main`, también con autorización: `gh workflow run release.yml --ref main -f tag=vX.Y.Z`. Si la release ya existe, el flujo solo cambia su título y sus notas. Las etiquetas publicadas no se mueven sin autorización.
