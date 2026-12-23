# SPEC-033 · Lectura de las capturas temporales

- Identificador: SPEC-033
- Estado: IN_FINAL_REVIEW
- Tipo: Seguridad
- Creada: 2026-12-23
- Dependencias: SPEC-032
- Relacionadas: SPEC-009, SPEC-025
- Incremento: PATCH
- Versión: 3.3.0

## Contexto

Custodia pide a los agentes que guarden las capturas de diagnóstico en `$CUSTODIA_SCREENSHOTS_DIR`, que es `/tmp/custodia-capturas` dentro del aislamiento (SPEC-009). El perfil de OpenCode deniega `external_directory`, así que `read` no llega a esa carpeta. Es la única forma que tiene el modelo de ver una imagen.

## Problema

En la última ejecución real de un proyecto con pruebas de navegador, del 2026-12-23, casi todas las 17 lecturas denegadas fuera de `/work` eran capturas. Los agentes siguieron con aserciones del DOM y anotaron que no podían mirar la imagen, aunque las instrucciones del proyecto exigían observarla. Solo la QA de una tarea marcada como visual recibe un rodeo: copiar la captura a `/work`, lo que el resto de los encargos prohíbe.

## Objetivos

- O1. Cualquier sesión local de OpenCode puede ver las capturas que guarda, sin copiarlas a `/work`.
- O2. El acceso de las herramientas de archivos fuera de `/work` se limita a leer esa carpeta.

## Alcance

- El perfil de permisos que Custodia genera para OpenCode.
- Los textos del encargo sobre capturas y herramientas de archivos.
- La documentación del aislamiento y del entorno de los agentes.

## Fuera de alcance

- El resto de `/tmp`, el directorio personal y cualquier otra ruta externa.
- Montajes, red, credenciales y perfiles de Claude Code y Codex.
- Conservar las capturas al terminar la sesión.

## Comportamiento existente relevante

- `sandbox.profile` permite `read`, `edit`, `write`, `glob`, `grep` y `shell`, y deniega `external_directory` para cualquier ruta.
- `isolated` monta un `/tmp` privado y vacío en cada ejecución y crea la carpeta de capturas. `shell` ya puede leer y escribir en ella, y en todo lo que ve el aislamiento.
- OpenCode evalúa los permisos en orden y aplica la última regla que coincide, según su [documentación de permisos](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/permissions.mdx).

## Historias de usuario

- HU1. Como responsable, quiero que el agente mire lo que ha dibujado antes de darlo por bueno.
- HU2. Como responsable, quiero que ese permiso no abra ninguna otra ruta.

## Requisitos funcionales

- **SPEC-033-FR-001** (MUST) En las sesiones de OpenCode, `read`, `glob` y `grep` alcanzan `/tmp/custodia-capturas` y sus subcarpetas.
- **SPEC-033-FR-002** (MUST) `write` y `edit` siguen denegadas en `/tmp/custodia-capturas`. Todas las herramientas de archivos siguen denegadas en el resto de las rutas externas a `/work`.
- **SPEC-033-FR-003** (MUST) El encargo de las sesiones locales describe ese alcance. Si el modelo admite imágenes, el encargo y la continuación indican que las capturas se examinan con `read` en `/tmp/custodia-capturas`, sin copiarlas a `/work`, y se limitan a las necesarias para el criterio. Si no las admite, no piden examinarlas.
- **SPEC-033-FR-004** (MUST) El encargo de la QA visual pide examinar la captura en su carpeta y deja de pedir una copia en `/work`. Conserva la obligación de no dar por verificada la parte visual si falla la lectura.
- **SPEC-033-FR-005** (MUST) La documentación del aislamiento y del entorno describe el permiso y su límite.

## Requisitos no funcionales

- **SPEC-033-NFR-001** (MUST) No cambian los montajes, la red, las credenciales, las variables de entorno ni los agentes de nube.

## Invariantes

- Las herramientas de archivos no obtienen ningún dato que `shell` no pudiera leer ya en la misma sesión.
- Cada sesión y cada comprobación tienen su propia carpeta de capturas, vacía al empezar y eliminada al terminar.

## Casos límite

- Un enlace simbólico dentro de la carpeta: `read` lo sigue. Solo alcanza lo que el aislamiento muestra, que `shell` ya puede leer.
- Una ruta con `..` que sale de la carpeta: OpenCode la normaliza y la deniega.
- Un enlace simbólico dentro de `/work` que apunta a `/tmp`: OpenCode ya lo sigue hoy al leer y al escribir. No cambia, y tampoco supera lo que permite `shell`.
- `shell` puede usar la carpeta como directorio de trabajo, algo que el perfil anterior denegaba. Ya leía y escribía en ella por su ruta absoluta.
- La captura está en otra carpeta de `/tmp`: la lectura se deniega y el encargo indica la carpeta correcta.

## Escenarios de error

- OpenCode cambia la sintaxis o el orden de los permisos: la prueba con el ejecutable real falla.

## Criterios de aceptación

- **SPEC-033-AC-001** (SPEC-033-FR-001) Given una sesión del OpenCode instalado con un modelo simulado y una captura creada con `shell`, When usa `read`, `glob` y `grep` sobre la carpeta y una subcarpeta, Then las tres funcionan y la imagen llega al modelo.
- **SPEC-033-AC-002** (SPEC-033-FR-002) Given la misma sesión, When usa `write` y `edit` en la carpeta, y `read` sobre otro archivo de `/tmp`, una ruta con `..` y un archivo del directorio personal, Then las cinco se deniegan y no cambia ningún archivo. When escribe en `/work`, Then funciona.
- **SPEC-033-AC-003** (SPEC-033-FR-003, SPEC-033-FR-004) Given encargos y continuaciones de desarrollo, corrección, vigilancia, QA ordinaria y auditoría, con imágenes admitidas y sin ellas, When se componen, Then todos los encargos describen el alcance, solo los de un modelo con imágenes indican cómo examinarlas, con el límite de las necesarias para el criterio, y ninguno pide una copia en `/work`. Given una QA visual con pantalla e imágenes admitidas, Then conserva la obligación de FR-004.
- **SPEC-033-AC-004** (SPEC-033-FR-005, SPEC-033-NFR-001) Given el cambio completo, When se examinan su diff y la documentación, Then en `core/sandbox.py` solo cambian `profile`, la constante de la ruta y su uso en `isolated`, con el mismo valor, no cambian `core/net.py`, `core/bridge.py` ni `core/agents.py`, y la documentación describe el permiso y su límite.

## Compatibilidad

Se conservan la CLI, la API, el estado, la configuración y `custodia-sdd/1`. El perfil se genera en cada sesión, así que no hay migración.

## Aclaraciones

- 2026-12-23. Autorización de III.7: el responsable aceptó la propuesta de «una especificación de seguridad para permitir la lectura solo en la carpeta de capturas» y pidió aplicarla. La autorización no cubre otras rutas ni la escritura.
- 2026-12-23. Las sesiones locales de FR-003 son las que enumera AC-003: desarrollo, corrección, vigilancia, QA y auditoría. La documentación con OpenCode recibe el permiso, pero su encargo no cambia, porque no produce capturas. Lo señaló la revisión de T001 (R1-03).
- 2026-12-23. Se deniegan `write` y `edit` en la carpeta porque la autorización es de lectura. Las capturas las crean las pruebas y `shell`.

## Suposiciones

- El límite de seguridad es Bubblewrap. Los permisos de OpenCode ordenan el trabajo del agente y no contienen a `shell`.

## Criterios de éxito

- Un modelo con imágenes examina sus capturas sin denegaciones ni copias en `/work`.
