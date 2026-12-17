# SPEC-011 · Versionado coherente de Custodia

- Identificador: SPEC-011
- Estado: IN_SPEC_REVIEW
- Tipo: Proceso
- Creada: 2026-12-17
- Dependencias: ninguna
- Relacionadas: SPEC-004, SPEC-005, SPEC-006, SPEC-007, SPEC-008, SPEC-009, SPEC-010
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

- La regla de incremento por tipo y su justificación, en el flujo de trabajo, la Definition of Done, la plantilla de especificación, la guía de publicación y las instrucciones de agentes. La política de QA especifica qué ajustes de versión son administrativos.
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
- **SPEC-011-FR-003** (MUST) La cabecera declara `- Versión: pendiente` hasta la primera convergencia y `- Versión: X.Y.Z` tras asignarla. Las transiciones posteriores conservan la asignación y su sección, incluido el regreso a revisión de especificación. El recálculo de FR-013 actualiza el número de la asignación y la cancelación vuelve a `pendiente`.
- **SPEC-011-FR-004** (MUST) El incremento mínimo es `MINOR` para Funcionalidad y Arquitectura, y `PATCH` para Corrección, Refactorización, Seguridad, Documentación y Proceso. Cualquier cambio incompatible en un contrato de Custodia exige `MAJOR`, con independencia del tipo.
- **SPEC-011-FR-005** (MUST) En Compatibilidad, un incremento superior al mínimo lleva la línea no vacía `- Incremento justificado: motivo`. `MAJOR` exige también la línea no vacía `- Incompatibilidad: contrato afectado`, que identifica la CLI, la API, la configuración, los archivos de estado o `custodia-sdd/1`. QA contrasta la declaración con el contrato y el cambio en la revisión de especificación y en la auditoría final.
- **SPEC-011-FR-006** (MUST) Cuando la especificación pasa por primera vez a `IN_FINAL_REVIEW`, el commit de convergencia aplica el incremento a `VERSION`, escribe `- Versión: X.Y.Z` en la cabecera, añade la sección al registro de cambios y actualiza `docs/reference/configuration.md`. La auditoría final revisa ese diff. Una convergencia posterior reutiliza la asignación vigente, con el número resultante de cualquier recálculo de FR-013.
- **SPEC-011-FR-007** (MUST) El commit que registra `CANCELLED` elimina la sección de la versión asignada, devuelve la cabecera a `- Versión: pendiente` y recalcula, según FR-013, las versiones posteriores en ese mismo commit. Sin versiones posteriores, restaura la anterior. En ambos casos sincroniza `VERSION` y `docs/reference/configuration.md` con la sección más reciente resultante.
- **SPEC-011-FR-008** (MUST) `CHANGELOG.md` contiene una sección `## X.Y.Z · AAAA-MM-DD` por versión en orden descendente. Las secciones nuevas llevan la fecha del commit de primera convergencia y la conservan al integrar o recalcular. Las secciones retroactivas llevan la fecha histórica de integración. Salvo la base `2.0.0`, cada sección contiene exactamente una línea `- Incremento: MAJOR`, `- Incremento: MINOR` o `- Incremento: PATCH` y una línea `- Especificaciones: SPEC-NNN`, con uno o más identificadores sin Markdown separados por coma y espacio. Los enlaces a sus especificaciones van en el texto de la sección. La suite reconoce las referencias únicamente por esa línea. La base carece de ambas líneas.
- **SPEC-011-FR-009** (MUST) `./custodia test` falla si `VERSION` no es SemVer o no coincide con la sección más reciente del registro, y nombra ambos valores.
- **SPEC-011-FR-010** (MUST) `./custodia test` exige versión numérica a las especificaciones en `IN_FINAL_REVIEW` y `VERIFIED`, y `pendiente` a las que están en `DRAFT` o `CANCELLED`. Para `IN_PROGRESS`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `BLOCKED` y `SUPERSEDED` admite ambos valores. Toda versión numérica debe corresponder a la sección que cita la especificación y toda cita de una no legada debe coincidir con su cabecera. La suite admite conservar los informes históricos de auditoría final tras volver a revisión de especificación con una versión y su sección. En `DRAFT`, o en una especificación anterior a la implementación que sigue sin versión, mantiene el rechazo de una auditoría prematura.
- **SPEC-011-FR-011** (MUST) `./custodia test` falla si las secciones del registro no están en orden estrictamente descendente o repiten versión, y si el salto entre dos secciones consecutivas no coincide con el incremento declarado en la más nueva, con `MAJOR` poniendo a cero `MINOR` y `PATCH` y `MINOR` poniendo a cero `PATCH`.
- **SPEC-011-FR-012** (MUST) `./custodia test` falla si el incremento de una especificación es inferior al de su tipo, si le falta la línea `- Incremento justificado:` o `- Incompatibilidad:` que exige FR-005, o si esas líneas están vacías.
- **SPEC-011-FR-013** (MUST) El flujo de trabajo establece los recálculos de la tabla siguiente. Cada uno registra la correspondencia de versiones en el mensaje del commit y sincroniza los metadatos del registro, las cabeceras afectadas, `VERSION` y la configuración. Las fechas, los textos de las secciones vigentes y los informes de revisión se conservan.
- **SPEC-011-FR-014** (MUST) El flujo de trabajo, la plantilla de especificación, la guía de publicación y las instrucciones de agentes describen la regla de versionado, y ninguno afirma ya que la versión no se incrementa.
- **SPEC-011-FR-015** (MUST) La Definition of Done incluye como criterio 13 que la versión esté asignada y coherente con el registro.
- **SPEC-011-FR-016** (MUST) El repositorio recibe la asignación retroactiva por orden de integración: `2.1.0` para SPEC-001 y la orden `custodia update`, `2.2.0` para SPEC-002 y SPEC-003, `2.2.1` para SPEC-005, `2.2.2` para SPEC-006, `2.3.0` para SPEC-009, `2.4.0` para SPEC-007 y `2.5.0` para SPEC-008, y `VERSION` pasa a `2.5.0`.
- **SPEC-011-FR-017** (MUST) `./custodia test` falla si el incremento de la cabecera de una especificación difiere de la línea `- Incremento:` de la sección del registro que la cita, y nombra ambos valores.
- **SPEC-011-FR-018** (MUST) `./custodia test` falla si `docs/reference/configuration.md` cita una versión distinta de `VERSION`, y nombra ambos valores.
- **SPEC-011-FR-019** (MUST) La [política de QA](../qa-policy.md) declara administrativos los recálculos de FR-013 que únicamente renumeran una asignación con su incremento intacto, la retirada de la sección cancelada de FR-007 y la migración de cabeceras de FR-016. El permiso cubre la constante, el valor de configuración, los campos de versión de las cabeceras y los números de versión de los encabezados del registro afectados. Se preserva el resto de cada sección vigente. La primera asignación se audita con el commit de convergencia. Una especificación reabierta que cambia su incremento vuelve a revisión de especificación y su próxima auditoría final incluye el diff del recálculo.

| Cuándo se recalcula (FR-013) | Base e incrementos | Commit |
| --- | --- | --- |
| La versión de `main` avanzó desde la asignación en la rama | Sobre la versión actual de `main`, reaplicar los incrementos de la rama del más antiguo al más reciente | Commit propio de recálculo al integrar |
| La cancelación de una asignación deja secciones posteriores | Sobre la sección inmediatamente anterior a la retirada, reaplicar los incrementos posteriores del más antiguo al más reciente | Commit de cancelación |
| Una especificación reabierta tras su primera auditoría cambia su incremento antes de completarse | Sobre la sección inmediatamente anterior a la afectada, aplicar el incremento nuevo y reaplicar los posteriores del más antiguo al más reciente | Mismo commit que cambia `Incremento` en la cabecera y el registro y somete el cambio a revisión de especificación |

## Requisitos no funcionales

- **SPEC-011-NFR-001** (MUST) El cambio de versión no modifica el comportamiento del supervisor: solo cambia el valor de la constante y su documentación, sin dependencias externas ni cambios en `custodia update`, el estado persistente o la API más allá del valor del campo `version`.

## Invariantes

- La versión solo sube, y solo en el commit de convergencia de una especificación, salvo la asignación retroactiva de FR-016 y la retirada o el recálculo de FR-007 y FR-013.
- Una especificación tiene como mucho una versión. Las legadas y los cambios sin especificación comparten sección con quien se integró en la misma fecha, como en `2.1.0` y `2.2.0`.
- `VERSION` es igual a la sección más reciente del registro.
- Un cambio editorial menor nunca altera la versión.
- Las rondas de revisión emitidas no se modifican.

## Casos límite

- Una especificación `IN_FINAL_REVIEW` o `VERIFIED` que pasa a `SUPERSEDED`, o una `IN_FINAL_REVIEW` que pasa a `IN_PROGRESS` o `BLOCKED`, conserva su versión y su sección.
- Si tras una auditoría rechazada hay que revisar requisitos, la versión y las rondas anteriores se conservan al volver a `IN_SPEC_REVIEW` y durante `CHANGES_REQUESTED` y `READY`. Una especificación que recorre esos estados por primera vez declara `pendiente`.
- Una especificación que vuelve a `IN_FINAL_REVIEW` conserva la asignación vigente. Si la reapertura cambió su incremento, la segunda convergencia parte de la versión recalculada y el auditor revisa ese ajuste junto con la implementación.
- Una especificación `CANCELLED` que nunca llegó a `IN_FINAL_REVIEW` no tiene versión ni sección, y una `SUPERSEDED` que nunca llegó puede declarar `pendiente`.
- Una Corrección o Funcionalidad que rompe un contrato declara `MAJOR` e identifica el contrato afectado.
- Una rama creada antes de que esta regla exista adquiere `Incremento` en su siguiente commit de especificación y su versión en la convergencia.
- Dos ramas que convergen en paralelo toman versiones consecutivas por orden de integración, según FR-013.
- Un cambio sin especificación que ya está integrado, como `custodia update` en `2.1.0`, solo existe en la asignación retroactiva.

## Escenarios de error

- `VERSION` no coincide con el registro de cambios: la suite falla y nombra ambos valores.
- Una especificación en convergencia sin versión, con versión sin sección, con una sección que cita otra versión o con una cabecera que difiere de su sección: la suite falla y nombra la especificación.
- Un salto de versión que no coincide con el incremento declarado: la suite falla y muestra la versión anterior, la esperada y la encontrada.
- Un incremento inferior al del tipo o una justificación ausente o vacía: la suite falla y nombra la especificación y la línea que falta.

## Criterios de aceptación

- **SPEC-011-AC-001** (SPEC-011-FR-001) Given el código de `core/common.py`, When se lee `VERSION` y se consultan `/api/state` y `/api/ping` en una prueba, Then es una cadena `X.Y.Z` y ambas respuestas contienen ese mismo valor.
- **SPEC-011-AC-002** (SPEC-011-FR-002) Given una `spec.md` no legada sin `Incremento` o con un valor distinto de `MAJOR`, `MINOR` y `PATCH`, When se ejecuta la suite documental, Then falla y nombra la especificación y el campo, y una con `MINOR` pasa.
- **SPEC-011-AC-003** (SPEC-011-FR-003, SPEC-011-FR-010) Given ejemplos `DRAFT` y `CANCELLED` con versión y `IN_FINAL_REVIEW` con `pendiente`, When se ejecuta la suite documental, Then fallan. Pasan una `DRAFT` con `pendiente`, una `VERIFIED` con su versión y los ejemplos `IN_PROGRESS`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED` y `READY` que conservan versión, sección e informe de una auditoría anterior.
- **SPEC-011-AC-004** (SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-012) Given una Funcionalidad con `PATCH` y ejemplos con incrementos superiores al tipo cuyas líneas de justificación o incompatibilidad faltan o están vacías, When se ejecuta la suite documental, Then fallan con el motivo. Pasan una Funcionalidad con `MINOR`, una Corrección con `MINOR` justificada y una Corrección con `MAJOR` y ambas líneas no vacías.
- **SPEC-011-AC-005** (SPEC-011-FR-006) Given la sección Versionado del flujo, When se lee el procedimiento de convergencia, Then exige actualizar juntos la constante, la cabecera, el registro y la configuración en la primera transición a `IN_FINAL_REVIEW`. La Definition of Done exige al auditor comprobar ese commit y cualquier recálculo por cambio de incremento antes de volver a converger.
- **SPEC-011-AC-006** (SPEC-011-FR-007) Given la sección Versionado del flujo, When se lee el procedimiento de cancelación, Then describe en un único commit la retirada y la sincronización de los artefactos, con un ejemplo de retirada de la última versión y otro que recalcula una versión posterior.
- **SPEC-011-AC-007** (SPEC-011-FR-008) Given el registro tras T002, When se inspeccionan sus secciones, Then cada una tiene el encabezado con su fecha histórica y las dos líneas de metadatos con el formato y el orden prescritos. La base `2.0.0` figura al final sin esas líneas, y las demás secciones enlazan en su texto las especificaciones que incluyen.
- **SPEC-011-AC-008** (SPEC-011-FR-009) Given un repositorio sintético con `VERSION` `2.5.1` y la sección más reciente `2.5.0`, y otro con `VERSION` `2.5`, When se ejecuta la suite documental, Then fallan con los dos valores en el mensaje, y el repositorio real pasa.
- **SPEC-011-AC-009** (SPEC-011-FR-010) Given una especificación `VERIFIED` sin sección, una sección que cita una especificación cuya cabecera declara otra versión y una especificación `IN_PROGRESS` cuya versión numérica carece de sección, When se ejecuta la suite documental, Then fallan los tres casos con el nombre de la especificación.
- **SPEC-011-AC-010** (SPEC-011-FR-011) Given un registro con `2.1.1` seguido de `2.3.0` y un incremento `MINOR`, otro con dos secciones `2.2.0`, otro desordenado y otro con `MAJOR` que no pone a cero `MINOR`, When se ejecuta la suite documental, Then fallan los cuatro con la versión anterior, la esperada y la encontrada, y pasa una secuencia válida `2.1.1`, `2.2.0`, `3.0.0`.
- **SPEC-011-AC-011** (SPEC-011-FR-018) Given una `configuration.md` que cita `2.0.0` con `VERSION` `2.5.0`, When se ejecuta la suite documental, Then falla con los dos valores, y pasa cuando coinciden.
- **SPEC-011-AC-012** (SPEC-011-FR-013) Given versiones de partida distintas en la rama y en `main`, When se lee el ejemplo de integración del flujo, Then explica desde qué versión se reaplican los incrementos y exige un commit que documente la correspondencia, por ejemplo de `2.5.2` a `2.6.1`, preservando las fechas, las descripciones y los informes.
- **SPEC-011-AC-013** (SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-014, SPEC-011-FR-015, SPEC-011-FR-019) Given los documentos citados, When se leen y se ejecuta la suite documental vigente, Then cada uno enlaza o describe la regla, los enlaces resuelven, la Definition of Done exige que el auditor compruebe la versión y la política de QA limita las excepciones de invalidación a FR-019. El flujo y la plantilla exigen `MAJOR` para una Corrección incompatible e indican quién contrasta el contrato.
- **SPEC-011-AC-014** (SPEC-011-FR-016) Given el repositorio tras la asignación retroactiva, When se lee `CHANGELOG.md`, `VERSION` y las cabeceras, Then las secciones y versiones son `2.1.0`, `2.2.0`, `2.2.1`, `2.2.2`, `2.3.0`, `2.4.0` y `2.5.0` en el orden de FR-016, las cabeceras de SPEC-005 a SPEC-009 llevan su versión y `VERSION` es `2.5.0`.
- **SPEC-011-AC-015** (SPEC-011-NFR-001) Given una misma instancia HTTP con una instantánea sintética fija, When una prueba consulta ambas rutas con el valor anterior `2.0.0` sustituido temporalmente en `core.httpd.VERSION` y con el valor efectivo, Then las respuestas coinciden al quitar el campo `version`. Además, `./custodia test` pasa y el diff textual de `core/` solo modifica la asignación de `VERSION`.
- **SPEC-011-AC-016** (SPEC-011-FR-017) Given una especificación `Incremento: MINOR` cuya sección del registro dice `- Incremento: PATCH`, When se ejecuta la suite documental, Then falla con ambos valores y el nombre de la especificación, y pasa con `MINOR` en las dos.
- **SPEC-011-AC-017** (SPEC-011-FR-008) Given registros sintéticos con una línea de metadatos ausente, repetida o mal formada en una sección posterior a la base, When la suite analiza sus secciones, Then falla y nombra la sección y la línea. Acepta una base sin metadatos y una sección válida cuyo texto menciona otra especificación.
- **SPEC-011-AC-018** (SPEC-011-FR-003, SPEC-011-FR-013, SPEC-011-FR-019) Given el procedimiento de reapertura, When se lee el ejemplo de una primera convergencia en `2.5.1` seguida por otra asignación `PATCH` en `2.5.2`, Then indica que la primera conserva `2.5.1` si sigue en `PATCH`. Si pasa a `MAJOR`, el commit con el cambio de incremento asigna `3.0.0`, la sección posterior pasa a `3.0.1`, la constante y la configuración quedan en `3.0.1`, y el cambio de incremento y su recálculo entran en la nueva auditoría.

## Compatibilidad

Sin cambios incompatibles. El campo `version` de la API y el valor del panel pasan de `2.0.0` a `2.5.0` tras la asignación retroactiva y a `2.5.1` en la convergencia de SPEC-011. `core/update.py` sigue usando la referencia de Git. La cabecera de `spec.md` gana dos campos, que las especificaciones no legadas reciben en la asignación retroactiva. La Definition of Done pasa de 12 a 13 criterios.


## Aclaraciones

2026-12-17. Decisiones de esta redacción:

- **Autorización.** El responsable pidió actualizar la versión de Custodia, que lleva en `2.0.0` desde hace tiempo, y que cada cambio de especificación la actualice de forma proporcional. El 2026-12-17 confirmó expresamente tres reglas de esta redacción: los tipos Proceso y Documentación suben `PATCH`, los cambios editoriales menores no suben la versión y la versión retroactiva se asigna por orden de integración con la base `2.0.0` en el commit de publicación. No se modifica la constitución, no se crean etiquetas y no se publica nada.
- **Qué es proporcional.** SemVer sobre el tipo de la especificación y su efecto en la compatibilidad. SPEC-006 recibe `PATCH` por ser una Corrección, aunque añadió comportamiento visible compatible: el tipo manda.
- **Cuándo se asigna.** La primera convergencia asigna la versión y la auditoría final comprueba ese commit. La asignación conserva su lugar en el registro hasta la cancelación. Si una reapertura cambia el incremento, recalcular en el mismo commit mantiene coherente cada revisión intermedia y permite auditar el ajuste. El registro usa en las secciones nuevas la fecha de primera convergencia, disponible al auditarlas. La migración usa las fechas históricas de integración.
- **Versión retroactiva.** La base `2.0.0` es el commit `065e121`. Después se integraron SPEC-001 y la orden `custodia update` (2026-12-13, `2.1.0`), SPEC-002 y SPEC-003 (2026-12-14, `b15dae7`, `2.2.0`), SPEC-005 y SPEC-006 (2026-12-15, `2.2.1` y `2.2.2`) y SPEC-009, SPEC-007 y SPEC-008 (2026-12-17, por el orden de sus auditorías finales, `2.3.0`, `2.4.0` y `2.5.0`). SPEC-004 y SPEC-010 no están verificadas. Las secciones legadas declaran su propio incremento en el registro porque no tienen cabecera.
- **Evidencia del procedimiento.** T001 permite verificar las reglas escritas de asignación, cancelación y recálculo. Para el criterio 13 de la Definition of Done, la auditoría final de SPEC-011 compara el commit de convergencia con su padre y comprueba que la cabecera, el registro, la constante y la configuración pasan juntos de la situación inicial a `2.5.1`, sobre la base `2.5.0` que deja T002. La suite validará la coherencia resultante, incluidas las versiones repetidas y los saltos incoherentes.
- **Registros históricos.** El recuento de 12 criterios de la Definition of Done del registro de validación de SPEC-005 se conserva y se añade una nota fechada, porque ese registro documenta lo verificado entonces.

## Suposiciones

- Los consumidores de la versión (panel, API, `serve`) leen la constante y no la interpretan. Se confirma en T002 con `grep`.
- Ninguna prueba existente depende del valor `2.0.0`. Se confirma con la suite completa.

## Criterios de éxito

Tras T002, `VERSION` vale `2.5.0` y cada especificación verificada tiene su versión en el registro y en su cabecera. En la convergencia de SPEC-011 pasa a `2.5.1`. `./custodia test` falla si la versión, el registro, las cabeceras y la documentación dejan de coincidir.
