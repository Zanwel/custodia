# Tareas · SPEC-004

## Orden y paralelismo

T001 → T002 → T003 → T004. Las cuatro comparten `tests/test_reasoning.py` o la documentación del razonamiento, así que no avanzan en paralelo. Ninguna puede empezar mientras SPEC-010 no esté `VERIFIED`, porque la política se fija con su recomendación.

## Implementación

### [ ] T001 — Registrar la variante recomendada por el ensayo

- Estado: PENDING
- Requisitos: SPEC-004-FR-002
- Criterios asociados: SPEC-004-AC-002
- Dependencias: ninguna
- Archivos: `specs/004-razonamiento-qa/spec.md`
- Implementación: leer la recomendación de SPEC-010 en su registro de validación y en su revisión final aprobada. Con `adoptar uniforme` o `adoptar candidata`, añadir una aclaración con fecha que cite la variante y ese registro. Con cualquier otro cierre, no modificar archivos de política, comprobar que `git diff 8925a12 -- core/reasoning.py` está vacío y pedir al responsable la decisión sobre la cancelación.
- Aceptación: la aclaración existe con la variante y las citas, o consta el cierre sin recomendación con el diff vacío y la decisión del responsable.
- Validación: `python3 -m unittest discover -s tests -p test_docs.py`
- Evidencias: texto de la aclaración y salida del diff.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Congelar la política anterior como referencia del banco

- Estado: PENDING
- Requisitos: SPEC-004-FR-013
- Criterios asociados: SPEC-004-AC-013
- Dependencias: T001
- Archivos: `tests/live_review.py`, `tests/test_review_cost.py`
- Implementación: guardar el informe de `--simulate` antes de tocar nada. Añadir `previous`, copia literal de `reasoning.decide` de la base `8925a12`, y hacer que `policy(nombre, original=None)` construya `vigente`, `uniforme` y `candidata` sobre ella, sin llamar a la producción e ignorando `original`, que se conserva para no romper a los llamadores actuales ni al ejecutor de SPEC-010. Ajustar las pruebas de `tests/test_review_cost.py` que dependían de la producción.
- Aceptación: el informe de `--simulate` es byte a byte el guardado, las pruebas del banco pasan con la producción sin cambios y `vigente` devuelve `low` y `review` para toda revisión ordinaria adaptativa con Alto sin llamar a `reasoning.decide`.
- Validación: `python3 tests/live_review.py --simulate | cmp - <informe guardado>` y `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales.
- Evidencias: resultado de `cmp` y de la suite.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Aplicar la variante a la revisión ordinaria

- Estado: PENDING
- Requisitos: SPEC-004-FR-001, SPEC-004-FR-003, SPEC-004-FR-004, SPEC-004-FR-005, SPEC-004-FR-006, SPEC-004-FR-007, SPEC-004-FR-008, SPEC-004-FR-009, SPEC-004-FR-010, SPEC-004-FR-011, SPEC-004-FR-012, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-001, SPEC-004-AC-003, SPEC-004-AC-004, SPEC-004-AC-005, SPEC-004-AC-006, SPEC-004-AC-007, SPEC-004-AC-008, SPEC-004-AC-009, SPEC-004-AC-010, SPEC-004-AC-011, SPEC-004-AC-012, SPEC-004-AC-013, SPEC-004-AC-016
- Dependencias: T002
- Archivos: `core/reasoning.py`, `tests/test_reasoning.py`, `tests/test_transport.py`, `tests/test_review_cost.py`
- Implementación: sustituir en la rama de QA ordinaria de `reasoning.decide` la elección fija de Bajo por la fila de la variante registrada en T001, tras las comprobaciones de convencional, rechazo, documentación local y ausencia de Bajo, y conservar `low` con motivo `review` sin Alto. Cambiar `test_production_decision_is_untouched` para que compruebe la variante. Actualizar `test_delivery_and_review_levels_on_wire` y las demás pruebas que esperan Bajo en esa fase. Añadir pruebas de la tabla de valores, de carril (documentación y escalado en nube con decisión nula, y revisiones solo en el carril local), de la secuencia de rechazos con `QA_GATE` y repetición superada, de los umbrales a 16.383, 16.384 y 16.385, del intento durante un cambio de política, de la pausa como fin del intento, del reinicio como descarte y de dos proyectos.
- Aceptación: las tablas de AC-001, AC-003, AC-004, AC-005 y AC-007 se cumplen, las reservas de nube no deciden, los rechazos pendientes son 0, 1, 1, 2, 2, 0 y 0, el intento conserva su nivel hasta terminar, la reanudación tras una pausa reserva con la política vigente y el informe del banco no cambia.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y `python3 tests/live_review.py --simulate | cmp - <informe guardado>`.
- Evidencias: salida de la suite y de `cmp`, y diff de `core/reasoning.py` limitado a la rama de QA ordinaria.
- Commit: pendiente
- QA: pendiente

### [ ] T004 — Explicar la política en el panel y la documentación

- Estado: PENDING
- Requisitos: SPEC-004-FR-014, SPEC-004-FR-015, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-014, SPEC-004-AC-015, SPEC-004-AC-016
- Dependencias: T003
- Archivos: `web/app.js`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/development/testing.md`, `docs/architecture/reasoning.md`, `README.md`, `README.en.md`, `docs/development/validation.md`
- Implementación: actualizar la ayuda de Adaptativo y la pista de la guía de uso en español e inglés con los textos de la variante adoptada del [plan](plan.md#textos-del-panel), añadir la clave del motivo de la variante en `effortReasons` y su traducción, sustituir la frase de la pista de la guía de uso sobre cuándo se pide Alto, conservar los textos de revisiones antiguas en Bajo y de perfil limitado, y ampliar la validación en navegador con una revisión en curso, una antigua y un perfil limitado. Describir el comportamiento en la tabla de `reasoning.md`, corregir en `testing.md` que el banco compara la política anterior con las variantes y registrar en `validation.md` lo verificado y sus límites, incluido que la variante se sustenta en el ensayo de SPEC-010.
- Aceptación: a 320, 390 y 1280 píxeles, en ambos idiomas, la ayuda y la pista de la guía de uso contienen los textos del plan, **Ver sesión** muestra el nivel y el motivo guardados con su traducción, la antigua conserva Bajo, la pausa y el cierre del diálogo funcionan con teclado y no hay desbordamiento.
- Validación: `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles, y `./custodia test`.
- Evidencias: resultado de la validación en navegador por idioma y ancho, y sección de `validation.md` con sus límites.
- Commit: pendiente
- QA: pendiente
