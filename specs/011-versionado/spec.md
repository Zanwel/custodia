# SPEC-011 · Versionado coherente de Custodia

- Identificador: SPEC-011
- Estado: CHANGES_REQUESTED
- Tipo: Proceso
- Creada: 2026-12-17
- Dependencias: ninguna
- Relacionadas: SPEC-005
- Incremento: PATCH
- Versión: pendiente

## Contexto

La constante `VERSION` de [`core/common.py`](../../core/common.py) vale `2.0.0` desde el commit de publicación del 2026-12-13. El panel, la API (`version`) y la orden `serve` la muestran, y [`docs/reference/configuration.md`](../../docs/reference/configuration.md) la documenta. Desde entonces se han verificado e integrado SPEC-002, SPEC-003, SPEC-005, SPEC-006, SPEC-007, SPEC-008 y SPEC-009 sin cambiarla. La [guía de publicación](../../docs/development/release-process.md#versión) y el [registro de cambios](../../CHANGELOG.md) dicen que no se incrementa y el [roadmap](../roadmap.md) la lista como decisión pendiente del responsable. El responsable decidió el 2026-12-17 que cada especificación actualice la versión de forma proporcional.

No hay etiquetas de Git. `custodia update` distribuye lo que llega a `origin/main` y muestra los diez primeros caracteres del commit.

## Problema

La versión que muestra el producto no dice nada del contenido instalado: nueve cambios funcionales, correcciones y mejoras del proceso conviven bajo `2.0.0`. No existe una regla que vincule una especificación con un incremento, ni nada que compruebe que la versión, el registro de cambios y la documentación coinciden.

## Motivación

Que quien opera Custodia, o quien lee el registro de cambios, sepa qué entrega cada versión y cuánto cambió, y que esa información no dependa de la memoria de quien integra.

## Objetivos

- O1. Cada especificación verificada deja una versión SemVer proporcional a su tipo y a su efecto en la compatibilidad.
- O2. La versión de `core/common.py`, el registro de cambios, las cabeceras de las especificaciones y la documentación coinciden, y `./custodia test` lo comprueba.
- O3. Las especificaciones ya verificadas reciben su versión retroactiva y `VERSION` refleja el estado actual.

## Alcance

- La regla de incremento por tipo y su justificación, en el flujo de trabajo, la Definition of Done, la plantilla de especificación, la guía de publicación y las instrucciones de agentes.
- Los campos `Incremento` y `Versión` de la cabecera de `spec.md`.
- La estructura del registro de cambios por versión y su comprobación en `tests/test_docs.py`.
- La asignación retroactiva y la actualización de `VERSION` y de la documentación que la cita.

## Fuera de alcance

- Crear etiquetas de Git, releases o paquetes. Siguen requiriendo la autorización expresa del responsable (XI.4).
- Cambiar la versión de la constitución, que tiene su propio [versionado](../constitution.md#versionado) y su historial.
- Cambiar lo que hace `custodia update` o cómo identifica una instalación.
- Versionar los datos de proyectos gestionados o el contrato `custodia-sdd/1`.
- Que los cambios editoriales menores alteren la versión.

## Comportamiento existente relevante

- `core/httpd.py` muestra `VERSION` en el panel, en la respuesta de la API y en el mensaje de arranque. `core/update.py` no la usa.
- `tests/test_docs.py` interpreta la cabecera de `spec.md` (`HEADER_FIELDS`), el índice, las revisiones y los enlaces. No comprueba la versión del producto.
- La constitución define su versión (MAJOR, MINOR y PATCH) para sí misma. Esta especificación define la del producto, que es distinta.
- Los cambios editoriales menores no pasan por una especificación ni por una versión.

## Historias de usuario

- HU1. Como persona que opera Custodia, quiero que la versión instalada diga si recibí una corrección, una función nueva o un cambio incompatible, para decidir cuándo actualizar.
- HU2. Como responsable, quiero que cada especificación cierre con su versión y su entrada en el registro, para no reconstruirlo después.
- HU3. Como agente, quiero una regla sin ambigüedad sobre cuánto subir y cuándo, para aplicarla sin preguntar.

## Requisitos funcionales

- **SPEC-011-FR-001** (MUST) `VERSION` en `core/common.py` es una versión SemVer `MAJOR.MINOR.PATCH` y la única fuente de la versión del producto que muestran el panel, la API y la orden `serve`.
- **SPEC-011-FR-002** (MUST) La cabecera de cada `spec.md` no legada declara `- Incremento: MAJOR`, `MINOR` o `PATCH` desde su creación, y `- Versión: pendiente` hasta que se verifica.
- **SPEC-011-FR-003** (MUST) El incremento mínimo lo fija el tipo: Funcionalidad y Arquitectura son `MINOR`, y Corrección, Refactorización, Seguridad, Documentación y Proceso son `PATCH`.
- **SPEC-011-FR-004** (MUST) Una especificación puede declarar un incremento mayor que el de su tipo, justificado en su sección Compatibilidad. `MAJOR` solo se declara si rompe la compatibilidad de la CLI, la API, la configuración, los archivos de estado o `custodia-sdd/1`.
- **SPEC-011-FR-005** (MUST) El commit que registra la auditoría final `APPROVED` y pasa la especificación a `VERIFIED` aplica el incremento declarado a `VERSION` y escribe la versión resultante en `- Versión: X.Y.Z`, en el registro de cambios y en la documentación que cita la versión.
- **SPEC-011-FR-006** (MUST) `CHANGELOG.md` contiene una sección `## X.Y.Z · AAAA-MM-DD` por versión, ordenadas de la más reciente a la más antigua, con la especificación enlazada y sus commits, y la base `2.0.0` como la más antigua.
- **SPEC-011-FR-007** (MUST) `./custodia test` comprueba que `VERSION` es SemVer y coincide con la sección más reciente del registro, que cada especificación no legada `VERIFIED` declara incremento y versión y aparece en la sección de esa versión, que cada salto entre secciones consecutivas coincide con el incremento de su especificación y que `docs/reference/configuration.md` cita `VERSION`.
- **SPEC-011-FR-008** (MUST) Si al integrar una rama en `main` la versión de `main` cambió desde que la rama asignó la suya, la rama que se integra después recalcula su versión sobre la de `main` en un commit propio antes de integrarse, sin modificar las rondas de revisión ya emitidas.
- **SPEC-011-FR-009** (MUST) El flujo de trabajo, la Definition of Done, la plantilla de especificación, la guía de publicación y las instrucciones de agentes describen la regla, y la Definition of Done incluye la versión actualizada como criterio.
- **SPEC-011-FR-010** (MUST) Las especificaciones ya verificadas reciben su versión por orden de verificación: SPEC-002 y SPEC-003, legadas e implementadas en un único commit, `2.1.0`; SPEC-005 `2.1.1`; SPEC-006 `2.1.2`; SPEC-009 `2.2.0`; SPEC-007 `2.3.0`; SPEC-008 `2.4.0`. `VERSION` pasa a `2.4.0`.

## Requisitos no funcionales

- **SPEC-011-NFR-001** (MUST) El cambio de versión no modifica el comportamiento del supervisor: solo cambia el valor de la constante y su documentación, sin dependencias externas ni cambios en `custodia update`, el estado persistente o la API más allá del valor del campo `version`.

## Invariantes

- La versión solo sube, y solo en el commit de cierre de una especificación.
- Una especificación verificada tiene exactamente una versión, salvo las legadas SPEC-002 y SPEC-003, que comparten la `2.1.0`.
- `VERSION` es igual a la sección más reciente del registro de cambios.
- Un cambio editorial menor nunca altera la versión.

## Casos límite

- Una especificación `CANCELLED` o `SUPERSEDED` no declara versión ni aparece en el registro de versiones.
- Una especificación de tipo Funcionalidad que además rompe la compatibilidad declara `MAJOR` y lo justifica. `MAJOR` pone a cero `MINOR` y `PATCH`, y `MINOR` pone a cero `PATCH`.
- Dos ramas que se verifican en paralelo toman versiones consecutivas por orden de integración, según FR-008.
- Una especificación que vuelve de `VERIFIED` a revisión por un cambio sustancial conserva su versión ya publicada y el cambio se registra con una especificación nueva.

## Escenarios de error

- `VERSION` no coincide con el registro de cambios: `./custodia test` falla y nombra ambos valores.
- Una especificación `VERIFIED` sin incremento, sin versión o sin sección en el registro: la prueba falla y nombra la especificación.
- Un salto de versión que no coincide con el incremento declarado: la prueba falla y muestra la versión anterior, la esperada y la encontrada.

## Criterios de aceptación

- **SPEC-011-AC-001** (SPEC-011-FR-001) Given el código de `core/common.py`, When se lee `VERSION` y se consulta la API y el arranque de `serve`, Then es una cadena `X.Y.Z` y la API y el panel devuelven ese mismo valor.
- **SPEC-011-AC-002** (SPEC-011-FR-002) Given una `spec.md` no legada sin `Incremento`, o con un valor distinto de `MAJOR`, `MINOR` o `PATCH`, o `VERIFIED` con `Versión: pendiente`, When se ejecuta `./custodia test`, Then la prueba falla y nombra la especificación y el campo.
- **SPEC-011-AC-003** (SPEC-011-FR-003, SPEC-011-FR-004) Given una especificación de tipo Funcionalidad con `Incremento: PATCH`, una de tipo Corrección con `MINOR` sin justificación en Compatibilidad y una con `MAJOR` sin declarar una incompatibilidad, When se ejecuta `./custodia test`, Then fallan las tres, y pasan una Corrección con `PATCH`, una Funcionalidad con `MINOR` y una Corrección con `MINOR` justificada en Compatibilidad.
- **SPEC-011-AC-004** (SPEC-011-FR-005) Given una especificación aprobada por su auditoría final, When se cierra, Then el commit que la pasa a `VERIFIED` cambia a la vez `VERSION`, `- Versión`, `CHANGELOG.md` y `docs/reference/configuration.md`, y la nueva versión es la anterior más el incremento declarado.
- **SPEC-011-AC-005** (SPEC-011-FR-006) Given `CHANGELOG.md`, When se leen sus encabezados, Then cada versión tiene una sección `## X.Y.Z · AAAA-MM-DD` en orden descendente, la primera es `VERSION` y la última es `2.0.0`.
- **SPEC-011-AC-006** (SPEC-011-FR-007) Given un registro de pruebas con `VERSION` distinta de la sección más reciente, una versión sin su especificación, un salto de `2.1.1` a `2.3.0` para un incremento `MINOR` y una configuración que cita otra versión, When se ejecuta `./custodia test`, Then fallan los cuatro con el valor esperado y el encontrado, y el repositorio real pasa.
- **SPEC-011-AC-007** (SPEC-011-FR-008) Given `main` en `2.5.0`, alcanzada por otra rama, y una rama con una especificación `PATCH` que asignó `2.4.1` sobre `2.4.0`, When la rama se integra, Then recalcula su versión sobre la de `main` en un commit propio con la correspondencia `2.4.1` a `2.5.1`, el registro de cambios resultante pasa las comprobaciones de AC-006 y las rondas de revisión ya emitidas no cambian.
- **SPEC-011-AC-008** (SPEC-011-FR-009) Given los documentos citados en FR-009, When se leen, Then cada uno enlaza o repite la regla de FR-003 a FR-005, la Definition of Done lista la versión como criterio 13 y `./custodia test` comprueba sus enlaces.
- **SPEC-011-AC-009** (SPEC-011-FR-010) Given el repositorio tras la asignación retroactiva, When se lee `CHANGELOG.md`, `VERSION` y la cabecera de cada especificación verificada, Then las versiones son `2.1.0` para SPEC-002 y SPEC-003, `2.1.1`, `2.1.2`, `2.2.0`, `2.3.0` y `2.4.0` para SPEC-005, SPEC-006, SPEC-009, SPEC-007 y SPEC-008, y `VERSION` es `2.4.0`.
- **SPEC-011-AC-010** (SPEC-011-NFR-001) Given la suite completa con datos temporales, When se ejecuta `./custodia test`, Then pasa, el diff de `core/` se limita al valor de `VERSION`, y la respuesta de la API solo difiere en el campo `version`.

## Compatibilidad

Sin cambios incompatibles. El campo `version` de la API y el valor mostrado en el panel pasan de `2.0.0` a `2.4.0`. No hay consumidores internos que lo comparen: `core/update.py` no lo usa. La cabecera de `spec.md` gana dos campos que `tests/test_docs.py` interpreta, y las especificaciones existentes no legadas los reciben en la asignación retroactiva. La Definition of Done pasa de 12 a 13 criterios. La constitución no cambia: la regla vive en el flujo de trabajo.

## Aclaraciones

2026-12-17. Decisiones de esta redacción:

- **Autorización.** El responsable pidió el 2026-12-17 actualizar la versión de Custodia, que lleva en `2.0.0` desde hace tiempo, y que cada cambio de especificación la actualice de forma proporcional. No se necesita otra autorización: no se modifica la constitución, no se crean etiquetas y no se publica nada.
- **Qué es proporcional.** SemVer sobre el tipo de la especificación y su efecto en la compatibilidad. Los tipos de documentación y de proceso suben `PATCH` para que cada especificación deje rastro, aunque no cambien el producto.
- **Cuándo sube.** En el commit de cierre (`VERIFIED`), no al empezar ni durante las tareas, para que una especificación que se cancela no deje versiones huecas.
- **Cambios editoriales.** No suben la versión, porque no pasan por una especificación. Es una decisión de esta redacción que el responsable puede revertir.
- **Versión retroactiva.** Se ordena por el commit de la auditoría final: SPEC-005 y SPEC-006 (2026-12-15), SPEC-009, SPEC-007 y SPEC-008 (2026-12-17). SPEC-002 y SPEC-003 se implementaron el 2026-12-14 en un único commit y comparten versión. SPEC-001 forma parte de la base `2.0.0`. SPEC-004 y SPEC-010 no están verificadas y no tienen versión.
- **Constitución.** Su versión `1.0.0` es independiente de la del producto.

## Suposiciones

- Los consumidores de la versión (panel, API, `serve`) leen la constante y no la interpretan. Se confirmará con `grep` en la tarea T002.
- Ninguna prueba existente depende del valor `2.0.0`. Se confirmará con la suite completa.

## Criterios de éxito

`VERSION` vale `2.4.0`, cada especificación verificada tiene su versión en el registro y en su cabecera, y `./custodia test` falla si la versión, el registro, las cabeceras y la documentación dejan de coincidir.
