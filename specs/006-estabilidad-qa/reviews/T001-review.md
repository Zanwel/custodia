# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T001 (commit 9874f87febac, sus pruebas y los criterios SPEC-006-AC-001, SPEC-006-AC-002 y SPEC-006-AC-014, con SPEC-006-FR-001, SPEC-006-FR-002 y SPEC-006-NFR-002)
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_session_integrity.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md`, `tasks.md` y `data-model.md`, en la versión del commit revisado
- Commit revisado: d05ae6acaf80

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es d05ae6acaf80 y el árbol está limpio: se revisa directamente, sin worktree para la revisión |
| `git diff 9874f87febac~1 d05ae6acaf80 --stat` | Tres archivos: `core/office.py`, `tests/test_session_integrity.py` y `tasks.md` (solo estado y commit de T001). Sin cambios fuera de alcance |
| `./custodia test` | 211 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_session_integrity.py"` | 15 pruebas, OK |
| Lectura de `changed_review_files` frente al `changed_review_file` anterior | Equivalencia de ramas comprobada: ruta con `..` o absoluta sigue lanzando `Halt`, carpeta con enlace en el original o la copia, ausente, tipo distinto, enlace distinto, permiso de ejecución, contenido y tipo inesperado (que no sea submódulo) se detectan igual. La diferencia es que acumulan en lugar de devolver la primera. No se sigue ningún enlace: todo se decide con `lstat`, `is_symlink` y `readlink`, y `filecmp.cmp` solo se llama sobre dos archivos regulares sin enlaces en sus carpetas |
| Mutaciones en un worktree temporal con `core/office.py` alterado (retirado después) | Detectadas por las pruebas: tolerar siempre, comparar la extensión sin `.lower()`, ignorar el permiso de ejecución, no ordenar, no limitar a 200, añadir `.txt` a `TRACKING`, no tratar los enlaces en carpetas como producto, no lanzar `Halt`. No detectada: añadir `.json` a `TRACKING` (ver R1-01) |
| Comprobación manual con datos sintéticos | Un documento sustituido por una carpeta y una carpeta sustituida por un enlace simbólico se clasifican como producto, y el enlace no se sigue |
| AC-001 | `test_returns_every_difference_with_product_first`: las cuatro rutas, `requirements.txt` y `src/a.ts` como producto y primero, `NOTAS.md` y `captura.png` como seguimiento, total 4. Cumple |
| AC-002 | `test_structural_changes_to_a_document_are_product` (borrado, enlace, permiso) y `test_symlinked_folder_is_product_and_is_not_followed`. Cumple |
| AC-014 | `test_invalid_index_path_halts` (`..` y ruta absoluta) y la prueba de la carpeta enlazada, que verifica que ninguna comparación de contenido toca `docs`. Cumple |
| FR-001, FR-002, NFR-002 | Se cumplen en `core/office.py:214-284`. `tolerate=False` por defecto y `changed_review_file` sin tolerancia dejan `Office.execute` con el comportamiento anterior hasta T002. No hay ejecución de filtros ni ganchos de Git en la clasificación, ni cambio de montajes, red o permisos |
| Estado de los artefactos | `tasks.md` deja T001 con la casilla sin marcar, `Estado: IN_QA`, `Commit: 9874f87febac` y `QA: pendiente`, coherente con el flujo |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_session_integrity.py:244-256` | SPEC-006-FR-002 | La prueba de extensiones solo cubre `.md`, `.MD`, `.png`, `.txt` y un nombre oculto (`.md`). Los casos límite de la especificación (archivo sin extensión, `.json`, `.yml`) y el resto de la lista (`.markdown`, `.rst`, `.adoc`, `.jpg`, `.jpeg`, `.gif`, `.webp`) no se prueban, y añadir `.json` a `TRACKING` no hace fallar ninguna prueba | Parametrizar con `subTest` las nueve extensiones de seguimiento y varias de producto (`.json`, `.yml`, sin extensión), o comparar `TRACKING` con el conjunto esperado. Puede hacerse en una tarea posterior de la especificación |
| R1-02 | LOW | `specs/006-estabilidad-qa/tasks.md:19`, mensaje del commit 9874f87febac | SPEC-006-NFR-002 | La evidencia que pide la tarea es «salida de las dos órdenes en el mensaje del commit». El mensaje solo resume los resultados («15 pruebas, OK» y «211 pruebas, OK»). Este informe las reproduce por su cuenta, así que no impide la aprobación | En las tareas siguientes, copiar al mensaje las líneas finales de la salida de cada orden |

### Limitaciones

- La integración con `Office.execute` y `Office.finish` (descarte, evento, contador) queda fuera de T001 y se revisa en T002 a T004. El diagrama de `docs/architecture/orchestration.md:48` aún nombra `changed_review_file`, que sigue existiendo como envoltorio. Su documentación corresponde a T007.
- No se ejecutó inferencia real: no es necesaria para T001.
- Las mutaciones se probaron solo sobre el comportamiento de `changed_review_files`. No sustituyen la cobertura de `Office.execute` de T002.
- R1-01 y R1-02 son LOW y no bloquean la aceptación.

- Veredicto: APPROVED
