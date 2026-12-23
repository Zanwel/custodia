# Revisión · SPEC-032

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: auditoría final de la especificación completa: FR-001 a FR-013, NFR-001, NFR-002, AC-001 a AC-012, T001 a T003 y el diff fa35741..65557313eea6, incluida la asignación de la versión 3.3.0
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/roadmap.md`, todos los artefactos y revisiones de `specs/032-revision-antes-de-comprobar/`, el diff completo de `core/`, `tests/`, `docs/` y `CHANGELOG.md`, y los dos README
- Commit revisado: 65557313eea6

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio, al empezar y al terminar |
| `./custodia test` | 769 pruebas en 156 s, 0 fallos. Incluye las pruebas con Bubblewrap y pantalla virtual reales |
| `python3 tests/vigencia.py` | T002 vigente. Los candidatos de T001, T003 y la revisión de especificación se examinaron en el diff y no invalidan su aprobación: los cambios de T002 y T003 no tocan el orden ni la clasificación, 9ce57ca corrige una frase del texto de T003 y añade un documento a la lista de T002, y dd62c5f precisa el plan como pidió la revisión |
| Sonda propia con `sandbox.check` real y agente simulado, con 51 minutos recordados: programa inexistente | La entrega pasa a QA sin comprobar. Tras el dictamen se ejecuta dos veces, pasa a `FIX` con el código 127 en la nota, conserva la duración y la corrección se comprueba antes de la revisión |
| La misma sonda con el límite total superado | Dos ejecuciones y paso a `FIX` con el motivo |
| La misma sonda con un comando que exige el contenido de la entrega y un árbol limpio | Una ejecución tras el dictamen y tarea aprobada |
| La misma sonda con una pausa durante la comprobación | La tarea sigue en QA, sin `check_first` y con la misma duración |
| Invariante de aprobación: cuatro secuencias aleatorias de hasta 14 turnos con dictámenes variados y una comprobación que nunca pasa | Ninguna tarea queda aprobada |
| Dictamen favorable sobre una copia modificada, con la comprobación pendiente | Se descarta sin ejecutar la comprobación |
| Ocho alteraciones propias, una a una: sin resultado en QA como fallo técnico, aplazar en vigilancia, anotar el fallo en la instantánea, no persistirlo, no retirarlo al pasar, aplazar también en QA, ignorar la marca del aislamiento y avisar en la auditoría | La suite detecta las ocho |
| Lectura de encargos y continuaciones generados para `DEV`, `FIX` y `QA`, con y sin duración | Cada uno contiene los textos de FR-006 a FR-010 que le corresponden |
| FR-011 y FR-012, lectura de `finish`, `growth_note` y `save_turn` y de sus pruebas | Cumplidos |
| AC-011, diff desde fa35741 | Sin cambios en `core/net.py`, `core/bridge.py`, `core/agents.py`, `web/` ni la CLI. En `core/sandbox.py` solo cambian `check` y su clasificación |
| Versión | La 3.2.2 está en la copia local de `origin/main`. Corresponde abrir 3.3.0, `MINOR` por ser una Funcionalidad. Coinciden `VERSION`, la cabecera, el registro y Configuración |
| Datos privados en el diff y en los mensajes de los commits | Sin rutas personales, tokens ni identificadores de sesión |
| Ruff en `core` y `tests` | 14 avisos, los mismos que constan en las revisiones de las tareas |

Todos los requisitos MUST y los criterios AC-001 a AC-012 se cumplen.

Definition of Done:

| # | Resultado |
| --- | --- |
| 1 a 7 | Cumplidos: requisitos, tareas verificadas, pruebas, regresiones, hallazgos bloqueantes, garantías de los principios III y IV, y compatibilidad |
| 8 | No cumplido: los README no describen el orden nuevo (R1-01) |
| 9 | Pendiente de una ronda aprobada |
| 10 a 13 | Cumplidos: evidencia reproducible, commits locales, limitaciones registradas y versión coherente |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `README.md:72`, `README.en.md:72` | SPEC-032-FR-002, Definition of Done 8 | Los dos README siguen diciendo que Custodia ejecuta el comando de comprobación, pide después la revisión y tras ella «comprueba de nuevo el resultado», con la única excepción de la evidencia reutilizable. Con esta especificación, una entrega cuya última comprobación duró 10 minutos o más se revisa sin comprobar, y el comando se ejecuta por primera vez tras el dictamen. `AGENTS.md` pide actualizar la documentación que describe el comportamiento cambiado y el criterio 8 de la Definition of Done nombra los README. Ninguna tarea los incluye. El mismo párrafo ya se corrigió por este motivo en SPEC-025 (bac9f62). `docs/architecture/orchestration.md` sí es correcto | Describir en ese párrafo el orden de las comprobaciones largas, con los dos README sincronizados |

El hallazgo no afecta al código ni a las garantías. Impide el cierre porque deja sin cumplir un criterio de la Definition of Done y no está registrado como deuda.

### Limitaciones

- No hubo inferencia real. No se sabe si un modelo local sigue las indicaciones nuevas ni cuánto tiempo ahorran. El registro de validación lo declara. No bloquea la aceptación.
- Las duraciones de 10 minutos o más y los almacenes de más de 2 GiB se inyectaron. No bloquea la aceptación.
- La publicación de la 3.2.2 se comprobó en la referencia local de `origin/main`. Una consulta al remoto sin descargar cambios no mostró novedades. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-032
- Alcance: la especificación completa, con T001 a T004, el diff fa35741..e8154a128c21 y el estado de los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: el mismo subagente de Claude Code de la ronda 1, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: los de la ronda 1, el diff completo desde 65557313eea6, `README.md`, `README.en.md`, `CHANGELOG.md`, `tasks.md`, `analysis.md`, `specs/index.md` y `reviews/T004-review.md`
- Commit revisado: e8154a128c21

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| Diff desde el commit de la ronda 1 | Sin cambios en `core/`, `tests/`, `web/`, `docs/` ni la CLI. Cambian un párrafo de cada README, una frase del registro y los artefactos de la especificación |
| `./custodia test` | 769 pruebas en 170 s, 0 fallos |
| Párrafo de los README frente a `review_first`, `reusable_check`, `note_check` y `check_delivery` | Correcto: orden habitual, aplazamiento desde 10 minutos, reutilización de 24 horas sobre el mismo commit, vuelta a comprobar antes tras un fallo y ejecución en la auditoría final. Las dos versiones dicen lo mismo |
| T004 | Casilla, estado, commit y revisión `APPROVED` coherentes. Corrige una observación dentro del alcance, sin cambiar requisitos, criterios ni las tareas aprobadas |
| `python3 tests/vigencia.py` | T002 y T004 vigentes. Los demás candidatos son los examinados en la ronda 1, más la fila de `analysis.md` y T004 en `tasks.md`, que no invalidan la revisión de especificación |
| Versión 3.3.0 | Sin cambios. La sección del registro añade `531a955`, que existe y corresponde a los README |
| Datos privados en el diff y en los mensajes de los commits nuevos | Ninguno |

Todos los requisitos MUST y los criterios AC-001 a AC-012 se cumplen. Se cumplen los criterios 1 a 8 y 10 a 13 de la Definition of Done, y esta ronda acredita el 9.

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 | Corregido en 531a955, en los dos README |

Sin hallazgos nuevos.

### Limitaciones

- Siguen vigentes las de la ronda 1: sin inferencia real y con duraciones largas y tamaños de almacén inyectados. No bloquean la aceptación.
- Las sondas y alteraciones de la ronda 1 no se repitieron, porque el código y las pruebas no han cambiado.

- Veredicto: APPROVED
