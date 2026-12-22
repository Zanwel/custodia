# Revisión · SPEC-025-T003

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T003, commit e6db69b
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `core/office.py`, `tests/test_long_checks.py`, `tests/test_audit.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`, `docs/reference/glossary.md`, `README.md`, `README.en.md`, `docs/README.md`
- Commit revisado: cd5a754acdb2

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en clones temporales del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `cd5a754acdb2…`, árbol limpio |
| `./custodia test` | 603 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_long_checks test_audit test_qa_copies`, en un clon | 77 pruebas, OK |
| Lectura del diff frente al apartado 3 del plan y las transiciones de `data-model.md` | Coincide. La evidencia solo la escribe `finish` y `valid_checked` exige los siete campos |
| Sonda: archivo nuevo, archivo seguido modificado y commit ajeno durante la comprobación | La tarea pasa a QA sin evidencia y el HEAD registrado coincide con el del repositorio. Un cambio en un archivo ignorado conserva la evidencia, como aceptan las suposiciones |
| Sonda: comprobación fallida, recibo `FAIL`, `YIELD` en corrección y fallo del primer checkpoint | Sin evidencia y con el HEAD al día. La comprobación fallida deja la tarea en DEV con `wip`, y el turno siguiente llega a QA sin cambios nuevos |
| Fallo del segundo checkpoint, excepción no prevista, interrupción y corte durante la comprobación | Las pruebas de la tarea los cubren. El HEAD, los avisos y el turno siguiente cumplen AC-016 |
| Sonda: entrega grande con un cambio pequeño del usuario durante la comprobación | Se conserva el aviso de crecimiento de la entrega completa |
| 11 mutaciones de `core/office.py` | Las pruebas detectan 7. Dos supervivientes no cambian el resultado: el filtro del modo vigilancia, que `finish` ya trata aparte, y la validación de una evidencia que el propio supervisor compone bien. Las otras dos figuran en R1-02 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `README.md:70`, `README.en.md:70`, `docs/README.md:14` | SPEC-025-FR-006 | Los tres textos siguen situando la comprobación antes del checkpoint. T003 invierte ese orden en desarrollo y corrección, y `AGENTS.md` pide actualizar en el mismo cambio la documentación que describe el comportamiento. No bloquea: `docs/architecture/orchestration.md`, que es el documento responsable, es correcto | Corregir el orden en los tres archivos antes del cierre, con los dos README sincronizados |
| R1-02 | LOW | `tests/test_long_checks.py:73`, `:93` y `:113` | SPEC-025-FR-006, SPEC-025-NFR-003 | Faltan tres casos. Si `ms` se guardara en segundos, ninguna prueba fallaría, y de ese valor dependerá el umbral de 10 minutos de T004. Tampoco fallaría si `before` se midiera de nuevo en el segundo checkpoint, lo que ocultaría el crecimiento de la entrega cuando algo cambia durante la comprobación. `test_watch_mode_and_missing_command_leave_no_evidence` no prueba la entrega sin comando que anuncia su nombre. El código es correcto en los dos primeros casos | Comprobar la duración con un reloj o una espera conocida, añadir el caso de crecimiento con un cambio simultáneo y probar la entrega sin comando o cambiar el nombre |

### Limitaciones

- El corte abrupto se simuló con una excepción que no pasa por `finish`, no con la muerte del proceso. No bloquea la aceptación.
- La reutilización de la evidencia pertenece a T004 y no se evalúa aquí.
- No se usó inferencia real ni cuota externa. El modelo de las sondas es simulado.
- Una búsqueda de texto en `docs/` mostró por error líneas sueltas de un informe excluido por `.gitignore`. No se han usado en esta revisión.

- Veredicto: APPROVED
