# SPEC-020 · Detección de aprobaciones invalidadas

- Identificador: SPEC-020
- Estado: CHANGES_REQUESTED
- Tipo: Proceso
- Creada: 2026-12-21
- Dependencias: ninguna
- Relacionadas: SPEC-005, SPEC-011
- Incremento: PATCH
- Versión: pendiente

## Contexto

La [política de QA](../qa-policy.md#invalidación) define qué cambios posteriores al commit revisado invalidan una aprobación y cuáles no: el propio informe, las actualizaciones administrativas de estado, los ajustes de versionado, los cambios editoriales aprobados y los archivos ajenos al alcance. La [trazabilidad del flujo](../workflow.md#trazabilidad) reconoce que `tests/test_docs.py` no lo detecta y pide comprobarlo a mano con `git diff` por cada archivo. El [roadmap](../roadmap.md) lo mantiene como propuesta.

## Problema

El coordinador compara a mano el SHA de cada revisión con `HEAD`, archivo por archivo. Es lento y propenso a omisiones. En la auditoría final de [SPEC-017](../017-adaptativo-tres-niveles/reviews/final-review.md) (R1-03), un commit de registro cambió un campo no administrativo de `tasks.md` sin que ninguna comprobación lo señalara.

## Motivación

Cada especificación acumula varias revisiones, y las tareas posteriores tocan a menudo archivos de las anteriores. Una lista automática de candidatos reduce el riesgo de cerrar una especificación con una aprobación caducada.

## Objetivos

- O1. Listar, para cada especificación activa, las aprobaciones vigentes afectadas por commits posteriores a su commit revisado.
- O2. Descartar automáticamente los cambios que la política declara no invalidantes.
- O3. Integrar la comprobación en el flujo antes de pedir QA o la auditoría final.

## Alcance

- Una comprobación de desarrollo, sin cambios en el producto.
- La lectura de los informes de revisión, las tareas y el historial de Git.
- La documentación del flujo.

## Fuera de alcance

- Decidir si un cambio es sustancial: lo decide el coordinador, que documenta la decisión.
- Las especificaciones cerradas, cuyos cambios van en una especificación nueva.
- Cambiar el formato de los informes o de `tasks.md`.

## Comportamiento existente relevante

`tests/test_docs.py` lee las rondas de `reviews/`, comprueba que los commits citados existen y que el commit revisado los contiene, y valida estados, casillas e índice. Los commits editoriales llevan la línea `Revisión editorial: APPROVED`.

## Historias de usuario

- HU1. Como coordinador, quiero ver qué aprobaciones pueden haber caducado antes de pedir la auditoría final, para no tener que revisar el historial a mano.

## Requisitos funcionales

- **SPEC-020-FR-001** (MUST) Para cada especificación activa, tomar la última ronda `APPROVED` de cada revisión, su commit revisado y su alcance: los archivos de la tarea en `tasks.md` o los artefactos de la especificación en la revisión de especificación.
- **SPEC-020-FR-002** (MUST) Listar los commits posteriores al commit revisado que modifican archivos de ese alcance.
- **SPEC-020-FR-003** (MUST) Descartar los cambios no invalidantes de la política: el propio informe, las líneas de estado, casilla, `Commit`, `QA` y `- Bloqueo:` de `tasks.md`, la fila del índice, los ajustes administrativos de versionado y los commits editoriales aprobados.
- **SPEC-020-FR-004** (MUST) Informar por cada revisión si tiene candidatos, con los commits y archivos implicados, y terminar con un código distinto cuando haya alguno.
- **SPEC-020-FR-005** (MUST) Documentar en el flujo cuándo ejecutarla y cómo registrar la decisión del coordinador.

## Requisitos no funcionales

- **SPEC-020-NFR-001** (MUST) Solo la biblioteca estándar y Git local, sin red. Determinista y en menos de cinco segundos sobre el repositorio actual.

## Invariantes

- La comprobación no modifica archivos ni el índice de Git.

## Casos límite

- Una revisión cita un commit que no está en la historia de `HEAD`: se informa como error, no como aprobación vigente.
- Un commit mezcla líneas administrativas y de contenido en `tasks.md`: se informa como candidato.
- Una tarea posterior de la misma especificación modifica un archivo de una tarea anterior: se informa como candidato para que decida el coordinador.

## Escenarios de error

- Un informe mal formado o sin commit revisado: se informa la revisión y el motivo sin detener el resto.

## Criterios de aceptación

- **SPEC-020-AC-001** (SPEC-020-FR-001, SPEC-020-FR-002, SPEC-020-FR-004) Given un repositorio temporal con una tarea aprobada y un commit posterior que cambia su código, When se ejecuta la comprobación, Then informa esa revisión con el commit y el archivo, y termina con el código de candidatos.
- **SPEC-020-AC-002** (SPEC-020-FR-003) Given commits posteriores que solo registran estados, añaden el informe, ajustan el versionado o son editoriales aprobados, When se ejecuta, Then no informa ningún candidato.
- **SPEC-020-AC-003** (SPEC-020-FR-003) Given un commit de registro que también cambia el campo `Archivos`, When se ejecuta, Then lo informa como candidato.
- **SPEC-020-AC-004** (SPEC-020-NFR-001) Given el repositorio actual, When se ejecuta, Then termina en menos de cinco segundos sin cambiar el árbol ni el índice.
- **SPEC-020-AC-005** (SPEC-020-FR-005) Given el flujo de trabajo, When se consulta la convergencia, Then indica ejecutar la comprobación y registrar la decisión sobre cada candidato.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable pidió redactar esta especificación. No requiere autorizaciones adicionales.

2026-12-21. El responsable delegó en el coordinador las decisiones abiertas. La comprobación solo informa y no hace fallar `./custodia test`: bloquear exigiría un formato nuevo para registrar la decisión sobre cada candidato y frenaría cambios legítimos, como una tarea posterior que amplía un archivo de otra. El coordinador la ejecuta antes de pedir QA y antes de la auditoría final, y registra su decisión sobre cada candidato en el cuerpo del commit que solicita la revisión.

## Suposiciones

- Las líneas administrativas de `tasks.md` se pueden reconocer por su prefijo de campo. Se confirmará en el plan con el historial de SPEC-016 y SPEC-017.

## Criterios de éxito

- Antes de cada auditoría final, el coordinador obtiene en una orden la lista de aprobaciones que debe reconsiderar.
