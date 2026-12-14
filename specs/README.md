# Especificaciones de Custodia

Esta carpeta gobierna el desarrollo de Custodia: el supervisor, el panel, la CLI, las integraciones, las pruebas y la documentación. Cada cambio significativo tiene una carpeta numerada con su especificación, su plan, sus tareas y sus revisiones. Los agentes empiezan por [AGENTS.md](../AGENTS.md), que indica el orden de lectura.

## Contenido

| Ruta | Responsabilidad |
| --- | --- |
| [constitution.md](constitution.md) | Principios y gobierno. Prevalece sobre cualquier otro documento |
| [workflow.md](workflow.md) | Fases, estados, numeración, identificadores, formatos y procedimientos |
| [qa-policy.md](qa-policy.md) | Papeles, revisión independiente, registro e invalidación |
| [definition-of-ready.md](definition-of-ready.md) | Condiciones para empezar a implementar |
| [definition-of-done.md](definition-of-done.md) | Condiciones para cerrar una especificación |
| [index.md](index.md) | Registro oficial de especificaciones y su estado |
| [roadmap.md](roadmap.md) | Propuestas y decisiones pendientes, todavía sin especificación aprobada |
| [templates/](templates/) | Plantillas de los artefactos |
| `NNN-nombre/` | Una especificación |

## Especificaciones y documentación

Las especificaciones definen el comportamiento esperado y conservan la historia de cada cambio: requisitos, decisiones, tareas y revisiones. [docs/](../docs/README.md) describe cómo funciona Custodia hoy. Cuando una especificación cambia el comportamiento, actualiza en la misma especificación los documentos afectados de `docs/`.

## Proyectos gestionados

Los proyectos que gestiona Custodia usan otro contrato, `custodia-sdd/1`: un `AGENTS.md` y un manifiesto `spec/custodia.json` en su propio repositorio. Lo describe la [referencia del contrato](../docs/reference/managed-sdd-contract.md). El flujo de esta carpeta no lo modifica, y un cambio de ese contrato requiere su propia especificación.

## Carpetas anteriores a la adopción

Las carpetas 001 a 004 son anteriores a este flujo y usan el formato de los proyectos gestionados, con `AGENTS.md` y `spec/custodia.json`. Se conservan como registro con su numeración. El [flujo de trabajo](workflow.md#carpetas-anteriores-a-la-adopción) explica cómo se tratan y cómo se continúa una propuesta legada.
