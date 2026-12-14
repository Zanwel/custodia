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

## Ronda 2 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T003, política de QA en `specs/qa-policy.md`, creada en `133a7744aaf4` y corregida en `debbb9891cb4` tras la ronda 1. Abarca FR-010 a FR-012, AC-010 a AC-012 y el [registro de QA del anexo](../criteria.md#registro-de-qa).
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en la implementación ni en las correcciones
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/qa-policy.md`, `AGENTS.md`, `specs/constitution.md` y `specs/workflow.md`. Para contrastar: `specs/definition-of-done.md`, `specs/templates/review-template.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,quickstart}.md` y la ronda 1 de este informe. Todos en la versión del commit revisado.
- Commit revisado: 33d96f491778

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff` y `git diff --cached` | HEAD es `33d96f4`. No hay cambios sin confirmar en archivos versionados. Solo hay dos archivos sin seguimiento ajenos al alcance, que no se leyeron. Se revisó el árbol de trabajo. |
| `git show --stat debbb98 33d96f4`, `git log -- specs/qa-policy.md` y `git merge-base --is-ancestor` | La corrección solo modifica `specs/qa-policy.md` (4 inserciones y 3 eliminaciones) y el archivo no cambia después. El commit revisado contiene `133a774` y `debbb98`. `33d96f4` solo cambia `tasks.md`: T003 pasa a `IN_QA` y su campo `Commit` cita los dos SHA. No hay cambios fuera de alcance. |
| Dependencia T001 | Sigue `VERIFIED` con su ronda 1 `APPROVED`. |
| `./custodia test` | 171 pruebas superadas en 33,386 s, sin omisiones ni fallos. |
| `quickstart.md`, apartado 3 (enlaces) | 66 archivos y 0 enlaces rotos, incluido el enlace de `:125` a `workflow.md#estados-de-una-tarea`. |
| `quickstart.md`, apartado 5 (privacidad) | 0 coincidencias que revisar. |
| Diff de `debbb98` frente a los hallazgos de la ronda 1 | Detalle en la tabla de estado de los hallazgos anteriores. |
| Coherencia de las reglas de veredicto, caso por caso | MUST incumplido: HIGH, impide aprobar (`:95`, `:99`). SHOULD o MAY incumplido sin registro: sus criterios se evalúan como los demás y, si no se cumplen, impiden aprobar (`:99-100`). Con registro y justificación suficiente: criterios satisfechos, hallazgo MEDIUM y deuda (`:96`, `:100`). Concuerda con `:88`, con el criterio 1 de la Definition of Done (`definition-of-done.md:7`) y con la fase 10 (`workflow.md:151`). |
| AC-010 a AC-012 y registro del anexo sobre el texto corregido | La corrección conserva la regla que impide aprobar con un MUST o un criterio incumplidos (`:99`), la deuda justificada (`:100-101`), las severidades (`:92-97`), la vinculación al commit (`:103-105`) y la invalidación (`:107-125`). El encargo (`:127-154`) no cambia. Esta revisión se encargó con ese texto, con dos tareas y un informe por tarea, como permite `:54`. Se siguen cumpliendo todos los criterios y campos del anexo. |
| Lectura cruzada con la constitución y el flujo | Sin contradicciones con VI.1 a VI.4, XI.3, III.5 ni VIII.6. `:125` concuerda con `workflow.md:187`, `:254`, `:312` y `:339`. `workflow.md:55`, corregido en T002, permite reescribir identificadores en rondas emitidas, en contra de `:65`. Esta política es coherente con FR-011 y con `criteria.md:88`, así que el hallazgo se asigna a T002 (su R2-01). |
| Mensajes de `debbb98` y `33d96f4` | El de la tarea solo registra la comprobación de enlaces, y el de envío no registra resultados (R2-02). |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | `:88` limita `APPROVED` a los requisitos MUST y a todos los criterios del alcance. `:96` clasifica como MEDIUM la desviación justificada de un SHOULD. `:100` define cómo se evalúan los criterios de un SHOULD o MAY con la desviación registrada y sin ella. Queda una imprecisión menor sobre dónde se registra, recogida en R2-01. |
| R1-02 | Corregido | `:125` asigna al coordinador la devolución de los estados en el mismo commit que integra el cambio, y obliga a señalarlo a quien lo prepare. Concuerda con `workflow.md:254` y `:339`. |

Se cumplen los requisitos MUST y todos los criterios del alcance, y no quedan hallazgos CRITICAL, HIGH ni MEDIUM. R2-01 se acepta como deuda: la vía de las aclaraciones de `spec.md` está definida y basta para aplicar la regla, y el hallazgo puede resolverse en `workflow.md` al corregir T002 sin modificar este documento. R2-02 no exige cambios. Si T002 R2-01 se resuelve modificando `qa-policy.md`, esta aprobación queda invalidada y hace falta una ronda nueva.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/qa-policy.md:100`, `specs/workflow.md:151` | SPEC-005-FR-011 | `:100` admite que la desviación de un SHOULD o MAY se registre «en la fase de convergencia». Sin embargo, la fase 10 solo produce tareas nuevas (`workflow.md:151`) y ningún documento indica en qué artefacto se registran las justificaciones de las desviaciones opcionales. El auditor final no tiene un lugar definido donde comprobarlas, y en las revisiones de tarea (fase 9) esa vía todavía no existe. La otra vía, las aclaraciones de `spec.md`, sí está definida. | Nombrar el artefacto. Por ejemplo, añadir a las salidas de la fase 10 en `workflow.md:151` el registro de las desviaciones en las aclaraciones de `spec.md`, dentro de la corrección de T002 y sin tocar este documento. Otra opción es limitar `:100` a las aclaraciones de `spec.md`. |
| R2-02 | LOW | Mensajes de `debbb98` y `33d96f4` | Proceso (`workflow.md:347`, `plan.md:210`) | El cuerpo del commit de la tarea debe indicar el resultado de sus validaciones (`workflow.md:347`), y el commit de envío, los resultados del lote (`plan.md:210`). `debbb98` solo registra la comprobación de enlaces y `33d96f4` no registra ningún resultado, aunque la validación de T003 incluye `./custodia test` y la lectura cruzada. No se declara ningún resultado falso, y esta ronda reproduce la suite con resultado satisfactorio. | Ninguna sobre el historial. En las correcciones y los envíos siguientes, registrar el resultado de cada validación de la tarea. |

### Limitaciones

- `:105` atribuye a `./custodia test` comprobaciones que corresponden a T008, y `:25` remite a guías de `docs/development/` que corresponden a T011. Ninguna existe en `33d96f4`, así que esas afirmaciones no pueden verificarse en esta ronda. Deben contrastarse en las revisiones de T008 y T011 y en la auditoría final. Es una limitación del arranque declarada en `spec.md` y en `tasks.md`. No bloquea la aceptación.
- La independencia procede de un contexto nuevo. El revisor usa el mismo proveedor que la coautoría declarada en los commits, algo que permite `:21`. No bloquea la aceptación.

- Veredicto: APPROVED
