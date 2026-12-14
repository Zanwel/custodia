# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T005, las nueve plantillas de `specs/templates/` en `3c4706aa4421`. FR-015 y AC-015.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/templates/{spec,plan,tasks,research,data-model,quickstart,checklist,analysis,review}-template.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md`, `specs/005-sdd-foundation/checklists/requirements.md` y `core/common.py`, en la versión del commit revisado.
- Commit revisado: 0cdf1a69aa6a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `0cdf1a6`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance |
| `git show --name-status 3c4706a` y `git diff 3c4706a HEAD -- specs/templates` | El commit solo añade las nueve plantillas y es ancestro del revisado. No hay cambios posteriores |
| Cotejo de cada plantilla con `criteria.md:64-80` | `spec`, `plan`, `research`, `data-model` y `checklist` contienen todos los apartados del anexo. `plan-template.md` cubre además V.2, II.2, II.4 y la tabla de los once principios con sus nombres exactos. `tasks`, `analysis`, `review` y `quickstart` presentan las carencias de R1-01 a R1-04 |
| Cotejo de los formatos de línea con `workflow.md:91-123` y `plan.md:135-166` | Coinciden la cabecera de `spec.md`, los tipos, el requisito, el criterio, el encabezado y el orden de los campos de tarea, y la ronda con `- Commit revisado:` y `- Veredicto:` al final. `grep -n "Obligatoria\|Bloqueo\|Sustituida\|Cancelación" specs/templates/*.md` no encuentra ninguno de los campos condicionales |
| Análisis sintético en un directorio temporal con copias de `spec-template.md` y `tasks-template.md` | Se reconocen la cabecera (`DRAFT`, `Funcionalidad`, `ninguna`, `ninguna`), dos requisitos MUST, dos criterios Given/When/Then y las dos tareas con los once campos en orden. La orden provisional de cobertura de `quickstart.md` no reconoce los marcadores `SPEC-NNN` porque busca dígitos. Es esperable en una plantilla y T008 debe tenerlo en cuenta |
| Comprobación de variables de `quickstart-template.md` | `CUSTODIA_DATA` y `CUSTODIA_ROOT` existen en `core/common.py:16-17` |
| Apartados 2, 3 y 5 de `quickstart.md` | 64 requisitos, 64 criterios y 14 tareas sin incidencias. 61 archivos y 0 enlaces rotos. 0 coincidencias de privacidad. Las plantillas no contienen enlaces |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,308 s, sin omisiones |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/templates/tasks-template.md:3-41` y `specs/templates/spec-template.md:3-14` | SPEC-005-FR-015, SPEC-005-AC-015 | El anexo exige que la plantilla de tareas permita «señalar bloqueos y trabajo opcional» (`criteria.md:72`). FR-015 exige además los formatos de línea que lee la prueba documental. Ninguna plantilla contiene ni menciona `- Obligatoria: no` ni `- Bloqueo:` de las tareas (`workflow.md:122-123`, `plan.md:165-166`). Tampoco aparecen los campos condicionales de la cabecera `- Bloqueo:`, `- Sustituida por:` y `- Cancelación:` (`workflow.md:98`), aunque la prueba comprobará el bloqueo con motivo (`plan.md:256`). El cálculo del progreso depende de `- Obligatoria: no` (`workflow.md:277`) | Añadir a `tasks-template.md` un ejemplo o líneas comentadas de `- Obligatoria: no` y de `- Bloqueo: motivo y quién puede resolverlo`, este último solo en `BLOCKED`. Indicar en el comentario de `spec-template.md` los tres campos condicionales con su formato y cuándo se usan |
| R1-02 | MEDIUM | `specs/templates/analysis-template.md:3-12` | SPEC-005-FR-015 | El comentario pide derivar la cobertura y no duplicar matrices manuales, pero la sección Cobertura propone una matriz manual por requisito. La plantilla tampoco orienta las búsquedas del anexo de tareas sin requisitos y criterios imposibles de verificar (`criteria.md:77`). Solo menciona los ciclos | Sustituir la matriz por medidas derivadas, como hace el análisis de SPEC-005: requisitos con criterio y con tarea, criterios con tarea, tareas sin requisitos, referencias inexistentes, ciclos y criterios no verificables. Citar las búsquedas del anexo en la plantilla |
| R1-03 | LOW | `specs/templates/review-template.md:3-17` | SPEC-005-FR-015 | La plantilla solo muestra la primera ronda. No indica que las rondas siguientes registran el estado de los hallazgos anteriores (`qa-policy.md:78`). Tampoco que `Documentos evaluados` incluye la versión cuando difiere del commit revisado (`qa-policy.md:75`, `criteria.md:89`), ni que una transcripción del coordinador se señala en el informe (`qa-policy.md:60`) | Añadir estas tres indicaciones al comentario o a la ronda de ejemplo |
| R1-04 | LOW | `specs/templates/quickstart-template.md:1-5` | SPEC-005-FR-015 | A diferencia de `research-template.md:3` y `data-model-template.md:3`, la plantilla no indica que el artefacto solo se crea si la comprobación manual aporta evidencia (`workflow.md:80`, «cuando proceda» en `criteria.md:75`). Tampoco pide sustituir los marcadores ni retirar las instrucciones | Añadir el comentario de aplicabilidad y de sustitución, como en las demás plantillas opcionales |

### Limitaciones

- La comprobación automática de AC-015 con `./custodia test` corresponde a T008. Esta ronda la sustituye por la lectura elemento por elemento y por el análisis sintético descrito.
- T005 depende de T002 y T003, que otro revisor examina en paralelo. Si cambian los formatos de `workflow.md` o los campos de `qa-policy.md`, habrá que volver a cotejar las plantillas. La tarea no puede pasar a `VERIFIED` hasta que ambas dependencias lo estén.
- Las plantillas no contienen órdenes que se puedan ejecutar contra el sistema, salvo la preparación de `quickstart-template.md`. Se leyó sin ejecutarla. No se consultaron servicios externos, Ruff no aplica y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md:21`).

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T005, corrección de R1-01 a R1-04 en `0d37680d56aa` sobre `3c4706aa4421`. FR-015 y AC-015.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/templates/{spec,plan,tasks,research,data-model,quickstart,checklist,analysis,review}-template.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md` y la ronda 1 de este informe, en la versión del commit revisado.
- Commit revisado: 33d96f491778

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `33d96f4`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance |
| `git merge-base --is-ancestor` de `3c4706a` y `0d37680`, `git show 0d37680` y `git diff --stat 0d37680 HEAD -- specs/templates` | Ambos commits son ancestros del revisado. La corrección solo cambia cinco plantillas. No hay cambios posteriores |
| R1-01 frente a `workflow.md:105,129-130` y `criteria.md:72` | `tasks-template.md:7-10` explica `- Obligatoria: no` y `- Bloqueo:` con su orden al final de la tarea, y T002 muestra el primero (`tasks-template.md:47`). `spec-template.md:14-17` indica `- Bloqueo:`, `- Sustituida por:` y `- Cancelación:` con su formato y su estado |
| R1-02 frente a `criteria.md:77` | `analysis-template.md:3-21` sustituye la matriz por medidas derivadas con su orden e incluye tareas sin requisitos o sin criterios, referencias inexistentes, criterios no verificables y ciclos |
| R1-03 frente a `qa-policy.md:60,75,78,82` | `review-template.md:7-12` indica la versión de los documentos, el estado de los hallazgos anteriores, la numeración `R2-NN` y la transcripción del coordinador |
| R1-04 frente a `workflow.md:87` | `quickstart-template.md:3-6` indica cuándo se crea el artefacto y que se sustituyen los marcadores |
| Cotejo de las nueve plantillas con `criteria.md:64-80` | Cubren los apartados del anexo. Las opcionales indican cuándo proceden y el plan pide justificar los apartados no aplicables |
| Cotejo de formatos con `workflow.md:98-130`, tras las correcciones de T002 | Coinciden la cabecera, los tipos, el requisito, el criterio, el encabezado de tarea, el orden de los trece campos y la ronda con `- Commit revisado:` y `- Veredicto:` al final. El único formato de línea nuevo de T002 es el de retirada (`workflow.md:70`), que no figura en las tablas de formatos |
| Instanciación en un directorio temporal: `spec-template.md` y `tasks-template.md` con `SPEC-NNN` sustituido por `SPEC-006`, analizadas con expresiones de los formatos y con la orden del apartado 2 de `quickstart.md` | Se reconocen la cabecera de seis líneas, dos requisitos MUST, dos criterios Given/When/Then y dos tareas con los once campos en orden y `Obligatoria` en duodécimo lugar en T002. La orden termina con «2 requisitos, 2 criterios, 2 tareas» y «Sin incidencias». No distingue las tareas opcionales, así que no detecta R2-01 |
| Apartados 2, 3 y 5 de `quickstart.md` | 64 requisitos, 64 criterios y 14 tareas sin incidencias. 66 archivos y 0 enlaces rotos. 0 coincidencias de privacidad |
| `git diff --check a750ba4^ 33d96f4 -- specs/templates` | Sin errores |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,365 s, sin omisiones |

### Hallazgos

Estado de los hallazgos anteriores:

- R1-01 corregido. Las plantillas de tareas y de especificación recogen los campos condicionales con el formato y el orden del flujo.
- R1-02 corregido. La cobertura usa medidas derivadas e incluye las búsquedas del anexo.
- R1-03 corregido. La plantilla de revisión explica las rondas siguientes, la versión de los documentos y la transcripción.
- R1-04 corregido. La plantilla de comprobación manual indica cuándo procede y que se sustituyen los marcadores.

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/templates/tasks-template.md:34-47`, `specs/templates/spec-template.md:58` | SPEC-005-FR-015 | La tarea de ejemplo T002, marcada `- Obligatoria: no`, es la única que cubre `SPEC-NNN-NFR-001` y `SPEC-NNN-AC-002`, y la plantilla de especificación declara ese requisito como MUST. Al instanciar ambas, un requisito obligatorio depende solo de trabajo que no cuenta en el progreso (`workflow.md:287`). La especificación podría pasar a `IN_FINAL_REVIEW` con todas las tareas obligatorias verificadas (`workflow.md:188`) sin implementarlo. La convergencia y el criterio 1 de la DoD lo detendrían, pero la plantilla muestra una práctica incoherente con ellos | Vincular la tarea opcional del ejemplo a un requisito SHOULD o MAY, o mantener T002 obligatoria y mostrar `- Obligatoria: no` en una tercera tarea que cubra un requisito no obligatorio. Conviene añadir al comentario que cada requisito MUST necesita al menos una tarea obligatoria |
| R2-02 | LOW | `specs/templates/tasks-template.md:11` | SPEC-005-FR-015 | «Una tarea sin requisitos ni criterios no es válida» solo invalida la tarea que carece de ambos. La condición de salida de la fase 5 exige que cada tarea cite requisitos y criterios (`workflow.md:146`), y `analysis-template.md:18` cuenta las «tareas sin requisitos o sin criterios» | Redactar la regla completa, por ejemplo: «Cada tarea cita al menos un requisito y un criterio. Si le falta alguno, vincúlala o elimínala antes del análisis» |

Ninguno de los dos afecta a AC-015 ni a un requisito MUST. Pueden corregirse más adelante, con una nueva ronda por la invalidación que eso supone, o aceptarse como deuda justificada: los ejemplos se sustituyen al instanciar la plantilla y la convergencia y la auditoría final comprueban la cobertura de los requisitos MUST.

### Limitaciones

- La comprobación automática de AC-015 con `./custodia test` corresponde a T008. `tests/test_docs.py` no existe en el commit revisado, así que la prueba preparada que cita el mensaje de `0d37680` no es evidencia. Se sustituyó por la lectura de cada plantilla y la instanciación sintética.
- La corrección de T002 introduce en `workflow.md:70` la línea de retirada `- ~~SPEC-NNN-FR-NNN~~ Retirado el AAAA-MM-DD: motivo.`. No figura en las tablas de formatos del flujo ni del plan, así que FR-015 no la exige en las plantillas. Si T008 la interpreta, conviene mencionarla en `spec-template.md`.
- T005 depende de T002 y T003, que siguen en `IN_QA` y se revisan aparte. No puede pasar a `VERIFIED` hasta que ambas lo estén. Si cambian los formatos de `workflow.md` o los campos de `qa-policy.md`, habrá que volver a cotejar las plantillas.
- No se ejecutó la preparación de `quickstart-template.md`. No se consultaron servicios externos. Ruff no aplica y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md:21`).

- Veredicto: APPROVED
