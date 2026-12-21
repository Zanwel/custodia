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

## Ronda 2 · 2026-12-21

- Especificación: SPEC-023
- Alcance: spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md y la fila de specs/index.md
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: specs/023-gobierno-repositorio/{spec,plan,tasks,analysis}.md, checklists/requirements.md, specs/index.md, SECURITY.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md, docs/development/{claude-code,codex,opencode}.md, specs/README.md
- Commit revisado: 8560ceaae37c

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Pendiente en parte | AC-005 ya fija la expresión regular (singular y plural) y el alcance de la búsqueda. Sin embargo, esa búsqueda sobre `docs/` aún da resultados que ninguna tarea corrige (véase R2-01). Sigue sin decidirse qué se hace con `specs/README.md:15`, aunque queda fuera de la búsqueda de AC-005 (R2-02) |
| R1-02 | Corregido | AC-001 se comprueba antes de publicar contra la plantilla de GitHub y la detección pasa a criterio de éxito. Queda un detalle menor (R2-03) |
| R1-03 | Corregido | FR-003 y el plan declaran los límites: cuenta de GitHub obligatoria y el issue revela la cuenta. AC-003 lo comprueba |
| R1-04 | Corregido | `docs/development/claude-code.md` figura en los componentes afectados y en T004, y AC-004 comprueba el registro de la decisión sobre los perfiles |
| R1-05 | Corregido | FR-002 y el plan precisan que las correcciones van a `main` y a una release nueva, y cómo se distribuyen |
| R1-06 | Corregido | La activación y SECURITY.md (T002) quedan separadas del procedimiento de conducta (T003); la recuperación del plan lo recoge |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 8560ceaae37c y el árbol está limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| `grep -rniE "decisi(ón|ones) pendiente" README.md README.en.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md docs/` (AC-005 antes de implementar) | Resultados esperados en CONTRIBUTING.md:5, SECURITY.md:11, CODE_OF_CONDUCT.md:23 y docs/development/claude-code.md:14 y :62, cubiertos por T001 a T004. Además, docs/development/codex.md:61 y docs/development/opencode.md:13, que ninguna tarea toca |
| Trazabilidad y consistencia entre artefactos | 6 FR y 1 NFR con criterio y tarea; las cuatro tareas coinciden con el plan, los componentes y las aclaraciones; la fila del índice (IN_SPEC_REVIEW, Proceso) coincide con spec.md |
| Contraste con la constitución | Sin conflictos: la única acción externa es la activación delegada del aviso y publicar sigue sujeto a XI.2 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `spec.md:92`, `plan.md:57`, `tasks.md:55`, `docs/development/codex.md:61`, `docs/development/opencode.md:13` | SPEC-023-AC-005, SPEC-023-FR-006 | AC-005 exige cero resultados bajo `docs/`, pero `codex.md:61` y `opencode.md:13` dicen que los perfiles versionados de agentes son una decisión pendiente. Ni los componentes afectados ni los archivos de T004 los incluyen, así que ejecutar las tareas tal como están deja AC-005 sin cumplirse y deja guías contradiciendo la decisión de no versionar perfiles | Añadir `docs/development/codex.md` y `docs/development/opencode.md` a los componentes afectados, al punto 4 del diseño y a los archivos y la aceptación de T004 (guía de Claude Code, FR-004/FR-005), indicando que el perfil no se versiona y por qué |
| R2-02 | LOW | `specs/README.md:15`, `specs/roadmap.md:5` | SPEC-023-FR-006 | `specs/README.md` describe el roadmap como «Propuestas y decisiones pendientes». Tras vaciar la sección puede quedar impreciso, y la especificación no lo menciona ni lo excluye expresamente de AC-005 | Anotar en las aclaraciones o en el plan que `specs/README.md` se deja tal cual (porque el roadmap sigue acogiendo propuestas) o ajustarlo en T004 |
| R2-03 | LOW | `spec.md:84`, `spec.md:86`, `spec.md:113` | SPEC-023-AC-001 | Si GitHub no detecta MIT tras publicar, el criterio de éxito falla y no se declara qué ocurre ni dónde se registra la comprobación posterior a la publicación | Indicar que la detección se comprueba tras la publicación autorizada y se anota en la auditoría final o en una nota fechada; si no se detecta, se abre una corrección menor sobre `LICENSE` |

### Limitaciones

No se consultó la API de GitHub (estado del aviso privado, plantilla `licenses/mit` ni licencia detectada), por la regla de no consumir servicios externos ni ampliar permisos. Esas afirmaciones quedan sin comprobar y no bloquean la ronda. No hay navegador ni cambios en `web/`.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-21

- Especificación: SPEC-023
- Alcance: spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md y la fila de specs/index.md
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: specs/023-gobierno-repositorio/{spec,plan,tasks,analysis}.md, checklists/requirements.md, specs/index.md, CONTRIBUTING.md, SECURITY.md, CODE_OF_CONDUCT.md, docs/development/{claude-code,codex,opencode}.md, specs/README.md
- Commit revisado: 59bfb8436682

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R2-01 | Corregido | `codex.md` y `opencode.md` figuran en los componentes afectados, en el punto 4 del diseño y en los archivos de T004; con ello las 7 coincidencias de la búsqueda de AC-005 tienen tarea (T001 a T004) |
| R2-02 | Corregido | `specs/README.md` entra en FR-006, en AC-005, en el plan y en T004 |
| R2-03 | Corregido | Los criterios de éxito indican dónde se anota la detección tras publicar y cómo se corrige si no es MIT |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 59bfb8436682 y el árbol está limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| Búsqueda de AC-005 antes de implementar | 7 resultados: CONTRIBUTING.md:5, SECURITY.md:11, CODE_OF_CONDUCT.md:23, claude-code.md:14 y :62, codex.md:61, opencode.md:13 y specs/README.md:15; todos cubiertos por T001 a T004 |
| Trazabilidad y consistencia | 6 FR y 1 NFR con criterio y tarea; plan, componentes, tareas y aclaraciones coinciden; fila del índice coherente |
| Contraste con la constitución | Sin conflictos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `spec.md:35-41`, `tasks.md:17-30` | SPEC-023-FR-006 | La sección Alcance no menciona las guías de Codex y OpenCode ni `specs/README.md`, que FR-006 sí incluye. Además, la anotación de la licencia detectada «en el registro de validación» no figura en los archivos de ninguna tarea | Añadir esos archivos al Alcance y precisar en el cierre quién anota la detección; no bloquea |

### Limitaciones

No se consultó la API de GitHub (aviso privado, plantilla `licenses/mit`, licencia detectada) por la regla de no consumir servicios externos. No bloquea la ronda. No hay cambios en `web/`.

- Veredicto: APPROVED
