# Plan · SPEC-024

## Resumen técnico

Se elimina la línea 10 de `AGENTS.md` y se añade una línea equivalente en «Garantías del supervisor», en imperativo como las demás garantías, que pide conservar el comportamiento de Custodia descrito en X.3 y enlaza ese principio.

## Contexto arquitectónico

No aplica: el cambio es documental. El comportamiento descrito está en `core/office.py:1314` y `:1397`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | El cambio de significado de una regla de `AGENTS.md` sigue esta especificación |
| II. Simplicidad arquitectónica | Una línea se mueve y se reescribe; no hay código |
| III. Seguridad y privacidad | Sin datos personales ni cambios de seguridad |
| IV. Aislamiento de proyectos | Sin cambios |
| V. Resiliencia e integridad | Sin cambios |
| VI. Verificación independiente | Revisión de especificación, de tarea y auditoría final con revisores de contexto nuevo |
| VII. Compatibilidad | Sin contratos afectados |
| VIII. Calidad y pruebas | `./custodia test` comprueba enlaces y anclas |
| IX. Trazabilidad | La tarea cita requisitos y criterios |
| X. Autonomía controlada | `AGENTS.md` (nivel 3 de la jerarquía) queda alineado con X.3 sin contradecirlo |
| XI. Git y publicación | Commits locales; la publicación sigue sujeta a autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `AGENTS.md` | Elimina la línea 10 de «Ámbito» y añade una línea en «Garantías del supervisor» |

## Diseño propuesto

1. En «Ámbito», borrar la línea «Mantén la implementación de los proyectos nuevos en pausa. La autorización para generar su documentación se gestiona por separado.»
2. En «Garantías del supervisor», añadir antes de la línea que remite a los principios III y IV:
   ```markdown
   - Conserva la pausa inicial de los proyectos nuevos: Custodia no empieza su implementación hasta que el usuario la autoriza. La documentación de esos proyectos tiene su propia cola y autorización, y puede ejecutarse durante la pausa, como establece el principio [X.3](specs/constitution.md#x-autonomía-controlada).
   ```

## Flujo de datos

No aplica: no hay datos ni llamadas.

## Interfaces y contratos

No aplica: sin cambios de CLI, API, configuración, eventos ni formatos.

## Archivos relevantes

- `AGENTS.md`: único archivo que cambia T001. El registro de estados y la asignación de versión tocan además `specs/index.md` y los archivos de [Versionado](../workflow.md#asignación-y-registro).
- `specs/constitution.md`: fuente de la regla; no cambia.

## Dependencias

Ninguna.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Dejar la línea en «Ámbito» con otra redacción | La sección delimita qué toca el agente; mezclar ahí una garantía del producto mantiene la ambigüedad |
| Eliminar la línea sin sustituirla | X.3 dejaría de estar resumida en `AGENTS.md`, que resume las garantías del supervisor |
| Actualizar también `borradores/AGENTS.md` | SPEC-023 decidió no modificar `borradores/` |

## Estrategia de implementación

Una sola tarea, T001.

## Estrategia de pruebas

`./custodia test` comprueba el enlace y su ancla. Las búsquedas de AC-002 y AC-003 comprueban la ubicación de la regla y los archivos cambiados.

## Seguridad

No aplica: no cambia ninguna superficie.

## Privacidad

No aplica: no se leen ni guardan datos.

## Rendimiento

No aplica.

## Concurrencia

No aplica.

## Persistencia

No aplica.

## Recuperación

No aplica.

## Compatibilidad

Se conservan todos los contratos.

## Migraciones

No aplica.

## Rollback

Revertir el commit de T001.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| La nueva redacción cambia el significado de X.3 | AC-001 enumera los elementos de X.3 y el revisor los contrasta con la constitución |
| Un agente que usa `borradores/` sigue leyendo la redacción antigua | Fuera de alcance por la decisión de SPEC-023; queda registrado en «Fuera de alcance» |
