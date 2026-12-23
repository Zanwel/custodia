# Revisión · SPEC-032-T002

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T002, commit df15552, con FR-006 a FR-010, NFR-001, AC-006, AC-007, AC-008 y AC-011
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md` y `tasks.md` de `specs/032-revision-antes-de-comprobar/`, `core/office.py`, `core/sandbox.py`, `core/spec.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/development/validation.md` y `docs/guides/troubleshooting.md`
- Commit revisado: 4e78d7c0324d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio al empezar. Durante la revisión apareció sin seguimiento el informe de T003, ajeno a este alcance |
| Suite completa por módulos en paralelo | 769 pruebas en 28 módulos, 0 fallos |
| `test_review_first.Orders` con el `core/office.py` anterior a df15552 | Fallan 7 de las 8 pruebas. La octava comprueba que el recibo ya admitía 1800 caracteres |
| Lectura de encargos y continuaciones generados para desarrollo, corrección, QA ordinaria, auditoría y vigilancia | Cada sesión contiene los textos que le corresponden. La auditoría y la vigilancia en QA solo ganan el de FR-008 |
| Sonda propia: todas las clases de continuación, en modo plan y SDD, para `DEV`, `FIX` y `QA` con 51 minutos recordados | Todas llevan la duración, las pruebas focalizadas, la espera, la repetición aislada y la prevalencia del criterio. Solo QA admite 1800 caracteres |
| Sonda propia: duraciones límite y campos mal formados | Con 599 999 ms no se cita la duración y con 600 000 ms sí. Con seis valores vacíos o no válidos de `check_times` no hay error ni se cita una duración |
| AC-008: el recorrido de `test_the_turns_send_these_orders` con un defecto de 1800 caracteres exactos | La primera sesión de corrección lo recibe entero |
| 16 alteraciones propias de los textos y sus condiciones, una a una | La suite detecta 12. Las otras 4 quitan frases obligatorias (R1-01) |
| AC-011: diff desde fa35741 | Sin cambios en `core/net.py`, `core/bridge.py` ni `core/agents.py`. T002 no toca `core/sandbox.py`, donde solo cambian `check` y su clasificación |
| Registro de validación | Declara que no hubo inferencia real y qué queda sin medir |
| `uvx ruff check core tests` | 14 avisos, los mismos que constan en la revisión de T001 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_review_first.py:262` | SPEC-032-FR-006, SPEC-032-FR-007, SPEC-032-FR-008 | Los textos son correctos, pero la suite no detecta que se quiten cuatro indicaciones obligatorias: que la ejecución de Custodia cubre las partes del criterio que piden la suite completa, en desarrollo y en QA, la espera si las pruebas pasan a segundo plano y la repetición aislada de un fallo por tiempo agotado | Añadir esas frases a las que exigen las pruebas de `Orders` |
| R1-02 | LOW | `docs/guides/troubleshooting.md:5` | SPEC-032-FR-009 | La guía sigue diciendo que en el recibo «se piden hasta 900 caracteres». Un `FAIL` de una QA ordinaria admite ahora 1800 | Añadir la excepción o enlazar a la descripción de `docs/architecture/orchestration.md` |
| R1-03 | LOW | `core/office.py:800` | SPEC-032-FR-010 | `CRITERION_ORDER` pide además «corrige la anotación», que no figura en FR-010 ni en `plan.md`. En un proyecto SDD, las decisiones son secciones `DEC` de `spec/architecture.md` y forman parte de la huella de cada tarea que las cita (`core/spec.py`, `fingerprints`). Si el modelo local las edita, la siguiente relectura devuelve a desarrollo esas tareas y sus dependientes, aunque estuvieran aprobadas. No afecta a la garantía de aprobación | Limitar la petición a las notas de seguimiento y excluir `spec/`, o retirarla. Si se conserva como está, registrar la decisión en `plan.md` |

### Limitaciones

- No se ejecutó inferencia real, así que no se sabe si un modelo local sigue las indicaciones. La especificación lo admite. No bloquea la aceptación.
- La suite se ejecutó por módulos en paralelo y no con `./custodia test`. Son las mismas pruebas. No bloquea la aceptación.
- La suite se ejecutó en el commit revisado, que incluye T003, y no en df15552. La cifra de 765 pruebas del commit no se comprobó.
- El efecto de R1-03 en una relectura se dedujo del código y de la guía de SDD. No se reprodujo.

- Veredicto: APPROVED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T002, commits df15552 y 9ce57ca, con el estado de los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: el mismo subagente de Claude Code de la ronda 1, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `tasks.md` de `specs/032-revision-antes-de-comprobar/`, `core/office.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/guides/troubleshooting.md` y el diff completo desde 4e78d7c0324d
- Commit revisado: 56d09def6b50

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| Diff desde el commit de la ronda 1 | En el código solo cambia una frase de `CRITERION_ORDER`. El resto son pruebas, dos frases de documentación, `tasks.md` y los informes |
| Suite completa por módulos en paralelo | 769 pruebas en 28 módulos, 0 fallos |
| Las cuatro alteraciones que sobrevivían en la ronda 1, repetidas una a una | La suite detecta las cuatro |
| Otras tres alteraciones: el texto anterior sobre la anotación y la retirada de `CRITERION_ORDER` y de `RUN_ORDER` en la continuación | Detectadas |
| FR-010 y AC-006 con el texto nuevo | Se cumplen. La prevalencia del criterio se mantiene y se pide indicar la contradicción en la evidencia, sin pedir que se edite el proyecto |
| Frase de `orchestration.md` sobre la medición de imágenes, contrastada con `Office.stopper` | Correcta. La señal reúne la pausa del proyecto y el cierre de Custodia |
| AC-011, diff desde fa35741 | Sin cambios en `core/net.py`, `core/bridge.py` ni `core/agents.py`. `core/sandbox.py` no cambia desde la ronda 1 |
| `uvx ruff check core tests` | 14 avisos, como en la ronda 1 |

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 | Corregido en 9ce57ca. Las pruebas exigen las cuatro indicaciones |
| R1-02 | Corregido en 9ce57ca. La guía cita los 1800 caracteres del rechazo de QA |
| R1-03 | Corregido en 9ce57ca. El encargo ya no pide corregir la anotación |

Sin hallazgos nuevos.

### Limitaciones

- Siguen vigentes la falta de inferencia real y la ejecución de la suite por módulos en paralelo. No bloquean la aceptación.
- Las demás comprobaciones de la ronda 1 no se repitieron, salvo la suite, porque el código que cubren no ha cambiado.

- Veredicto: APPROVED
