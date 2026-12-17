# Tareas · SPEC-004

## Orden y paralelismo

T001 → T002. Las dos comparten `tests/test_reasoning.py` y la documentación del razonamiento, así que no avanzan en paralelo. Ninguna puede empezar mientras SPEC-010 no esté `VERIFIED` con una recomendación, porque la política se fija con ella.

## Implementación

### [ ] T001 — Aplicar la variante recomendada a la revisión ordinaria

- Estado: PENDING
- Requisitos: SPEC-004-FR-001, SPEC-004-FR-002, SPEC-004-FR-003, SPEC-004-FR-004, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-001, SPEC-004-AC-002, SPEC-004-AC-003, SPEC-004-AC-004, SPEC-004-AC-005, SPEC-004-AC-007
- Dependencias: ninguna
- Archivos: `core/reasoning.py`, `tests/live_review.py`, `tests/test_reasoning.py`, `tests/test_review_cost.py`, `specs/004-razonamiento-qa/spec.md`
- Implementación: registrar en una aclaración con fecha la variante recomendada por SPEC-010 con sus agregados y su revisión final, o cancelar la especificación si no hay recomendación. Contrastar con `core/office.py` que `weight`, `visual` y `qa` significan lo que supone la variante. Congelar la política anterior en el banco como `anterior`, redefinir sobre ella las variantes uniforme y candidata y mantener `vigente` como `reasoning.decide`. Sustituir en la rama de QA ordinaria de `reasoning.decide` la elección fija de Bajo por la variante adoptada, tras las comprobaciones de política, rechazo y capacidades, con degradación a `low` y motivo `limited` sin Alto. Actualizar las pruebas de política y transporte que esperan Bajo en esa fase.
- Aceptación: una matriz de perfiles y tareas devuelve el nivel y el motivo esperados, la auditoría y las demás fases no cambian, ningún resultado envía `xhigh` sin selección manual, un intento conserva su nivel tras pausa, reinicio o cambio de política, y las secuencias de rechazo, `QA_GATE` y 16.383, 16.384 y 16.385 tokens dan los contadores previstos.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y `python3 tests/live_review.py --simulate` con código de salida 0.
- Evidencias: salida de la suite y de la simulación, aclaración con la variante y diff de `core/reasoning.py` limitado a la rama de QA ordinaria.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Explicar la política en el panel y la documentación

- Estado: PENDING
- Requisitos: SPEC-004-FR-005, SPEC-004-NFR-001
- Criterios asociados: SPEC-004-AC-006, SPEC-004-AC-007
- Dependencias: T001
- Archivos: `web/app.js`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/reasoning.md`, `README.md`, `README.en.md`, `docs/development/validation.md`
- Implementación: actualizar la ayuda de Adaptativo y la pista de la guía de uso en español e inglés con la regla de la variante adoptada, traducir el motivo nuevo si lo hay, conservar los textos de revisiones antiguas en Bajo y de perfil limitado, y ampliar la validación en navegador con una revisión en curso, una antigua y un perfil limitado. Describir el comportamiento en la tabla de `reasoning.md` y registrar en `validation.md` lo verificado y sus límites, incluido que la variante se sustenta en el ensayo de SPEC-010.
- Aceptación: a 320, 390 y 1280 píxeles, en ambos idiomas, la ayuda describe la regla, **Ver sesión** muestra el nivel y el motivo guardados, la pausa y el cierre del diálogo funcionan con teclado y no hay desbordamiento. Cada texto coincide con el nivel realmente solicitado en el servidor simulado.
- Validación: `node --check web/app.js`, `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles, y `./custodia test`.
- Evidencias: resultado de la validación en navegador por idioma y ancho, y sección de `validation.md` con sus límites.
- Commit: pendiente
- QA: pendiente
