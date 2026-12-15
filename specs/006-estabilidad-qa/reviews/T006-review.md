# Revisión · SPEC-006

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T006 (commit ad351fe71b1c, sus pruebas y el criterio SPEC-006-AC-012, con el requisito SPEC-006-FR-010, que es SHOULD, y la sección que añade a `docs/architecture/orchestration.md`). T001 a T005 ya están verificadas y no forman parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `specs/006-estabilidad-qa/spec.md`, `plan.md`, `data-model.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: cf344dc8e263

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es cf344dc8e263 y el árbol está limpio: se revisa directamente |
| `git show ad351fe71b1c` | Toca `core/office.py` (+27/-4), `tests/test_qa_copies.py` (+77), `docs/architecture/orchestration.md` (+6) y el estado de T006 en `tasks.md`. Sin cambios fuera de alcance |
| `./custodia test` | 248 pruebas, OK (código 0) |
| `python3 -m unittest discover -s tests -p "test_qa_copies.py"` | 16 pruebas, OK |
| Lectura de `store_bytes`, `growth_note`, `Office.execute` y `Office.finish` (`core/office.py:412-423`, `:1824-1830`, `:1925-1929`, `:1977`) | `execute` mide el almacén (`git count-objects -v`, sueltos y empaquetados) antes y después de `checkpoint` en las fases de desarrollo y corrección y guarda `out["growth"]` con el aumento (mínimo 0) y el total. `finish` elige `delta` si el aumento supera `GROWTH_LIMIT` (128 MiB) o `total` si el almacén supera `GROWTH_TOTAL` (2 GiB), y solo si el umbral no está en `growth_warned` registra un evento `git` con aumento, total y causa. El campo solo se crea cuando hay aviso y se elimina al aprobar la tarea. La fase QA devuelve antes de medir, igual que antes. El texto cabe en el límite de 420 caracteres del evento |
| Lectura de las pruebas frente a AC-012 | `Growth` cubre: un checkpoint sobre el umbral reducido avisa con aumento, total y causa, y un segundo checkpoint de la misma tarea no repite el aviso; un checkpoint pequeño no avisa ni crea el campo; el umbral de total avisa aparte y una sola vez; la lista se vacía al aprobar; `store_bytes` cuenta objetos sueltos y empaquetados. Los umbrales se reducen con `patch` y el contenido es aleatorio |
| Sonda con datos sintéticos (fuera del repositorio) con `growth_warned` igual a `None` o a una cadena | La expresión de `finish` lanza `TypeError` (con `None`) o `AttributeError` al añadir (con una cadena). Ver R1-01 |
| `grep` de la copia ligera en `docs/architecture/sandbox-and-security.md` | Sin coincidencias: el enlace de la sección nueva apunta a un documento que aún no la describe (la cubre T007). Ver R1-03 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:1927` | SPEC-006-NFR-001 | `data-model.md` establece que `growth_warned` se lee como lista vacía si falta o no es una lista, y `dirty_count` aplica ese criterio a `dirty`. `finish` usa `t.setdefault("growth_warned", [])`, de modo que un valor de otro tipo (estado editado a mano) lanza una excepción dentro de `finish`, tras haber guardado el checkpoint. El caso no se produce con estados generados por Custodia | Normalizar antes de usarlo, por ejemplo `if not isinstance(t.get("growth_warned"), list): t["growth_warned"] = []`, y añadir una prueba breve. Opcional |
| R1-02 | LOW | `core/office.py:1815-1820`, `docs/architecture/orchestration.md:69` | SPEC-006-FR-010 | La documentación dice que se mide «cada `checkpoint` de desarrollo o corrección», pero el checkpoint de relevo (`REFOCUS`) sale antes de la medida y no avisa, aunque ocurre en esas mismas fases y puede versionar los binarios generados. Tampoco se mide el punto de partida ni los de documentación y supervisor. El plan y la tarea dicen además que `checkpoint` devuelve el aumento, y la implementación lo mide en `execute`, lo cual es razonable (los otros cinco llamadores esperan el SHA) pero no está registrado | Precisar en la documentación que se miden los puntos de control de cierre de turno, o medir también el de relevo; anotar en `plan.md` que la medida se hace en `execute`. Opcional por ser SHOULD |
| R1-03 | LOW | `docs/architecture/orchestration.md:71` | SPEC-006-FR-010 | El último párrafo enlaza `sandbox-and-security.md` como descripción de la copia ligera de `.git`, que ese documento todavía no contiene | Aceptable hasta T007, que actualiza ese documento. Comprobar el enlace al cerrar T007 |

### Limitaciones

No se probó con un repositorio real de más de 128 MiB por checkpoint: AC-012 se verifica con umbrales reducidos, como pide el criterio. No se ejecutaron mutaciones propias del código, pero la lectura de las pruebas muestra que cubren la repetición del aviso, los dos umbrales, la limpieza al aprobar y el recuento de objetos empaquetados. Ninguna limitación bloquea la aceptación. Las desviaciones R1-01 a R1-03 no incumplen ningún MUST ni el criterio AC-012.

- Veredicto: APPROVED
