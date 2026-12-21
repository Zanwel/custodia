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

## Ronda 2 · 2026-12-21

- Especificación: SPEC-017
- Alcance: auditoría final de la especificación completa (T001, T002 y T003; SPEC-017-FR-001 a FR-007, NFR-001; SPEC-017-AC-001 a AC-005), la asignación de la versión 2.7.0, las validaciones de `quickstart.md`, la Definition of Done y el tratamiento de los hallazgos de la ronda 1. Diff de la rama respecto de `main`: a355f26bc2a4..a6e8841b2336. Cambios desde la ronda 1: ffdd6baddbfa..a6e8841b2336
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/017-adaptativo-tres-niveles/` (spec, plan, tasks, data-model, contracts/lectura, quickstart, analysis, checklists, reviews), `specs/016-segunda-ronda-ensayo-qa/spec.md` y `tasks.md`, `specs/index.md`, `core/reasoning.py`, `core/office.py`, `core/common.py`, `web/app.js`, `tests/test_reasoning.py`, `tests/test_review_cost.py`, `tests/live_review.py`, `tests/review_trial.py`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/reasoning.md`, `docs/reference/glossary.md`, `docs/reference/configuration.md`, `docs/development/testing.md`, `docs/development/validation.md`, `README.md`, `README.en.md`, `CHANGELOG.md`
- Commit revisado: a6e8841b2336

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es a6e8841b2336 y el árbol está limpio antes y después de las pruebas. Se examina ese commit sin worktree adicional |
| `git diff --stat ffdd6ba a6e8841` y `git show` de c80b7d2, 4f6d7ff, 0f059b7, 132ccd8, 9e6e66a y a6e8841 | Desde la ronda 1 solo cambian `web/app.js` (dos textos de la guía), `tests/panel_reasoning.cjs`, el glosario, `validation.md`, `CHANGELOG.md`, `spec.md`, `tasks.md`, `index.md` y los informes. `core/` no cambia. Los commits de registro solo tocan estados, casillas, `Commit`, `QA`, la fila del índice y los informes |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 491 pruebas, OK (incluye `tests/test_docs.py`: casillas, revisiones, índice, registro y versión) |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 26 pruebas, OK |
| `node --check web/app.js` | OK |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con datos temporales y Playwright externo indicado con `NODE_PATH` | es y en a 320, 360, 390 y 1280 px: OK. Incluye la comprobación nueva de la tarjeta de la guía (texto de tres niveles presente y texto de 2.6.0 ausente) |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` con datos temporales | Código 0. Las tres políticas del banco se ejecutan y el informe se genera sin motor ni red |
| Script propio sobre `core/reasoning.py` (`decide`, `quality`, `intervene`) | DEV/FIX: pesos 1–2 Bajo, 3–4 Alto, 5 y 8 Muy alto. Visual de peso 1: Alto. QA ordinaria Alto, QA de peso desde 5 y auditoría Muy alto. Guía con dos rechazos y peso 8: Bajo (`refocus`). Secuencia FAIL, FAIL, FAIL, OK: Bajo, Alto, Muy alto, Bajo, con contadores a cero tras consumir la subida doble aunque falle. Tras el relevo guiado la subida doble sigue pendiente y se consume en el intento siguiente. Uno y dos rechazos de QA: Alto (`rejection`) y Muy alto (`rejections`). Resultados técnicos sin efecto. Perfil `[low, xhigh]`: peso 3 da Bajo (`fallback`) y peso 5 Muy alto. `[low, high]`: peso 5 da Alto (`fallback`). `[low]`: `limited`. Sin Bajo o tras rechazo del parámetro: `auto`. Manual y documentación intactos |
| Comparación de `baseline`, `baseline_quality` y `baseline_intervene` de `tests/live_review.py` con `core/reasoning.py` de 32ab774^ | Idénticas salvo los nombres. `decided()` de `tests/review_trial.py` sustituye y restaura las tres funciones en un `finally`. `test_production_and_historical_qa_are_independent` contrasta producción y referencia (FR-007, AC-005) |
| Lectura de `core/office.py` (reserva, `_reserve_refocus`, `finish`, `snapshot`) | La decisión se fija al reservar y se guarda en `busy`. El relevo solo se reserva en DEV/FIX y QA no se corta. Los agregados por nivel usan los mismos intervalos que `stats.evaluation`, se imputan al nivel reservado, excluyen manual, documentación y nube, y el peso aprobado se suma al aprobar en QA. `snapshot` omite un mapa inválido sobre la copia profunda |
| Lectura de `web/app.js` | La tarjeta de la guía en ambos idiomas describe Bajo, Alto o Muy alto por intento y remite a la ayuda del selector. `effortHint` refleja la escala del perfil: con `[low, xhigh]` el tramo intermedio muestra Bajo, coherente con `decide`. `effortStats` valida y escapa |
| Búsqueda de descripciones de la política de 2.6.0 en `web/`, `docs/`, README y `core/` | Ninguna descripción vigente. Las coincidencias restantes (README y `reasoning.md`) describen la escala nueva. README y README.en están alineados |
| Versión: `main:core/common.py`, ramas locales, cabecera, `CHANGELOG.md` y Configuración | `main` y `origin/main` en a355f26 con 2.6.0, antecesor de HEAD. MINOR (mínimo para Funcionalidad) da 2.7.0. Coinciden `VERSION`, la cabecera, la sección `## 2.7.0 · 2026-12-21` con `- Incremento: MINOR` y `- Especificaciones: SPEC-017`, y Configuración. Los SHA citados en el registro existen |
| Commits de SPEC-016 en la rama (`git show --stat`) | 51e38a8, 61ba3ef, 5108af4, 738e03b y 948006e solo tocan `tests/` y `specs/016-*`. 610e0b5 solo toca `docs/development/` y el contrato de SPEC-008. Ninguno cambia el producto |
| Datos privados en el diff y en los mensajes de commit | Sin rutas personales, tokens, correos ni identificadores de sesión |

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido en 4f6d7ff (T003, revisión `APPROVED`). Comprobado en el código y en el recorrido de navegador |
| R1-02 | Corregido en 4f6d7ff. La entrada del glosario resume la política vigente y enlaza `reasoning.md` sin copiar la tabla |
| R1-03 | Aceptado como deuda por el coordinador en c80b7d2. Los commits de registro posteriores (132ccd8, a6e8841) se limitan a campos administrativos |
| R1-04 | Resuelto con la decisión del responsable registrada en las aclaraciones de `spec.md:87` y en la sección 2.7.0 de `CHANGELOG.md`. Ver R2-01 |

Definition of Done:

| # | Resultado |
| --- | --- |
| 1 | FR-001 a FR-007 y NFR-001 se cumplen en el código y las pruebas |
| 2 | T001, T002 y T003 `[x]` con revisiones `APPROVED`. La suite comprueba la correspondencia |
| 3 | Suite y validaciones de `quickstart.md` reproducidas: OK |
| 4 | Sin regresiones detectadas en la suite ni en el diff completo |
| 5 | Sin hallazgos CRITICAL ni HIGH abiertos |
| 6 | Sin cambios de aislamiento, permisos, loopback ni secretos. `core/` solo cambia en `reasoning.py`, `office.py` (estadísticas) y `VERSION`. Textos dinámicos escapados |
| 7 | API aditiva y objeto de estadísticas opcional. Configuración sin cambios de formato |
| 8 | Cumplido: `docs/`, README, glosario, guía del panel y `CHANGELOG.md` describen el comportamiento nuevo |
| 9 | Esta ronda |
| 10 | Órdenes reproducidas con el mismo resultado |
| 11 | Árbol limpio y commits citados existentes |
| 12 | Límites registrados en `docs/development/validation.md` y abajo |
| 13 | Versión 2.7.0 coherente con el registro, la constante y Configuración |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/016-segunda-ronda-ensayo-qa/spec.md:11`, `CHANGELOG.md:14` | — | La decisión de integrar los commits de SPEC-016 con 2.7.0 solo consta en SPEC-017 y en el registro. Los artefactos de SPEC-016 no la mencionan, y el registro omite 610e0b5, que también entra en `main` con cambios de `docs/development/` y del contrato de SPEC-008. Al converger SPEC-016 en el futuro, su sección del registro podría describir trabajo ya distribuido sin indicarlo. No afecta a la aceptación de SPEC-017 | Al integrar, anotar en las aclaraciones de SPEC-016 (o en las notas del índice) que T001 a T004 se integran con 2.7.0, y citar 610e0b5 junto a los demás commits en el registro o precisar que la lista es solo de código de pruebas |
| R2-02 | LOW | `specs/017-adaptativo-tres-niveles/reviews/T003-review.md:29` | — | La revisión de T003 usa la severidad `INFO`, que no existe en la escala de `specs/qa-policy.md`. No cambia su veredicto | En revisiones futuras, usar LOW o no registrar el comentario como hallazgo. No se modifican rondas anteriores |

### Limitaciones

No se usó inferencia real: no se comprobaron el nivel que aplica el motor, el coste real ni la calidad, que están fuera del alcance. El recorrido de navegador usó un Playwright y un Chromium ajenos al repositorio, indicados con `NODE_PATH`, según `docs/development/validation.md`. La ayuda de Configuración con perfiles `[low, high]` y `[low, xhigh]` y los motivos `visual`, `failure`, `rejection` y `fallback` en el panel se comprobaron leyendo el código y las traducciones, y la decisión que los produce con el script propio y las pruebas unitarias, no en el recorrido de navegador. No se consultó el remoto: el estado de `origin/main` es el de la referencia local. Ninguna de estas limitaciones bloquea la aceptación.

- Veredicto: APPROVED
