# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T003, política de QA en `specs/qa-policy.md`, creada en `133a7744aaf4`. Abarca FR-010 a FR-012, AC-010 a AC-012 y el [registro de QA del anexo](../criteria.md#registro-de-qa).
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/qa-policy.md`, `AGENTS.md`, `specs/constitution.md` y `specs/workflow.md`. Para contrastar: `specs/definition-of-done.md`, `specs/templates/review-template.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md` y `reviews/T001-review.md`. Todos en la versión del commit revisado.
- Commit revisado: 0cdf1a69aa6a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `0cdf1a6`. Solo hay dos archivos sin seguimiento ajenos al alcance, que no se leyeron. Se revisó el árbol de trabajo. |
| `git show --stat 133a774`, `git log -- specs/qa-policy.md` y `git merge-base --is-ancestor 133a774 0cdf1a6` | El commit de la tarea solo crea `specs/qa-policy.md` (153 líneas), cita T003 e indica `IMPLEMENTED` con el resultado de las validaciones. El archivo no cambia después y el commit revisado lo contiene. No hay cambios fuera de alcance. |
| Dependencia T001 | Está `VERIFIED` en `tasks.md` y su ronda 1 es `APPROVED` sobre `015bf8d`, que contiene `4ad0447`. |
| `./custodia test` | 171 pruebas superadas en 33,070 s, sin omisiones ni fallos. |
| `quickstart.md`, apartado 3 (enlaces) | 61 archivos y 0 enlaces rotos. Resuelven los enlaces de la política a `constitution.md#vi-verificación-independiente`, `workflow.md#procedimiento-editorial` y `workflow.md#estados-de-una-tarea`, y las anclas `#roles`, `#registro` e `#invalidación` que usa el flujo. |
| `quickstart.md`, apartado 5 (privacidad) | 0 coincidencias que revisar. |
| AC-010 | Roles (`:5-15`). Independencia por sesión separada o subagente con contexto nuevo; un contexto bifurcado o copiado no se admite (`:17-25`). Entradas (`:27-36`), dimensiones (`:38-43`), modo de solo revisión (`:56-61`) y revisiones de especificación, de tarea, final y editorial proporcional (`:45-54`). Se cumple. |
| AC-011 | Campos y ubicación de los informes (`:47-51`, `:63-82`), veredictos y severidades (`:84-97`), un MUST o un criterio incumplidos impiden aprobar (`:99`), deuda justificada (`:100`), vinculación al commit (`:102-104`) y lo que invalida y lo que no invalida una aprobación, con `git diff SHA HEAD` y `git diff HEAD` (`:106-124`). Se cumple. |
| AC-012 y aceptación de la tarea | El encargo (`:126-153`) tiene marcadores para el tipo, la especificación, la carpeta, el alcance, el commit y el informe. Nombra `AGENTS.md`, la constitución, el flujo, la política y la plantilla, y prohíbe añadir resúmenes o valoraciones del implementador (`:128`). No depende de ningún proveedor. Esta revisión se encargó con ese texto y los marcadores sustituidos. Se cumple. |
| Registro del anexo, campo a campo | Especificación, tarea o alcance, fecha, revisor sin identificadores privados, modelo, documentos y versiones, commit revisado, comprobaciones con su resultado, hallazgos, severidad, archivo y línea, requisito afectado, acción correctiva, limitaciones y veredicto: todos figuran en `:67-80`. También constan los papeles del primer párrafo del anexo, las once dimensiones del segundo, la conservación de las rondas (`:65`), la transcripción fiel por el coordinador (`:60`), la revisión pendiente a falta de independencia (`:23`) y los actos administrativos que no invalidan (`:116-117`). |
| Lectura cruzada con la constitución y el flujo | No hay contradicciones con VI.1 a VI.4, con XI.3 (`:13`), con III.5 (`:73`, `:82`) ni con VIII.6 (limitaciones). Los papeles y las fases coinciden con `workflow.md:129-146`. |

### Hallazgos

Se cumplen todos los requisitos y criterios del alcance. Hay que corregir R1-01 antes de aprobar: afecta a la regla que decide los veredictos y, si se corrigiera después, invalidaría la aprobación. R1-02 puede corregirse en la misma ronda o aceptarse como deuda justificada.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `specs/qa-policy.md:88`, `:96`, `:99-100` | SPEC-005-FR-011 | Los requisitos no obligatorios reciben un tratamiento contradictorio. `:88` exige para `APPROVED` que se cumplan «todos los requisitos», incluidos los SHOULD y los MAY. `:96` y `:100` clasifican un SHOULD incumplido como MEDIUM, que puede aceptarse como deuda justificada. Sin embargo, `:99` impide aprobar con cualquier criterio incumplido, y cada requisito tiene al menos uno (`workflow.md:135`), así que un SHOULD incumplido nunca admite esa deuda. La Definition of Done (`definition-of-done.md:7`) y la convergencia (`workflow.md:144`, «se justifican las desviaciones opcionales») solo exigen los requisitos MUST. En SPEC-005 afecta a FR-029 y a NFR-011. | Limitar `:88` a los requisitos MUST y a los criterios aplicables. Definir cómo se evalúa el criterio de un requisito SHOULD o MAY cuando su desviación está justificada. Por ejemplo, la justificación registrada en el plan o en la convergencia satisface el criterio y el hallazgo queda como deuda. |
| R1-02 | LOW | `specs/qa-policy.md:124` | SPEC-005-FR-011 | «Quien hace un cambio que invalida una aprobación devuelve en el mismo commit los elementos afectados». En cambio, el flujo asigna esas transiciones al coordinador (`workflow.md:177`, `:244`) y, en el trabajo en paralelo, solo le permite a él editar `spec.md` y `tasks.md` (`workflow.md:329`). Un implementador delegado no puede cumplir ambas reglas. | Alinear los dos documentos. Por ejemplo, indicar que el coordinador devuelve los estados en el mismo commit que integra el cambio. |

### Limitaciones

- `qa-policy.md:104` atribuye a `./custodia test` comprobaciones que corresponden a T008, y `:25` remite a guías de `docs/development/` que corresponden a T011. Ninguna existe en `0cdf1a6`, así que esas afirmaciones no pueden verificarse en esta ronda. Deben contrastarse en las revisiones de T008 y T011 y en la auditoría final. Es una limitación del arranque declarada en `spec.md` y en `tasks.md`. No bloquea la aceptación.
- La independencia procede de un contexto nuevo. El revisor usa el mismo proveedor que la coautoría declarada en los commits, algo que permite `:21`. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED
