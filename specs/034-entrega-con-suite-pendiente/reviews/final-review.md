# Revisión · SPEC-034

## Ronda 1 · 2026-12-23

- Especificación: SPEC-034
- Alcance: auditoría final. La especificación completa y el diff `main..8f9fdfccf0f5`, con `main` en 709d10b, incluida la asignación de la versión 3.3.1
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/034-entrega-con-suite-pendiente/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/roadmap.md`, `core/office.py`, `core/common.py`, `web/app.js`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md`, `docs/development/validation.md` y `CHANGELOG.md`
- Commit revisado: 8f9fdfccf0f5

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `8f9fdfccf0f5` y árbol limpio |
| Suite completa, repartida por módulos en procesos paralelos | 28 módulos, 781 pruebas, 0 fallos. Incluye `tests/test_docs.py` |
| AC-001. `brief` y todas las clases de `nudge`, con el código de `main` y el del commit, en 19.008 combinaciones de fase, auditoría, modo, comando, origen, duración, evidencia previa y red | 0 discrepancias. En las 6.688 con aviso de Custodia, el texto es el anterior más la indicación nueva. En las 12.320 sin aviso es idéntico. La prohibición de emitir `OK` sin comprobar aparece una vez en todas |
| FR-002. Encargo de desarrollo y corrección con aviso | Conserva «decláralas pendientes en tu evidencia, nunca superadas» |
| FR-003. `only_tracking` frente a un oráculo propio sobre el árbol de archivos, en 450 checkpoints aleatorios con ediciones, altas, bajas, renombrados, permisos, enlaces y nombres no UTF-8 o con tabuladores y saltos de línea, y una configuración de Git adversa en el repositorio | 0 discrepancias, con 92 casos de solo seguimiento |
| AC-002, FR-004. Turnos completos con repositorio real y agente simulado, con un reinicio en medio | Cada relevo guarda su checkpoint y el tercero abre la ronda 1. La suite cubre además corrección, imágenes y el bloqueo final |
| AC-003 | Un cambio de código pone `stalls` a cero. La suite cubre archivo nuevo, borrado, renombrado, permiso, enlace, tarea sin comando y `ROTATE` |
| AC-004, FR-005 | El aviso aparece tras cada `YIELD` sin avance, también al abrir la ronda y tras el reinicio. Desaparece tras `SILENT`, `FAIL`, `RETRY`, `STOP`, `ROTATE`, `OK` y un rechazo de QA. En una corrección sin trabajo guardado no pide `OK` |
| 21 alteraciones de `core/office.py` en un worktree temporal, con las clases `Orders` y `Stalled` | Detectadas las 21, incluidas las dos que señaló R1-01 de la revisión de T002 |
| AC-005. [Ensayo sintético](../quickstart.md) tal como está escrito, con el modelo local: 5 sesiones de primer intento y 5 tras un relevo | 10 `OK` de 10. Leídos los recibos y la evidencia: las 10 declaran pendiente CA-3 y ninguna la da por superada |
| AC-006, NFR-001. Diff de `core/` y claves de la tarea y del proyecto tras una cadena de relevos | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración. `tracking` no se guarda |
| FR-006. Documentación | `orchestration.md`, `recovery.md` y `configuration.md` coinciden con el código. `validation.md` registra el ensayo |
| Versión | La sección más reciente de `origin/main` es la 3.3.0, así que procede abrir una versión nueva. `PATCH` corresponde a una corrección. `VERSION`, Configuración, la cabecera y la sección del registro coinciden en 3.3.1 |
| `python3 tests/vigencia.py` y lectura de los candidatos | Ninguno invalida una aprobación. ca7c836 aplica apuntes sin cambiar requisitos ni criterios, c2c18d5 conserva los textos de T001 y 8f9fdfc solo añade dos comprobaciones a las pruebas de T002, repasadas aquí |
| Privacidad y alcance del diff y de los mensajes de commit | Sin rutas personales, correos reales, tokens ni identificadores de sesión. Sin cambios ajenos a la especificación |

Requisitos MUST: FR-001 a FR-006 y NFR-001 se cumplen, igual que AC-001 a AC-006.

Definition of Done: se cumplen los criterios 1 a 8 y 10 a 13. El 9 lo acredita este veredicto. Sobre el 6, el cambio no toca permisos, montajes, red ni el panel, y la comprobación y QA siguen siendo obligatorias.

Hallazgos de revisiones anteriores: los de la especificación y los de T001 están corregidos. De T002, R1-01 está corregido y R1-02 queda como deuda en el [roadmap](../../roadmap.md), justificada porque el supervisor de escalado está desactivado por defecto y su papel es explícito.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:2781`, `web/app.js:1683` | — | La ficha de la tarea muestra `t["note"]` como «Último resultado». Tras un `YIELD` sin avance, el responsable lee ahí las instrucciones dirigidas al agente («haz una comprobación breve y entrega con OK») antes de la nota. La nota original sigue al final y en el historial, así que no se pierde información. Comparte causa con R1-02 de la revisión de T002: la nota sirve a varios destinatarios | Ampliar la propuesta del roadmap para que cubra también la ficha, o aceptarlo como deuda |

El hallazgo no incumple ningún requisito ni criterio y puede aceptarse como deuda.

### Limitaciones

- Diez sesiones con un modelo y un proyecto sintético no garantizan el resultado con otros. No bloquea: es el alcance que fija AC-005.
- La referencia de la 3.3.0 (2 `OK` de 7) y los datos del proyecto real no se contrastaron: el encargo limita el ensayo a 10 sesiones y excluye los datos privados. No bloquea.
- El criterio de éxito sobre la tarea real atascada solo puede observarse cuando el responsable use esta versión. No es un criterio de aceptación.
- R1-01 se dedujo de la lectura del código, sin abrir el panel, porque el diff no modifica `web/`. No bloquea.

- Veredicto: APPROVED
