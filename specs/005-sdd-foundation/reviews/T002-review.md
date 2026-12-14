# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T002, flujo de trabajo en `specs/workflow.md`, creado en `9dbda67ee6e0`. Abarca FR-005 a FR-009, FR-033 a FR-040 y NFR-011, y sus criterios AC-005 a AC-009, AC-043 y AC-044 a AC-051.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/workflow.md`, `AGENTS.md`, `specs/constitution.md` y `specs/qa-policy.md`. Para contrastar: `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `specs/templates/plan-template.md`, `specs/index.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md` y `reviews/T001-review.md`. Todos en la versión del commit revisado.
- Commit revisado: 0cdf1a69aa6a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `0cdf1a6`. Solo hay dos archivos sin seguimiento ajenos al alcance, que no se leyeron. Se revisó el árbol de trabajo. |
| `git show --stat 9dbda67`, `git log -- specs/workflow.md` y `git merge-base --is-ancestor 9dbda67 0cdf1a6` | El commit de la tarea solo crea `specs/workflow.md` (365 líneas), cita T002 e indica `IMPLEMENTED` con el resultado de las validaciones. El archivo no cambia después y el commit revisado lo contiene. No hay cambios fuera de alcance. |
| Dependencia T001 | Está `VERIFIED` en `tasks.md` y su ronda 1 es `APPROVED` sobre `015bf8d`. `git merge-base --is-ancestor 4ad0447 015bf8d` confirma que ese commit contiene el de T001. |
| `./custodia test` | 171 pruebas superadas en 33,070 s, sin omisiones ni fallos. |
| `quickstart.md`, apartado 2 (cobertura) | 64 requisitos, 64 criterios y 14 tareas. `Sin incidencias`. |
| `quickstart.md`, apartado 3 (enlaces) | 61 archivos y 0 enlaces rotos. Resuelven todos los enlaces y anclas de `workflow.md` hacia la constitución, `qa-policy.md`, la DoR, la DoD, el índice, el roadmap, las plantillas y el plan. |
| `quickstart.md`, apartado 5 (privacidad) | 0 coincidencias que revisar. |
| Transiciones frente a diagramas, con un script temporal externo al repositorio que expande los orígenes múltiples y «Cualquiera salvo» | Especificación: la tabla tiene 32 transiciones y 6 retornos desde `BLOCKED`, y el diagrama, las mismas 38 aristas. No hay diferencias en ningún sentido. Tarea: 15 transiciones y 6 retornos frente a las mismas 21 aristas. Figuran los 10 estados de especificación y los 8 de tarea del anexo, sin estados ajenos. |
| Orden de numeración de `workflow.md:46-50` y `git log --all --name-only --format= -- specs/` | La orden devuelve `005`. El historial solo contiene las carpetas 001 a 005, igual que `specs/index.md`. |
| Fases frente a `criteria.md#ciclo-de-desarrollo` | Las 12 fases aparecen en orden con su papel, entradas, salidas y condición de salida. El diagrama recorre el ciclo desde la constitución hasta el push autorizado (`:148-161`). Lo exigible en la fase 3 (riesgos, migración y pruebas) se obtiene con la plantilla del plan y con los criterios 6, 9 y 10 de la Definition of Ready, que exige la fase 7 (`:141`). |
| AC-005 a AC-009 | Fases (`:129-163`). Transiciones con origen, destino, papel y condición, diagramas, `IMPLEMENTED` distinto de `VERIFIED` (`:232`) y progreso (`:277`). Numeración, colisiones e identificadores (`:40-69`). Clasificación de los cambios con criterios, ejemplos, regla de la duda y revisión editorial (`:7-38`). Un procedimiento numerado para reanudar, cambiar requisitos, bloquearse, trabajar en paralelo y hacer relevos (`:293-365`). Se cumplen todos. |
| AC-044 a AC-051 | Progreso sin opcionales, con pesos previos y cierre condicionado a la auditoría (`:277`). Numeración permanente con la colisión como única excepción y orden según dependencias (`:52-56`). Convergencia con tareas trazables y gestión de cambios ante ampliaciones (`:144`, `:163`). Cancelaciones conservadas, sucesoras, sin verificación con comprobaciones pendientes y estados ajenos al supervisor (`:5`, `:98`, `:228`, `:241`). Trabajo en paralelo (`:326-332`), Git (`:334-342`), reanudación y relevo (`:344-365`), bloqueos y discrepancias (`:308-324`). Se cumplen todos. |
| AC-043 (NFR-011) | Los dos diagramas de estados coinciden con sus tablas, según la comprobación anterior. |
| Lectura cruzada con la constitución | No hay contradicciones con la jerarquía ni con los principios I, VI, VIII, IX, X y XI. La clasificación como PATCH coincide con el apartado de versionado. Lo mismo ocurre con la integración sin squash ni rebase y XI.4 y con la conservación de los cambios del usuario y XI.5. |

### Hallazgos

Se cumplen todos los requisitos y criterios del alcance. Hay que corregir R1-01 antes de aprobar: su corrección cambia el significado de una regla normativa y, si se hiciera después, invalidaría la aprobación. Los hallazgos LOW pueden corregirse en la misma ronda o aceptarse como deuda justificada.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `specs/workflow.md:173`, `:179`, `:181`, `:242`, `:245` | SPEC-005-FR-006 | Las tablas asignan al Revisor QA tres transiciones: `IN_SPEC_REVIEW → CHANGES_REQUESTED`, `IN_FINAL_REVIEW → IN_PROGRESS` (que además convierte los hallazgos en tareas) e `IN_QA → CHANGES_REQUESTED`. A «Cualquier papel» le asignan el paso a `BLOCKED`, que incluye registrar `- Bloqueo:`. Esto contradice `qa-policy.md:59` (el revisor solo escribe su informe), `qa-policy.md:12` (el coordinador registra los resultados), `workflow.md:329` (solo el coordinador edita `spec.md` y `tasks.md`), `workflow.md:339` (el commit de registro de QA actualiza los estados) y la fase 10 (`:144`, el coordinador crea las tareas). En cambio, las transiciones con veredicto `APPROVED` sí corresponden al coordinador (`:175`, `:241`). Un revisor que siga la tabla modificaría los artefactos que revisa. | Asignar al coordinador el registro de esas transiciones, con el veredicto del revisor como condición. Otra opción es declarar que la columna indica quién provoca la transición y que siempre la registra el coordinador. En ambos casos, precisar que el revisor solo emite el veredicto `BLOCKED` y no edita `- Bloqueo:`. |
| R1-02 | LOW | `specs/workflow.md:13-17`, `:25`, `:30` | SPEC-005-FR-008 | Las condiciones del cambio editorial no encajan con los ejemplos. La condición 3 no incluye aclarar la redacción ni reordenar, pero `:25` y `:30` clasifican ambos casos como editoriales. La condición 1 admite «comentarios», mientras que `:17` pone como ejemplo de cambio significativo cualquier modificación de `core/`, `web/`, `custodia` o `tests/`, sin aclarar si corregir un comentario de código es editorial. | Ampliar la condición 3 a las aclaraciones y reordenaciones que no cambian el significado, o reclasificar los ejemplos. Indicar si los comentarios en código pueden ser cambios editoriales. |
| R1-03 | LOW | `specs/workflow.md:54` | SPEC-005-FR-007, SPEC-005-FR-034 | Ante una colisión, hay que renumerar «todos sus identificadores» en un único commit. Sin embargo, no se dice qué ocurre con las rondas de revisión existentes, que no pueden reescribirse (`qa-policy.md:65`). Tampoco se dice si la renumeración invalida las aprobaciones: no figura entre los cambios que no las invalidan (`qa-policy.md:114-120`). | Indicar que las rondas anteriores se conservan sin cambios, con una nota de correspondencia entre los identificadores antiguos y los nuevos, y si la renumeración cuenta como cambio administrativo. |
| R1-04 | LOW | `specs/workflow.md:69` | SPEC-005-FR-007, SPEC-005-FR-009 | La forma de retirada solo cubre los requisitos y se ilustra con FR. No define cómo retirar un criterio o una tarea, ni qué ocurre con los criterios y tareas que solo citan un requisito retirado. Con los formatos de `:100-102`, la línea tachada deja de interpretarse como requisito, de modo que sus criterios citarían un identificador sin definición. | Extender la regla a NFR, AC y tareas, o establecer que los criterios y tareas dependientes se retiran con la misma forma, para que T008 sepa tratarlos. |
| R1-05 | LOW | `specs/workflow.md:143`, `:155` | SPEC-005-FR-005, SPEC-005-NFR-011 | La fase 9 indica «Si no, vuelve a implementación». La frase también abarca una tarea `APPROVED` con dependencias sin verificar, que según `:241` permanece en `IN_QA`. El diagrama del ciclo enlaza `S9 -- APPROVED --> S10` sin un regreso a la fase 8 para las tareas restantes, de modo que parece que la convergencia sigue a cada tarea. | Distinguir `CHANGES_REQUESTED`, que devuelve la tarea a implementación, de la espera de dependencias. Etiquetar la arista hacia S10 como «todas las tareas verificadas» y añadir otra hacia S8 para las tareas restantes. |

### Limitaciones

- Los diagramas Mermaid no se renderizaron: no hay un renderizador local y no se descargaron herramientas. Su correspondencia con las tablas se comprobó sobre el texto. No bloquea la aceptación.
- `workflow.md:93`, `:287` y `:352` describen en presente comprobaciones de `tests/test_docs.py`, que todavía no existe en `0cdf1a6` porque corresponde a T008. Esas afirmaciones no pueden verificarse en esta ronda. La revisión de T008 y la auditoría final deben contrastar con la prueba la lista de `:287`. Es una limitación del arranque declarada en `spec.md` y en `tasks.md`. No bloquea la aceptación.
- La orden de numeración solo pudo considerar las ramas que conoce este clon. No bloquea la aceptación.
- La independencia procede de un contexto nuevo. El revisor usa el mismo proveedor que la coautoría declarada en los commits, algo que permite `qa-policy.md:21`. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED
