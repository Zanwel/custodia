# Revisión final · SPEC-031

## Ronda 1 · 2026-12-22

- Especificación: SPEC-031
- Alcance: la especificación completa, tareas T001, T002 y T003 y versión 3.2.2, diff b78a590..2b77893
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, los artefactos y las revisiones de `specs/031-auditoria-general/`, y todos los archivos del diff
- Commit revisado: 2b7789357800

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 736 pruebas, `OK` |
| `node --check web/app.js` y `git diff --check` | Correctos |
| `panel_overview`, `panel_creation` y `panel_reasoning` en Chromium, en español e inglés a 320, 360, 390 y 1280 px | Pasan las 24 combinaciones |
| `panel_overview` con nueve variantes de `web/app.js`, cada una con un cambio revertido, en inglés a 1280 px | Falla en las nueve: desplegables, límite, `sift()` tras `render()`, **Editar criterio**, **Desbloquear** en documentación y en externos, contador, título y aviso |
| `tests/test_general_audit.py` con el `core/` de b78a590 | Fallan las pruebas de los cinco fallos de la cola y de las validaciones |
| Sonda propia del panel en inglés a 320 y 1280 px | Ver AC-001, AC-003 y AC-004. Sin errores de consola |
| Sondas propias de la cola con Git real y agentes simulados | Ver AC-005 a AC-008 |
| `python3 tests/vigencia.py` | T001, T002 y T003 vigentes. Señala 9dd13d2 como candidato en la revisión de especificación. d44bc41 explica por qué no la invalida, y el diff lo confirma: solo añade un documento a dos listas de archivos |
| Búsqueda de rutas personales, correos, claves e identificadores de sesión en el diff y en los mensajes de los commits | Ninguno |

Requisitos y criterios:

| Requisito | Criterio | Resultado |
| --- | --- | --- |
| FR-001 | AC-001 | Cumplido. Al abrir se ven 142 filas, 100 de ellas aprobadas, y el botón del resto. **Todas** muestra 225 sin el botón, también tras un refresco. Un desplegable cerrado sigue cerrado al volver a componer la vista. Al reabrir la ficha vuelve el límite |
| FR-002 | AC-002 | Cumplido. El recorrido cubre los tres casos y detecta cada condición revertida. Las condiciones coinciden con los rechazos de `Office.project_action` |
| FR-003 | AC-003 | Cumplido. El contador indica 2 y la vista muestra dos proyectos. Ambos usan `turns()` |
| FR-004 | AC-004 | Cumplido. Título «Project» y aviso en inglés |
| FR-005 | AC-005 | Cumplido. **Reintentar** adopta el commit una sola vez y el turno siguiente abre la sesión. En SDD relee la especificación, y si no es válida o el repositorio está ocupado el proyecto no cambia. Sin bloqueos previos, el commit ajeno sigue bloqueando |
| FR-006 | AC-006 | Cumplido. Un manifiesto con un hito sin título, otro numérico y otro vacío da dos errores, uno por cada hito no válido, y el alta responde con ellos |
| FR-007 | AC-007 | Cumplido. Al retirar la consulta, el carril local toma la tarea en el mismo turno. Una consulta en ejecución continúa |
| FR-008 | AC-008 | Cumplido por las dos vías de bloqueo. También con una consulta de escalado en ejecución y tras un reinicio con la pausa pedida |
| FR-009 | AC-009 | Cumplido. Todos los consumidores de `model` separan por la primera barra |
| NFR-001, NFR-002 | AC-010 | Cumplidos. No cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py`, no hay dependencias nuevas, y pasan la suite y los tres recorridos |

Resultado conjunto: con la política `stop` y dos proyectos, un commit ajeno bloquea el primero y pausa el segundo. **Reintentar** continúa el primero desde el commit nuevo y el segundo sigue en pausa, como piden los invariantes.

Definition of Done:

| Criterios | Resultado |
| --- | --- |
| 1 a 5 | Requisitos MUST satisfechos, tareas con revisión `APPROVED`, pruebas superadas, sin regresiones conocidas ni hallazgos bloqueantes |
| 6 | Se conservan los principios III y IV. Los textos nuevos del panel pasan por `t()` y `esc()`. El HEAD solo se adopta con el repositorio reservado y tras una acción del usuario |
| 7 | Se conservan los contratos. `model` admite más valores. FR-006 no invalida ningún manifiesto importable, porque `import_spec` ya fallaba sin ese título |
| 8 | `docs/`, los dos README y `CHANGELOG.md` describen el comportamiento nuevo |
| 10 a 12 | Validaciones reproducidas, trabajo en commits y límites en el registro de validación |
| 13 | Incremento `PATCH`, el mínimo de una Corrección. La 3.2.1 figura en `origin/main`, así que corresponde abrir la 3.2.2. Coinciden la cabecera, la sección del registro, `VERSION` y Configuración |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/031-auditoria-general/analysis.md:31`, `specs/031-auditoria-general/tasks.md:29` | — | AN-02 dice que T002 ajusta dos pruebas y la tarea incluye `tests/test_extend.py`, pero solo hizo falta cambiar `tests/test_core.py`. La prueba de `tests/test_extend.py` no asigna turnos y pasa sin cambios | Ninguna obligatoria. Se acepta como deuda: es una previsión del análisis y no afecta al resultado ni a la trazabilidad |

### Limitaciones

- Datos sintéticos, agentes simulados y Chromium. No se probaron el motor local, Claude Code, Codex, vLLM ni LM Studio reales, ni otros navegadores. No bloquea la aceptación.
- Las variantes del panel se ejecutaron solo en inglés a 1280 px. No bloquea la aceptación.
- La publicación de la 3.2.1 se comprobó con la copia local de `origin/main`, sin ejecutar `git fetch`. No bloquea la aceptación.

- Veredicto: APPROVED
