# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T006, `specs/README.md`, `specs/index.md` y `specs/roadmap.md` en `ac628dc30464`. FR-016, FR-017, FR-018, AC-016, AC-017 y AC-018.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/README.md`, `specs/index.md`, `specs/roadmap.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,research,quickstart}.md`, `specs/005-sdd-foundation/reviews/{spec-review,T001-review}.md`, los manifiestos y resúmenes de `specs/001` a `specs/004`, `docs/sdd.md`, `docs/validacion.md`, `.gitignore` y `core/common.py`, en la versión del commit revisado.
- Commit revisado: 0cdf1a69aa6a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `0cdf1a6`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance |
| `git show --name-status ac628dc` y `git diff ac628dc HEAD -- specs/README.md specs/index.md specs/roadmap.md` | El commit solo añade los tres archivos y es ancestro del revisado. No hay cambios posteriores |
| `ls -d specs/[0-9]*/` frente a las filas del índice, la orden de numeración de `workflow.md:44-50` y `git log --all --name-only -- specs/` | Hay cinco carpetas, cinco filas y ningún número de otra rama ni retirado. SPEC-005 figura `IN_PROGRESS` en `spec.md:4` y en el índice. 001 a 004 no tienen `spec.md` y conservan `AGENTS.md` y `spec/custodia.json`. Su marca coincide con `workflow.md:127` y con la aclaración 5 |
| Aprobaciones citadas por AC-016 | Ronda 3 `APPROVED` como último veredicto de `reviews/spec-review.md`. T001 tiene `[x]`, `VERIFIED` y ronda `APPROVED` en `reviews/T001-review.md`. No hay revisión final ni enlace a ella |
| Nombres, dependencias y commits de 001 a 004 | Los nombres coinciden con los H1 y manifiestos. `e9d24eb` añade la propuesta de 001 y `b15dae7` las de 002 y 003. 003 depende de 002 (`003/spec/overview.md:5`) y 004 de 001 (`004/spec/requirements.md:23`). 004 también cita 002 (R1-01). `docs/validacion.md` contiene la cobertura de las tres implementadas |
| Fuentes del roadmap | H8 y H9 en `research.md:53-54`, SR-15 y SR-21 en `spec-review.md:57,63`, aclaración 2 de `spec.md`, resúmenes de 001 y 004 (línea 3 de cada uno) y `workflow.md:287`. Además, `.gitignore:14-17` excluye `.claude/`, `.codex/` y `.opencode/`, `git tag` está vacío y `git ls-files` no contiene licencia ni `.github/`. `VERSION = "2.0.0"` está en `core/common.py:21` |
| Cotejo con FR-016 a FR-018 | El índice tiene los siete campos y ningún estado de tarea. El roadmap recoge las ocho materias de FR-017 y la integración continua, con fuente, separadas de las especificaciones aprobadas. `specs/README.md` explica la estructura, la separación de `docs/` y de `custodia-sdd/1` y el formato legado |
| Apartados 2, 3 y 5 de `quickstart.md` | 64 requisitos, 64 criterios y 14 tareas sin incidencias. 61 archivos y 0 enlaces rotos. 0 coincidencias de privacidad |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,308 s, sin omisiones |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/index.md:10` | SPEC-005-FR-016 | La fila de SPEC-004 solo declara la dependencia de SPEC-001. Sin embargo, su RF-003 conserva y amplía la recuperación de QA de SPEC-002 (`specs/004-razonamiento-qa/spec/requirements.md:24-25`, con enlace a 002) y su caso C05 la prueba (`testing.md:13`). Con el criterio que llevó a declarar SPEC-001 desde `requirements.md:23`, debería figurar también SPEC-002. No bloquea, porque SPEC-002 ya está implementada y SPEC-004 declarará sus dependencias al redactarse en el formato vigente | Añadir SPEC-002 a las dependencias de SPEC-004 o explicar en las notas el criterio seguido con las filas legadas |
| R1-02 | LOW | `specs/roadmap.md:11` | SPEC-005-FR-017 | «`VERSION` sigue en `2.0.0`» puede leerse como un archivo, pero el repositorio no tiene ninguno con ese nombre. El dato es la constante de `core/common.py:21` | Nombrar la constante y su archivo |

### Limitaciones

- La parte automática de AC-016 («When se ejecuta `./custodia test`») corresponde a T008. Se verificó a mano. `specs/index.md:3` ya atribuye a la suite esa comprobación, que hasta T008 no existe.
- `specs/roadmap.md:10` dice que `SECURITY.md` explica qué hacer mientras tanto. Ese archivo lo creará T012, y la afirmación debe comprobarse en esa tarea y en la auditoría final. Los enlaces a `docs/operacion.md`, `docs/sdd.md` y `docs/validacion.md` (`specs/README.md:21,25` e `index.md:15`) resuelven hoy y los reescribirá T007.
- El estado del repositorio en GitHub (aviso privado de vulnerabilidades, escaneo de secretos) procede de H8. No se volvió a consultar para no usar servicios externos. Se comprobó lo que el clon permite: sin etiquetas, sin licencia y sin `.github/`.
- T006 depende de T002, que otro revisor examina en paralelo. No puede pasar a `VERIFIED` hasta que T002 lo esté. Ruff no aplica y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md:21`).

- Veredicto: APPROVED

## Ronda 2 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T006, corrección de R1-01 y R1-02 en `a6f95c944966` sobre `ac628dc30464`, que invalida la aprobación de la ronda 1. FR-016, FR-017, FR-018, AC-016, AC-017 y AC-018.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/README.md`, `specs/index.md`, `specs/roadmap.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,research}.md`, los informes de `specs/005-sdd-foundation/reviews/`, los manifiestos, resúmenes y requisitos de `specs/001` a `specs/004`, `.gitignore` y `core/common.py`, en la versión del commit revisado.
- Commit revisado: 33d96f491778

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `33d96f4`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance |
| `git merge-base --is-ancestor` de `ac628dc` y `a6f95c9`, `git show a6f95c9` y `git diff --stat a6f95c9 HEAD -- specs/README.md specs/index.md specs/roadmap.md` | Ambos commits son ancestros del revisado. La corrección cambia una línea de `index.md` y otra de `roadmap.md`. No hay cambios posteriores |
| R1-01: `index.md:10` frente a `004-razonamiento-qa/spec/requirements.md:23,25` y una búsqueda de referencias cruzadas entre 001 y 004 | SPEC-004 declara SPEC-001 y SPEC-002, las dos que enlaza su RF-003. No cita SPEC-003. SPEC-003 conserva SPEC-002 por `003-integridad-y-continuidad/spec/overview.md:5`, y 001 y 002 no citan otras |
| R1-02: `roadmap.md:11` | Nombra la constante `VERSION` de `core/common.py`, que vale `"2.0.0"` en `core/common.py:21`. `git tag` sigue vacío |
| Índice frente a las carpetas: `ls -d specs/[0-9]*/`, la orden de `workflow.md:48-50` y `git log --all --name-only -- specs/` | Cinco carpetas, cinco filas y los números 001 a 005, sin otros en ramas ni retirados. SPEC-005 figura `IN_PROGRESS`, `Proceso` y `ninguna` en `spec.md:4-7` y en el índice. 001 a 004 no tienen `spec.md` y conservan `AGENTS.md` y `spec/custodia.json`. `e9d24eb` y `b15dae7` existen y cambian `core/` |
| Aprobaciones de AC-016 | El último veredicto de `reviews/spec-review.md` (ronda 3) es `APPROVED`. La única casilla `[x]` es T001, `VERIFIED`, con ronda `APPROVED` sobre `015bf8d`, y `git diff --stat 015bf8d HEAD` sobre sus archivos no muestra cambios. No existe ninguna `final-review.md` |
| FR-017 y AC-017 | Las ocho materias de FR-017 y la integración continua citan su fuente: H8 y H9 en `research.md:53-54`, SR-15 y SR-21 en `spec-review.md:57,63`, la aclaración 2 de `spec.md`, los resúmenes de 001 y 004 y `workflow.md:297`. `.gitignore:14-17` excluye `.claude/`, `.codex/` y `.opencode/`. Ninguna entrada figura como especificación aprobada |
| FR-018 y AC-018 | `specs/README.md` no cambia desde la ronda 1 y sigue explicando la estructura, la separación de `docs/` y de `custodia-sdd/1` y el formato legado |
| Apartados 2, 3 y 5 de `quickstart.md` | 64 requisitos, 64 criterios y 14 tareas sin incidencias. 66 archivos y 0 enlaces rotos. 0 coincidencias de privacidad |
| `git diff --check a750ba4^ 33d96f4` sobre los tres archivos | Sin errores |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,365 s, sin omisiones |

### Hallazgos

Estado de los hallazgos anteriores:

- R1-01 corregido. La fila de SPEC-004 declara SPEC-001 y SPEC-002.
- R1-02 corregido. El roadmap identifica la constante y su archivo.

No hay hallazgos nuevos.

### Limitaciones

- La parte automática de AC-016 corresponde a T008. `tests/test_docs.py` no existe en el commit revisado y `specs/index.md:3` ya atribuye esa comprobación a la suite. Se verificó a mano.
- `specs/roadmap.md:10` remite a `SECURITY.md`, que creará T012. Los enlaces a `docs/operacion.md`, `docs/sdd.md` y `docs/validacion.md` de `specs/README.md:21,25` y `specs/index.md:15` resuelven hoy y los reescribirá T007.
- El estado del repositorio en GitHub procede de H8. No se volvió a consultar para no usar servicios externos.
- Registro del estado, ajeno al alcance de T006: el mensaje de `a6f95c9` dice que T006 «vuelve a IMPLEMENTED», pero ese commit no modifica `tasks.md` y `33d96f4` la mantiene en `IN_QA`. En el commit revisado, `IN_QA` refleja la situación real porque se pide esta ronda. Sin embargo, `workflow.md:250-255` no prevé ninguna transición desde `IN_QA` cuando se invalida una aprobación que esperaba a sus dependencias, mientras que `qa-policy.md:125` pide devolver el elemento a su estado de trabajo en el mismo commit. Es una laguna del flujo y de la política, y se señala al coordinador para la revisión de T002 y T003 o para la convergencia. No afecta a este veredicto.
- T006 depende de T002, que sigue en `IN_QA` y se revisa aparte. No puede pasar a `VERIFIED` hasta que T002 lo esté. Ruff no aplica y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md:21`).

- Veredicto: APPROVED
