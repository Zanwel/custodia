# SPEC-024 · Regla de pausa de los proyectos nuevos en AGENTS.md

- Identificador: SPEC-024
- Estado: IN_SPEC_REVIEW
- Tipo: Documentación
- Creada: 2026-12-21
- Dependencias: ninguna
- Relacionadas: SPEC-005
- Incremento: PATCH
- Versión: pendiente

## Contexto

[AGENTS.md](../../AGENTS.md) resume para los agentes las reglas de la [constitución](../constitution.md). Su principio [X.3](../constitution.md#x-autonomía-controlada) dice que Custodia debe mantener en pausa la implementación de los proyectos nuevos hasta que el usuario la autorice, y que la documentación conserva su propia cola y autorización. El código lo cumple: `core/office.py:1397` registra «Proyecto añadido en pausa» y la [guía de proyectos gestionados](../../docs/guides/managed-projects.md) dice que los proyectos nuevos empiezan en pausa.

## Problema

`AGENTS.md:10` resume X.3 en la sección «Ámbito», en imperativo y dirigido al agente: «Mantén la implementación de los proyectos nuevos en pausa. La autorización para generar su documentación se gestiona por separado.» Las demás líneas de esa sección delimitan qué puede tocar el agente, así que la regla se puede leer como una prohibición de trabajar en proyectos nuevos, cuando describe una garantía del producto. Una auditoría de las instrucciones de agentes hecha en una sesión del 2026-12-21, sin documento versionado, la señaló como ambigua.

## Motivación

Los modelos actuales siguen las instrucciones al pie de la letra. Una regla ambigua en el archivo que todos los agentes cargan al empezar puede frenar trabajo legítimo o, al revés, dejar sin vigilar la garantía que pretende proteger.

## Objetivos

- O1. `AGENTS.md` presenta la pausa de los proyectos nuevos como garantía del supervisor, con el mismo significado que X.3.
- O2. La sección «Ámbito» solo contiene reglas sobre qué puede tocar el agente.

## Alcance

- La línea 10 de `AGENTS.md` y la sección «Garantías del supervisor» del mismo archivo.
- Los ajustes administrativos del flujo: la fila de [index.md](../index.md) y la asignación de versión de [Versionado](../workflow.md#asignación-y-registro).

## Fuera de alcance

- La constitución y su principio X.3, que no cambian.
- El comportamiento de Custodia, el panel y la CLI.
- `CLAUDE.md`, que solo importa `AGENTS.md`.
- Los archivos históricos de `borradores/`, que no se modifican, como decidió [SPEC-023](../023-gobierno-repositorio/spec.md).

## Comportamiento existente relevante

Custodia crea los proyectos en pausa (`core/office.py:1314` y `:1397`). La documentación tiene su propia cola, como explica `README.md:66`. `tests/test_docs.py` comprueba los enlaces y anclas de `AGENTS.md` y que `CLAUDE.md` solo lo importe.

## Historias de usuario

- HU1. Como agente que desarrolla Custodia, quiero saber si la regla de pausa limita mi trabajo o describe el producto, para no frenar tareas legítimas ni descuidar la garantía.

## Requisitos funcionales

- **SPEC-024-FR-001** (MUST) La sección «Garantías del supervisor» de `AGENTS.md` pide al agente, con la misma forma imperativa que las demás garantías, que conserve la pausa de los proyectos nuevos con el significado de X.3: Custodia no empieza la implementación de un proyecto nuevo hasta que el usuario la autoriza, y la documentación de esos proyectos tiene su propia cola y autorización y puede ejecutarse durante la pausa. Enlaza el principio X.3.
- **SPEC-024-FR-002** (MUST) La sección «Ámbito» de `AGENTS.md` deja de contener la regla de pausa.

## Requisitos no funcionales

- **SPEC-024-NFR-001** (MUST) El commit de T001 solo cambia `AGENTS.md` y artefactos de esta especificación, y `./custodia test` pasa. Los ajustes administrativos del flujo quedan fuera de esta restricción.

## Invariantes

- Las demás reglas de `AGENTS.md` conservan su texto.
- `CLAUDE.md` sigue conteniendo solo `@AGENTS.md`.
- `borradores/AGENTS.md` no cambia.

## Casos límite

- Un agente que trabaja en el código de la cola o del alta de proyectos: la garantía le indica qué comportamiento debe conservar, sin impedirle tocar ese código.

## Escenarios de error

- El enlace al principio X.3 no resuelve: `tests/test_docs.py` falla y el enlace se corrige antes del commit.

## Criterios de aceptación

- **SPEC-024-AC-001** (SPEC-024-FR-001) Given `AGENTS.md`, When se lee la sección «Garantías del supervisor», Then una línea en imperativo pide conservar la pausa, dice que Custodia no empieza la implementación de un proyecto nuevo hasta que el usuario la autoriza, que la documentación de esos proyectos tiene su propia cola y autorización y puede ejecutarse durante la pausa, y enlaza `specs/constitution.md#x-autonomía-controlada`.
- **SPEC-024-AC-002** (SPEC-024-FR-002) Given `AGENTS.md`, When se ejecuta `grep -n "pausa" AGENTS.md`, Then hay una sola línea con coincidencias y está en la sección «Garantías del supervisor».
- **SPEC-024-AC-003** (SPEC-024-NFR-001) Given el commit de la tarea, When se ejecutan `git show --stat` y `./custodia test`, Then solo cambian `AGENTS.md` y artefactos de `specs/024-pausa-proyectos-nuevos/`, y la suite pasa.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable pidió abrir esta especificación tras la auditoría de las instrucciones de agentes. El cambio no altera X.3 ni ninguna decisión de producto: `AGENTS.md` pasa a resumir la regla con el sentido que ya tiene en la constitución y en el código. No se necesitan otras autorizaciones.

2026-12-21. Ronda 1 de revisión. La línea propuesta nombra «la documentación de esos proyectos», porque en `AGENTS.md` «la documentación» sin más es la de Custodia. Se redacta en imperativo, como las demás garantías. NFR-001 se limita al commit de T001 y el alcance incluye los ajustes administrativos del flujo.

2026-12-21. Ronda 2 de revisión. La línea en imperativo ya no contiene «en pausa», así que AC-002 y la validación de T001 buscan «pausa». Sobre una copia de `AGENTS.md` con el diseño aplicado, la búsqueda da una sola línea, dentro de «Garantías del supervisor».

## Suposiciones

- X.3 describe el comportamiento del producto y no una restricción del trabajo de los agentes. Lo confirman su redacción («Custodia debe mantener…»), `core/office.py:1397` y la guía de proyectos gestionados. El revisor de la especificación lo contrasta.

## Criterios de éxito

- Ninguna línea de «Ámbito» de `AGENTS.md` habla del comportamiento del producto.
