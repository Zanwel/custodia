# SPEC-022 · Versiones publicadas en GitHub

- Identificador: SPEC-022
- Estado: IN_SPEC_REVIEW
- Tipo: Proceso
- Creada: 2026-12-21
- Dependencias: SPEC-019
- Relacionadas: SPEC-011
- Incremento: PATCH
- Versión: pendiente

## Contexto

Cada versión de Custodia tiene una sección `## X.Y.Z · AAAA-MM-DD` en [CHANGELOG.md](../../CHANGELOG.md), con su incremento y sus especificaciones, según la regla de [versionado](../workflow.md#versionado). El repositorio no tiene etiquetas ni releases en GitHub: la única forma de ver qué cambió en una versión es leer el registro completo. [SPEC-019](../019-integracion-continua/spec.md) añadió un flujo de GitHub Actions de solo lectura. La regla [XI.4](../constitution.md#xi-git-y-publicación) exige autorización expresa para publicar releases o etiquetas remotas.

## Problema

En GitHub no se puede consultar ni enlazar una versión concreta ni sus notas. Quien actualiza con `custodia update` no ve en la página del repositorio qué trae cada versión.

## Motivación

El responsable pidió el 2026-12-21 registrar los cambios de cada versión de forma limpia para que se vean por versión en GitHub. El registro ya contiene esa información: basta con publicarla en el sitio que GitHub muestra para cada versión.

## Objetivos

- O1. Una release de GitHub por versión, titulada con la versión y con su sección del registro como notas.
- O2. Una etiqueta `vX.Y.Z` en el commit de cada versión, comprobable antes de publicarla.
- O3. Publicar las versiones existentes y las futuras con el mismo procedimiento documentado.

## Alcance

- Una herramienta de la biblioteca estándar que extrae las notas de una versión y propone el commit de cada versión.
- Un flujo de GitHub Actions que crea o actualiza la release de una etiqueta.
- El procedimiento en la guía de publicación y en el registro de cambios.
- Las etiquetas y releases de las versiones 2.0.0 a la actual, con autorización del responsable.

## Fuera de alcance

- Paquetes, archivos adjuntos o binarios en las releases.
- Cambiar `custodia update`, que sigue la referencia de `main` y no las etiquetas.
- Cambiar el formato del registro o la regla de versionado.
- Generar las notas a partir de los commits en lugar del registro.

## Comportamiento existente relevante

`tests/test_docs.py` valida los encabezados del registro, sus metadatos y la coherencia con `VERSION`. `core/common.py` guarda la versión en la línea `VERSION = "X.Y.Z"`. Las secciones de 2.1.0 a 2.4.0 son retroactivas: ningún commit tuvo esas versiones en `VERSION`, y sus entregas se citan por hash en el texto de la sección.

## Historias de usuario

- HU1. Como usuario de Custodia, quiero ver en GitHub las notas de cada versión, para saber qué cambia antes de actualizar.
- HU2. Como responsable, quiero autorizar la publicación de una versión sabiendo qué etiqueta, commit y notas se publican.

## Requisitos funcionales

- **SPEC-022-FR-001** (MUST) Extraer las notas de una versión: el contenido de su sección del registro sin el encabezado, con los enlaces relativos convertidos en enlaces absolutos al repositorio en la etiqueta de esa versión. Fallar si la versión no tiene sección o si la sección está vacía.
- **SPEC-022-FR-002** (MUST) Proponer el commit de cada versión del registro: el commit más reciente de la historia de `main` que introduce `VERSION = "X.Y.Z"` en `core/common.py`. Para una versión retroactiva sin ese commit, el commit citado en su sección que desciende de todos los demás citados. Informar con un error de las versiones sin commit determinable.
- **SPEC-022-FR-003** (MUST) Un flujo de GitHub Actions que, al recibir una etiqueta `vX.Y.Z` o a petición manual con el nombre de una etiqueta existente, compruebe que la etiqueta apunta al commit que propone FR-002 para esa versión, extraiga las notas y cree la release o actualice sus notas si ya existe. La release solo se marca como la más reciente si su versión es la mayor publicada.
- **SPEC-022-FR-004** (MUST) El flujo de releases solo tiene permiso de escritura sobre el contenido, no usa secretos propios ni `pull_request_target`, fija sus acciones por SHA y no se ejecuta en propuestas de cambio.
- **SPEC-022-FR-005** (MUST) Documentar en la guía de publicación cómo etiquetar y publicar una versión nueva y cómo pedir la autorización, que nombra la etiqueta, el commit y la release que se crea. El registro de cambios indica dónde se ven las releases.
- **SPEC-022-FR-006** (MUST) Publicar, con la autorización expresa del responsable, las etiquetas y releases de las versiones existentes del registro.

## Requisitos no funcionales

- **SPEC-022-NFR-001** (MUST) Sin cambios en el comportamiento del producto ni dependencias nuevas.
- **SPEC-022-NFR-002** (MUST) La extracción es determinista: la misma sección produce las mismas notas.

## Invariantes

- `CHANGELOG.md` sigue siendo la única fuente de las notas.
- Ninguna etiqueta ni release se publica sin la autorización expresa del responsable.
- `custodia update` no cambia.

## Casos límite

- La sección base `2.0.0`, sin líneas de incremento ni de especificaciones.
- Versiones retroactivas sin commit con su `VERSION`.
- Versiones recalculadas: el commit más reciente que introduce la versión vigente.
- Una release ya existente: se actualizan sus notas en lugar de fallar.
- Una etiqueta antigua cuyo commit no contiene el flujo: se publica a petición manual desde `main`.

## Escenarios de error

- La etiqueta no corresponde a ninguna sección: el flujo falla sin crear la release.
- La etiqueta apunta a otro commit que el propuesto: el flujo falla con los dos commits.

## Criterios de aceptación

- **SPEC-022-AC-001** (SPEC-022-FR-001, SPEC-022-NFR-002) Given el registro actual, When se extraen las notas de cada versión, Then cada resultado es su sección sin encabezado, con los enlaces relativos absolutos en su etiqueta, el mismo en dos ejecuciones, y una versión inexistente o vacía da un error.
- **SPEC-022-AC-002** (SPEC-022-FR-002) Given la historia de `main`, When se proponen los commits, Then 2.0.0 y 2.5.0 a 2.8.x usan el commit que introduce su `VERSION`, 2.1.0 a 2.4.0 usan el commit citado más reciente de su sección, y un repositorio sintético sin commit determinable da un error.
- **SPEC-022-AC-003** (SPEC-022-FR-003, SPEC-022-FR-004) Given el archivo del flujo, When se inspecciona y se ejecuta con una etiqueta publicada, Then tiene los disparadores y permisos exigidos, crea la release con el título y las notas esperados, y la vuelve a ejecutar sin duplicarla.
- **SPEC-022-AC-004** (SPEC-022-FR-005) Given la guía de publicación, When se sigue para una versión nueva, Then las órdenes coinciden con las de la herramienta y el flujo.
- **SPEC-022-AC-005** (SPEC-022-FR-006, SPEC-022-NFR-001) Given la autorización del responsable, When se publican las etiquetas, Then cada versión del registro tiene su etiqueta en el commit propuesto y su release con las notas de su sección, la mayor marcada como la más reciente, y el producto no cambia.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable pidió una forma limpia de registrar los cambios de cada versión para verlos por versión en GitHub. Antes delegó en el coordinador las decisiones abiertas. Se eligen las releases de GitHub con las notas del registro existente, sin cambiar su formato.

2026-12-21. Publicar etiquetas y releases exige la autorización expresa del responsable según [XI.4](../constitution.md#xi-git-y-publicación). La petición nombra cada etiqueta, su commit y la release que el flujo creará al recibirla, de modo que una sola autorización cubre las dos cosas. No se modifica la constitución.

## Suposiciones

- El `GITHUB_TOKEN` del flujo puede crear y editar releases con `permissions: contents: write`.
- Un envío de etiqueta ejecuta el flujo de la versión del commit etiquetado. Las etiquetas anteriores a este flujo se publican a petición manual desde `main`.

## Criterios de éxito

- La página de releases del repositorio muestra todas las versiones del registro con sus notas.
- Publicar una versión nueva añade un solo paso autorizado al procedimiento de publicación.
