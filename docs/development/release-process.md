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
3. Comprueba que la documentación afectada está al día: `docs/`, los README y `CHANGELOG.md`. El archivo `CHANGELOG.md` aún no existe. Cuando exista, se actualizará con cada versión.
4. Revisa `git status`, el diff y los archivos preparados. No deben incluir datos privados.
5. Integra en `main` conservando los commits citados en las revisiones: avance rápido o commit de merge. Nunca squash ni rebase de commits revisados ([Commits e integración](../../specs/workflow.md#commits-e-integración)).
6. Pide la autorización del responsable con los datos del apartado anterior.
7. Con la autorización, ejecuta `git push origin main`. No uses la API ni la CLI de GitHub para publicar por otra vía.
8. Desde otro clon o carpeta, ejecuta `git fetch origin` y comprueba con `git branch -r --contains COMMIT` que `origin/main` contiene los commits publicados. `custodia update --check` confirma desde la instalación que hay novedades, sin aplicar nada.

La actualización de un servicio ya instalado se prueba en clones temporales, como hace [test_update.py](../../tests/test_update.py). No pruebes `custodia update` sobre tu servicio activo antes de publicar.

## Versión

La constante `VERSION` de [core/common.py](../../core/common.py) vale `2.0.0`. El panel y la orden `serve` la muestran. No se incrementa con cada cambio y no hay etiquetas de Git. La política de versiones es una [decisión pendiente](../../specs/roadmap.md#decisiones-pendientes-del-responsable-del-proyecto) del responsable. Hasta que se decida:

- No cambies `VERSION` ni crees etiquetas o releases como parte de un cambio ordinario.
- La versión efectiva de una instalación es su commit de `main`. `custodia update` lo indica con sus diez primeros caracteres.
