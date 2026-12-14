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

## Ronda 2 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T002, flujo de trabajo en `specs/workflow.md`, creado en `9dbda67ee6e0` y corregido en `ed8ad526f4e9` tras la ronda 1. Abarca FR-005 a FR-009, FR-033 a FR-040 y NFR-011, y sus criterios AC-005 a AC-009, AC-043 y AC-044 a AC-051.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en la implementación ni en las correcciones
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/workflow.md`, `AGENTS.md`, `specs/constitution.md` y `specs/qa-policy.md`. Para contrastar: `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `specs/templates/review-template.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,quickstart}.md` y la ronda 1 de este informe. Todos en la versión del commit revisado.
- Commit revisado: 33d96f491778

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff` y `git diff --cached` | HEAD es `33d96f4`. No hay cambios sin confirmar en archivos versionados. Solo hay dos archivos sin seguimiento ajenos al alcance, que no se leyeron. Se revisó el árbol de trabajo. |
| `git show --stat ed8ad52 33d96f4`, `git log -- specs/workflow.md` y `git merge-base --is-ancestor` | La corrección solo modifica `specs/workflow.md` (24 inserciones y 14 eliminaciones) y el archivo no cambia después. El commit revisado contiene `9dbda67` y `ed8ad52`. `33d96f4` solo cambia `tasks.md`: T002 pasa a `IN_QA` y su campo `Commit` cita los dos SHA. No hay cambios fuera de alcance. |
| Dependencia T001 | Sigue `VERIFIED` con su ronda 1 `APPROVED`. |
| `./custodia test` | 171 pruebas superadas en 33,386 s, sin omisiones ni fallos. |
| `quickstart.md`, apartado 2 (cobertura) | 64 requisitos, 64 criterios y 14 tareas. `Sin incidencias`. |
| `quickstart.md`, apartado 3 (enlaces) | 66 archivos y 0 enlaces rotos, incluido el ancla nueva `#gestión-de-cambios` de `:70`. |
| `quickstart.md`, apartado 5 (privacidad) | 0 coincidencias que revisar. |
| Orden de numeración de `:45-51` | Devuelve `005`, igual que `specs/index.md`. |
| Transiciones frente a diagramas, con un script temporal externo al repositorio que expande los orígenes múltiples, «Cualquiera salvo» y los retornos desde `BLOCKED` | Especificación: 32 transiciones y 6 retornos en la tabla, y las mismas 38 aristas en el diagrama. Tarea: 15 y 6 frente a las mismas 21 aristas. No hay diferencias en ningún sentido ni estados ajenos al anexo. Las tablas ya no asignan ninguna transición al revisor QA. |
| Diff de `ed8ad52` frente a los hallazgos de la ronda 1 | Detalle en la tabla de estado de los hallazgos anteriores. |
| AC-005 a AC-009, AC-043 y AC-044 a AC-051 sobre el texto corregido | Fases (`:140-171`), estados y diagramas (`:173-283`), progreso (`:287`), numeración e identificadores (`:41-76`), clasificación de cambios (`:7-39`), gestión de cambios (`:303-316`), discrepancias, bloqueos, trabajo en paralelo, Git, reanudación y relevo (`:318-375`). La corrección no elimina contenido exigido y se siguen cumpliendo todos los criterios. |
| Lectura cruzada con la constitución y la política de QA | Sin contradicciones con la constitución, aunque el procedimiento editorial omite VIII.3 en un caso nuevo (R2-03). Hay una contradicción con `qa-policy.md:65` introducida por la corrección de R1-03 (R2-01). |
| Mensajes de `ed8ad52` y `33d96f4` | El de la tarea solo registra la comprobación de enlaces, y el de envío no registra resultados (R2-05). |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | `:177` establece que el revisor QA nunca registra transiciones y que el coordinador registra los estados y `- Bloqueo:`. Las filas `:183`, `:189`, `:191`, `:252` y `:255` pasan al coordinador, y los pasos 1 y 2 de los bloqueos (`:330-331`) también. Queda una incoherencia menor en la definición de la columna, recogida en R2-02. |
| R1-02 | Corregido | La condición 1 (`:13`) admite comentarios de código sin líneas ejecutables, la 3 (`:15`) incluye aclarar y reordenar, `:17` limita los cambios significativos al código ejecutable, los estilos y las pruebas, y `:26` añade el ejemplo del comentario. Queda un caso límite en `web/`, recogido en R2-03. |
| R1-03 | Corregido en parte | `:55` exige la correspondencia entre números antiguos y nuevos y declara administrativa la renumeración. A cambio, permite reescribir rondas emitidas, en contra de la política de QA (R2-01). |
| R1-04 | Corregido | `:70-74` extienden la retirada a NFR y AC, retiran los criterios que solo cubren el requisito retirado y regulan las tareas con y sin historial. |
| R1-05 | Corregido | La fase 9 (`:150`) distingue `CHANGES_REQUESTED` de la espera de dependencias. El diagrama (`:161-163`) vuelve a S8 mientras quedan tareas y solo pasa a S10 con todas las obligatorias verificadas. |

Se siguen cumpliendo todos los requisitos y criterios del alcance. Hay que corregir R2-01 antes de aprobar: la regla contradice otra de un documento del mismo rango, así que no se resuelve con la jerarquía, y su corrección posterior cambiaría el significado de una regla normativa e invalidaría la aprobación. Los hallazgos LOW pueden corregirse en la misma ronda o aceptarse como deuda justificada. R2-05 no exige cambiar el historial.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `specs/workflow.md:55`, `specs/qa-policy.md:65` | SPEC-005-FR-007, SPEC-005-FR-011 | La corrección de R1-03 dispone que el commit de renumeración sustituya los identificadores «incluidos los de las rondas de revisión existentes» y lo declara «la única modificación permitida de una ronda ya emitida». `qa-policy.md:65` establece que las rondas anteriores «nunca se borran ni reescriben», y la plantilla (`review-template.md:5`) y el encargo (`qa-policy.md:151`) repiten que no se modifican. Ambos documentos tienen el mismo rango en la jerarquía de la constitución, de modo que un coordinador ante una colisión no puede resolver la contradicción aplicando el superior. Afecta a la conservación de los registros de QA. | Preferiblemente, corregir `workflow.md:55` para que las rondas emitidas se conserven sin cambios y la correspondencia entre identificadores antiguos y nuevos quede en el mensaje del commit de renumeración, como proponía la ronda 1. La afirmación de que la renumeración no invalida las aprobaciones es compatible con `qa-policy.md:109`, porque no es un cambio sustancial. Si se mantiene la excepción, hay que recogerla en `qa-policy.md:65`, en la plantilla y en el encargo, lo que exige una ronda nueva de T003. |
| R2-02 | LOW | `specs/workflow.md:177`, `:193`, `:339`, `:349` | SPEC-005-FR-006, SPEC-005-FR-037 | `:177` define la columna Papel como quién registra la transición en los artefactos. Con esa definición, el arquitecto y el implementador registran sus transiciones en `spec.md` y `tasks.md` (`:181-186`, `:246-253`), pero en el trabajo en paralelo solo el coordinador edita esos archivos (`:339`). SPEC-005 aplica esa regla a sus subagentes delegados (`tasks.md:25`, `plan.md:213`). Además, el responsable del proyecto tendría que registrar él mismo `- Cancelación:` (`:193`). Por último, `:177` sitúa `- Bloqueo:` en el commit de registro, pero `:349` limita ese commit a estados, casillas y campos `Commit` y `QA`, y omite la fila del índice que exigen `:175` y `qa-policy.md:118`. | Precisar que la columna indica quién decide o ejecuta la transición y que el coordinador la registra cuando trabaja con agentes delegados o cuando decide el responsable. Otra opción es añadir la excepción en `:339`. Alinear la lista de `:349` con `:175`, `:177` y `qa-policy.md:118`. |
| R2-03 | LOW | `specs/workflow.md:13`, `:30`, `:36-39` | SPEC-005-FR-008 | Tras la corrección, cambiar un comentario de cualquier código es editorial, también en `web/app.js` y `web/style.css`, que tienen comentarios. Sin embargo, el ejemplo de `:30` justifica la clase con «porque `web/` cambia», criterio que ya no es general. Además, la constitución (VIII.3) exige comprobar en navegador cualquier cambio en `web/`, y el procedimiento editorial no lo menciona. Un agente que lo siga podría omitir esa comprobación. | Cambiar el motivo de `:30` a «porque cambia un estilo de `web/`». Excluir de la clase editorial los comentarios de `web/` o indicar en el procedimiento que esos cambios siguen requiriendo la comprobación de VIII.3. |
| R2-04 | LOW | `specs/workflow.md:76` | SPEC-005-FR-007 | El párrafo sobre `RF` y `RNF` empieza con un espacio sobrante introducido por la corrección. No altera la presentación. | Eliminar el espacio. |
| R2-05 | LOW | Mensajes de `ed8ad52` y `33d96f4` | Proceso (`workflow.md:347`, `plan.md:210`) | El cuerpo del commit de la tarea debe indicar el resultado de sus validaciones (`:347`), y el commit de envío, los resultados del lote (`plan.md:210`). `ed8ad52` solo registra la comprobación de enlaces y `33d96f4` no registra ningún resultado, aunque la validación de T002 incluye `./custodia test` y la lectura cruzada. No se declara ningún resultado falso, y esta ronda reproduce la suite con resultado satisfactorio. | Ninguna sobre el historial. En las correcciones y los envíos siguientes, registrar el resultado de cada validación de la tarea. |

### Limitaciones

- Los diagramas Mermaid no se renderizaron porque no hay un renderizador local y no se descargaron herramientas. Su correspondencia con las tablas se comprobó sobre el texto. No bloquea la aceptación.
- `tests/test_docs.py` todavía no existe porque corresponde a T008. Las afirmaciones de `:100` y `:297` sobre lo que comprueba no pueden verificarse en esta ronda. Deben contrastarse en la revisión de T008 y en la auditoría final. Es una limitación del arranque declarada en `spec.md` y en `tasks.md`. No bloquea la aceptación.
- La orden de numeración solo considera las ramas que conoce este clon. No bloquea la aceptación.
- La independencia procede de un contexto nuevo. El revisor usa el mismo proveedor que la coautoría declarada en los commits, algo que permite `qa-policy.md:21`. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T002, flujo de trabajo en `specs/workflow.md`, creado en `9dbda67ee6e0` y corregido en `ed8ad526f4e9`, `85c0c7129b7e` y `69a4fbc2f633`. Abarca FR-005 a FR-009, FR-033 a FR-040 y NFR-011, y sus criterios AC-005 a AC-009, AC-043 y AC-044 a AC-051.
- Fecha: 2026-12-14
- Revisor: subagente de OpenCode con contexto nuevo, sin participación en la implementación ni en las correcciones
- Modelo: Qwen4 con OpenCode
- Documentos evaluados: `specs/workflow.md`, `AGENTS.md`, `specs/constitution.md` y `specs/qa-policy.md`. Para contrastar: `specs/definition-of-done.md`, `specs/index.md`, `specs/templates/review-template.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md` y las rondas 1 y 2 de este informe. Todos en la versión del commit revisado.
- Commit revisado: 414b2a832d84

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff` y `git diff --cached` | HEAD es `414b2a8`. Árbol limpio, sin cambios sin confirmar ni preparados. Se revisó el árbol de trabajo. |
| `git show --stat` de los cuatro commits, `git log -- specs/workflow.md` y `git merge-base --is-ancestor` | `9dbda67` crea `specs/workflow.md` (365 líneas); `ed8ad52` lo corrige (24 inserciones y 14 eliminaciones); `85c0c71` lo corrige (11 inserciones y 8 eliminaciones) y pasa T002 a `IMPLEMENTED` en `tasks.md`; `69a4fbc` añade la regla de tarea obligatoria por requisito MUST (1 línea). Los cuatro son ancestros del commit revisado. `workflow.md` no cambia después de `69a4fbc`. |
| Dependencia T001 | `VERIFIED` con su ronda 1 `APPROVED` sobre `015bf8d`, que contiene `4ad0447`, el commit de T001. |
| T003 | `VERIFIED` con su ronda 2 `APPROVED`. `debbb9891cb4` es ancestro del commit revisado. |
| `./custodia test` | 171 pruebas superadas en 32,849 s, sin omisiones ni fallos. |
| `quickstart.md`, apartado 2 (cobertura) | 64 requisitos, 64 criterios y 14 tareas. `Sin incidencias`. Coincide con `analysis.md`. |
| `quickstart.md`, apartado 3 (enlaces) | 66 archivos y 0 enlaces rotos. |
| `quickstart.md`, apartado 5 (privacidad) | 1 coincidencia: `/home/x` en el cuerpo del checkpoint `e352a84`, que referencia el dato sintético de `tests/test_core.py:1014`. No es una ruta personal. |
| Orden de numeración de `workflow.md:45-53` | Devuelve `005`. El historial contiene las carpetas 001 a 005, igual que `specs/index.md`. |
| Transiciones frente a diagramas, con un script temporal externo al repositorio que expande los orígenes múltiples, «Cualquiera salvo» y los retornos desde `BLOCKED` | Especificación: 38 aristas en la tabla y las mismas 38 en el diagrama, sin diferencias en ningún sentido. Tarea: 22 y 22, sin diferencias. Papeles: Arquitecto, Coordinador, Implementador y Responsable del proyecto; ninguna transición asignada al Revisor QA. |
| Fases frente a `criteria.md#ciclo-de-desarrollo` | Las 12 fases aparecen en orden con papel, entradas, salidas y condición de salida. El diagrama recorre el ciclo desde la constitución hasta el push autorizado. |
| AC-005 a AC-009 | Fases (`:141-170`). Transiciones con origen, destino, papel y condición, diagramas, `IMPLEMENTED` distinto de `VERIFIED` (`:243`) y fórmula del progreso (`:290`). Numeración, colisiones e identificadores (`:41-76`). Clasificación de cambios con criterios, ejemplos, regla de la duda y revisión editorial (`:7-39`). Procedimiento numerado para reanudar, cambiar requisitos, bloquearse, trabajar en paralelo y hacer relevos (`:306-378`). Se cumplen todos. |
| AC-044 a AC-051 | Progreso sin opcionales, con pesos previos y cierre condicionado a la auditoría (`:290`). Numeración permanente con la colisión como única excepción y orden según dependencias (`:53-57`). Convergencia con tareas trazables y gestión de cambios ante ampliaciones (`:152`, `:172`). Cancelaciones conservadas, sucesoras, sin verificación con comprobaciones pendientes y estados ajenos al supervisor (`:5`, `:239`, `:252`). Trabajo en paralelo (`:339-345`), Git (`:347-355`), reanudación y relevo (`:357-378`), bloqueos y discrepancias (`:321-337`). Se cumplen todos. |
| AC-043 (NFR-011) | Los dos diagramas de estados coinciden con sus tablas, según la comprobación anterior. El diagrama del ciclo coincide con la tabla de fases. |
| Lectura cruzada con la constitución | Sin contradicciones. La clasificación como PATCH coincide con el versionado. La integración sin squash ni rebase concuerda con XI.4. La conservación de cambios del usuario concuerda con XI.5. El revisor no registra transiciones y el coordinador sí, según `:178`. |
| Diff de `ed8ad52`, `85c0c71` y `69a4fbc` frente a los hallazgos de la ronda 2 | Detalle en la tabla de estado de los hallazgos anteriores. |
| Mensajes de `85c0c71`, `69a4fbc` y `97b98ae` | Las correcciones registran el resultado de sus validaciones; el envío registra SHA y estados por tarea, pero no los resultados del lote (R3-01). |

### Hallazgos

Estado de los hallazgos de la ronda 2:

| Id | Estado | Comprobación |
| --- | --- | --- |
| R2-01 | Corregido | `:55` declara que las rondas emitidas no se modifican, conservan los identificadores antiguos y se interpretan con la correspondencia del commit de renumeración, y pide una ronda nueva antes de integrar. Concuerda con `qa-policy.md:65`, la plantilla y el encargo. Sin contradicción. |
| R2-02 | Corregido | `:178` define la columna Papel como quién decide o ejecuta, y que el coordinador la registra siempre; el responsable decide cancelaciones y el coordinador las registra. `:352` incluye `- Bloqueo:` y la fila del índice en el commit de registro. `:342` asigna la edición de archivos compartidos al coordinador. |
| R2-03 | Corregido | `:30` justifica la clase con «cambia el comportamiento visible de `web/`». `:37` exige la comprobación en navegador de VIII.3 si el cambio toca `web/`, aunque sea un comentario. `:13`, `:15` y `:26` cubren comentarios y reordenaciones. |
| R2-04 | Corregido | `:76` empieza sin espacio sobrante (verificado con `cat -A`). |
| R2-05 | Corregido en parte | `85c0c71` registra `./custodia test` y la comprobación de enlaces; `69a4fbc` registra la comprobación de enlaces y justifica por qué la suite no cambia (verificado: ninguna prueba lee `workflow.md`). El envío `97b98ae` registra SHA y estados por tarea, pero no los resultados del lote (R3-01). |

Se cumplen todos los requisitos MUST y los criterios del alcance, y no quedan hallazgos CRITICAL, HIGH ni MEDIUM. R3-01 es LOW y puede corregirse en la misma ronda o aceptarse como deuda.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | Mensaje de `97b98ae`, `plan.md:210` | Proceso (`workflow.md:350`, `plan.md:210`) | El commit de envío registra el SHA y el estado de cada tarea, pero no los resultados de las validaciones del lote, que `plan.md:210` exige («El commit de envío registra resultados y SHA por tarea»). Las correcciones `85c0c71` y `69a4fbc` sí los registran. | En los envíos siguientes, registrar el resultado de cada validación del lote (p. ej., la suite y la comprobación de enlaces). Ninguna sobre el historial. |

### Limitaciones

- Los diagramas Mermaid no se renderizaron: no hay un renderizador local y no se descargaron herramientas. Su correspondencia con las tablas se comprobó sobre el texto. No bloquea la aceptación.
- `workflow.md:300` y `:365` describen en presente comprobaciones de `tests/test_docs.py`, que todavía no existe porque corresponde a T008. Esas afirmaciones no pueden verificarse en esta ronda; deben contrastarse en la revisión de T008 y en la auditoría final. Es una limitación del arranque declarada en `spec.md` y `tasks.md`. No bloquea la aceptación.
- La orden de numeración solo pudo considerar las ramas que conoce este clon. No bloquea la aceptación.
- La comprobación de privacidad devuelve 1 coincidencia (`/home/x` en el checkpoint `e352a84`), que es el dato sintético de `tests/test_core.py:1014`, no una ruta personal. No bloquea la aceptación.
- La independencia procede de un contexto nuevo. El revisor usa el mismo proveedor que la coautoría declarada en los commits, algo que permite `qa-policy.md:21`. No bloquea la aceptación.

- Veredicto: APPROVED
