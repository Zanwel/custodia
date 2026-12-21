# Revisión · SPEC-020

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: spec.md, plan.md, tasks.md, analysis.md y checklists/requirements.md (fases 1 a 6)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/020-vigencia-aprobaciones/spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md; contraste con specs/qa-policy.md, specs/workflow.md, specs/roadmap.md y tests/test_docs.py
- Commit revisado: e2208bc9f176

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es e2208bc9f176 y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida) |
| Lectura de `tests/test_docs.py` | `parse_tasks`, `review_rounds`, `reviewed_commit`, `field` y `ROW` existen, como indica el plan |
| Contraste del plan con la política de QA (Invalidación) | La lista de cambios no invalidantes se amplía en dos puntos (R1-01) |
| Contraste del campo `Archivos` con las tareas existentes | Hay entradas de directorio (`borradores/`) y «ambos README» sin comillas; no hay comodines |
| `git log --merges` | Sin commits de fusión en la historia |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `spec.md:57`, `plan.md:48-52`, `analysis.md:17` | SPEC-020-FR-003 | FR-003 y el plan descartan las líneas `- Bloqueo:` de `tasks.md` y las líneas `Estado`, `Versión` y `Bloqueo` de `spec.md`. La política de QA solo enumera estado, casilla, `Commit`, `QA`, fila del índice, versionado, editoriales e informe. El análisis afirma que el plan aplica la política «sin ampliarla». FR-003 no menciona `spec.md`, pero el plan sí. | Justificar en las aclaraciones de `spec.md` la ampliación respecto a la política (un bloqueo es administrativo) o ajustarla. Alinear FR-003, el plan y el análisis sobre las mismas líneas descartadas. |
| R1-02 | MEDIUM | `plan.md:44-52` | SPEC-020-FR-001, SPEC-020-FR-002 | El alcance de una revisión de especificación son todos los artefactos, incluido `tasks.md`, pero el filtro administrativo se define solo para «la sección de la tarea». No se indica cómo se aplica al archivo completo. Si se compara entero, cada transición de tarea (estado, casilla, `Commit`, `QA`) marcará como candidata la aprobación de la especificación. Además, el plan añade el alcance de auditoría final («cualquier archivo»), que FR-001 no recoge. Con ese alcance, cualquier commit posterior a una auditoría final de una especificación aún activa, aunque sea ajeno, sería candidato, lo que contradice la regla de la política sobre archivos ajenos. | Definir el filtro por sección para todas las del archivo de tareas y reflejarlo en FR-001 o FR-003. Acotar el alcance de la auditoría final a la carpeta de la especificación y a los archivos de sus tareas, o justificar su tratamiento y añadirlo a FR-001 y a un criterio. |
| R1-03 | MEDIUM | `spec.md:73-82`, `plan.md:62`, `tasks.md:17-20` | SPEC-020-FR-004 | El código 2 (errores), el informe de un commit no antecesor de `HEAD` y el informe mal formado figuran en casos límite y escenarios de error. Ningún FR los exige ni ningún AC los verifica: FR-004 solo habla de «código distinto cuando haya [candidatos]». La aceptación de T001 no cubre errores. El código 2 solo existe en el plan. Los casos límite son comportamiento, no solo narrativa. | Añadir un requisito MUST sobre la distinción entre candidatos y errores (códigos 1 y 2) y criterios para commit ajeno a la historia, informe sin commit revisado y cambio mixto en `tasks.md`. Reflejarlos en la aceptación de T001. |
| R1-04 | LOW | `spec.md:94` | SPEC-020-FR-003 | La suposición «se confirmará en el plan con el historial de SPEC-016 y SPEC-017» sigue abierta: el plan no recoge esa confirmación ni qué prefijos de línea se hallaron. | Registrar en el plan o en las aclaraciones la comprobación hecha sobre el historial, o retirar la suposición. |
| R1-05 | LOW | `spec.md:55`, `plan.md:38` | SPEC-020-FR-001 | FR-001 habla de «la última ronda APPROVED» y el plan de «la última ronda, que cuenta solo si es APPROVED». Son semánticas distintas cuando una ronda posterior es CHANGES_REQUESTED: el plan deja esa revisión sin informar y FR-001 podría tomar una anterior. | Fijar la semántica en FR-001 e indicar si una revisión cuya última ronda no es aprobada se omite o se informa. |
| R1-06 | LOW | `plan.md:44-52` | SPEC-020-FR-002, SPEC-020-FR-003 | El diseño no cubre varios casos: archivos borrados o renombrados (`git show` previo o posterior inexistente), commits de fusión, entradas de directorio en `Archivos` (como `borradores/`) y un `Archivos` sin comillas que resulte en alcance vacío y devuelva `vigente` en falso. El descarte de versionado tampoco distingue la primera asignación, que forma parte de la auditoría final, de un recálculo. | Indicar que un archivo ausente antes o después se informa como candidato, que un alcance vacío es un error y cómo se expanden los directorios. Documentar el límite de versionado en la guía. |
| R1-07 | LOW | `plan.md:100`, `tasks.md:17-19` | SPEC-020-AC-004, SPEC-020-NFR-001 | La prueba de duración sobre el repositorio real forma parte de `./custodia test` y puede ser inestable en máquinas lentas, pues la suite dura unos 95 s. Además, una prueba sobre el repositorio vivo depende de su estado. | Afirmar en esa prueba solo la duración con margen y la inmutabilidad del árbol y el índice, sin depender del código de salida. |

### Limitaciones

Es una revisión de especificación: no existe implementación que ejecutar. El NFR de cinco segundos no se pudo medir y solo se evaluó su viabilidad por el diseño (una llamada a `rev-list` por revisión y dos `git show` por archivo afectado). No hay hallazgos CRITICAL ni HIGH. Los MEDIUM exigen corrección antes de aprobar porque dejan ambigua la clasificación y los errores.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-020
- Alcance: spec.md, plan.md, tasks.md, analysis.md y checklists/requirements.md (fases 1 a 6), incluido el tratamiento de los hallazgos de la ronda 1
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/020-vigencia-aprobaciones/spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md; contraste con specs/qa-policy.md, specs/workflow.md, specs/index.md y tests/test_docs.py
- Commit revisado: aa48ac0f3188

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | FR-003, el plan y el análisis citan el registro de QA del flujo, que enumera estados, casillas, `Commit`, `QA`, `- Bloqueo:` y fila del índice. Coinciden en las mismas líneas descartadas |
| R1-02 | Corregido | El plan aplica el filtro de `tasks.md` al archivo entero en las revisiones de especificación y auditoría y por sección en las de tarea. FR-001 define el alcance de la auditoría final |
| R1-03 | Corregido | FR-006 y AC-006 cubren los errores y el código 2. T001 los incluye en la aceptación. Persiste una laguna menor de criterios (R2-02) |
| R1-04 | Corregido | La suposición queda marcada como confirmada con las cifras del historial |
| R1-05 | Corregido en lo esencial | El plan omite la revisión cuya última ronda no es `APPROVED`. FR-001 no lo dice de forma expresa (R2-03) |
| R1-06 | Corregido en parte | Casos límite y plan cubren borrados, renombrados, fusiones, carpetas y alcance vacío. El tratamiento de la versión sigue contradictorio (R2-01) |
| R1-07 | Corregido en lo esencial | El plan limita la prueba sobre el repositorio real a duración e inmutabilidad. AC-004 sigue exigiendo cinco segundos sin margen (R2-04) |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es aa48ac0f3188 y el árbol está limpio |
| `git log e2208bc9f176..HEAD` | Dos commits: registro de la ronda 1 y atención de los hallazgos. Solo tocan artefactos de SPEC-020 |
| `./custodia test` | 491 pruebas, OK (1 omitida), 95 s |
| Contraste de FR-003 con `workflow.md#commits-e-integración` | El registro de QA permite estados, casillas, `Commit`, `QA`, `- Bloqueo:`, fila del índice e informes: coincide con FR-003 |
| Contraste del versionado con `qa-policy.md#invalidación` y `workflow.md#asignación-y-registro` | La política deja en la auditoría final la primera asignación y el recálculo con cambio de incremento. Hay contradicción con el plan (R2-01) |
| Campo `Archivos` de todas las tareas del repositorio | Todas usan comillas invertidas salvo la expresión «ambos README», que el plan cubre |
| Especificaciones activas y número de informes | 2 activas y 83 informes: el NFR de cinco segundos es viable por diseño. No hay implementación que medir |
| Consistencia de `analysis.md` y del índice | Recuentos correctos: 6 FR y 1 NFR, 6 AC. El estado `IN_SPEC_REVIEW` coincide en `spec.md` y en el índice |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `spec.md:57,78`, `plan.md:51-53` | SPEC-020-FR-003 | FR-003 y el plan descartan `- Versión:` y los ajustes de versionado en todo tipo de revisión. El caso límite dice que se descartan «en las revisiones de tarea y de especificación porque la primera asignación la examina la auditoría final», lo que implica no descartarlos en la auditoría. El plan lo contradice («incluida su primera asignación … que examina la auditoría final») y la política de QA deja en la auditoría la primera asignación y el recálculo con cambio de incremento. Un commit posterior a una auditoría aprobada que recalcula con otro incremento no se señalaría. | Decidir y escribir una sola regla por tipo de revisión. Por ejemplo, descartar la versión y sus ajustes solo en tarea y especificación, y en la auditoría descartar los recálculos que conservan el incremento, o informar como candidato todo cambio de versión posterior a la auditoría. Reflejarla en FR-003, el caso límite, el plan y un criterio. |
| R2-02 | LOW | `spec.md:68-76,86-93` | SPEC-020-FR-002, SPEC-020-FR-003 | Los casos límite de carpeta, borrado, renombrado, fusión y versión no tienen criterio de aceptación propio. Solo AC-003 cubre el cambio mixto. El plan los incluye en la estrategia de pruebas, pero ni AC ni la aceptación de T001 los nombran, así que `test_docs.py` y el revisor no pueden exigirlos. | Añadir un criterio, o ampliar AC-001 y AC-003, que enumere borrado, renombrado, fusión, carpeta y alcance de auditoría final, y citarlo en T001. |
| R2-03 | LOW | `spec.md:55` | SPEC-020-FR-001 | FR-001 dice «tomar la última ronda … si su veredicto es APPROVED» pero no dice qué se informa cuando la última ronda no está aprobada. Solo el plan indica que se omite. Es un comportamiento observable que un requisito MUST debería fijar. | Añadir a FR-001 o FR-004 que una revisión cuya última ronda no es `APPROVED` no se informa. |
| R2-04 | LOW | `spec.md:90`, `plan.md:100` | SPEC-020-AC-004 | AC-004 exige menos de cinco segundos sin margen. El plan dice que la prueba afirma la duración «con margen» sin fijarlo. Una suite de unos 95 s en máquinas lentas puede hacer inestable un umbral exacto. | Fijar en el plan o la aceptación de T001 el umbral de la prueba, por ejemplo 5 s medidos en la orden y un margen explícito para la aserción automática. |
| R2-05 | LOW | `tasks.md:30`, `qa-policy.md` (sección Invalidación) | SPEC-020-FR-005 | La política de QA describe la comprobación manual con `git diff SHA HEAD` y T002 solo modifica `workflow.md`, la guía de pruebas y el roadmap. La política quedaría con un procedimiento distinto del flujo, contra la regla de enlazar en lugar de copiar. | Añadir a T002 un enlace desde la política a la orden, o justificar en las aclaraciones por qué no se toca. |

### Limitaciones

Es una revisión de especificación: no existe implementación. El NFR de cinco segundos solo se evaluó por el diseño y el tamaño del repositorio. No hay hallazgos CRITICAL ni HIGH. El MEDIUM R2-01 deja una regla de clasificación ambigua y debe resolverse antes de aprobar. Los LOW pueden aceptarse como deuda si se justifican.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-21

- Especificación: SPEC-020
- Alcance: spec.md, plan.md, tasks.md, analysis.md y checklists/requirements.md (fases 1 a 6), incluido el tratamiento de los hallazgos de las rondas 1 y 2
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/020-vigencia-aprobaciones/spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md; contraste con specs/qa-policy.md, specs/workflow.md, specs/roadmap.md, specs/definition-of-ready.md y tests/test_docs.py
- Commit revisado: 1b5aac522808

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 a R1-07 | Corregidos | Ya valorados como corregidos o corregidos en lo esencial en la ronda 2. Los restos se retomaron como R2-01 a R2-05 |
| R2-01 | Corregido | FR-003, el caso límite de versión (`spec.md:74`), el plan (apartado 4, viñetas de `spec.md` y versionado) y AC-007 aplican una sola regla: el versionado se descarta en las revisiones de tarea y de especificación y es candidato en la auditoría final. Coincide con la política (`qa-policy.md`, Invalidación), que reserva a la auditoría la primera asignación y el recálculo con cambio de incremento |
| R2-02 | Corregido | AC-007 cubre carpeta, borrado, renombrado, fusión, versionado por tipo de revisión y última ronda sin aprobar. T001 lo cita en criterios y en aceptación |
| R2-03 | Corregido | FR-001 fija que una revisión cuya última ronda no es `APPROVED` se informa como `sin aprobación vigente` y no se compara. Es una decisión distinta de la sugerida (informar en lugar de omitir), coherente con el plan y con AC-007 |
| R2-04 | Corregido con reserva | AC-004 y el plan fijan cinco segundos de reloj sin margen, y ya no hay ambigüedad. Queda el riesgo de inestabilidad (R3-02) |
| R2-05 | Corregido | T002 incluye `specs/qa-policy.md` en `Archivos` y sustituye el procedimiento manual por un enlace a la orden |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 1b5aac522808 y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida), 93 s |
| Contraste de FR-003 con `workflow.md#commits-e-integración` | El registro de QA permite estados, casillas, `Commit`, `QA`, `- Bloqueo:`, fila del índice e informes: coincide con FR-003 y el plan |
| Contraste del versionado con `workflow.md#versionado` y `qa-policy.md#invalidación` | Regla por tipo de revisión coherente entre FR-003, caso límite, plan y AC-007 |
| Campo `Archivos` de las 64 tareas del repositorio | Todas las rutas van entre comillas invertidas, salvo «ambos README». No hay comodines ni entradas con espacios. Ninguna termina en `/` hoy, de modo que la regla de carpetas es previsión y la cubre AC-007 |
| Suposición sobre las líneas administrativas (historial de `tasks.md` de SPEC-016 y SPEC-017) | Reproducida de forma aproximada con `git log -p` sobre los commits «registra»: la mayoría de las líneas empiezan por casilla, `Estado`, `Commit`, `QA` o `- Bloqueo:` y el resto son altas o correcciones de tareas, como la de R1-03 de SPEC-017. Las cifras exactas del texto (165 y 8) dependen del método de recuento y no se reprodujeron |
| Consistencia de `analysis.md` y checklist | 7 requisitos (6 FR y 1 NFR) y 7 criterios, todos con tarea. Estado `IN_SPEC_REVIEW` igual en `spec.md` y en el índice |
| Contraste con la Definition of Ready | Objetivos, alcance, requisitos, plan, tareas, riesgos, constitución y análisis presentes. Falta solo la aprobación (criterio 12), que es esta revisión. Autorizaciones: la aclaración del 2026-12-21 deja constancia de que no se necesita ninguna |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `spec.md:30-40`, `plan.md:48-53`, `tasks.md` (T002) | SPEC-020-FR-005 | La política manda examinar también las dependencias, las entradas de la revisión y el árbol de trabajo (`git diff HEAD`). La orden solo compara commits sobre el alcance declarado: no mira cambios sin commitear, el `spec.md` de una revisión de tarea ni las tareas de las que depende. Ni la especificación ni T002 enumeran qué queda a cargo del coordinador, aunque T002 promete la «revisión a mano solo para lo que la orden no decide» | Enumerar en `spec.md` (Fuera de alcance) o en la aceptación de T002 los límites: árbol de trabajo, entradas y dependencias. La guía de pruebas los documenta |
| R3-02 | LOW | `spec.md:87`, `plan.md:98` | SPEC-020-AC-004, SPEC-020-NFR-001 | La prueba automática afirma cinco segundos de reloj sin margen dentro de una suite de 93 s. Una máquina cargada o con la caché de Git fría puede dar un falso fallo. La decisión consta en el plan, pero no el riesgo ni cómo atenuarlo | Aceptable si T001 lo registra como límite. Opciones: medir la duración de la orden en una ejecución aislada, o documentar que un fallo por tiempo se repite antes de investigarlo |
| R3-03 | LOW | `spec.md:56,88`, `tasks.md` (T002) | SPEC-020-FR-005 | T002 modifica también `specs/qa-policy.md` (R2-05), pero FR-005 y AC-005 solo hablan del flujo. Ningún criterio comprueba el enlace desde la política | Citar la política en FR-005 y en AC-005, o en la aceptación de T002 (ya lo hace) con una comprobación concreta |
| R3-04 | LOW | `spec.md:54`, `plan.md:51` | SPEC-020-FR-003 | La política de versionado conserva las fechas y el texto de las secciones del registro. FR-003 descarta «los encabezados de versión» sin precisar si un cambio de fecha en el encabezado también se descarta | Precisar que solo se ignora el número de versión del encabezado `## X.Y.Z · AAAA-MM-DD` y que un cambio de fecha o de texto es candidato |
| R3-05 | LOW | `spec.md:55` | SPEC-020-FR-004 | FR-004 habla de informar «vigente o con candidatos», pero FR-001 y FR-006 añaden `sin aprobación vigente` y `error`. El código de salida de una especificación con revisiones sin aprobación vigente (0 si no hay candidatos) puede leerse como «todo vigente» | Enumerar en FR-004 los cuatro resultados y aclarar que `sin aprobación vigente` no cambia el código de salida |

### Limitaciones

Es una revisión de especificación: no existe implementación. El NFR de cinco segundos se evaluó solo por el diseño (una llamada a `rev-list` por revisión y dos `git show` por archivo afectado, con 83 informes y dos especificaciones activas en la ronda 2). Las cifras de la suposición sobre el historial no se reprodujeron exactamente. Ningún hallazgo es CRITICAL, HIGH ni MEDIUM; los cinco LOW pueden aceptarse como deuda o atenderse en la implementación sin devolver la especificación a revisión.

- Veredicto: APPROVED
