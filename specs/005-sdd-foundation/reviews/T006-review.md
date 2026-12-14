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
