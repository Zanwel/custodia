# Revisión · SPEC-032-T003

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T003, commit abfd0af, con FR-011, FR-012, NFR-002, AC-009, AC-010 y AC-011
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md`, `tasks.md` y `data-model.md` de `specs/032-revision-antes-de-comprobar/`, `core/office.py`, `core/common.py` (`git_read_limited`), `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `docs/architecture/state-and-persistence.md` y `docs/reference/configuration.md`
- Commit revisado: 4e78d7c0324d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio. Desde abfd0af solo cambia `tasks.md` |
| Suite completa por módulos en paralelo | 769 pruebas en 28 módulos, 0 fallos |
| Clases `Growth` e `ImageCheckpoints` con el `core/office.py` anterior a la tarea, en un worktree | Fallan las cuatro pruebas nuevas y las tres modificadas. Con el nuevo pasan las 19 |
| Siete alteraciones propias, una a una: incluir el límite exacto del GiB, duplicar el paso, que un aviso por aumento desplace la referencia, citar siempre el aumento, no anotar nunca una medición incompleta, anotarla siempre y mirar solo la parada global | La suite detecta las siete |
| Otras tres alteraciones: admitir booleanos en `growth_total`, admitir negativos y descartar una medición completa si hay una parada | La suite no las detecta. Las dos primeras no cambian el resultado, porque el almacén supera 2 GiB y el aviso se emite igual. La tercera exige una pausa entre el final de la medición y la consulta siguiente |
| AC-009, sonda propia con tres tareas aprobadas por QA, con recarga del estado tras cada una y un almacén de 2101 a 2103 MiB | Un solo aviso, que no cita el aumento. Con el código anterior, tres avisos con un aumento de 1 MiB |
| AC-009, resto de casos, con el código y las pruebas `test_the_total_repeats_only_after_another_gibibyte` y `test_a_growth_warning_does_not_replace_the_total_one` | Cumplidos: repetición tras más de un GiB en la misma tarea, aviso total después de uno por aumento, texto con aumento y total, y referencia que no se mueve con los avisos por aumento |
| AC-010, sonda propia con la pausa entre las dos consultas de Git de la medición | Proyecto en pausa y sin «Medición de imágenes versionadas incompleta» |
| AC-010, sonda propia con el plazo de la medición agotado y sin pausa | El aviso se registra |
| NFR-002, sonda propia: `growth_total` y `growth_warned` mal formados, guardados, recargados y seguidos de un turno. También `growth_warned` de la versión anterior, con `total` | Sin errores. Se emite un aviso y se guarda el tamaño nuevo |
| AC-011, diff desde fa35741 | Sin cambios en `core/net.py`, `core/bridge.py` ni `core/agents.py`. T003 no toca `core/sandbox.py` ni `web/` |
| `uvx ruff check core tests` | 14 avisos, los mismos que registró la revisión de T001 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/architecture/orchestration.md:137` | SPEC-032-FR-012 | El párrafo conserva que el aviso de medición incompleta aparece si «la operación se interrumpe» y añade que una pausa no lo deja. Las únicas interrupciones de `git_read_limited` son la pausa y el cierre de Custodia, y ninguna de las dos deja ya aviso, como prevé el punto 9 de `plan.md` con `stopper(p)`. La primera frase describe un caso que no existe y el cierre no se menciona | Quitar «la operación se interrumpe» y decir que una pausa o el cierre de Custodia cancelan la medición sin dejar aviso |

El hallazgo no afecta al comportamiento ni a los criterios. Se puede corregir en la convergencia o aceptar como deuda.

### Limitaciones

- Los tamaños de almacén de más de 2 GiB se inyectaron en `store_bytes`. No se creó un repositorio real de ese tamaño. No bloquea la aceptación, porque la medición no cambia y tiene pruebas propias con Git real.
- La suite completa se ejecutó por módulos en paralelo y no con `./custodia test`. Son las mismas pruebas. No bloquea la aceptación.
- La comparación de AC-011 cubre los cambios hasta este commit. Los encargos corresponden a T002.

- Veredicto: APPROVED
