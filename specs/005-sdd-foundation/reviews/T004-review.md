# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T004, Definition of Ready y Definition of Done en `a750ba47c723`. FR-013, FR-014, AC-013 y AC-014.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,analysis,quickstart}.md` y `core/update.py`, en la versión del commit revisado.
- Commit revisado: 0cdf1a69aa6a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `0cdf1a6`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance. No hizo falta un worktree |
| `git show --name-status a750ba4`, `git merge-base --is-ancestor` y `git diff a750ba4 HEAD -- specs/definition-of-ready.md specs/definition-of-done.md` | El commit de la tarea solo añade los dos documentos y es ancestro del revisado. No hay cambios posteriores en ellos |
| Recuento de filas numeradas y cotejo elemento por elemento con `criteria.md:42-62` | 13 criterios en la DoR y 12 en la DoD, en el orden y con el sentido del anexo, cada uno con evidencia y fase. La DoR declara que la existencia de los archivos no basta (`definition-of-ready.md:3`). La DoD excluye el push (`definition-of-done.md:20`) y distingue los cuatro niveles (`definition-of-done.md:22-31`) |
| Lectura cruzada con la constitución, `workflow.md` y `qa-policy.md` | Las fases, transiciones y papeles citados coinciden con `workflow.md:133-184`. Se detectan las discrepancias R1-01 a R1-03 frente a X.2, V.3, III.6, el procedimiento de enmienda, el principio IV, `workflow.md:342` y `core/update.py:14,41-42` |
| Apartado 2 de `quickstart.md` (cobertura) | 64 requisitos, 64 criterios y 14 tareas. Sin incidencias |
| Apartado 3 de `quickstart.md` (enlaces y anclas) | 61 archivos, 0 enlaces rotos. Resuelven `workflow.md#fases`, `workflow.md#gestión-de-cambios` y `constitution.md#xi-git-y-publicación` |
| Apartado 5 de `quickstart.md` (privacidad) | 0 coincidencias que revisar |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,308 s, sin omisiones |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `specs/definition-of-ready.md:19` | SPEC-005-FR-013; constitución X.2, V.3, III.6 y enmiendas | La evidencia del criterio 13 enumera qué requiere autorización del responsable: «los cambios de seguridad, permisos, alcance o producto, y las excepciones a la constitución». Omite casos que la constitución reserva expresamente al responsable: las enmiendas de la constitución (`constitution.md:108`), el cambio del turno único de inferencia (`constitution.md:59`) y la retirada de exclusiones de `.gitignore` (`constitution.md:45`). Una especificación de tipo Proceso que enmiende la constitución podría cumplir el criterio 13 sin esa autorización. SPEC-005 es el propio ejemplo: su aclaración 8 registra la autorización de la constitución | Sustituir la enumeración por una remisión a todas las autorizaciones que la constitución reserva al responsable (X.2, III.1, III.6, III.7, V.3, enmiendas y excepciones) o añadir los casos que faltan |
| R1-02 | LOW | `specs/definition-of-done.md:12` | SPEC-005-FR-014 | La evidencia de «Se conservan las garantías de seguridad» solo comprueba el principio III. El aislamiento en Bubblewrap y los límites de cada papel (principio IV) también son garantías del supervisor según `AGENTS.md` y la severidad CRITICAL de `qa-policy.md:94` | Citar los principios III y IV, y la lista de seguridad si existe, como evidencia del criterio 6 |
| R1-03 | LOW | `specs/definition-of-done.md:29` | SPEC-005-FR-014 | El nivel «Versión publicada» se acredita cuando «la rama remota contiene los commits». Publicar una rama de trabajo lo cumpliría sin distribuir ninguna versión. Según `workflow.md:342`, la versión se distribuye al integrar en `main` y publicar, y `custodia update` solo avanza desde `origin/main` (`core/update.py:14,41-42`) | Acreditar el nivel con la presencia de los commits en `main` del remoto tras la autorización expresa, y distinguirlo de la publicación de una rama |

### Limitaciones

- AC-013 y AC-014 se cumplen. El veredicto pide corregir R1-01 antes de aprobar porque afecta a una garantía de autorización del responsable (X.2) en un documento normativo. Si se corrigiera después de aprobar, la aprobación quedaría invalidada. R1-02 y R1-03 pueden corregirse en la misma ronda.
- Las filas 3, 7 y 8 de la DoR y la fila 2 de la DoD atribuyen a `./custodia test` comprobaciones que implementará T008. Hoy no se pueden ejecutar y se contrastaron con el diseño de `plan.md:243-259`. La fila 8 de la DoD cita `CHANGELOG.md`, que creará T012. El enlace de `definition-of-done.md:18` a `docs/validacion.md` resuelve hoy y lo reescribirá T007 según `plan.md:113`.
- T004 depende de T002 y T003, que otro revisor examina en paralelo. Según la excepción de lote de `plan.md:212`, la tarea no puede pasar a `VERIFIED` hasta que ambas lo estén. Un cambio en `workflow.md` o `qa-policy.md` derivado de esa revisión puede exigir revisar de nuevo las referencias a fases y estados.
- No se consultaron servicios externos. Ruff no aplica porque la tarea no cambia Python, y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad, como admite `qa-policy.md:21`.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T004, corrección de R1-01 a R1-03 en `92d5acbcc086` sobre `a750ba47c723`. FR-013, FR-014, AC-013 y AC-014.
- Fecha: 2026-12-14
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `AGENTS.md`, `specs/{constitution,workflow,qa-policy}.md`, `specs/005-sdd-foundation/{spec,criteria,plan,tasks,quickstart}.md`, la ronda 1 de este informe y `core/update.py`, en la versión del commit revisado.
- Commit revisado: 33d96f491778

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `33d96f4`. Solo hay dos archivos del usuario sin seguimiento, ajenos al alcance. No hizo falta un worktree |
| `git merge-base --is-ancestor` de `a750ba4` y `92d5acb`, `git show 92d5acb` y `git diff --stat 92d5acb HEAD -- specs/definition-of-ready.md specs/definition-of-done.md` | Ambos commits son ancestros del revisado. La corrección solo cambia tres filas de los dos documentos. No hay cambios posteriores |
| R1-01: fila 13 de la DoR frente a `constitution.md:40,45,46,59,92,108,123` | Remite a la constitución y enumera X.2, III.1, III.6, III.7, V.3, las enmiendas y las excepciones. De X.2 solo omite la publicación remota y los bloqueos, que no son condiciones de preparación: la publicación queda fuera de la DoD y la regula XI |
| R1-02: fila 6 de la DoD | Cita los principios III y IV, la seguridad y el aislamiento, y la lista de seguridad si existe |
| R1-03: nivel «Versión publicada» frente a `core/update.py:13-14,42,123-126` y `workflow.md:352` | Exige los commits en `origin/main` del remoto oficial y aclara que publicar otra rama no publica una versión. `custodia update` solo acepta un `origin` que apunte al repositorio oficial y avanza desde `refs/remotes/origin/main` |
| Recuento y cotejo con `criteria.md:42-62` | 13 criterios en la DoR y 12 en la DoD, en el orden del anexo y con evidencia y fase. Se mantienen la declaración de que los archivos no bastan (`definition-of-ready.md:3`), la exclusión del push (`definition-of-done.md:20`) y los cuatro niveles (`definition-of-done.md:22-31`) |
| Coherencia con las correcciones de T002 y T003 (`git diff 0cdf1a6 HEAD -- specs/workflow.md specs/qa-policy.md`) | Las fases y anclas citadas no cambian. La DoR asigna el cambio de estado al coordinador, como `workflow.md:177`. La DoD exige los requisitos MUST, de acuerdo con `APPROVED` en `qa-policy.md:88` y con la deuda de SHOULD de `qa-policy.md:100` |
| Apartados 2, 3 y 5 de `quickstart.md` | 64 requisitos, 64 criterios y 14 tareas sin incidencias. 66 archivos y 0 enlaces rotos. 0 coincidencias de privacidad |
| `git diff --check a750ba4^ 33d96f4` sobre los dos documentos | Sin errores |
| `git diff --stat 1509bca HEAD -- core web custodia pyproject.toml .gitignore tests` | Sin salida |
| `./custodia test` | 171 pruebas superadas en 33,365 s, sin omisiones |

### Hallazgos

Estado de los hallazgos anteriores:

- R1-01 corregido. `definition-of-ready.md:19` cubre todas las autorizaciones que la constitución reserva al responsable y que afectan a la preparación.
- R1-02 corregido. `definition-of-done.md:12` cita los principios III y IV.
- R1-03 corregido. `definition-of-done.md:29` acredita la publicación con `origin/main` y la distingue de la publicación de otra rama.

No hay hallazgos nuevos.

### Limitaciones

- Las filas 3, 7 y 8 de la DoR y la fila 2 de la DoD atribuyen a `./custodia test` comprobaciones que implementará T008. `tests/test_docs.py` no existe en el commit revisado. Se contrastaron con el diseño de `plan.md:243-259`. Siguen pendientes `CHANGELOG.md`, que creará T012, y la reescritura del enlace a `docs/validacion.md` de `definition-of-done.md:18`, que hará T007.
- T004 depende de T002 y T003, que siguen en `IN_QA` y se revisan aparte. Según `workflow.md:251` y la excepción de lote de `plan.md:212`, no puede pasar a `VERIFIED` hasta que ambas lo estén. Si su revisión cambia fases, estados o anclas, habrá que volver a cotejar estas referencias.
- No se consultaron servicios externos. Ruff no aplica porque la tarea no cambia Python, y no hay cambios en `web/`.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md:21`).

- Veredicto: APPROVED
