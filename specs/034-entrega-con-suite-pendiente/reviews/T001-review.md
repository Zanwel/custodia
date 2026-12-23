# Revisión · SPEC-034

## Ronda 1 · 2026-12-23

- Especificación: SPEC-034
- Alcance: T001, con FR-001, FR-002, FR-006, NFR-001, AC-001 y AC-006 en la parte que corresponde a la tarea. Commit de la tarea: b8f7043aade2
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/034-entrega-con-suite-pendiente/` (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md` y `reviews/spec-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/office.py`, `core/sandbox.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/development/validation.md` y `docs/development/coding-standards.md`
- Commit revisado: d59b1b176bc1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `d59b1b176bc1` y árbol limpio. Desde b8f7043aade2 solo cambian campos administrativos de `tasks.md` |
| Suite completa, repartida por módulos en procesos paralelos, en un worktree del commit | 28 módulos, 771 pruebas, 0 fallos, 2 omitidas |
| AC-001. `brief` y todos los tipos de `nudge`, con el código de `main` y el de la rama, en 12.960 combinaciones de fase, auditoría, modo, comando, origen del comando, duración, evidencia reutilizable y red | 0 discrepancias. En las 4.464 con aviso de Custodia, el texto es el anterior más la indicación nueva. En las 8.496 sin aviso, es idéntico byte a byte. La prohibición de emitir `OK` sin comprobar aparece una vez en todas |
| AC-001. Límites en QA | La indicación aparece solo en revisión ordinaria, desde 10 minutos exactos y sin evidencia reutilizable. No aparece con un milisegundo menos, en auditoría ni en vigilancia |
| FR-002. Lectura de `check_order` | Conserva «decláralas pendientes en tu evidencia, nunca superadas» |
| Cinco variantes defectuosas en un worktree: recibo anterior, indicación siempre presente, indicación solo en el encargo, condición basada solo en el comando y sin la prohibición | La prueba nueva falla en las cinco. Confirma la aceptación de `tasks.md` |
| [Ensayo sintético](../quickstart.md) tal como está escrito, con el modelo local: 5 sesiones de primer intento y 5 tras un relevo | 10 `OK` de 10. Las 10 declaran CA-3 pendiente en el recibo y en la evidencia, y ninguna la da por superada. En las 5 tras un relevo se corrigió el código pese a la nota |
| AC-006. `git diff main..HEAD` | En `core/` solo cambian `receipt` y sus dos llamadas. Sin campos de estado ni cambios en la CLI, la API o la configuración |
| FR-006. Documentación | `orchestration.md` describe el recibo y coincide con el código. `validation.md` registra el ensayo. El recuento de relevos corresponde a T002 |
| Privacidad del diff | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/architecture/orchestration.md:106` | SPEC-034-FR-006 | El párrafo dice que el `OK` «es lo que inicia» la ejecución pendiente. En desarrollo y corrección, si ya se conoce que la comprobación es larga, ese `OK` lleva antes a QA y el comando se ejecuta tras el dictamen, como explica la misma página en «Revisión antes de una comprobación larga». En el recibo la simplificación es la que pide FR-001 y no perjudica | Precisar en la documentación que el `OK` inicia la ejecución o el paso previo por QA |
| R1-02 | LOW | `core/office.py:1015`, `core/office.py:1058` | — | Las dos llamadas a `receipt` ocupan 124 y 175 caracteres, y la convención es 108. La segunda ya la superaba, con 150. Además, cada texto evalúa `check_order` dos veces. `tests/test_review_first.py:272` y `:315` también la superan | Guardar el aviso en una variable local y reutilizarlo en el texto y en el recibo |

Ningún hallazgo incumple un requisito ni un criterio. Los dos pueden corregirse con T002, que modifica el mismo archivo, o aceptarse como deuda.

### Limitaciones

- No se repitió la referencia de la 3.3.0 (2 `OK` de 7) que cita `validation.md`: el encargo limitaba el ensayo a 10 sesiones. No bloquea, porque la aceptación solo depende del resultado con el recibo nuevo.
- Diez sesiones con un modelo y un proyecto sintético no garantizan el resultado con otros. AC-005 se decide con el cambio completo, tras T002.
- AC-006 solo se evaluó en la parte de T001.

- Veredicto: APPROVED
