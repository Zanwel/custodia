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
