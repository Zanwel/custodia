# Revisión · SPEC-034

## Ronda 1 · 2026-12-23

- Especificación: SPEC-034
- Alcance: T002, con FR-001, FR-003, FR-004, FR-005, FR-006, NFR-001 y AC-002 a AC-006. Commit de la tarea: c2c18d54918e
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/034-entrega-con-suite-pendiente/` (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md` y `reviews/T001-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/office.py`, `core/agents.py`, `core/common.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md` y `docs/development/validation.md`
- Commit revisado: e786980a2690

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `e786980a2690` y árbol limpio. Desde c2c18d54918e solo cambian campos administrativos de `tasks.md` |
| Suite completa, repartida por módulos en procesos paralelos, en un worktree del commit | 28 módulos, 781 pruebas, 0 fallos. Repetida al final, con el mismo resultado |
| FR-003. `only_tracking` frente a un oráculo propio que compara el árbol de archivos, en 400 checkpoints aleatorios con ediciones, altas, bajas, renombrados, permisos, enlaces y nombres no ASCII o no UTF-8 | 0 discrepancias, con 34 casos de solo seguimiento. Los 202 cambios sin altas se contrastaron también con `changed_review_files`, sin diferencias de clasificación. Tampoco influyen `diff.renames`, `color.ui` ni `diff.noprefix` del repositorio |
| AC-002, FR-004. Cadena de turnos completos con repositorio real y agente simulado | Crear la evidencia cuenta como avance. Los tres `YIELD` siguientes que solo la editan guardan su checkpoint y el tercero abre la ronda 1. La suite lo cubre también en corrección y con una imagen, y comprueba que la cadena acaba en bloqueo |
| AC-003 | Un cambio de código tras dos relevos sin avance deja `stalls` a cero. `ROTATE` y las tareas sin comando conservan su regla |
| AC-004, FR-005. Encargo tras cada resultado | El aviso aparece tras un `YIELD` sin avance, también con `RECOVERY` y tras reiniciar el supervisor. Desaparece tras `SILENT`, `FAIL`, `RETRY`, `STOP`, `ROTATE` y `OK`. La suite cubre `GATE` y el rechazo de QA. Un `YIELD` de QA no lo añade. En corrección sin trabajo guardado no pide `OK`, y con él sí |
| Alteraciones de `core/office.py` en un worktree, con las clases `Stalled` y `Orders`, o solo `Stalled` en la última | Detectadas 16 de 18. Las dos restantes son R1-01 |
| AC-005. [Ensayo sintético](../quickstart.md) tal como está escrito, con el modelo local: 5 sesiones de primer intento y 5 tras un relevo | 10 `OK` de 10. Leídos los recibos y la evidencia: las 10 declaran pendiente CA-3 y ninguna la da por superada |
| AC-006, NFR-001. `git diff main HEAD` y claves de la tarea antes y después de un relevo sin avance | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración. `tracking` no se guarda |
| FR-006. Documentación | `recovery.md`, `configuration.md` y `orchestration.md` coinciden con el código. `validation.md` registra el ensayo |
| Apuntes R1-01 y R1-02 de la revisión de T001 | Corregidos: el aviso se calcula una vez por texto y la documentación menciona el paso previo por QA |
| Privacidad del diff y de los mensajes de commit | Sin rutas personales, correos reales, tokens ni identificadores de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_review_first.py:463`, `tests/test_review_first.py:437` | SPEC-034-FR-003, SPEC-034-FR-005 | El código es correcto, pero dos alteraciones pasan la suite nueva. Sin `--no-renames`, renombrar un documento provoca un `ValueError` en `only_tracking` que ninguna prueba detecta. Tampoco se detecta que `stalled_note` pierda la nota del agente, que el punto 6 del plan exige conservar | Añadir un caso de renombrado a `test_a_product_change_is_an_advance` y comprobar que la nota contiene la del agente |
| R1-02 | LOW | `core/office.py:2839`, `core/agents.py:186` | — | Con el supervisor de escalado activo, la nota con el aviso llega a su encargo como «Último error registrado». Incluye «haz una comprobación breve y entrega con OK», que se dirige a la sesión local, mientras ese encargo pide diagnosticar sin implementar. El plan prevé que `escalate` conserve la nota, pero no este destinatario. El efecto es menor: el supervisor está desactivado por defecto y su papel queda explícito | Pasar al supervisor la nota original y el dato de que el relevo no cambió código, sin las instrucciones, o aceptarlo como deuda |

Ningún hallazgo incumple un requisito ni un criterio. Los dos pueden corregirse o aceptarse como deuda.

### Limitaciones

- Diez sesiones con un modelo y un proyecto sintético no garantizan el resultado con otros. No bloquea: es el alcance que fija AC-005.
- El encargo del supervisor de escalado se compuso sin ejecutarlo, para no consumir cuota externa. No bloquea.
- La referencia de la 3.3.0 que cita `validation.md` no se repitió, por el límite de sesiones del encargo. No bloquea.

- Veredicto: APPROVED
