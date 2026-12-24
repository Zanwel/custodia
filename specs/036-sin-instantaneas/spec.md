# SPEC-036 · Sesiones sin instantáneas de OpenCode

- Identificador: SPEC-036
- Estado: IN_FINAL_REVIEW
- Tipo: Corrección
- Creada: 2026-12-24
- Dependencias: ninguna
- Relacionadas: SPEC-006
- Incremento: PATCH
- Versión: 3.3.3

## Contexto

OpenCode guarda por defecto instantáneas de los archivos del proyecto para sus funciones de deshacer. Usa un almacén de Git por proyecto, `snapshot/<proyecto>/<carpeta>`, en su directorio de datos, que en Custodia está en el HOME persistente de cada papel, `.local/agents/<id>/`. Custodia no usa esas funciones: guarda el avance con sus propios commits y descarta las copias de revisión.

## Problema

En un proyecto real, `.local/agents` llegó a 130 GB en doce días. De ellos, 98,7 GB eran 173 almacenes de instantáneas de revisiones terminadas, de unos 0,6 GB cada uno.

OpenCode identifica el proyecto por su primer commit. Cuando el repositorio supera 1 GiB, Custodia revisa sobre una copia con el historial recortado, cuyo primer commit cambia de una entrega a otra. OpenCode la toma por un proyecto nuevo y crea otro almacén, que nadie borra. Los almacenes que sí se reutilizan también crecen: otros 29 GB en el mismo proyecto.

## Objetivos

- O1. Las sesiones de OpenCode de Custodia no ocupan disco con instantáneas que nadie usa.
- O2. El responsable sabe cómo liberar el espacio que ya ocupan.

## Alcance

- La configuración que Custodia genera para OpenCode en cada sesión.
- La documentación de los datos y de los problemas frecuentes.

## Fuera de alcance

- Borrar desde Custodia los almacenes existentes. Lo decide el responsable, con las indicaciones de la documentación.
- La base de datos, los registros y las cachés de OpenCode.
- Las copias de revisión con el historial recortado.
- Claude Code y Codex.

## Comportamiento existente relevante

- `sandbox.profile` compone la configuración de OpenCode. `sandbox.isolated` la escribe en cada sesión en el HOME aislado del papel, nunca en el del usuario, y fija las variables de entorno de la sesión.
- La configuración del proyecto, en `opencode.json`, `opencode.jsonc` o la carpeta `.opencode/`, prevalece sobre la del HOME. La variable `OPENCODE_CONFIG_CONTENT` prevalece sobre las dos.
- La opción `snapshots` de OpenCode activa o desactiva las instantáneas, según su [documentación](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/snapshots.mdx). Están activadas si no se indica.

## Historias de usuario

- HU1. Como responsable, quiero que un proyecto largo no llene el disco con datos que Custodia no usa.
- HU2. Como usuario de OpenCode fuera de Custodia, quiero que mi configuración y mis datos no cambien.

## Requisitos funcionales

- **SPEC-036-FR-001** (MUST) Las sesiones de OpenCode que lanza Custodia no crean ni amplían almacenes de instantáneas, en ninguna fase ni papel, aunque la configuración del proyecto las active.
- **SPEC-036-FR-002** (MUST) Una sesión empezada con instantáneas continúa sin ellas, también si se borraron sus almacenes.
- **SPEC-036-FR-003** (MUST) La configuración y los datos del OpenCode del usuario no cambian.
- **SPEC-036-FR-004** (MUST) La documentación dice que Custodia desactiva las instantáneas y cómo liberar el espacio de las anteriores.

## Requisitos no funcionales

- **SPEC-036-NFR-001** (MUST) No cambian los permisos, los montajes, la red, el estado, la CLI ni la API.

## Invariantes

- El avance se conserva en los commits de Custodia. Ninguna recuperación depende de las instantáneas.
- Una versión instalada de OpenCode que no reconozca la opción no impide trabajar.

## Casos límite

- El HOME del papel ya tiene almacenes: se conservan sin crecer.
- El proyecto activa las instantáneas en su configuración de OpenCode: Custodia las desactiva en sus sesiones y no cambia ese archivo. El usuario las conserva cuando abre el proyecto con su OpenCode.
- El repositorio supera 1 GiB y la revisión usa una copia recortada: tampoco se crea un almacén.
- La sesión cambia archivos con las herramientas de OpenCode y con `shell`: en ningún caso se guardan instantáneas.

## Escenarios de error

- Una versión futura cambia el nombre o el efecto de la opción: la prueba con el ejecutable real falla.

## Criterios de aceptación

- **SPEC-036-AC-001** (SPEC-036-FR-001) Given un repositorio con un commit y con las instantáneas activadas en `opencode.json` y en `.opencode/opencode.json`, un HOME persistente y un modelo simulado que escribe un archivo y ejecuta `shell`, When termina una sesión del OpenCode instalado dentro de Bubblewrap, Then el archivo existe y el HOME no contiene ningún almacén de instantáneas. When se repite sin la opción de Custodia, Then lo contiene.
- **SPEC-036-AC-002** (SPEC-036-FR-002) Given una sesión empezada con instantáneas, con sus almacenes o sin ellos, When continúa con la opción de Custodia, Then conserva su identificador, termina con un recibo `OK` y los almacenes no aparecen ni cambian.
- **SPEC-036-AC-003** (SPEC-036-FR-003, SPEC-036-NFR-001) Given el cambio completo, When se examina su diff, Then en `core/` solo cambian la opción que `sandbox.isolated` pasa a las sesiones de OpenCode y la versión, y ningún código escribe en la configuración ni en los datos del OpenCode del usuario.
- **SPEC-036-AC-004** (SPEC-036-FR-004) Given la documentación, When se lee la descripción de los datos y los problemas frecuentes, Then dice que las instantáneas están desactivadas, qué carpeta se puede borrar cuando el proyecto no tiene ninguna sesión en marcha, tampoco de documentación, y qué se pierde.

## Compatibilidad

Se conservan la CLI, la API, el estado, la configuración de Custodia y `custodia-sdd/1`. La opción se pasa en cada sesión, así que no hay migración.

## Aclaraciones

- 2026-12-24. El responsable autorizó borrar los 173 almacenes de revisiones terminadas de su proyecto y pidió que OpenCode deje de crearlos. Preguntó si afecta a su OpenCode habitual: no, y FR-003 lo exige.
- 2026-12-24. El responsable autorizó publicar este cambio cuando esté aprobado: con la especificación en `VERIFIED`, tras la auditoría final.
- 2026-12-24. La opción se impone a la configuración del proyecto, en lugar de respetarla, porque el almacén quedaría en los datos de Custodia, donde nadie lo usa. Lo señaló la revisión de la especificación (R1-01).
- 2026-12-24. No hace falta otra autorización de III.7: no se amplían permisos, red ni acceso a archivos.

## Suposiciones

- Nadie abre las sesiones de Custodia con OpenCode para deshacer cambios desde ellas.

## Criterios de éxito

- Un proyecto con un repositorio de más de 1 GiB no acumula almacenes por cada revisión.
