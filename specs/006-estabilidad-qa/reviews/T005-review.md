# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T005 (commit b4c5580ea9d1, sus pruebas y los criterios SPEC-006-AC-010 y SPEC-006-AC-011, con SPEC-006-FR-009 y SPEC-006-NFR-003). T001 a T004 ya están verificadas y no forman parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_qa_copies.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 96b79ec2131e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 96b79ec2131e y el árbol está limpio: se revisa directamente |
| `git show b4c5580ea9d1 --stat` y `git show 96b79ec2131e --stat` | El primero toca `core/office.py` (+112), `tests/test_qa_copies.py` (+225) y el estado de T005. El segundo solo cambia `tasks.md` (estado `IN_QA` y commit). Sin cambios fuera de alcance |
| `./custodia test` | 243 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_qa_copies.py" -v` | 11 pruebas, OK |
| Lectura de `light_source`, `light_blocker`, `build_light_git` y `copy_repository` (`core/office.py:307-406`) | La decisión se toma una vez por carpeta temporal (`light-git` o `light-off`). El almacén se mide sin seguir enlaces. Se excluyen `.git` que no es carpeta, `alternates`, `shallow`, `modules`, `lfs` y entradas `160000` del índice. El clon usa `--depth 2 --no-local --no-checkout` sobre `Path.as_uri()`, se sustituye `config` por el del original, se eliminan `refs/remotes` y sus líneas de `packed-refs`, y se verifica que HEAD coincide. Cada copia recibe `index` e `info/exclude` del original en ese momento. Cualquier fallo borra lo parcial, marca `light-off`, registra el motivo y recurre a `shutil.copytree` |
| Lectura de `Office.execute` y `check_delivery` (`:1619`, `:1744`, `:1770`) y `Office.finish` (`:1904`) | Las dos copias usan `copy_repository` con la misma carpeta temporal, de modo que el `.git` ligero se construye una vez por ejecución. Con QA, `verify_qa_base` fija HEAD entre la copia de revisión y la de comprobación. El motivo llega a `out["copy_notes"]` y `finish` lo registra como evento `git`, una sola vez |
| Sonda con datos sintéticos (fuera del repositorio): remoto con `origin/main`, rama con seguimiento, etiqueta, `git gc`, modo ejecutable | La copia tiene 2 commits, HEAD igual, `status --porcelain` vacío, `diff HEAD~1 --stat` y `log` operativos, `git fsck` sin errores, `config` idéntico al original y `packed-refs` sin referencias remotas. Con HEAD desacoplado, la copia queda en la rama `main` que apunta al mismo commit (HEAD y árbol idénticos) |
| Sonda con `core.splitIndex=true` (fuera del repositorio) | La copia ligera no recibe `sharedindex.*` y `git status` falla con `index file open failed` (ver R1-01) |
| Lectura de las pruebas frente a AC-010 y AC-011 | Cubren: 2 commits, estado limpio, `diff HEAD~1`, ruta con espacios, `ñ`, `#`, `%` y `?`, ausencia de remotos, índice y `info/exclude` por copia, una sola construcción, `core.fileMode=false` con archivo ejecutable, submódulo, `alternates`, `shallow`, fallo simulado de `git clone` (una sola nota y copia completa), umbral no superado (misma lista de archivos que el original) y variación de tamaño entre 5 y 30 commits de 256 KiB aleatorios (≤ máx. de 1 MiB o 5 %, y ≤ 2,5 × HEAD + 5 MiB). Dos pruebas de integración recorren `Office.execute` con revisión y comprobación, y el motivo llega al historial |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:381` | SPEC-006-FR-009 | La copia ligera solo transfiere `index` e `info/exclude`. Un original con `core.splitIndex=true` tiene un índice que depende de `.git/sharedindex.<sha>`: en la copia ligera `git status` falla (comprobado con una sonda) y la preparación no lo detecta, de modo que no recurre a la copia completa. `info/attributes` tampoco se transfiere y podría cambiar el resultado de `git status` si el original lo usa. La copia completa actual sí los conserva. Es una configuración infrecuente y por encima de 1 GiB | Tratar `sharedindex.*` e `info/attributes` como bloqueo de la copia ligera (`light_blocker`), o copiarlos junto al índice. Opcional: validar que `git status --porcelain` funciona en la copia ligera antes de usarla y, si no, recurrir a la completa |
| R1-02 | LOW | `core/office.py:1770` | SPEC-006-AC-011 | `out["copy_notes"]` se asigna después de `sandbox.invoke`. Si la invocación lanza una excepción, o si el turno vuelve antes por parada (`return dict(result="STOP")`), el motivo de la copia completa se pierde y no llega al historial. En el flujo normal sí se registra | Opcional: asignar las notas también cuando `invoke` falla (bloque `finally`) o registrarlas en el momento de la copia |
| R1-03 | LOW | `tests/test_qa_copies.py:90` | SPEC-006-AC-010 | AC-010 exige que la configuración de la copia sea la del original. Ninguna prueba compara el `config` completo: solo `core.fileMode`, la ausencia de remotos y que no aparezca la ruta del original. La comprobación directa existe solo en la sonda de esta revisión | Opcional: comparar el contenido de `.git/config` de la copia con el del original en una prueba con un valor propio, por ejemplo `user.name` |

### Limitaciones

- No se ejecutó inferencia real ni un repositorio de más de 1 GiB: no es necesario. El umbral se redujo con `patch` y su cálculo se revisó por lectura (`store_size` suma los archivos de `objects/` sin seguir enlaces).
- No se verificó el panel en navegador: T005 no modifica `web/` ni la API.
- La documentación de la copia ligera queda para T007 y no forma parte del alcance.
- Las sondas se ejecutaron con datos sintéticos fuera del repositorio. Etiquetas anteriores al padre de HEAD no figuran en la copia ligera (consecuencia de la profundidad 2 y riesgo aceptado en `spec.md`). Los tres hallazgos no bloquean la aceptación: AC-010, AC-011, FR-009 y NFR-003 se cumplen por lectura del código, por las pruebas y por la sonda.

- Veredicto: APPROVED
