# Tareas · SPEC-004

## Orden y paralelismo

T001 → T002. Las dos comparten `tests/test_reasoning.py` y la documentación del razonamiento, así que no avanzan en paralelo. Ninguna puede empezar mientras SPEC-010 no esté `VERIFIED` con una recomendación, porque la política se fija con ella.

## Implementación

### [ ] T001 — Aplicar la variante recomendada a la revisión ordinaria

- Estado: PENDING
- Requisitos: SPEC-004-FR-001, SPEC-004-FR-002, SPEC-004-FR-003, SPEC-004-FR-004, SPEC-004-FR-005, SPEC-004-FR-006, SPEC-004-FR-007, SPEC-004-FR-008, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-001, SPEC-004-AC-002, SPEC-004-AC-003, SPEC-004-AC-004, SPEC-004-AC-005, SPEC-004-AC-006, SPEC-004-AC-007, SPEC-004-AC-008, SPEC-004-AC-010
- Dependencias: ninguna
- Archivos: `core/reasoning.py`, `tests/live_review.py`, `tests/test_reasoning.py`, `tests/test_review_cost.py`, `specs/004-razonamiento-qa/spec.md`
- Implementación: registrar en una aclaración con fecha la variante recomendada por SPEC-010, con su revisión final y sus agregados. Si SPEC-010 concluye conservar la política anterior, detenerse sin modificar archivos de política y pedir al responsable la decisión sobre la cancelación. Añadir `anterior(original)` a `tests/live_review.py` y hacer que `policy` construya `vigente`, `uniforme` y `candidata` sobre ella. Sustituir en la rama de QA ordinaria de `reasoning.decide` la elección fija de Bajo por la fila de la variante adoptada, tras las comprobaciones de convencional, rechazo, documentación local y ausencia de Bajo, y conservar `low` con motivo `review` sin Alto. Cambiar `test_production_decision_is_untouched` para que compruebe la variante adoptada y actualizar las pruebas de política y transporte que esperan Bajo en esa fase. Añadir pruebas de carril (nube y supervisores externos con decisión nula), de la secuencia de rechazos y de reservas durante un cambio de política.
- Aceptación: una matriz de perfiles y tareas devuelve el nivel y el motivo de la fila adoptada, la política anterior congelada y la auditoría y demás fases coinciden con la producción fuera de la revisión ordinaria, ningún resultado envía `xhigh` sin selección manual, un intento conserva su nivel tras pausa, reinicio o cambio de política, la secuencia de rechazos da 0, 1, 1, 2, 2, 0 y 0, y el informe de `--simulate` es el mismo que antes del cambio.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y `python3 tests/live_review.py --simulate` con código de salida 0.
- Evidencias: salida de la suite y de la simulación, aclaración con la variante y la revisión final de SPEC-010, y diff de `core/reasoning.py` limitado a la rama de QA ordinaria.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Explicar la política en el panel y la documentación

- Estado: PENDING
- Requisitos: SPEC-004-FR-009, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-009, SPEC-004-AC-010
- Dependencias: T001
- Archivos: `web/app.js`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/reasoning.md`, `README.md`, `README.en.md`, `docs/development/validation.md`
- Implementación: actualizar la ayuda de Adaptativo y la pista de la guía de uso en español e inglés con la regla de la variante adoptada, traducir el motivo de la variante adoptada en `effortReasons`, conservar los textos de revisiones antiguas en Bajo y de perfil limitado, y ampliar la validación en navegador con una revisión en curso, una antigua y un perfil limitado. Describir el comportamiento en la tabla de `reasoning.md` y registrar en `validation.md` lo verificado y sus límites, incluido que la variante se sustenta en el ensayo de SPEC-010.
- Aceptación: a 320, 390 y 1280 píxeles, en ambos idiomas, la ayuda describe la regla, **Ver sesión** muestra el nivel y el motivo guardados, la pausa y el cierre del diálogo funcionan con teclado y no hay desbordamiento. Cada texto coincide con el nivel realmente solicitado en el servidor simulado.
- Validación: `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles, y `./custodia test`.
- Evidencias: resultado de la validación en navegador por idioma y ancho, y sección de `validation.md` con sus límites.
- Commit: pendiente
- QA: pendiente
