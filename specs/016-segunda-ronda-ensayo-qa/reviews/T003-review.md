# Revisión · SPEC-016

## Ronda 1 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T003, FR-005, FR-006, FR-009, FR-010, AC-003, AC-006 y AC-007
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/T002-review.md`), normativa de QA y cambios de `738e03b5b229` en `tests/review_trial.py` y `tests/test_review_trial.py`
- Commit revisado: c3f0c4157629

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 8751791 HEAD` y lectura del diff | SHA correcto, árbol limpio, sin errores de formato. T002 verificada. |
| Reanudación con cinco pilotos sintéticos de 36 filas | Se inicia la matriz con 8/12 en todas y 7/10 frente a 8/10. Con 7/12, 9/12 frente a 11/12 o denominador nulo se cierra con la causa y cero mediciones. |
| `conduct` con directorio temporal, motor simulado y 180 rechazos | Un EOF informa de los 180 pendientes. Interrumpir la preparación de una vista modificada y cambiar de clasificador con un lote incompleto reproducen los fallos descritos abajo. |
| `python3 -m unittest discover -s tests -p test_review_trial.py` y equivalente para `test_review_cost.py` | 70 y 62 pruebas correctas respectivamente |
| `./custodia test` con raíz y datos temporales | 485 pruebas correctas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/review_trial.py:626` | SPEC-016-FR-010, SPEC-016-AC-007 | Tras parar con la vista A, cambié un recibo visible y simulé una interrupción en `prepare_classification`. Antes de presentar B ya se había escrito su huella pendiente. Al reintentar con el mismo lote de A, el ensayo consumió las 180 respuestas y recomendó adoptar la candidata. | Mantener la huella previa hasta preparar y mostrar la vista nueva. Registrar entonces la nueva huella antes de leer y, si hubo cambio, cerrar sin consumir la entrada. Añadir una regresión con interrupción durante la preparación y reintento con el lote antiguo. |
| R1-02 | HIGH | `tests/review_trial.py:535` | SPEC-016-FR-010 | En un estado completo con la huella vigente y 180 rechazos presentables, sustituí las respuestas guardadas por una lista vacía. Al reanudar con clasificador provisional se invocó al clasificador, se sobrescribió el estado y se emitió un resultado. La validación solo comprueba cada elemento aislado. | Si la huella guardada corresponde a la vista actual, validar el lote completo contra esa vista antes de reservar, inferir o escribir, independientemente del clasificador solicitado. Conservar la vía de reclasificación para vistas modificadas. Probar cambio de clasificador con lote truncado y exigir cero llamadas y bytes intactos. |

### Limitaciones

Comprobaciones sintéticas de T003, sin consumo de motor real. Los fallos afectan a la recuperación y la validez de la clasificación y bloquean la aceptación.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T003, FR-005, FR-006, FR-009, FR-010, AC-003, AC-006 y AC-007
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor, continuidad de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `reviews/T003-review.md`), normativa de QA y cambios de `738e03b5b229` y `948006e133b1` en `tests/review_trial.py` y `tests/test_review_trial.py`
- Commit revisado: f307358df9ce

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check c3f0c41 HEAD` y lectura del diff | SHA correcto, árbol limpio, sin errores de formato. Correcciones y regresiones dentro del alcance previsto. |
| Interrupción en la preparación y en el último mensaje de una vista modificada con 180 rechazos | Estado intacto en ambas interrupciones. El reintento detectó el cambio sin consumir el lote antiguo. El nuevo lote permitió concluir con cero mediciones adicionales. |
| Cambio a clasificador provisional con huella vigente y lotes de 0, 179 y 181 respuestas para 180 recibos | Los tres se rechazaron antes de reservar o invocar al clasificador. El archivo de estado conservó los mismos bytes. |
| `python3 -m unittest discover -s tests -p test_review_trial.py` y equivalente para `test_review_cost.py` | 71 y 62 pruebas correctas respectivamente |
| `./custodia test` con raíz y datos temporales | 486 pruebas correctas |

### Hallazgos

- R1-01 corregido. La huella pendiente se registra después de mostrar la vista y antes de leer el lote.
- R1-02 corregido. Se valida el lote guardado de la vista vigente antes de la reserva y del cambio de clasificador.

Sin hallazgos nuevos.

### Limitaciones

Comprobaciones sintéticas de T003. La inferencia real y la clasificación humana quedan pendientes de la fase operativa y no impiden aceptar T003.

- Veredicto: APPROVED
