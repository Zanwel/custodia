# SPEC-022 · Versiones publicadas en GitHub

- Identificador: SPEC-022
- Estado: IN_FINAL_REVIEW
- Tipo: Proceso
- Creada: 2026-12-21
- Dependencias: SPEC-019
- Relacionadas: SPEC-011
- Incremento: PATCH
- Versión: 2.8.2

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

- **SPEC-022-FR-001** (MUST) Extraer las notas de una versión: el contenido de su sección en el `CHANGELOG.md` de `main` sin el encabezado, con los enlaces relativos convertidos en enlaces absolutos al repositorio: en la etiqueta de esa versión si el destino existe en su commit y, si no, en `main`. Fallar si la versión no tiene sección o si la sección está vacía.
- **SPEC-022-FR-002** (MUST) Proponer el commit de cada versión del registro, en la historia de `main`. Regla `verificada`: si cada especificación de la línea `- Especificaciones:` tiene un commit que deja su `spec.md` en `VERIFIED` con una `VERSION` no mayor que la de la sección, el más reciente de esos commits por especificación y, entre ellos, el que desciende de los demás: el estado aprobado en la auditoría final. Regla `citada`: si la sección no nombra especificaciones o alguna no tiene `spec.md` en la historia de `main`, el commit citado en la sección que desciende de todos los demás citados. Si todas tienen `spec.md` y alguna no tiene commit de verificación, la versión no tiene commit determinable. Informar con un error de las versiones sin commit determinable. Una etiqueta ya publicada no se mueve: si la regla propone después otro commit, la herramienta lo señala y moverla exige la autorización de XI.4.
- **SPEC-022-FR-003** (MUST) Un flujo de GitHub Actions que, al recibir una etiqueta `vX.Y.Z` o a petición manual desde `main` con el nombre de una etiqueta existente, compruebe, al crear la release, que la etiqueta apunta al commit que propone FR-002 para esa versión, extraiga las notas y cree la release o actualice sus notas si ya existe. Al terminar, la release de la mayor versión con etiqueta queda marcada como la más reciente.
- **SPEC-022-FR-004** (MUST) El flujo de releases solo tiene permiso de escritura sobre el contenido, no usa secretos propios ni `pull_request_target`, fija sus acciones por SHA, no se ejecuta en propuestas de cambio, rechaza la ejecución manual fuera de `main` y valida el nombre de la etiqueta antes de usarlo, pasándolo a los pasos por variables de entorno.
- **SPEC-022-FR-005** (MUST) Documentar en la guía de publicación cómo etiquetar y publicar una versión nueva y cómo pedir la autorización, que nombra cada etiqueta, su commit, la release que se crea y las ejecuciones manuales del flujo que publican. El registro de cambios indica dónde se ven las releases.
- **SPEC-022-FR-006** (MUST) Publicar, con la autorización expresa del responsable, las etiquetas y releases de las versiones existentes del registro.

## Requisitos no funcionales

- **SPEC-022-NFR-001** (MUST) Sin cambios en el comportamiento del producto ni dependencias nuevas.
- **SPEC-022-NFR-002** (MUST) La extracción es determinista: la misma sección produce las mismas notas. Las notas de una release reflejan el registro de `main` en el momento de la ejecución, de modo que repetirla sincroniza las notas con el registro vigente.

## Invariantes

- `CHANGELOG.md` sigue siendo la única fuente de las notas.
- Ninguna etiqueta ni release se publica sin la autorización expresa del responsable.
- `custodia update` no cambia.

## Casos límite

- La sección base `2.0.0`, sin líneas de incremento ni de especificaciones.
- Versiones retroactivas sin commit con su `VERSION`.
- Versiones recalculadas: la regla `verificada` usa el commit de verificación, posterior al recálculo.
- Una especificación reabierta y verificada de nuevo en una versión posterior: la condición sobre `VERSION` conserva el commit de la versión anterior.
- Una release ya existente: se actualizan sus notas en lugar de fallar.
- Una etiqueta antigua cuyo commit no contiene el flujo: se publica a petición manual desde `main`.

## Escenarios de error

- La etiqueta no corresponde a ninguna sección: el flujo falla sin crear la release.
- La etiqueta apunta a otro commit que el propuesto: el flujo falla con los dos commits.

## Criterios de aceptación

- **SPEC-022-AC-001** (SPEC-022-FR-001, SPEC-022-NFR-002) Given el registro actual, When se extraen las notas de cada versión, Then cada resultado es su sección sin encabezado, con los enlaces relativos absolutos en su etiqueta o, si el destino no existe en su commit, en `main`, el mismo en dos ejecuciones, y una versión inexistente o vacía da un error.
- **SPEC-022-AC-002** (SPEC-022-FR-002) Given la historia de `main`, When se proponen los commits, Then 2.2.1 a 2.8.x usan el commit que verifica sus especificaciones, con su `VERSION` en las versiones desde 2.5.1, 2.0.0, 2.1.0 y 2.2.0 usan el commit citado que desciende de los demás, y repositorios sintéticos con una especificación reabierta, varias especificaciones, una etiqueta publicada en otro commit o sin commit determinable dan el resultado esperado, el aviso o el error.
- **SPEC-022-AC-003** (SPEC-022-FR-003, SPEC-022-FR-004) Given el archivo del flujo, When las pruebas de la suite leen el archivo y ejecutan la orden de publicación de la herramienta con `gh` sustituido por un registro de llamadas, Then el flujo tiene los disparadores, permisos y validaciones exigidos y solo invoca la herramienta, y la orden rechaza una etiqueta mal formada o en otro commit al crear, crea o edita con el título y las notas esperados y marca la mayor versión como la más reciente.
- **SPEC-022-AC-004** (SPEC-022-FR-005) Given la guía de publicación, When se sigue para una versión nueva, Then las órdenes coinciden con las de la herramienta y el flujo.
- **SPEC-022-AC-005** (SPEC-022-FR-006, SPEC-022-NFR-001) Given la autorización del responsable, When se publican las etiquetas, Then cada versión del registro tiene su etiqueta en el commit propuesto y su release con el título y las notas de su sección, la mayor marcada como la más reciente, una segunda ejecución de una etiqueta edita su release sin duplicarla, y el producto no cambia.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable pidió una forma limpia de registrar los cambios de cada versión para verlos por versión en GitHub. Antes delegó en el coordinador las decisiones abiertas. Se eligen las releases de GitHub con las notas del registro existente, sin cambiar su formato.

2026-12-21. Publicar etiquetas y releases exige la autorización expresa del responsable según [XI.4](../constitution.md#xi-git-y-publicación). La petición nombra cada etiqueta, su commit, la release que el flujo creará al recibirla y las ejecuciones manuales del flujo que publiquen o editen releases, de modo que una sola autorización cubre ese conjunto. No se modifica la constitución.

2026-12-21. Ronda 1 de revisión. La regla de commits pasa de la introducción de `VERSION`, que es el commit de primera convergencia anterior a la auditoría final, a la verificación de las especificaciones de la sección. Las notas salen siempre del registro de `main`. La validación real del flujo pasa a T004.

2026-12-21. Ronda 2 de revisión. Los enlaces a archivos que no existen en el commit de la versión apuntan a `main`. Las etiquetas publicadas son inmutables salvo autorización. La lógica de publicación pasa a una orden de la herramienta, de modo que el flujo solo la invoca y la suite la prueba con un `gh` simulado.

2026-12-21. Durante la implementación. T004 debe estar verificada antes de la auditoría final, pero el flujo solo existe en `main` después de integrar la especificación. Las versiones existentes se publican con la orden `publicar` desde el equipo del coordinador, que aplica las mismas comprobaciones que el flujo. La primera ejecución del flujo en GitHub será la de la etiqueta de la versión de SPEC-022, tras su verificación, y se anotará en el registro de validación. Ningún requisito ni criterio cambia.

## Suposiciones

- El `GITHUB_TOKEN` del flujo puede crear y editar releases con `permissions: contents: write`.
- Un envío de etiqueta ejecuta el flujo de la versión del commit etiquetado. Las etiquetas anteriores a este flujo se publican a petición manual desde `main`.

## Criterios de éxito

- La página de releases del repositorio muestra todas las versiones del registro con sus notas.
- Publicar una versión nueva añade un solo paso autorizado al procedimiento de publicación.

2026-12-21. Tras la auditoría final, ronda 1 (R1-01). FR-002 aplicaba la regla `citada` a cualquier especificación sin commit de verificación, pero la herramienta, la investigación y la guía solo la aplican cuando falta su `spec.md`; si existe y no está verificada, la versión da error. Se mantiene el comportamiento de la herramienta, que no etiqueta una versión cuya especificación aún no está aprobada, y se reformulan FR-002 y el plan. AC-002 ya lo cubre con su caso sin commit determinable. Se añade T005 para los hallazgos menores R1-03 y R1-04.
