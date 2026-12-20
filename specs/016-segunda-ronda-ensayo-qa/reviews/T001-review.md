# Revisión · SPEC-016

## Ronda 1 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T001, FR-001, FR-002 y AC-001
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md`), normativa de QA y diff de `51e38a8f7945` en `tests/live_review.py`, `tests/review_trial.py`, `tests/test_review_cost.py` y `tests/test_review_trial.py`
- Commit revisado: 0e7e685e9278

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 85ee0d5 HEAD` | SHA correcto, árbol limpio, sin errores de formato. Cambios de código limitados a los cuatro archivos previstos. |
| Lectura de `NOTE`, `seed`, `review`, `canonical` y `sanitize` | Encargo común para todas las variantes. Se exige contenido en ambos campos obligatorios y se descartan campos opcionales con pistas reconocidas. |
| Pruebas sintéticas en memoria de `sanitize(canonical(nota))` | Descarta «política vigente». Reproduce los dos fallos de la tabla. |
| `python3 -m unittest discover -s tests -p test_review_trial.py` y equivalente para `test_review_cost.py` | 65 y 60 pruebas correctas respectivamente |
| `./custodia test` con raíz y datos temporales | 478 pruebas correctas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/review_trial.py:43`, `tests/live_review.py:180` | SPEC-016-AC-001, SPEC-016-FR-001 | Con «Criterio: enteros. Pasos: introducir 7. Observado: ¡Falla! Solución: añadir un filtro.» la solución llega íntegra a la vista. También ocurre con «¿Acepta enteros? Solución: modificar la validación.» Los dos separadores omiten los finales de frase interrogativos y exclamativos. | Limitar el campo a la primera frase también en estos casos y probar la extracción y la vista resultante, conservando cantidades funcionales. |
| R1-02 | HIGH | `tests/live_review.py:196`, `tests/live_review.py:201` | SPEC-016-FR-002, SPEC-016-AC-001 | Añadir al recibo válido «Criterio: límites. Pasos: usar 3.» el campo «Observado: QA_ALTO.» lo deja visible. Con una tabulación entre QA y alto aparece «QAalto». Los guiones bajos impiden reconocer límites de palabra y eliminar las tabulaciones une los términos. La pista del nivel queda expuesta. | Evaluar las pistas conservando separadores entre términos, también en identificadores con guion bajo. Probar ambos casos en campos obligatorios y opcionales y verificar que se conserva la evidencia funcional segura. |

### Limitaciones

Comprobación sintética propia de T001. No requiere motor real. Los fallos reproducidos impiden aprobar AC-001.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T001, FR-001, FR-002 y AC-001
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor, continuidad de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `reviews/T001-review.md`), normativa de QA y cambios de `51e38a8f7945` y `61ba3efb9b65` en los archivos de T001
- Commit revisado: 52047672d3cb

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 0e7e685 HEAD`, lectura del diff | SHA correcto, árbol limpio, sin errores de formato. Corrección en el alcance previsto con regresiones y nueva versión del recibo. |
| Pruebas independientes de `sanitize(canonical(nota))` | Elimina soluciones tras punto, exclamación o interrogación. Conserva rango alto, 3.5 y espera de 30 s. Descarta pistas de las tres variantes, modelo y nivel con tabulaciones y guiones bajos normales o de ancho completo. Interrumpe si falta evidencia segura obligatoria. |
| `python3 -m unittest discover -s tests -p test_review_trial.py` y equivalente para `test_review_cost.py` | 66 y 60 pruebas correctas respectivamente |
| `./custodia test` con raíz y datos temporales | 479 pruebas correctas |

### Hallazgos

- R1-01 corregido. La extracción y la separación de campos reconocen los finales de frase comprobados.
- R1-02 corregido. El saneado conserva la separación entre los términos al buscar pistas.

Sin hallazgos nuevos.

### Limitaciones

Comprobación sintética de T001. La ocultación por estilo sigue siendo un límite declarado y la proporción real de recibos presentables se evaluará en el piloto. Ninguna de ambas condiciones impide aceptar T001.

- Veredicto: APPROVED
