# Revisión · SPEC-023

## Ronda 1 · 2026-12-21

- Especificación: SPEC-023
- Alcance: spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md y la fila de specs/index.md
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: specs/023-gobierno-repositorio/{spec,plan,tasks,analysis}.md, checklists/requirements.md, specs/index.md, SECURITY.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md, .gitignore, specs/roadmap.md, docs/development/claude-code.md
- Commit revisado: 937d5ca7b096

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 937d5ca7b096 y el árbol está limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| Búsqueda de remisiones a decisiones pendientes fuera de `borradores/` y de `specs/00x` a `specs/02x` | Quedan en SECURITY.md:11, CODE_OF_CONDUCT.md:23, CONTRIBUTING.md:5 y docs/development/claude-code.md:14 y :62, todas cubiertas por las tareas. `specs/README.md:15` y el encabezado del roadmap también usan «decisiones pendientes» |
| Lectura de `.gitignore` | Excluye `.claude/`, `.codex/`, `.opencode/`, `.agents/`. No excluye `CLAUDE.local.md`, como dice la especificación |
| Contraste con la constitución | III.5, III.6, X.2, XI.2 y XI.3 compatibles: activar el aviso es una acción delegada y registrada, y publicar sigue sujeto a XI.2 |
| Trazabilidad FR/AC/T | 6 FR y 1 NFR con criterio y tarea. Los identificadores existen. Incremento PATCH correcto para el tipo Proceso |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `spec.md:92`, `plan.md:47`, `tasks.md:46` | SPEC-023-AC-005 | El criterio pide que no quede ninguna referencia a decisiones pendientes, pero el plan conserva el encabezado «Decisiones pendientes del responsable del proyecto» y la frase «No hay decisiones pendientes». La validación busca solo «decisión pendiente», que no coincide con el plural «decisiones pendientes», y excluye `specs/0*` pero no `specs/README.md`. El resultado de la búsqueda no es determinista | Reformular AC-005 como «ningún enlace al ancla desde documentos vigentes pide una decisión abierta; la única mención es la frase de cierre». Definir la expresión regular exacta (singular y plural) y la lista de exclusiones. Decidir qué se hace con `specs/README.md:15` |
| R1-02 | MEDIUM | `spec.md:86`, `tasks.md:17`, `analysis.md:30` | SPEC-023-AC-001, SPEC-023-AC-002 | AC-001 solo se puede comprobar tras publicar `main`, y publicar exige la autorización de XI.2. Ni las tareas ni el flujo dicen dónde se verifica (auditoría final o paso posterior) ni qué ocurre si GitHub no detecta MIT o la especificación debe cerrarse antes del envío. AN-01 lo trata como LOW sin cerrar el caso | Indicar en AC-001 y en el plan que la detección se comprueba tras la publicación autorizada y se registra en la auditoría final o en una nota fechada. Declarar el comportamiento si no se detecta MIT |
| R1-03 | MEDIUM | `spec.md:63`, `spec.md:50`, `plan.md:45` | SPEC-023-FR-003 | HU3 pide comunicar un incidente «sin exponerme», pero el procedimiento exige abrir un issue público con la cuenta de quien informa. Eso revela que esa persona comunica un incidente. El documento no declara este límite. Tampoco prevé qué pasa si la persona no quiere usar GitHub, o si el incidente afecta a quien tiene el repositorio privado | Registrar el límite en la aclaración y en `CODE_OF_CONDUCT.md`, o ajustar HU3 («sin publicar detalles»). Valorar permitir que el issue lo abra otra persona o indicar la alternativa para quien no tiene cuenta |
| R1-04 | LOW | `spec.md:63`, `spec.md:91` | SPEC-023-FR-005 | FR-005 exige «registrar» que los perfiles no se versionan, pero AC-004 solo comprueba `.gitignore`. El registro está en las aclaraciones y en `docs/development/claude-code.md:62`, que el plan no lista como cambio concreto en esa frase | Añadir a AC-004 o a la aceptación de T003 la comprobación de que la guía de Claude Code ya no trata los perfiles como decisión pendiente |
| R1-05 | LOW | `plan.md:44`, `SECURITY.md:7` | SPEC-023-FR-002 | «Las versiones con soporte son la última release y `main`» no dice a cuál se aplica una corrección ni cómo llega a quien usa la release. SECURITY.md dice hoy que solo `main` tiene soporte y que se actualiza con `custodia update` | Precisar la política: correcciones en `main` y publicación de una release nueva, y la forma de actualizar para cada caso |
| R1-06 | LOW | `tasks.md:20`, `plan.md:112` | SPEC-023-FR-002, SPEC-023-FR-003 | T002 une la activación por API, SECURITY.md y el procedimiento de conducta. Si la API rechaza la activación, el escenario de error bloquea toda la tarea, incluido el procedimiento de conducta, que no depende de GitHub | Separar el procedimiento de conducta o declarar que, en caso de bloqueo, T002 se divide y se completa la parte documental |

### Limitaciones

No se consultó la API de GitHub (el estado actual del aviso privado y la licencia detectada), por la regla de no consumir servicios externos ni ampliar permisos. Las afirmaciones sobre el estado remoto del repositorio quedan sin comprobar y no bloquean esta ronda. No hay navegador ni cambios en `web/`.

- Veredicto: CHANGES_REQUESTED
