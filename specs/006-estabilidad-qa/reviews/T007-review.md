# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T007 (commit 1f4efbe3b2ef): documentación en `docs/architecture/recovery.md`, `sandbox-and-security.md` y `orchestration.md`, registro de `docs/development/validation.md` y `CHANGELOG.md`; criterios SPEC-006-AC-003, AC-008 y AC-010, requisitos FR-003, FR-008 y FR-009. T001 a T006 están verificadas y solo se usan para contrastar lo documentado
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: los cinco archivos del alcance, `core/office.py`, `core/common.py`, `specs/006-estabilidad-qa/spec.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 54cb14d95696

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 54cb14d95696 y el árbol está limpio. No hizo falta un worktree |
| `./custodia test` | 249 pruebas, OK. Incluye `tests/test_docs.py` |
| Lectura de `changed_review_files`, `TRACKING`, `dirty_event`, `dirty_hint`, `dirty_count`, `dirty_halt` y de `Office.execute`/`Office.finish` (`core/office.py`) frente a `recovery.md` | La clasificación, las extensiones, la condición del comando de comprobación, los textos, el orden y el tope de rutas, el contador `dirty`, `DIRTY_LIMIT = 3`, los reinicios (`OK`, `DONE`, `FAIL`, `GATE`, `QA_GATE`, otra identidad, Desbloquear y Reanudar) y el bloqueo sin `escalate` coinciden. El evento de seguimiento solo se registra con dictamen utilizable, como se documenta |
| Lectura de `store_size`, `light_blocker`, `build_light_git`, `light_source` y `copy_repository` frente a `sandbox-and-security.md` | Coinciden: umbral de 1 GiB, `git clone --depth 2 --no-local --no-checkout` sobre el URI `file`, entorno de `common.git` (sin ganchos, sin configuración del sistema ni del usuario, protocolo `file`), `config` del original, sin `refs/remotes`, índice, `info/exclude` e `info/attributes` por copia, condiciones de la copia completa (submódulos, alternos, `.git` que no es carpeta, superficial, LFS, índice dividido, fallo) y motivo registrado una vez. Las dos copias (`execute` y `check_delivery`) usan `copy_repository` |
| Contraste del diagrama de `Office.finish` y de la tabla de `recovery.md` con el código | `QA_DIRTY` suma `retries` mientras no se alcance `DIRTY_LIMIT` y pasa a `HALT` en el tercero, como dibuja el diagrama |
| Enlaces y anclas nuevos (`recovery.md#cambios-en-la-copia-de-revisión`, `sandbox-and-security.md#copias-de-revisión-y-comprobación`, `reviews/`, `analysis.md`) | Existen |
| SHAs del `CHANGELOG.md` (`9874f87`, `b70b700`, `8374886`, `3fc9950`, `b4c5580`, `ad351fe`, `506a9d2`) | Todos existen y su asunto corresponde a la tarea indicada |
| Cifras de `validation.md` | 249 pruebas confirmadas por la ejecución. 202 de línea base coinciden con `reviews/spec-review.md`. 7724 y 540 KiB coinciden con el mensaje de `b4c5580`. Las clases `ReviewChanges`, `TrackingChanges`, `DirtyLimit`, `Copies` y `Growth` existen en los archivos citados |
| Mutación sobre una exportación del commit fuera del repositorio: URI sin codificar (`"file://" + ruta`) en `build_light_git`; repetir el aviso de `growth_warned` | Ambas hacen fallar `test_qa_copies.py`, de acuerdo con lo registrado |
| Búsqueda de `descart`, `dictamen`, `copytree` y `copia de revisión` en `docs/`, `README.md` y `README.en.md` | Dos restos de comportamiento anterior en `orchestration.md` (R1-01) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `docs/architecture/orchestration.md:9` y `:38` | SPEC-006-FR-003, SPEC-006-AC-003 y criterio de T007 (cada documento describe el comportamiento implementado) | El paso 5 de la lista dice que, al cierre, «si la copia presenta cambios, descarta el dictamen y abre otra sesión de QA». Tras SPEC-006 eso solo ocurre con cambios de producto o pruebas: un `OK` o `FAIL` con solo documentos o imágenes modificados se conserva. El texto contradice `recovery.md` y el código, y el mismo documento ya enlaza las reglas dos secciones más abajo. Además, el diagrama de la comprobación sigue con `copytree sin .custodia` aunque `check_delivery` usa ahora `copy_repository`, que el propio diagrama de QA ya nombra | Reformular el paso 5 sin repetir las reglas (por ejemplo, «Custodia clasifica las diferencias y descarta el dictamen solo si hay cambios de producto o pruebas») con enlace a `recovery.md#cambios-en-la-copia-de-revisión`. Cambiar `copytree` por `copy_repository` en la línea 38 |
| R1-02 | LOW | `docs/architecture/recovery.md:47` | SPEC-006-FR-008 | Dice que **Desbloquear** y **Reanudar** vacían además la nota del bloqueo. El código (`core/office.py:1339` y `:1380`) solo la vacía si la tarea tenía el campo `dirty`, es decir, si el bloqueo venía de los descartes. En otros bloqueos la nota se conserva | Precisarlo: «Si el bloqueo venía de los descartes, vacían además su nota» |
| R1-03 | LOW | `CHANGELOG.md:11-16` | SPEC-006-FR-003 | La entrada cita un SHA por tarea y no recoge las correcciones posteriores a la aprobación que cambian el comportamiento (`1d4b603`, que añade el índice dividido y `info/attributes`, y `a114310`). Quien consulte el SHA de T005 no ve esas condiciones | Añadir los SHAs de las correcciones a la línea de su tarea, o indicar que el detalle está en el historial de la rama |
| R1-04 | LOW | `docs/development/testing.md:22-23` | SPEC-006-FR-009 | La tabla de cobertura no menciona `tests/test_qa_copies.py` (copia ligera, aviso de crecimiento) ni `DirtyLimit`. `validation.md` sí los cita, pero el índice de pruebas queda incompleto. Está fuera de los archivos de T007 | Añadir una fila o ampliar «Integridad y continuidad» y «Recuperación de QA». Puede hacerse en la auditoría final |

### Limitaciones

- No se ejecutaron pruebas con inferencia real ni se probó un repositorio de más de 1 GiB: el umbral se redujo con `patch` en las pruebas, como indica `validation.md`. No bloquea la aceptación.
- La afirmación de `validation.md` de que dos mutaciones sobrevivieron al principio no es verificable en los artefactos de Git: los mensajes de los commits solo registran que, al final, las mutaciones hacen fallar las pruebas. Se comprobó que hoy fallan. No bloquea.
- Las rutas y los números de línea de `core/office.py` son los del commit revisado.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T007 (commits 1f4efbe3b2ef y 51220bd770d7): documentación en `docs/architecture/recovery.md`, `sandbox-and-security.md` y `orchestration.md`, registro de `docs/development/validation.md`, `docs/development/testing.md` y `CHANGELOG.md`; criterios SPEC-006-AC-003, AC-008 y AC-010, requisitos FR-003, FR-008 y FR-009. T001 a T006 están verificadas y solo se usan para contrastar lo documentado
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: los archivos del alcance, `core/office.py`, `tests/test_qa_copies.py` y `tests/test_qa_recovery.py`, en la versión del commit revisado
- Commit revisado: a23a96b160b2

### Estado de los hallazgos de la ronda 1

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | El paso 5 de `orchestration.md` distingue ahora los cambios de producto o pruebas (descartan el dictamen) de los de documentos o imágenes (lo conservan) y enlaza a `recovery.md#cambios-en-la-copia-de-revisión`. El diagrama usa `copy_repository`. Queda un matiz editorial menor (R2-01) |
| R1-02 | Corregido | `recovery.md` limita el vaciado de la nota a una tarea bloqueada por descartes, como hacen `core/office.py:1338` y `:1379` (`if t.pop("dirty", None)`). Queda un matiz menor (R2-02) |
| R1-03 | Corregido | La entrada del `CHANGELOG.md` añade `a114310`, `0605f27` y `1d4b603` a la línea de su tarea. Los tres SHAs existen y su asunto corresponde a T002, T004 y T005 |
| R1-04 | Corregido | `testing.md` recoge el bloqueo al tercer descarte, la clasificación, el dictamen conservado con cambios de seguimiento, el encargo de QA y una fila nueva «Copias y crecimiento» que enlaza a `tests/test_qa_copies.py`, que existe |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es a23a96b160b2 y el árbol está limpio. No hizo falta un worktree |
| `./custodia test` | 249 pruebas, OK. Incluye `tests/test_docs.py` |
| Diff de `51220bd` (cinco archivos) y de `a23a96b` (solo `tasks.md`: SHA del commit y estado IN_QA) | La corrección solo toca los documentos citados en los hallazgos. No cambia código ni pruebas, así que lo verificado en la ronda 1 sobre `recovery.md`, `sandbox-and-security.md` y `validation.md` sigue vigente. `validation.md` conserva las 249 pruebas, que coinciden con la ejecución |
| Contraste del paso 5 y del diagrama de `orchestration.md` con `Office.execute`, `Office.finish` y `changed_review_files` | Coinciden: el descarte se produce con cambios de producto o pruebas y el dictamen `OK` o `FAIL` se conserva con solo seguimiento si hay comando de comprobación |
| Contraste de la nota de bloqueo con `core/office.py:1338`, `:1379` y `:1908-1913` | La nota solo se vacía si existía el campo `dirty`. El campo se crea en cada descarte y se elimina con `OK`, `DONE`, `FAIL`, `GATE` y `QA_GATE` |
| SHAs del `CHANGELOG.md` (`9874f87`, `b70b700`, `8374886`, `3fc9950`, `b4c5580`, `ad351fe`, `506a9d2`, `a114310`, `0605f27`, `1d4b603`) y los de `tasks.md` | Todos existen como commits y su asunto corresponde a la tarea indicada |
| Enlaces nuevos de `testing.md` y de `orchestration.md` (`recovery.md#cambios-en-la-copia-de-revisión`, `tests/test_qa_copies.py`) y clases `Copies`, `Integration`, `Growth` y `DirtyLimit` | Existen. `tests/test_docs.py` los comprueba |
| Unicidad de cada dato: reglas y contador solo en `recovery.md`, copia ligera solo en `sandbox-and-security.md`, crecimiento en `orchestration.md` con enlace; `orchestration.md`, `testing.md` y `CHANGELOG.md` enlazan o resumen sin copiar el texto | Cumple el criterio de «un solo documento por dato» |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `docs/architecture/orchestration.md:9` | SPEC-006-FR-003 | La frase «Los cambios solo en documentos o imágenes se descartan y conservan el dictamen» es ambigua (el sujeto de «conservan» no es claro) y omite que la conservación exige comando de comprobación. Sin él, esos cambios descartan el dictamen. El enlace inmediato a `recovery.md` da el detalle, por lo que no contradice el código | Reformular, por ejemplo, «Si solo cambian documentos o imágenes, el dictamen se conserva en las condiciones que indica la recuperación» |
| R2-02 | LOW | `docs/architecture/recovery.md:47` | SPEC-006-FR-008 | «Una tarea bloqueada por descartes» es una aproximación. El código vacía la nota si la tarea conserva el campo `dirty`, y este puede seguir presente con 1 o 2 descartes cuando el bloqueo viene de otra causa. Es un caso límite sin consecuencia práctica (la nota se vuelve a generar) | Dejarlo o precisar «una tarea con descartes anotados» |

### Limitaciones

- No se ejecutaron pruebas con inferencia real ni se probó un repositorio de más de 1 GiB: el umbral se redujo con `patch` en las pruebas, como indica `validation.md`. No bloquea la aceptación.
- La afirmación de `validation.md` de que dos mutaciones sobrevivieron al principio sigue sin poder verificarse en Git (limitación de la ronda 1). No bloquea.
- Los números de línea de `core/office.py` son los del commit revisado.
- Ninguno de los hallazgos de esta ronda incumple un requisito MUST ni un criterio de aceptación del alcance. Pueden corregirse en la auditoría final.

- Veredicto: APPROVED
