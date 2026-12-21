# Revisión · SPEC-017

## Ronda 1 · 2026-12-21

- Especificación: SPEC-017
- Alcance: auditoría final de la especificación completa (T001 y T002; SPEC-017-FR-001 a FR-007, NFR-001; SPEC-017-AC-001 a AC-005), la asignación de la versión 2.7.0, las validaciones de `quickstart.md` y la Definition of Done. Diff de la rama respecto de `main`: a355f26bc2a4..ffdd6baddbfa
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/017-adaptativo-tres-niveles/` (spec, plan, tasks, data-model, contracts/lectura, quickstart, analysis, checklists, reviews), `core/reasoning.py`, `core/office.py`, `core/common.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/test_transport.py`, `tests/test_review_cost.py`, `tests/test_review_trial.py`, `tests/live_review.py`, `tests/review_trial.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/reasoning.md`, `docs/architecture/telemetry.md`, `docs/reference/api.md`, `docs/reference/configuration.md`, `docs/reference/glossary.md`, `docs/development/testing.md`, `docs/development/validation.md`, `README.md`, `README.en.md`, `CHANGELOG.md`, `specs/index.md`
- Commit revisado: ffdd6baddbfa

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es ffdd6baddbfa y el árbol está limpio antes y después de las pruebas. Se examina ese commit sin worktree adicional |
| `git log a355f26..ffdd6ba` y `git diff --stat` | 47 archivos. Los commits de SPEC-017 empiezan en 32ab774. Los anteriores (c46b11e a 25c8adc) son de SPEC-016, en `BLOCKED`, y solo tocan `tests/`, `docs/` y `specs/`. Ver R1-04 |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 491 pruebas, OK (incluye `tests/test_docs.py`: casillas, revisiones, índice y versión) |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 26 pruebas, OK |
| `node --check web/app.js` | OK |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con datos temporales y Playwright externo indicado con `NODE_PATH` | es y en a 320, 360, 390 y 1280 px: OK. El recorrido cubre ayuda del perfil, selección, reanudación en Bajo, Alto o Muy alto, motivo en sesión e historial, detalle por nivel con medición completa, parcial, sin peticiones y tiempo cero, mapa corrupto, carga, error 503, consola y desbordamiento |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` con datos temporales | Código 0. Las tres políticas del banco se ejecutan y el informe se genera sin motor ni red |
| Lectura de `core/reasoning.py` (`decide`, `quality`, `intervene`) frente a FR-001 a FR-004 | Tabla por peso (1–2 Bajo, 3–4 Alto, desde 5 Muy alto), mínimo Alto para visual, guía con prioridad en Bajo, primer fallo o rechazo en Alto, dos en Muy alto, consumo de la subida doble en el siguiente intento evaluable sin guía aunque falle, conservación de rechazos hasta la aprobación, QA ordinaria en Alto, QA de peso desde 5 y auditoría en Muy alto, degradación al mayor nivel admitido que no supera el objetivo (`[low, xhigh]` con objetivo Alto da Bajo), delegación sin Bajo o tras rechazo, manual y documentación intactos. `LIMITS` añade `xhigh` con 16384 |
| Simulación manual de la secuencia de `tests/test_transport.py` (plan GATE×3, OK, FAIL, OK, FAIL, OK, OK y vigilancia OK, OK, DONE, OK) | Los niveles esperados coinciden con la lógica: low, high, xhigh, low, high, high, high, xhigh, high y low, low, low, xhigh |
| Lectura de `core/office.py` (reserva, `finish`, `snapshot`) | La decisión se fija al reservar. `quality` se aplica una vez por cierre. La aprobación en QA llama a `reasoning.reset`. Los agregados usan el nivel de `busy["decision"]`, los mismos intervalos que `stats.evaluation`, bajo el cierre existente. `effort_level` excluye manual, documentación y nube. `snapshot` omite un mapa inválido sobre la copia profunda. `_reserve_refocus` restaura el estado si falla la persistencia |
| Comparación de `baseline`, `baseline_quality` y `baseline_intervene` de `tests/live_review.py` con `core/reasoning.py` de 32ab774^ | Idénticas salvo el nombre. `decided()` sustituye y restaura las tres funciones, también ante excepción. La huella del ensayo incluye `live_review.py` y `review_trial.py` (FR-007, AC-005) |
| Lectura de `web/app.js` | Motivos nuevos y ayuda por perfil en español e inglés. `effortStats` valida claves y filas, escapa los textos y distingue ausencia, cero, sin peticiones, cobertura parcial y tiempo cero |
| Búsqueda de descripciones de la política anterior en `docs/`, README y `web/` | `docs/reference/glossary.md:7` y la guía de ayuda de `web/app.js:1067` y `:1076` siguen describiendo la política de 2.6.0. Ver R1-01 y R1-02 |
| Versión: `git show ffdd6ba`, `main:core/common.py` | `main` en 2.6.0. MINOR (mínimo para Funcionalidad) da 2.7.0. Coinciden `VERSION`, la cabecera, la sección `## 2.7.0 · 2026-12-21` con `- Incremento: MINOR` y `- Especificaciones: SPEC-017`, y Configuración. Los SHA citados en el registro existen |
| Datos privados en el diff y en los mensajes de commit | Sin rutas personales, tokens ni identificadores de sesión |

Definition of Done:

| # | Resultado |
| --- | --- |
| 1 | FR-001 a FR-007 y NFR-001 se cumplen en el código y las pruebas |
| 2 | T001 y T002 `[x]` con revisiones `APPROVED`. La suite comprueba la correspondencia |
| 3 | Suite y validaciones de `quickstart.md` reproducidas: OK |
| 4 | Sin regresiones detectadas en la suite ni en el diff |
| 5 | Sin hallazgos CRITICAL ni HIGH abiertos |
| 6 | Sin cambios de aislamiento, permisos, loopback ni secretos. Textos dinámicos escapados |
| 7 | API aditiva y estado opcional. Configuración sin cambios |
| 8 | No se cumple: el glosario y la guía de ayuda del panel describen la política anterior (R1-01, R1-02) |
| 9 | Pendiente de esta auditoría |
| 10 | Órdenes reproducidas con el mismo resultado |
| 11 | Árbol limpio y commits citados existentes |
| 12 | Límites registrados en `docs/development/validation.md` y abajo |
| 13 | Versión coherente |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `web/app.js:1067`, `web/app.js:1076` | SPEC-017-FR-005, DoD 8 | La tarjeta «Ajustar el razonamiento local» de la guía del panel, en español e inglés, sigue diciendo que Adaptativo empieza en Bajo y pide Alto tras fallos repetidos o en la auditoría final. Contradice la ayuda de Configuración y el comportamiento nuevo, en el que la auditoría pide Muy alto y el peso y el trabajo visual elevan el nivel | Actualizar ambos textos para describir la escala de tres niveles o remitir a la ayuda de Configuración. Repetir el recorrido de navegador afectado |
| R1-02 | MEDIUM | `docs/reference/glossary.md:7` | DoD 8 | La entrada «Adaptativo (modo)» del glosario describe la política de 2.6.0: nivel bajo y subida a alto tras dos fallos o dos rechazos | Alinear la definición con la escala de `docs/architecture/reasoning.md` o enlazarla sin repetir la tabla |
| R1-03 | LOW | `specs/017-adaptativo-tres-niveles/tasks.md:27` (commit 6f07bdd) | — | El commit que registra la aprobación de T002 también cambia el campo Archivos (retira `web/style.css`, R1-01 de T002). El flujo limita esos commits a estados, casillas, `Commit`, `QA`, `- Bloqueo:` y la fila del índice. El cambio refleja la realidad y no afecta a la aceptación | En adelante, aplicar estas correcciones en un commit propio o declararlas en el cuerpo del registro |
| R1-04 | LOW | `specs/017-adaptativo-tres-niveles/analysis.md:5`, `spec.md:8` | — | La rama contiene los commits de SPEC-016, que está en `BLOCKED` con versión pendiente. T001 modifica `tests/live_review.py` y `tests/review_trial.py` sobre ese trabajo, así que integrar SPEC-017 en `main` arrastra SPEC-016 sin reflejarlo en la sección 2.7.0. El análisis lo menciona, pero no indica cómo se integrará | Antes de integrar, decidir y registrar si SPEC-016 entra con esta rama (y cómo consta en el registro) o si se separa. No bloquea esta auditoría |

### Limitaciones

No se usó inferencia real: no se comprobaron el nivel que aplica el motor, el coste real ni la calidad, que están fuera del alcance. El recorrido de navegador usó un Playwright y un Chromium ajenos al repositorio, indicados con `NODE_PATH`, según `docs/development/validation.md`. La ayuda de Configuración con perfiles `[low, high]` y `[low, xhigh]` se verificó leyendo el código, no en el navegador. Los motivos `visual`, `failure`, `rejection` y `fallback` se comprobaron en el código, en las traducciones y en las pruebas unitarias, pero no en el recorrido. Ninguna de estas limitaciones bloquea. El veredicto se debe a que el criterio 8 de la Definition of Done no se cumple (R1-01, R1-02).

- Veredicto: CHANGES_REQUESTED
