# Revisión · SPEC-016

## Ronda 1 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T002, FR-003, FR-004, FR-008, AC-002 y AC-005
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `reviews/T001-review.md`), normativa de QA y cambios de `5108af4e61da` en `tests/live_review.py`, `tests/review_trial.py`, `tests/test_review_cost.py` y `tests/test_review_trial.py`
- Commit revisado: 875179136cc6

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 5204767 HEAD` y lectura del diff | SHA correcto, árbol limpio, sin errores de formato. T001 verificada. Se mantiene la extracción y el saneado aprobados. |
| Contraste de `presentation_counts` con productos cruzados de enteros | 8281 combinaciones con denominadores de 0 a 12 y dos variantes de igual proporción. Coinciden los umbrales inclusivos y el rechazo de denominadores nulos. Cada cierre informa las tres proporciones. |
| AC-005 con 15 permutaciones de filas y distintas semillas, observando las dos llamadas a `recommend` | Las matrices de 360 filas conservan claves, tiempos y tokens. Hay 8 inconclusas ordinarias y 12 emparejadas, sin sumar rechazos injustificados. Todas las permutaciones cierran por discrepancia sin alterar los dictámenes originales. |
| `conduct` con motor simulado y un rechazo oculto en control correcto | Conserva 181 FAIL privados, clasifica 180, veta la adopción por incertidumbre y no crea el archivo de resultado. |
| `python3 -m unittest discover -s tests -p test_review_trial.py` y equivalente para `test_review_cost.py` | 66 y 62 pruebas correctas respectivamente |
| `./custodia test` con raíz y datos temporales | 481 pruebas correctas |

### Hallazgos

Sin hallazgos. El cambio conserva los denominadores y la decisión con evidencia completa. Los filtros y el veto se aplican antes de publicar recomendaciones.

### Limitaciones

Comprobaciones sintéticas de T002. El piloto y la validación del estado al reanudar corresponden a T003. La inferencia real queda para las tareas operativas y no condiciona la aceptación de esta tarea.

- Veredicto: APPROVED
