# SPEC-011 · Versionado coherente de Custodia

- Identificador: SPEC-011
- Estado: CHANGES_REQUESTED
- Tipo: Proceso
- Creada: 2026-12-17
- Dependencias: ninguna
- Relacionadas: SPEC-004, SPEC-005, SPEC-010
- Incremento: PATCH
- Versión: pendiente

## Contexto

La constante `VERSION` de [`core/common.py`](../../core/common.py) vale `2.0.0`, el valor del commit de publicación del 2026-12-13 (`065e121`). El panel (`/api/state` y `/api/ping`), la orden `serve` y [`docs/reference/configuration.md`](../../docs/reference/configuration.md) la muestran o documentan. Desde ese commit se integraron SPEC-001 (`e9d24eb`) y la orden `custodia update` (`6041679`), SPEC-002 y SPEC-003 (`b15dae7`), SPEC-005, SPEC-006, SPEC-007, SPEC-008 y SPEC-009 sin cambiarla. La [guía de publicación](../../docs/development/release-process.md#versión) y el [registro de cambios](../../CHANGELOG.md) dicen que no se incrementa, y el [roadmap](../roadmap.md) la lista como decisión pendiente. El responsable decidió el 2026-12-17 que cada especificación actualice la versión de forma proporcional.

No hay etiquetas de Git. `custodia update` distribuye lo que llega a `origin/main`.

**Versión** significa en esta especificación la del producto, la constante `VERSION`. La de la constitución es otra, con su propio [versionado](../constitution.md#versionado). **Legada** es una especificación sin `spec.md`, en el formato anterior a la adopción del flujo.

## Problema

La versión que muestra el producto no dice nada del contenido instalado: nueve cambios conviven bajo `2.0.0`. No existe una regla que vincule una especificación con un incremento, ni nada que compruebe que la versión, el registro de cambios y la documentación coinciden.

## Motivación

Que quien opera Custodia, o quien lee el registro de cambios, sepa qué entrega cada versión y cuánto cambió, y que esa información no dependa de la memoria de quien integra.

## Objetivos

- O1. Cada especificación deja una versión SemVer proporcional a su tipo y a su efecto en la compatibilidad.
- O2. La versión de `core/common.py`, el registro de cambios, las cabeceras de las especificaciones y la documentación coinciden, y `./custodia test` lo comprueba.
- O3. Los cambios ya integrados reciben su versión retroactiva y `VERSION` refleja el estado actual.

## Alcance

- La regla de incremento por tipo y su justificación, en el flujo de trabajo, la Definition of Done, la plantilla de especificación, la guía de publicación y las instrucciones de agentes.
- Los campos `Incremento` y `Versión` de la cabecera de `spec.md` y la estructura del registro de cambios por versión.
- Las comprobaciones en `tests/test_docs.py` y una prueba del valor devuelto por la API.
- La asignación retroactiva y la actualización de `VERSION` y de la documentación que la cita.

## Fuera de alcance

- Crear etiquetas de Git, releases o paquetes. Siguen requiriendo la autorización expresa del responsable (XI.4).
- Cambiar la versión de la constitución ni su historial.
- Cambiar lo que hace `custodia update` o cómo identifica una instalación.
- Versionar los datos de proyectos gestionados o el contrato `custodia-sdd/1`.
- Que los cambios editoriales menores alteren la versión.
- Modificar los informes de revisión ya emitidos ni los registros históricos de validación.

## Comportamiento existente relevante

- `core/httpd.py` incluye `VERSION` en `/api/state`, en `/api/ping` y en el mensaje de arranque. `web/app.js` muestra el campo `version`. `core/update.py` no la usa.
- `tests/test_docs.py` interpreta la cabecera de `spec.md` (`HEADER_FIELDS`, `check_header`), el índice, las tareas y las revisiones. No comprueba la versión del producto.
- La [política de QA](../qa-policy.md) solo admite como cambios administrativos del commit de registro el estado, la casilla, `Commit`, `QA` y el índice. El commit que pide la auditoría final, en cambio, forma parte del trabajo auditado.
- Los cambios editoriales menores no pasan por una especificación ni por una versión.
- Las especificaciones legadas no tienen cabecera con `Incremento`.

## Historias de usuario

- HU1. Como persona que opera Custodia, quiero que la versión instalada diga si recibí una corrección, una función nueva o un cambio incompatible, para decidir cuándo actualizar.
- HU2. Como responsable, quiero que cada especificación cierre con su versión y su entrada en el registro, para no reconstruirlo después.
- HU3. Como agente, quiero una regla sin ambigüedad sobre cuánto subir y cuándo, para aplicarla sin preguntar.

## Requisitos funcionales

- **SPEC-011-FR-001** (MUST) `VERSION` en `core/common.py` es una versión SemVer `MAJOR.MINOR.PATCH` y la única fuente de la versión del producto que muestran el panel, la API y la orden `serve`.
- **SPEC-011-FR-002** (MUST) La cabecera de cada `spec.md` declara `- Incremento: MAJOR`, `MINOR` o `PATCH` desde su creación.
- **SPEC-011-FR-003** (MUST) La cabecera declara `- Versión: pendiente` hasta que la especificación pasa a `IN_FINAL_REVIEW` y `- Versión: X.Y.Z` desde entonces. Una especificación `CANCELLED` no declara versión numérica.
- **SPEC-011-FR-004** (MUST) El incremento no es inferior al que fija el tipo: Funcionalidad y Arquitectura son `MINOR`, y Corrección, Refactorización, Seguridad, Documentación y Proceso son `PATCH`.
- **SPEC-011-FR-005** (MUST) Un incremento superior al del tipo lleva en la sección Compatibilidad la línea `- Incremento justificado: motivo`, y `MAJOR` lleva además la línea `- Incompatibilidad: contrato afectado` que cita la CLI, la API, la configuración, los archivos de estado o `custodia-sdd/1`.
- **SPEC-011-FR-006** (MUST) El commit que pasa la especificación a `IN_FINAL_REVIEW` aplica el incremento a `VERSION`, escribe `- Versión: X.Y.Z` en la cabecera, añade la sección al registro de cambios y actualiza el valor de `docs/reference/configuration.md`, de modo que la auditoría final revisa la versión como parte de lo auditado.
- **SPEC-011-FR-007** (MUST) Si la auditoría pide cambios, la versión asignada se conserva. Si la especificación se cancela después de asignarla, un commit propio restaura `VERSION`, retira la sección y la cabecera y deja `- Versión: pendiente`.
- **SPEC-011-FR-008** (MUST) `CHANGELOG.md` contiene una sección `## X.Y.Z · AAAA-MM-DD` por versión, ordenadas de la más reciente a la más antigua. Cada una declara su incremento en la línea `Incremento: MAJOR`, `MINOR` o `PATCH.` y enlaza sus especificaciones, y la base `2.0.0` es la más antigua y no declara incremento. La fecha es la del commit que asigna la versión.
- **SPEC-011-FR-009** (MUST) `./custodia test` falla si `VERSION` no es SemVer o no coincide con la sección más reciente del registro, y nombra ambos valores.
- **SPEC-011-FR-010** (MUST) `./custodia test` falla si una especificación no legada en `IN_FINAL_REVIEW` o `VERIFIED` carece de versión numérica o de sección en el registro, si una sección cita una especificación cuya versión es otra, o si una especificación en otro estado declara versión numérica.
- **SPEC-011-FR-011** (MUST) `./custodia test` falla si las secciones del registro no están en orden estrictamente descendente o repiten versión, y si el salto entre dos secciones consecutivas no coincide con el incremento declarado en la más nueva, con `MAJOR` poniendo a cero `MINOR` y `PATCH` y `MINOR` poniendo a cero `PATCH`.
- **SPEC-011-FR-012** (MUST) `./custodia test` falla si el incremento de una especificación es inferior al de su tipo o si falta alguna de las líneas de justificación de FR-005, y si `docs/reference/configuration.md` cita una versión distinta de `VERSION`.
- **SPEC-011-FR-013** (MUST) El flujo de trabajo establece que, si al integrar una rama en `main` la versión de `main` cambió desde que la rama asignó la suya, la rama que se integra después recalcula su versión sobre la de `main` en un commit propio que declara la correspondencia entre versiones, sin modificar las rondas de revisión ya emitidas.
- **SPEC-011-FR-014** (MUST) El flujo de trabajo, la plantilla de especificación, la guía de publicación y las instrucciones de agentes describen la regla de versionado, y ninguno afirma ya que la versión no se incrementa.
- **SPEC-011-FR-015** (MUST) La Definition of Done incluye como criterio 13 que la versión esté asignada y coherente con el registro.
- **SPEC-011-FR-016** (MUST) El repositorio recibe la asignación retroactiva por orden de integración: `2.1.0` para SPEC-001 y la orden `custodia update`, `2.2.0` para SPEC-002 y SPEC-003, `2.2.1` para SPEC-005, `2.2.2` para SPEC-006, `2.3.0` para SPEC-009, `2.4.0` para SPEC-007 y `2.5.0` para SPEC-008, y `VERSION` pasa a `2.5.0`.

## Requisitos no funcionales

- **SPEC-011-NFR-001** (MUST) El cambio de versión no modifica el comportamiento del supervisor: solo cambia el valor de la constante y su documentación, sin dependencias externas ni cambios en `custodia update`, el estado persistente o la API más allá del valor del campo `version`.

## Invariantes

- La versión solo sube, y solo en el commit de convergencia de una especificación, salvo la asignación retroactiva de FR-016.
- Una especificación tiene como mucho una versión. Las legadas y los cambios sin especificación comparten sección con quien se integró en la misma fecha, como en `2.1.0` y `2.2.0`.
- `VERSION` es igual a la sección más reciente del registro.
- Un cambio editorial menor nunca altera la versión.
- Las rondas de revisión emitidas no se modifican.

## Casos límite

- Una especificación `VERIFIED` que pasa a `SUPERSEDED` conserva su versión y su sección.
- Una especificación `CANCELLED` o `SUPERSEDED` que nunca llegó a `IN_FINAL_REVIEW` no tiene versión ni sección.
- Una especificación de tipo Funcionalidad que además rompe la compatibilidad declara `MAJOR` y lo justifica.
- Una rama creada antes de que esta regla exista adquiere `Incremento` en su siguiente commit de especificación y su versión en la convergencia.
- Dos ramas que convergen en paralelo toman versiones consecutivas por orden de integración, según FR-013.
- Un cambio sin especificación que ya está integrado, como `custodia update` en `2.1.0`, solo existe en la asignación retroactiva.

## Escenarios de error

- `VERSION` no coincide con el registro de cambios: la suite falla y nombra ambos valores.
- Una especificación en convergencia sin versión, con versión sin sección o con una sección que cita otra versión: la suite falla y nombra la especificación.
- Un salto de versión que no coincide con el incremento declarado: la suite falla y muestra la versión anterior, la esperada y la encontrada.
- Un incremento inferior al del tipo o una justificación ausente: la suite falla y nombra la especificación y la línea que falta.

## Criterios de aceptación

- **SPEC-011-AC-001** (SPEC-011-FR-001) Given el código de `core/common.py`, When se lee `VERSION` y se consultan `/api/state` y `/api/ping` en una prueba, Then es una cadena `X.Y.Z` y ambas respuestas contienen ese mismo valor.
- **SPEC-011-AC-002** (SPEC-011-FR-002) Given una `spec.md` no legada sin `Incremento` o con un valor distinto de `MAJOR`, `MINOR` y `PATCH`, When se ejecuta la suite documental, Then falla y nombra la especificación y el campo, y una con `MINOR` pasa.
- **SPEC-011-AC-003** (SPEC-011-FR-003) Given especificaciones en `DRAFT` con `Versión: 2.5.1`, en `IN_FINAL_REVIEW` con `Versión: pendiente` y `CANCELLED` con una versión numérica, When se ejecuta la suite documental, Then fallan las tres, y pasan una `DRAFT` con `pendiente` y una `VERIFIED` con su versión.
- **SPEC-011-AC-004** (SPEC-011-FR-004, SPEC-011-FR-005) Given una Funcionalidad con `Incremento: PATCH`, una Corrección con `MINOR` sin línea `Incremento justificado`, una con `MAJOR` sin línea `Incompatibilidad` y una cuya Compatibilidad solo dice «Sin cambios incompatibles», When se ejecuta la suite documental, Then fallan las cuatro, y pasan una Funcionalidad con `MINOR`, una Corrección con `MINOR` y su línea de justificación y una con `MAJOR` con las dos líneas.
- **SPEC-011-AC-005** (SPEC-011-FR-006) Given el commit que pasa una especificación a `IN_FINAL_REVIEW`, When se compara con su padre, Then el diff cambia a la vez `VERSION`, `- Versión`, la sección del registro y el valor de `configuration.md`, y la nueva versión es la anterior más el incremento declarado.
- **SPEC-011-AC-006** (SPEC-011-FR-007) Given una especificación con versión asignada cuya auditoría pide cambios, When se corrige y se vuelve a pedir la auditoría, Then conserva la misma versión y sección. Given la misma especificación cancelada, When se registra la cancelación, Then un commit restaura `VERSION`, retira la sección y la cabecera vuelve a `pendiente`.
- **SPEC-011-AC-007** (SPEC-011-FR-008) Given `CHANGELOG.md`, When la suite lo analiza, Then cada versión tiene una sección `## X.Y.Z · AAAA-MM-DD` con su línea de incremento y sus enlaces, en orden descendente, y la última es `2.0.0` sin línea de incremento.
- **SPEC-011-AC-008** (SPEC-011-FR-009) Given un repositorio sintético con `VERSION` `2.5.1` y la sección más reciente `2.5.0`, y otro con `VERSION` `2.5`, When se ejecuta la suite documental, Then fallan con los dos valores en el mensaje, y el repositorio real pasa.
- **SPEC-011-AC-009** (SPEC-011-FR-010) Given una especificación `VERIFIED` sin sección, una sección que cita una especificación con otra versión y una especificación `IN_PROGRESS` con versión numérica, When se ejecuta la suite documental, Then fallan las tres con el nombre de la especificación.
- **SPEC-011-AC-010** (SPEC-011-FR-011) Given un registro con `2.1.1` seguido de `2.3.0` y un incremento `MINOR`, otro con dos secciones `2.2.0`, otro desordenado y otro con `MAJOR` que no pone a cero `MINOR`, When se ejecuta la suite documental, Then fallan los cuatro con la versión anterior, la esperada y la encontrada, y pasa una secuencia válida `2.1.1`, `2.2.0`, `3.0.0`.
- **SPEC-011-AC-011** (SPEC-011-FR-012) Given una `configuration.md` que cita `2.0.0` con `VERSION` `2.5.0`, When se ejecuta la suite documental, Then falla con los dos valores, y pasa cuando coinciden.
- **SPEC-011-AC-012** (SPEC-011-FR-013) Given el flujo de trabajo, When se lee su sección de versionado, Then describe el recálculo en un commit propio con la correspondencia, por ejemplo de `2.5.2` a `2.6.1`, y la suite falla si tras integrar dos secciones repiten versión.
- **SPEC-011-AC-013** (SPEC-011-FR-014, SPEC-011-FR-015) Given los documentos citados, When se leen y se ejecuta la suite documental, Then cada uno enlaza o repite la regla, ninguno dice que la versión no se incrementa, la Definition of Done lista 13 criterios con la versión como criterio 13 y los enlaces resuelven.
- **SPEC-011-AC-014** (SPEC-011-FR-016) Given el repositorio tras la asignación retroactiva, When se lee `CHANGELOG.md`, `VERSION` y las cabeceras, Then las secciones y versiones son `2.1.0`, `2.2.0`, `2.2.1`, `2.2.2`, `2.3.0`, `2.4.0` y `2.5.0` en el orden de FR-016, las cabeceras de SPEC-005 a SPEC-009 llevan su versión y `VERSION` es `2.5.0`.
- **SPEC-011-AC-015** (SPEC-011-NFR-001) Given la suite completa con datos temporales, When se ejecuta `./custodia test`, Then pasa, `git diff --stat core/` muestra solo el valor de `VERSION`, y las respuestas de `/api/state` y `/api/ping` solo difieren de las anteriores en el valor de `version`.

## Compatibilidad

Sin cambios incompatibles. Tras la asignación retroactiva, el campo `version` de la API y el valor del panel pasan de `2.0.0` a `2.5.0`, y a `2.5.1` al cerrar esta especificación. No hay consumidores internos que lo comparen: `core/update.py` no lo usa. La cabecera de `spec.md` gana dos campos, que las especificaciones no legadas reciben en la asignación retroactiva. La Definition of Done pasa de 12 a 13 criterios. La constitución no cambia: la regla vive en el flujo de trabajo.


## Aclaraciones

2026-12-17. Decisiones de esta redacción:

- **Autorización.** El responsable pidió actualizar la versión de Custodia, que lleva en `2.0.0` desde hace tiempo, y que cada cambio de especificación la actualice de forma proporcional. El 2026-12-17 confirmó expresamente tres reglas de esta redacción: los tipos Proceso y Documentación suben `PATCH`, los cambios editoriales menores no suben la versión y la versión retroactiva se asigna por orden de integración con la base `2.0.0` en el commit de publicación. No se modifica la constitución, no se crean etiquetas y no se publica nada.
- **Qué es proporcional.** SemVer sobre el tipo de la especificación y su efecto en la compatibilidad. SPEC-006 recibe `PATCH` por ser una Corrección, aunque añadió comportamiento visible compatible: el tipo manda.
- **Cuándo se asigna.** En el commit de convergencia que pasa a `IN_FINAL_REVIEW`, no al cerrar. Así la auditoría final revisa la versión como parte del trabajo auditado y el commit de registro de `VERIFIED` conserva su carácter administrativo. La versión se conserva si la auditoría pide cambios y se retira si la especificación se cancela, de modo que no queden versiones huecas.
- **Versión retroactiva.** La base `2.0.0` es el commit `065e121`. Después se integraron SPEC-001 y la orden `custodia update` (2026-12-13, `2.1.0`), SPEC-002 y SPEC-003 (2026-12-14, `b15dae7`, `2.2.0`), SPEC-005 y SPEC-006 (2026-12-15, `2.2.1` y `2.2.2`) y SPEC-009, SPEC-007 y SPEC-008 (2026-12-17, por el orden de sus auditorías finales, `2.3.0`, `2.4.0` y `2.5.0`). SPEC-004 y SPEC-010 no están verificadas. Las secciones legadas declaran su propio incremento en el registro porque no tienen cabecera.
- **Limitación.** El recálculo al integrar ramas paralelas (FR-013) es procedimental: la suite solo detecta sus consecuencias, versiones repetidas o saltos incoherentes.
- **Registros históricos.** El recuento de 12 criterios de la Definition of Done del registro de validación de SPEC-005 se conserva y se añade una nota fechada, porque ese registro documenta lo verificado entonces.

## Suposiciones

- Los consumidores de la versión (panel, API, `serve`) leen la constante y no la interpretan. Se confirma en T002 con `grep`.
- Ninguna prueba existente depende del valor `2.0.0`. Se confirma con la suite completa.

## Criterios de éxito

Tras T002, `VERSION` vale `2.5.0` y cada especificación verificada tiene su versión en el registro y en su cabecera. Al cerrar esta especificación pasa a `2.5.1`. `./custodia test` falla si la versión, el registro, las cabeceras y la documentación dejan de coincidir.
