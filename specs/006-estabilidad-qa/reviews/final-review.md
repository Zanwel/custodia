# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: auditoría final de la especificación completa, de la base `506a9d2` a `4bd071f3bb0e` (`git diff 506a9d2..HEAD`, 27 archivos): los 13 requisitos (FR-001 a FR-010 y NFR-001 a NFR-003), los 15 criterios de aceptación, las 7 tareas y los 12 criterios de la Definition of Done. Incluye las correcciones posteriores a la aprobación de tareas concretas (`0605f27`, `1d4b603` y `6b2dfd7`), que no tuvieron ronda propia, y la seguridad y privacidad (principios III y IV), la compatibilidad de contratos y estado, la documentación y la trazabilidad
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_session_integrity.py`, `tests/test_qa_recovery.py`, `tests/test_qa_copies.py`, `specs/006-estabilidad-qa/` (`spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `analysis.md` y `reviews/`), `docs/architecture/recovery.md`, `orchestration.md`, `sandbox-and-security.md`, `docs/development/testing.md`, `validation.md`, `CHANGELOG.md`, `specs/index.md` y `specs/roadmap.md`, en la versión del commit revisado
- Commit revisado: 4bd071f3bb0e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 4bd071f3bb0e y el árbol está limpio. No hizo falta un worktree |
| `./custodia test` | 249 pruebas, OK (38 s). Incluye `tests/test_docs.py` |
| `git diff 506a9d2..HEAD` (código, pruebas, documentación, índice, roadmap) | Lectura completa del diff de `core/office.py` y de la documentación. Sin cambios en `web/`, la API, la CLI ni la configuración |
| FR-001, FR-002, NFR-002: lectura de `changed_review_files` frente al código anterior | Recorre el mismo índice y los mismos controles (`..` y rutas absolutas lanzan `Halt`, carpetas con enlace, borrado, cambio de tipo, de enlace y de permiso de ejecución) y acumula en lugar de devolver el primero. `TRACKING` tiene las nueve extensiones, sin `.txt`, comparadas con `.lower()`. `tolerate` solo con comando de comprobación. No hay lecturas que sigan enlaces (`lstat`, `readlink`) ni ejecución de filtros. Orden con producto primero y tope de 200 con su total |
| FR-003, FR-004, AC-003 a AC-005, AC-015: lectura de `Office.execute` y `Office.finish` | Con cambios de producto o pruebas se sustituye el resultado por `QA_DIRTY`, no se ejecuta la comprobación y la sesión se descarta. Con solo seguimiento se conserva el resultado y se anota `qa_tracking`. El evento de seguimiento solo se registra con un dictamen utilizable. La copia no se traslada al original. La comprobación corre sobre otra copia del original |
| FR-005 a FR-007, AC-006, AC-007: `short_path`, `listed_paths`, `dirty_event`, `dirty_hint`, `QA_ORDER` | Recorte por la izquierda a 50 caracteres, cinco rutas con total, dictamen en el evento y no en la nota, orden de no modificar archivos versionados con relevos, decisiones, evidencias, informes y notas y su prevalencia, tanto en revisión ordinaria como en auditoría. `record` recorta a 420. Incumplimiento en el tercer descarte: R1-01 |
| FR-008, AC-008, AC-009, AC-013: `dirty_count`, `DIRTY_LIMIT`, `delivery_identity`, acciones `resume` y `unblock` | El contador usa la identidad (HEAD, fase, criterio y comando), tolera estados mal formados, se reinicia con `OK`, `DONE`, `FAIL`, `GATE` y `QA_GATE`, y con **Desbloquear** y **Reanudar**. `SILENT`, `RETRY`, `QA_LIMIT`, `STOP` y `REFOCUS` no lo tocan. Al tercero pasa a `HALT` sin `escalate` ni `ROUNDS`. `settle` y las tareas independientes siguen como antes |
| FR-009, NFR-003, AC-010, AC-011: lectura de `light_blocker`, `build_light_git`, `light_source` y `copy_repository` y experimento propio con un repositorio sintético de 8 commits, ruta con espacios, `core.fileMode=false` y un ejecutable, con `LIGHT_LIMIT` reducido por `patch` | Copia con 2 commits (`git log`), `git status --porcelain` vacío, `git diff HEAD~1 --stat` operativo, sin remotos y sin la ruta del original dentro del `.git` de la copia. Submódulos, `.git` que no es carpeta, alternos, superficial, LFS, índice dividido o fallo usan la copia completa y registran el motivo. El entorno de `common.git` impide ganchos y configuración global |
| FR-010, AC-012: lectura de `store_bytes`, `growth_note` y del bloque de crecimiento de `Office.finish` | El aviso se emite una vez por tarea y umbral, con estado mal formado normalizado y el campo se retira al aprobar. Casos límite: R1-02 y R1-05 |
| NFR-001: `migrate_task`, `data-model.md`, `dirty_count` y la lectura de `growth_warned` | Los dos campos son opcionales y se leen con tolerancia. No hay cambios en la API, la CLI ni la configuración |
| Correcciones posteriores a la aprobación: `0605f27`, `1d4b603`, `6b2dfd7` | Cada una responde a hallazgos de su revisión, son pequeñas, no alteran requisitos ni contratos y están cubiertas por pruebas que hoy pasan. Su contenido queda revisado en esta auditoría. Trazabilidad: R1-04 |
| Seguridad y privacidad (principios III y IV): búsqueda en el diff de rutas personales, correos, tokens e identificadores de sesión | Sin coincidencias en lo versionado salvo referencias genéricas a `.local/` del método de la investigación. Las cifras de `research.md` y `analysis.md` son agregadas. No cambian montajes, red ni permisos del sandbox. Los ejemplos y las pruebas usan datos sintéticos |
| Documentación: contraste de `recovery.md`, `orchestration.md`, `sandbox-and-security.md`, `testing.md`, `validation.md` y `CHANGELOG.md` con el código, y búsqueda de restos (`changed_review_file`, `copytree`, «Conserva los archivos versionados») en `docs/`, README y `web/` | Describen el comportamiento implementado y cada dato tiene un solo documento. No quedan restos del comportamiento anterior fuera de los artefactos históricos. La excepción son las tres rutas del bloqueo (R1-03) |
| Trazabilidad: casillas, estados, SHAs y última ronda de cada revisión | Las siete tareas están `[x]` y `VERIFIED`, con último veredicto `APPROVED` (T002 y T007 en su ronda 2). Los SHAs citados existen. `spec.md` e índice están en `IN_FINAL_REVIEW`. T006 es opcional (`Obligatoria: no`) y está verificada |

### Definition of Done

| # | Criterio | Resultado |
| --- | --- | --- |
| 1 | Requisitos MUST satisfechos | No. FR-005 queda incumplido en el tercer descarte (R1-01). El resto se cumple |
| 2 | Tareas obligatorias verificadas | Sí |
| 3 | Pruebas pertinentes | Sí. 249 pruebas OK. No hay `quickstart.md` |
| 4 | Sin regresiones conocidas | Sí. Suite completa y diff completo revisado |
| 5 | Hallazgos bloqueantes resueltos | Ninguna revisión de tarea deja CRITICAL ni HIGH abiertos. Esta auditoría abre R1-01 |
| 6 | Garantías de seguridad | Sí |
| 7 | Contratos compatibles o migrados | Sí. Campos opcionales y sin migración |
| 8 | Documentación actualizada | Sí, con R1-03 y R1-04 como matices |
| 9 | Auditoría final aprobada | No, pendiente de la corrección de R1-01 |
| 10 | Evidencia reproducible | Sí. Las órdenes de las tareas y de `validation.md` se reproducen |
| 11 | Trabajo en commits locales | Sí, con la salvedad de R1-04 |
| 12 | Limitaciones documentadas | Sí. `validation.md` y esta sección |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py` (`Office.finish`, rama `HALT`) y `tests/test_qa_recovery.py:265-282` | SPEC-006-FR-005, O4, criterio de éxito «Cada dictamen descartado queda en el historial con su veredicto y sus rutas» | Cuando el descarte alcanza `DIRTY_LIMIT`, `finish` convierte `QA_DIRTY` en `HALT` y la rama `HALT` solo registra «Requiere revisión · <motivo>». El motivo (`dirty_halt`) nombra el número de descartes y hasta tres rutas, pero no el dictamen descartado (`OK`, `FAIL` u otro) ni el total de rutas. Solo en el tercero se pierde el dictamen: es el caso que corresponde al revisor que más veces reincidió y, si era un `FAIL`, sus hallazgos no llegan a corrección ni quedan en el historial, que es el problema 4 de la especificación. La prueba de bloqueo solo comprueba el motivo | Registrar también el evento de `dirty_event(out["qa_verdict"], out["qa_changes"])` del tercer descarte antes o dentro del evento de bloqueo (por ejemplo, un evento `error` previo o ampliar `dirty_halt` con el dictamen y el total, dentro de los 420 caracteres) y añadir una aserción en `test_third_discard_blocks_without_recovery_and_lets_another_task_run` que compruebe el dictamen y el total del tercer descarte. Cambiar el código obliga a una ronda nueva |
| R1-02 | MEDIUM | `core/office.py` (`Office.finish`, bloque `growth`) | SPEC-006-FR-010 (SHOULD) | `kind` elige un solo umbral: `delta` si el aumento supera 128 MiB y, solo si no, `total`. Con el patrón de la noche observada, cada checkpoint añade más de 128 MiB y el almacén supera 2 GiB: tras el primer aviso `delta` ningún checkpoint posterior emite el aviso `total`, porque `delta` ya figura en `growth_warned` y el `elif` nunca se evalúa. «Una vez por tarea y umbral» pide que cada umbral avise por separado. No bloquea la aceptación, pero el aviso del tamaño total es el que más interesa al operador | Evaluar los dos umbrales por separado y registrar los que superen su límite y aún no figuren en `growth_warned`, con una prueba que cubra ambos superados a la vez y un segundo checkpoint |
| R1-03 | LOW | `specs/006-estabilidad-qa/plan.md:105` y `specs/006-estabilidad-qa/data-model.md` (sección Restricciones) | SPEC-006-FR-008 | Los dos artefactos dicen que el motivo del bloqueo cita cinco rutas. Desde `0605f27`, `dirty_halt` cita tres para que el evento conserve su frase final dentro de 420 caracteres. Los artefactos no recogen la decisión | Cambiar «cinco» por «tres» en ambos y anotar el motivo en las aclaraciones de `spec.md` o en `plan.md` |
| R1-04 | LOW | `specs/006-estabilidad-qa/tasks.md` (campo `Commit` de T004, T005 y T006) y `CHANGELOG.md:11-16` | DoD 11 | Las correcciones posteriores a la aprobación (`0605f27`, `1d4b603`, `6b2dfd7`) no figuran en el campo `Commit` de su tarea. El `CHANGELOG.md` cita las dos primeras pero no `6b2dfd7` (normalización de `growth_warned`). Quien parta del SHA de la tarea no ve esas condiciones | Añadir los SHAs de corrección a la línea de su tarea y a la del `CHANGELOG.md` |
| R1-05 | LOW | `core/office.py` (`Office.execute`, `store_bytes` antes y después de `checkpoint`) | SPEC-006-FR-010 (SHOULD) | La medición, que solo alimenta un aviso informativo, no está protegida. Si `git count-objects` fallara después del `checkpoint`, el `Fault` saldría de `execute` con el checkpoint ya guardado y `out["head"]` perdido, y el HEAD del original dejaría de coincidir con el del plan. Es muy improbable y no hay evidencia de que ocurra | Envolver la medición en `try/except (Fault, OSError, ValueError)` y degradar a «sin medida» |

### Limitaciones

- No se ejecutaron pruebas con inferencia real ni se comprobó que un modelo obedezca la orden reforzada del encargo. Lo reconoce `validation.md`. No bloquea.
- No se probó un repositorio de más de 1 GiB: el umbral se redujo con `patch`, tanto en las pruebas como en mi experimento sintético. No bloquea.
- No existe `quickstart.md`, así que la DoD 3 y 10 se acreditan con `./custodia test` y las órdenes de las tareas.
- No pude confirmar en Git la afirmación de `validation.md` de que dos mutaciones sobrevivieron al principio, y no repetí las mutaciones: la eficacia de las pruebas se apoya en lo registrado en las revisiones de tarea. No bloquea.
- No se revisó el servicio instalado, que ejecuta código anterior hasta que se actualice, como indica `validation.md`.
- Las rutas y los números de línea de `core/office.py` son los del commit revisado.

- Veredicto: CHANGES_REQUESTED
