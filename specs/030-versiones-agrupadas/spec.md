# SPEC-030 · Versiones agrupadas e instrucciones históricas

- Identificador: SPEC-030
- Estado: IN_SPEC_REVIEW
- Tipo: Proceso
- Creada: 2026-12-22
- Dependencias: ninguna
- Relacionadas: SPEC-001, SPEC-011, SPEC-017, SPEC-022, SPEC-023, SPEC-024
- Incremento: PATCH
- Versión: pendiente

## Contexto

[SPEC-011](../011-versionado/spec.md) definió que cada especificación recibe su versión en la primera convergencia, y [SPEC-022](../022-releases-github/spec.md) publica cada versión como una release. El registro ya admite varias especificaciones en una sección, como en `2.2.0`.

Los agentes leen [AGENTS.md](../../AGENTS.md) al empezar. Algunas herramientas cargan además el `AGENTS.md` de la carpeta en la que trabajan. El repositorio tiene cinco de esos archivos anidados: uno en `borradores/` y cuatro en `specs/001` a `specs/004`.

## Problema

1. El flujo no dice qué hacer con varias especificaciones de una misma tanda. El 2026-12-22 se publicaron `3.0.0`, `3.1.0` y `3.2.0` en un día. Además, `check_release_specs` de `tests/test_docs.py` exige que la cabecera de cada especificación declare el mismo `Incremento` que su sección, así que una Funcionalidad y una Corrección no pueden compartir versión.
2. `borradores/AGENTS.md` es una copia del 2026-12-15 que se presenta como «el punto de entrada común para cualquier agente». Su línea 10 conserva la regla de pausa que [SPEC-024](../024-pausa-proyectos-nuevos/spec.md) retiró de la raíz por ambigua.
3. `specs/001-razonamiento-adaptativo/AGENTS.md` describe SPEC-001 como una propuesta por validar, aunque el [índice](../index.md) la marca `LEGACY` e implementada. El commit `0b260ad` alineó los archivos equivalentes de SPEC-002, SPEC-003 y SPEC-004, pero no este.

## Motivación

Una versión por especificación llena el historial de versiones que nadie usó por separado. Las instrucciones contradictorias o caducadas se siguen al pie de la letra y desvían el trabajo.

## Objetivos

- O1. Las especificaciones sin publicar que se verifican una tras otra comparten una versión, una sección del registro y una release.
- O2. Ninguna herramienta carga como instrucciones la copia histórica de `borradores/`.
- O3. Las instrucciones de SPEC-001 reflejan su estado.

## Alcance

- La sección Versionado del [flujo de trabajo](../workflow.md#versionado), la lista de ajustes administrativos de la [política de QA](../qa-policy.md#invalidación), la línea de versionado de `AGENTS.md` y la sección Versión de la [guía de publicación](../../docs/development/release-process.md#versión).
- La comprobación de incrementos de `tests/test_docs.py` y sus pruebas.
- El nombre de `borradores/AGENTS.md`.
- `specs/001-razonamiento-adaptativo/AGENTS.md`.

## Fuera de alcance

- Reescribir las versiones ya publicadas o sus releases.
- El contenido de los archivos de `borradores/`, que se conserva.
- `tests/release_notes.py`, que ya admite varias especificaciones por versión si sus verificaciones forman una cadena. FR-010 lo garantiza.
- El comportamiento del supervisor, el panel y la CLI.

## Comportamiento existente relevante

- `check_release_specs` compara la versión y el incremento de cada cabecera con los de su sección y nombra ambos valores (SPEC-011-FR-017). Las especificaciones legadas sin `spec.md` no tienen cabecera que comparar.
- `check_version_steps` comprueba que el salto entre secciones coincide con el incremento de la más nueva.
- `tests/release_notes.py` propone como etiqueta el último de los commits que verificaron las especificaciones de la sección, y falla si no forman una cadena. Dos especificaciones verificadas en ramas paralelas no la forman.

## Historias de usuario

- HU1. Como responsable, quiero que los cambios que pido juntos salgan en una sola versión.
- HU2. Como agente que desarrolla Custodia, quiero que solo se carguen instrucciones vigentes.

## Requisitos funcionales

- **SPEC-030-FR-001** (MUST) El flujo de trabajo establece que una especificación que converge por primera vez se incorpora a la sección más reciente del registro si esa versión no está publicada, salvo que el responsable pida separarlas. Define «publicada» como una versión cuya sección está en el `CHANGELOG.md` de `origin/main`, y prohíbe incorporar especificaciones a una versión publicada.
- **SPEC-030-FR-002** (MUST) El flujo de trabajo establece que el `Incremento` de una sección es el mayor de los de sus especificaciones, que cada cabecera conserva el suyo y que, si la incorporación lo eleva, el mismo commit recalcula el número de la versión y sincroniza las cabeceras de toda la sección, `VERSION` y Configuración. La sección conserva la fecha de la convergencia que la abrió.
- **SPEC-030-FR-003** (MUST) El flujo de trabajo establece que, al cancelar una especificación que comparte sección, se retiran su identificador y su texto, se conserva la sección con las demás y se recalcula si baja el mayor incremento.
- **SPEC-030-FR-004** (SHOULD) El flujo de trabajo recomienda una sola especificación con varias tareas cuando los cambios de una petición son pequeños y se pueden revisar juntos. Los cambios grandes se siguen dividiendo en especificaciones independientes, que comparten versión.
- **SPEC-030-FR-005** (MUST) `./custodia test` acepta una sección cuyas especificaciones declaran incrementos distintos si el de la sección es el mayor. Falla y nombra los valores si alguna cabecera lo supera, carece de un incremento válido o pertenece a una sección sin incremento válido, o si ninguna lo alcanza y todas las especificaciones de la sección tienen cabecera.
- **SPEC-030-FR-006** (MUST) La política de QA cuenta como administrativos los ajustes que la incorporación, la cancelación o la integración de una rama produce en las demás especificaciones de una sección, y los que la integración produce en una especificación ya `VERIFIED`: su número de versión y las líneas `Incremento` y `Especificaciones` de la sección. Ninguno cambia el incremento de las cabeceras. La incorporación de FR-001 forma parte de la auditoría final de la especificación que se incorpora.
- **SPEC-030-FR-007** (MUST) `AGENTS.md` y la guía de publicación resumen la regla y enlazan Versionado.
- **SPEC-030-FR-008** (MUST) `borradores/AGENTS.md` pasa a llamarse `borradores/AGENTS.borrador.md` sin cambiar su contenido.
- **SPEC-030-FR-009** (MUST) `specs/001-razonamiento-adaptativo/AGENTS.md` presenta la carpeta como registro de una especificación `LEGACY` implementada, remite a SPEC-017 para la política vigente y al roadmap para lo que queda por medir, y conserva el enlace a `AGENTS.md` y a la constitución.
- **SPEC-030-FR-010** (MUST) El flujo de trabajo establece qué ocurre si `main` avanzó desde que la rama asignó su versión. Una especificación que todavía no está `VERIFIED` integra `main` en la rama antes de su auditoría final y aplica FR-001 sobre la versión más reciente de `main`: se incorpora a ella si no está publicada o abre una nueva si lo está. Una especificación ya `VERIFIED` no se incorpora a la sección de otra rama: conserva una versión propia, con el recálculo vigente, y las pendientes que comparten su sección siguen en ella. Si parte de la sección que compartía la rama ya está publicada, las demás especificaciones forman una sección nueva con el mayor de sus incrementos.
- **SPEC-030-FR-011** (MUST) El flujo de trabajo establece que, si una especificación reabierta cambia su incremento, su sección lleva el mayor de los de sus especificaciones y solo se recalcula si ese valor cambia.

## Requisitos no funcionales

- **SPEC-030-NFR-001** (MUST) Los commits de las tareas no modifican `core/`, `web/` ni `custodia`, y `./custodia test` pasa. Los ajustes administrativos del flujo quedan fuera de esta restricción.

## Invariantes

- Las secciones publicadas del registro no cambian.
- Los saltos de versión siguen correspondiendo al incremento de cada sección.
- `CLAUDE.md` contiene solo `@AGENTS.md`.
- La constitución no cambia.

## Casos límite

- Una sección con especificaciones legadas sin cabecera: se comprueba que ninguna cabecera supere su incremento, pero no que alguna lo alcance, porque el de las legadas se desconoce.
- Una Funcionalidad se incorpora a una sección `PATCH` sin publicar: la sección pasa a `MINOR` y se recalcula sobre la versión anterior a ella. Por ejemplo, `3.2.1` sobre `3.2.0` pasa a `3.3.0`.
- Una sección compartida se publica desde `main` con parte de sus especificaciones mientras otra sigue en una rama: la sección publicada no cambia y la especificación de la rama forma una versión nueva al integrarse.
- Dos especificaciones verificadas en ramas paralelas: tienen versiones consecutivas aunque ninguna esté publicada, porque sus verificaciones no forman una cadena.
- Una especificación se incorpora un día distinto del de la apertura de la sección: la fecha no cambia.
- `origin/main` no está actualizado en el clon: el agente ejecuta `git fetch origin` antes de decidir.

## Escenarios de error

- Un incremento de sección inferior al de una de sus especificaciones, o superior a todos: la suite falla y nombra la sección y los valores.

## Criterios de aceptación

- **SPEC-030-AC-001** (SPEC-030-FR-001, SPEC-030-FR-002, SPEC-030-FR-004) Given la sección Versionado del flujo, When se lee, Then dice cuándo se comparte versión, cuándo está publicada, qué incremento lleva la sección, qué se sincroniza al elevarlo, con un ejemplo, y qué fecha conserva. Distingue también cuándo conviene una especificación con varias tareas y cuándo se dividen los cambios.
- **SPEC-030-AC-002** (SPEC-030-FR-003) Given el apartado de cancelación del flujo, When se lee, Then distingue la sección con una sola especificación, que se elimina, de la compartida, que se conserva con las demás.
- **SPEC-030-AC-003** (SPEC-030-FR-005) Given una sección `MINOR` con una especificación `MINOR` y otra `PATCH`, When se ejecuta la suite documental, Then pasa.
- **SPEC-030-AC-004** (SPEC-030-FR-005) Given la misma sección declarada `PATCH`, y otra `MINOR` cuyas especificaciones, todas con cabecera, son `PATCH`, When se ejecuta la suite documental, Then ambas fallan con la sección y los valores. Una sección `MINOR` con una legada sin cabecera y otra `PATCH` pasa. Una sección sin línea `Incremento` válida produce un error y no una excepción.
- **SPEC-030-AC-005** (SPEC-030-FR-006) Given la política de QA, When se lee su apartado de invalidación, Then enumera los ajustes de la sección por incorporación, cancelación e integración, y asigna la incorporación a la auditoría de la especificación que se incorpora.
- **SPEC-030-AC-006** (SPEC-030-FR-007) Given `AGENTS.md` y la guía de publicación, When se leen, Then dicen que las especificaciones sin publicar comparten versión y enlazan Versionado.
- **SPEC-030-AC-007** (SPEC-030-FR-008) Given el commit de la tarea, When se ejecuta `git diff -M --summary` contra su padre, Then el archivo figura como renombrado al 100 % y `git ls-files borradores` no lista `borradores/AGENTS.md`.
- **SPEC-030-AC-008** (SPEC-030-FR-009) Given `specs/001-razonamiento-adaptativo/AGENTS.md`, When se lee, Then dice que SPEC-001 está implementada y es `LEGACY`, y sus enlaces al índice, a SPEC-017, al roadmap, a `AGENTS.md` y a la constitución resuelven.
- **SPEC-030-AC-009** (SPEC-030-NFR-001) Given los commits de las tareas, When se ejecutan `git show --stat` y `./custodia test`, Then no cambian `core/`, `web/` ni `custodia`, y la suite pasa.
- **SPEC-030-AC-010** (SPEC-030-FR-010) Given el párrafo de integración del flujo, When se lee, Then distingue la especificación pendiente de auditoría final, que integra `main` antes y comparte o abre versión, de la ya `VERIFIED`, que conserva una versión propia, y explica la sección publicada en parte. Incluye un ejemplo de cada una de las dos primeras.
- **SPEC-030-AC-011** (SPEC-030-FR-011) Given el párrafo de reapertura del flujo, When se lee, Then dice que la sección lleva el mayor incremento resultante y cuándo se recalcula.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-22. El responsable indicó que se pueden poner varias cosas en una sola versión y autorizó escribir la regla en el flujo y en `AGENTS.md` y ajustar la suite junto con su siguiente petición. Esa petición es la de aplicar los resultados de una auditoría de las instrucciones de agentes hecha en una sesión del 2026-12-22, sin documento versionado, que incluye los problemas 2 y 3.

2026-12-22. SPEC-023 y SPEC-024 dejaron `borradores/` sin modificar. La petición del responsable revisa esa decisión solo para el nombre de `AGENTS.md`: el contenido se conserva y sus enlaces relativos siguen resolviendo porque no cambia de carpeta.

2026-12-22. SPEC-030-FR-005 sustituye la igualdad que exigía SPEC-011-FR-017 por la comparación con el mayor incremento de la sección. SPEC-011 está verificada y conserva sus artefactos.

2026-12-22. Ronda 1 de revisión. FR-010 y FR-011 cubren la integración de ramas y la reapertura (R1-01, R1-03). FR-004 distingue la petición pequeña del cambio grande (R1-02). FR-002 fija la fecha de la sección (R1-04). FR-005 cubre los incrementos ausentes o no válidos (R1-06). Se añade SPEC-017 a las relacionadas (R1-07).

2026-12-22. Ronda 2 de revisión. FR-010 exige integrar `main` antes de la auditoría final para compartir versión y conserva el recálculo vigente para las especificaciones ya verificadas, de modo que las verificaciones de una sección forman siempre una cadena (R2-01). Se descartó cambiar `tests/release_notes.py`. FR-006 y AC-005 incluyen los ajustes de la integración (R2-02).

2026-12-22. No se necesitan otras autorizaciones: el cambio no afecta a la constitución, la seguridad ni los permisos.

## Suposiciones

- Las herramientas que cargan instrucciones por carpeta solo buscan nombres exactos como `AGENTS.md`. Si alguna cargara `AGENTS.borrador.md`, bastaría con otro nombre.

## Criterios de éxito

- La siguiente petición con varias especificaciones produce una sola versión y una sola release.
