# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: T003 — Reducir el máximo de copias simultáneas
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo respecto al implementador
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md` y, bajo `specs/008-revision-eficiente/`, `spec.md`, `plan.md`, `tasks.md`, `research.md` y `reviews/T002-review.md` como formato. Contraste con `docs/architecture/orchestration.md`, `docs/development/setup.md` y `docs/development/coding-standards.md`.
- Commit revisado: cbdd1bd0a5c9

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es cbdd1bd0a5c9 y el árbol de trabajo está limpio. |
| `git diff --check 0674c80..cbdd1bd0a5c9` y lectura del diff completo | Sin errores de formato. El cambio de producción se limita a `core/office.py` (`RELEASABLE`, `RELEASE_NOTE`, `release_copy` y dos llamadas), un párrafo de `docs/architecture/orchestration.md`, `tests/test_qa_copies.py` y el estado de T003 en `tasks.md`. Sin cambios fuera de alcance. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales nuevos | 295 pruebas superadas, incluidas `tests/test_docs.py` y las 8 nuevas de `Release`. Ruff no está instalado en el entorno. |
| Lectura de `Office.execute` y `Office.check_delivery` | La copia `review` se libera tras `sandbox.invoke`, `verify_qa_base` y `changed_review_files`, y antes de clasificar, de la primera comprobación y de los demás usos. `changed_review_files` devuelve rutas y tipos ya calculados (`Change`), sin lecturas diferidas de la copia. Cada `gate-N` se libera tras `sandbox.check` y tras `artifacts.preserve`, y antes del `verify_qa_base` posterior, del registro de `qa_gate` y de la siguiente copia. `artifacts.preserve` copia los bytes a `<log>.artifacts` con descriptores y `O_NOFOLLOW`, de modo que los adjuntos no dependen del árbol liberado. `qa_gate` se persiste después de la liberación y solo guarda identidad y recibo, por lo que la recuperación tras reinicio no usa copias. Las transiciones FIX, QA_DIRTY, STOP y HALT y `verify_qa_base` no se han tocado. |
| Lectura de `copy_repository` y `light_source` | La copia ligera de `.git` se prepara en `light-git` y se copia a cada destino con `copytree`, de modo que liberar `review` o `gate-N` no la afecta. `RELEASABLE` excluye `light-git`, `light-off` y `light-stage`. |
| Seguridad de la eliminación | `release_copy` valida `name` contra una lista fija, y construye `Path(tmp) / name`. No recibe rutas del modelo. Un enlace simbólico en el nombre fijo se desvincula sin seguirlo. Dentro de la copia, `shutil.rmtree` desvincula los enlaces sin seguirlos. Sonda propia con un enlace a un directorio externo dentro de `gate-1`: el contenido externo y su modo permanecen intactos. |
| Sonda propia de permisos con la copia de `release_copy` (`python3 -I`, datos sintéticos) | Con subcarpetas de modo 0o500 y 0o700 la copia desaparece. Con subcarpetas sin permiso de lectura (modos 0o000, 0o100 y 0o300) `release_copy` lanza `TypeError: open() missing required argument 'flags'` y la copia permanece. Ver R1-01. |
| Compatibilidad con Python 3.11 | `release_copy` llama a `shutil.rmtree(..., onexc=...)`. El parámetro `onexc` solo existe desde Python 3.12, y el proyecto declara Python 3.11 o posterior (`README.md`, `docs/development/setup.md`, `docs/development/coding-standards.md`, `pyproject.toml`). No hay intérprete 3.11 en el entorno, así que se verifica por la firma de 3.14 y por la documentación de la biblioteca, no por ejecución. Ver R1-02. |
| AC-005 | `test_one_tree_at_a_time_and_attachments_survive_in_full_mode` y la variante ligera comprueban que en `gate-1` y `gate-2` solo existe su propio árbol, que `review` desaparece antes de la primera comprobación y que el adjunto del primer fallo sigue en `runs/<id>/*.check.artifacts`. Las dos verificaciones de base limpia (`verify_qa_base` antes de cada intento) no cambian. Cumplido. |
| AC-008 | FIX con sugerencia, descarte por modificación de producto (`test_a_dirty_review_is_released_after_its_changes_are_classified`, con `qa_changes` y `QA_DIRTY` intactos), interrupción (`test_gate_is_released_after_an_interruption`, resultado `STOP`) y HEAD externo (`verify_qa_base` sin cambios, cubierto por `tests/test_qa_recovery.py`) conservan su resultado. `QA_GATE` tras dos fallos se mantiene en `test_two_failed_checks_never_coexist_and_still_close_as_qa_gate`. Cumplido salvo el caso de R1-01. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:432`, `core/office.py:438` | SPEC-008-NFR-001, SPEC-008-AC-008 | El manejador `writable` llama a `function(target)` con cualquier operación que haya fallado. Si una carpeta de la copia carece de permiso de lectura (modo 0o000, 0o100 o 0o300, algo que un proceso aislado o el propio modelo pueden dejar), `shutil.rmtree` llama al manejador con `os.open`, y `os.open(target)` lanza `TypeError`, que no es `OSError`. La excepción escapa de `release_copy`, no se registra el aviso fijo, la copia no se libera y `Office.cycle` la convierte en `RETRY` con un mensaje críptico, de modo que el dictamen ya emitido por QA (o la comprobación) se pierde. Contradice lo que promete el docstring y `orchestration.md` («no oculta el resultado original» y «sin alterar el dictamen»). Antes de T003, `tempfile.TemporaryDirectory` limpiaba estas carpetas al terminar sin afectar al resultado. La prueba `test_a_failed_release_keeps_the_verdict...` solo simula `PermissionError` en `rmtree` y la de `release_copy` solo usa 0o500, de modo que no cubren este camino. | Hacer el manejador tolerante: restaurar el permiso del directorio afectado (`target` si es un directorio sin enlace, y su padre) y reintentar `shutil.rmtree` o la operación fallida solo para `os.unlink`, `os.rmdir` y `os.scandir`/`os.open` (no llamar a `function(target)` con firmas distintas). Capturar además cualquier excepción inesperada en `release_copy` (como mínimo `OSError` y `TypeError`) para registrar `RELEASE_NOTE` sin propagar. Añadir pruebas con subcarpetas sin permiso de lectura en `review` y `gate-N` que comprueben que el resultado se conserva. |
| R1-02 | HIGH | `core/office.py:444` | SPEC-008-NFR-001 | `shutil.rmtree(path, onexc=writable)` solo existe desde Python 3.12, y Custodia declara compatibilidad con Python 3.11 o posterior (README, `setup.md`, `coding-standards.md`, Ruff `py311`). En 3.11 la llamada lanza `TypeError: unexpected keyword argument 'onexc'` en cada `release_copy` cuyo árbol existe, es decir, en cada revisión de QA y en cada comprobación. La excepción no es `OSError`, por lo que acaba como `RETRY` y ninguna QA con comando de comprobación podría completarse. No se ha podido ejecutar con 3.11 (limitación indicada). | Usar un parámetro compatible con 3.11: pasar `onerror` con el mismo manejador, o elegir por versión (`onexc` desde 3.12, `onerror` en 3.11, que recibe `exc_info` en lugar de la excepción). Alternativamente, elevar el mínimo declarado, lo que cambia el requisito de plataforma y debe decidirlo el responsable. Añadir una prueba que no dependa del nombre del parámetro. |
| R1-03 | LOW | `tests/test_qa_copies.py:551`, `tests/test_qa_copies.py:556` | SPEC-008-FR-005 | El bloque `if __name__ == "__main__": unittest.main()` queda en medio del archivo, con tres líneas en blanco y las pruebas nuevas (`Release`) después. Ejecutar el módulo directamente no ejecuta las pruebas de T003. `./custodia test` las descubre igualmente. | Mover el bloque `__main__` al final del archivo y dejar el espaciado habitual. |

### Limitaciones

Se usaron proyectos, repositorios y respuestas sintéticos. No se ejecutó inferencia real ni se leyeron archivos ignorados por Git. No hay intérprete de Python 3.11 en el entorno y no se descargó ninguno para no ampliar el acceso externo, de modo que R1-02 se fundamenta en la firma de `shutil.rmtree` y en la documentación de la biblioteca, no en una ejecución. La ejecución real contra un contenedor Bubblewrap con carpetas sin permiso de lectura no se probó: R1-01 se reproduce llamando a `release_copy` directamente con datos sintéticos. Ambas incidencias bloquean la aceptación.

- Veredicto: CHANGES_REQUESTED


## Ronda 2 · 2026-12-17

- Especificación: SPEC-008
- Alcance: T003 — Reducir el máximo de copias simultáneas
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo respecto al implementador
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md` y, bajo `specs/008-revision-eficiente/`, `spec.md`, `plan.md`, `tasks.md`, `research.md` y la ronda 1 de este informe. Contraste con `docs/architecture/orchestration.md` y `pyproject.toml`.
- Commit revisado: bbe6c072699e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es bbe6c072699e y el árbol de trabajo está limpio. Se revisa directamente, sin worktree. |
| `git diff --check 0674c80..bbe6c072699e` y lectura del diff completo | Sin errores de formato. El cambio de producción sigue limitado a `core/office.py` (`RELEASABLE`, `RELEASE_NOTE`, `release_copy` y dos llamadas), un párrafo de `docs/architecture/orchestration.md`, `tests/test_qa_copies.py` y el estado de T003 en `tasks.md`. Sin cambios fuera de alcance. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales nuevos (Python 3.14) | 297 pruebas superadas, incluidas `tests/test_docs.py` y las 10 de `Release`. Ruff no está instalado: se comprobó a mano que la configuración (`E4`, `E7`, `E9`, `F`, `I`) no marca el código nuevo. |
| Suite completa con el intérprete Python 3.11.17 ya instalado en el entorno (`python3.11 -m unittest discover -s tests`, mismos directorios temporales nuevos) | 297 pruebas superadas. Esto verifica en ejecución real el mínimo declarado (3.11) que en la ronda 1 solo se pudo comprobar por la firma de la biblioteca. No se descargó ningún intérprete. |
| Lectura de `release_copy` y de sus dos llamadas | Valida `name` contra la lista fija `RELEASABLE` y construye `Path(tmp) / name`. Un enlace en el nombre fijo se desvincula sin seguirlo. Para un directorio recorre el árbol de forma iterativa, hace `chmod 0o700` solo de directorios reales (`is_dir(follow_symlinks=False)`) y luego llama a `shutil.rmtree(path)` sin parámetros de versión (compatible con 3.11 y 3.12 o posterior). Cualquier `OSError` registra el aviso fijo sin ruta. La llamada de la revisión va tras `verify_qa_base` y `changed_review_files` (que devuelve `Change` ya calculados) y antes de clasificar. La de cada `gate-N` va tras `sandbox.check` y `artifacts.preserve` y antes de `verify_qa_base`, del registro de `qa_gate` y de la copia siguiente. Las transiciones FIX, QA_DIRTY, STOP y HALT y `verify_qa_base` no se tocan. `sandbox.py` lanza el proceso con `--die-with-parent`, `--unshare-pid` y `--new-session`, de modo que al liberar no quedan procesos del modelo que compitan con el recorrido. |
| Sondas sintéticas propias de `release_copy` (Python 3.11 y 3.14, `-I`, datos temporales) | Se libera sin excepción ni aviso: árbol con todos los directorios y archivos en modo 0o000, raíz de la copia en 0o000, directorio con bit sticky y modo 0o1000, FIFO y enlace colgante, enlace simbólico como nombre fijo (también roto), árbol de 500 niveles, y ruta de más de 4096 caracteres. Un enlace a un directorio externo dentro de un directorio 0o000, o un enlace a un directorio externo de modo 0o500, deja el contenido y el modo externos intactos. Un archivo regular con el nombre fijo y la ausencia del nombre no lanzan: el primero registra el aviso, el segundo es un no-op. Nombres no permitidos (`light-git`, `../x`, `work`, ruta absoluta) lanzan `ValueError` y no tocan nada. |
| Sonda de integración propia sobre `Office.execute` (subclase temporal de `Release`, Python 3.11 y 3.14) | Una revisión que deja `x/y` en 0o000 y `x` en 0o100, y comprobaciones que dejan carpetas 0o000 en `gate-1` y `gate-2` con un primer fallo, terminan en `OK` con `copy_notes` vacío, solo un árbol vivo en cada momento y el orden de copias esperado. Una revisión que modifica el producto y deja carpetas 0o000 termina en `QA_DIRTY` y libera `review`. Es el caso de R1-01 de extremo a extremo. |
| AC-005 | `test_one_tree_at_a_time_and_attachments_survive_in_full_mode` y la variante ligera comprueban que en `gate-1` y `gate-2` solo existe su propio árbol (más `light-git` en modo ligero), que `review` desaparece antes de la primera comprobación, que `verify_qa_base` se ejecuta antes de cada intento y que el adjunto del primer fallo sigue en `runs/<id>/*.check.artifacts`. Cumplido. |
| AC-008 | FIX y HEAD externo no se alteran (las pruebas existentes de `tests/test_qa_recovery.py` y `tests/test_session_integrity.py` pasan). Descarte por producto modificado: `test_a_dirty_review_is_released_after_its_changes_are_classified` y mi sonda con carpetas sin permisos conservan `QA_DIRTY` y `qa_changes`. Interrupción: `test_gate_is_released_after_an_interruption` conserva `STOP`. Dos fallos cierran como `QA_GATE`. Cumplido. |
| FR-005 y NFR-001 | Cada copia se libera en cuanto se agota y la integridad, el aislamiento y la recuperación se mantienen (`qa_gate` se persiste después de liberar y solo guarda identidad y recibo). Cumplidos. |
| Documentación | El párrafo de `docs/architecture/orchestration.md` coincide con el comportamiento observado, incluido el aviso fijo ante un fallo de liberación. |

### Estado de los hallazgos anteriores

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | El recorrido abre antes cada directorio real y `shutil.rmtree` ya no necesita manejador. Las sondas con modos 0o000, 0o100, 0o300 y la integración con `Office.execute` terminan sin excepción, sin aviso y sin copia residual. El resultado (`OK`, `QA_DIRTY`) se conserva. La prueba `test_release_copy_opens_folders_without_permissions_and_never_raises` cubre los modos y el fallo de `rmtree`. |
| R1-02 | Corregido | `shutil.rmtree(path)` no usa `onexc`. La suite completa pasa en Python 3.11.17. La prueba `test_release_copy_does_not_use_the_python_3_12_only_callback` comprueba que no se pasan argumentos con nombre. |
| R1-03 | Corregido | El bloque `if __name__ == "__main__"` está al final del archivo, después de las pruebas de `Release`. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `core/office.py:436`, `core/office.py:445` | SPEC-008-NFR-001 | `release_copy` solo captura `OSError`. En Python 3.11, un árbol de la copia con más de unos 1000 niveles de profundidad hace que `shutil.rmtree` lance `RecursionError`, que escapa de la función (sonda propia: con 900 niveles se libera, con 1300 lanza). La limpieza anterior de `tempfile.TemporaryDirectory` falla igual en 3.11 con ese árbol, de modo que no es una regresión, y en 3.14 se libera sin error. Solo cambia dónde se manifiesta (antes, al cerrar el contexto, y ahora, durante la sesión). El caso es muy improbable. No afecta a la aceptación. | Opcional: capturar también `RecursionError` en `release_copy` para dejar el aviso fijo y la limpieza al terminar la ejecución. |

### Limitaciones

Se usaron proyectos, repositorios y respuestas sintéticos. No se ejecutó inferencia real ni se leyeron archivos ignorados por Git. La ejecución real contra un contenedor Bubblewrap con carpetas sin permisos no se probó: las sondas llaman a `release_copy` y a `Office.execute` con `sandbox.invoke` y `sandbox.check` simulados. La carrera entre un proceso del modelo y el recorrido no se reprodujo, porque el contenedor termina antes de liberar (`--die-with-parent`, `--unshare-pid`). R2-01 no bloquea la aceptación.

- Veredicto: APPROVED
