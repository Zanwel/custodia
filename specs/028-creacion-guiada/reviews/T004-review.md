# Revisión · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T004, guía, referencia, arquitectura, README, roadmap, registro de validación y corrección de la observación R2-01 de T003
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/028-creacion-guiada/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/T003-review.md` y los archivos del diff de `1591ddf`
- Commit revisado: 1591ddf51cea

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --stat 1591ddf HEAD` | HEAD es `3dd26d2450b4`, árbol limpio. Respecto al commit revisado solo cambian dos líneas de `tasks.md` |
| Los 24 módulos `tests/test_*.py`, en procesos simultáneos con datos temporales propios | 687 pruebas, 1 omitida, 0 fallos |
| `tests.test_docs` por separado | 56 pruebas, 0 fallos |
| `node --check web/app.js`, `git diff --check` del commit | Correctos |
| `panel_creation.check` en Chromium, `es` y `en` a 320, 360, 390 y 1280 px | Las ocho combinaciones pasan |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` | Pasa en los dos idiomas y los cuatro anchos |
| Mutación en una copia: retirar la condición `state.place === 'existing'` de `syncWizard` y repetir el recorrido (`es`, 390 px) | El recorrido falla en la comprobación nueva: la corrección de R2-01 de T003 está cubierta |
| Contraste del diff con `core/office.py`, `core/authoring.py` y `web/app.js` (`extend`, `discard`, `create`, `inspect`, `document`, `finish_docs`, `progress`, huecos, asistente y botones de la ficha) | Coincide, salvo lo indicado en los hallazgos |
| Búsqueda de textos del alta anterior en la documentación, los README y el panel | No queda ninguno |
| Comparación de `README.md` y `README.en.md` | Mismos cambios, con igual número de encabezados, filas y enlaces |
| Ayuda del panel en los dos idiomas | Describe los dos puntos de partida, el repaso, la ampliación y su cancelación |
| Sondeo de las afirmaciones del roadmap con repositorios sintéticos | Un worktree se anuncia sin Git y el alta falla sin cambiar la carpeta, también con `init` y `baseline`. Un cambio posterior a una almohadilla en un bloque de código no altera la huella |
| Sondeo: ampliar con agente una carpeta con código que Custodia no gestionaba y enviar `discard` | Queda como `feature`, sin `previous`, y la cancelación se rechaza (R1-01) |
| `python3 tests/vigencia.py` | Código 1: candidatos en T001, T003 y la revisión de especificación (R1-05) |

SPEC-028-FR-019 y SPEC-028-AC-019 se cumplen: la guía, la referencia, ambos README y la ayuda del panel describen los dos puntos de partida, las reglas, el repaso, `extend` y `discard`. La aceptación de la tarea, que ningún documento describa el alta anterior, también se cumple. El cambio de `web/app.js` corrige R2-01 de T003 y, a juicio de este revisor, no invalida la aprobación de T003.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/reference/glossary.md:9` | SPEC-028-FR-019 | El glosario define toda ampliación como cancelable hasta que se importa. La de **Ampliar un proyecto → Otra carpeta…** no lo es: no guarda `doc.previous`, no muestra **Cancelar ampliación** y `discard` la rechaza | Limitar la cancelación a los proyectos gestionados e indicar en la guía que en una carpeta ajena se detiene y se retira la ficha |
| R1-02 | LOW | `docs/guides/spec-driven-development.md:63` | SPEC-028-FR-019 | Dice que en un plan generado por un agente la marca `"done": true` se ignora. Custodia rechaza la documentación que añade esa marca (`authoring.kept`), como dice la misma guía más arriba. La adopción de marcas previas también ocurre al ampliar un proyecto de vigilancia, que Custodia sí gestionaba | Decir que se rechaza en lo generado y se ignora en la relectura y tras el supervisor, e incluir el caso de vigilancia |
| R1-03 | LOW | `docs/guides/spec-driven-development.md:24-31` | SPEC-028-FR-019 | La lista de rechazos omite las reglas de sustitución (el requisito citado debe existir, el nuevo no puede tener menos prioridad y ninguna tarea sin completar cita el antiguo) y que **Pasos** debe ser una lista numerada | Añadir ambas reglas |
| R1-04 | LOW | `docs/reference/api.md:151` | SPEC-028-FR-002 | Ningún documento dice que `create` con agente (panel o `custodia add`) trata como ampliación una carpeta con código y como proyecto nuevo la que solo tiene notas o recursos | Describirlo en la sección `create` o en la guía |
| R1-05 | LOW | mensaje del commit `3dd26d2` | Trazabilidad | La solicitud de revisión no explica los candidatos de `tests/vigencia.py` (T001: `docs/integrations/coding-agents.md`, entre otros; T003: `web/app.js` y `tests/panel_creation.cjs`), como pide `specs/workflow.md` | Anotar la decisión sobre cada candidato en el commit que registre este resultado |

Los cinco hallazgos no afectan a la aceptación y pueden corregirse antes de la auditoría final o aceptarse como deuda.

### Limitaciones

- No se ha ejecutado `./custodia test` en secuencia, sino todos sus módulos en paralelo. No bloquea.
- El trabajo de CI no se ha ejecutado. No bloquea.
- Agentes simulados, sin inferencia real ni cuotas externas, y solo Chromium. No bloquea.
- Las capturas `docs/panel.png` y `docs/panel.en.png` no se han comparado con el panel actual. No bloquea.

- Veredicto: APPROVED
