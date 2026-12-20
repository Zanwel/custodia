# Revisión · SPEC-016

## Ronda 1 · 2026-12-20

- Especificación: SPEC-016
- Alcance: fases 1 a 6
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `analysis.md`, `checklists/requirements.md`), `specs/index.md`, `specs/008-revision-eficiente/contracts/ensayo.md`, `docs/development/testing.md` y normativa de desarrollo y QA
- Commit revisado: 95f85d3ed3f2

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check a355f26 HEAD` | SHA correcto, árbol limpio, sin errores de formato |
| Cobertura y dependencias | 11 requisitos, 7 criterios y 6 tareas enlazados. Las cinco dependencias figuran verificadas. El alcance se limita al ensayo y sus documentos. |
| Lectura de `tests/review_trial.py`, `tests/live_review.py` y pruebas | El calendario permite identificar ternas por clave. Un dictamen nulo conserva el denominador. Los filtros y el veto son comprobables con matrices sintéticas. |
| Prueba en memoria con `blind_cases` y `classify` | Dos recibos con la misma clave y pasos distintos producen vistas distintas y aceptan el mismo lote posicional. |
| `./custodia test` con raíz y datos temporales | 477 pruebas correctas |
| `python3 -m unittest discover -s tests -p ARCHIVO` | Pasan `test_docs.py` (56), `test_review_trial.py` (65) y `test_review_cost.py` (59) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `data-model.md:7`, `spec.md:87` | SPEC-016-FR-010, SPEC-016-FR-005 | AC-007 solo comprueba respuestas ya guardadas. Si la persona recibe la vista A al parar, cambia un recibo visible antes de reanudar y entra por stdin el lote preparado para A, calcular el resumen al guardar permite asociarlo a la vista B con las mismas claves y cantidad. Se podría citar una detección que nadie reprodujo en B. | Definir cómo vincular la vista entregada al lote pendiente antes de aceptarlo. Por ejemplo, persistir su resumen al parar y, ante discrepancia al reanudar, descartar la entrada y pedir un lote nuevo para la vista actual. Añadir a AC-007 y T003 este caso sin respuestas guardadas y sin repetir mediciones. |
| R1-02 | MEDIUM | `tasks.md:81`, `specs/workflow.md:87` | SPEC-016-FR-006, SPEC-016-FR-007 | La clasificación humana aporta evidencia imprescindible para un veredicto citable y falta el `quickstart.md` de fase 3. La guía actual aún invalida toda la ronda por un solo recibo. | Añadir una guía breve de comprobación manual para T005 y T006 con precondiciones, parada, contraste en Bubblewrap, reanudación, salidas y evidencias públicas permitidas. Distinguir el cierre anticipado sin clasificación. |
| R1-03 | LOW | `plan.md:23` | Trazabilidad IX.1 | La tabla aún declara siete requisitos y cuatro criterios. | Actualizar a once y siete como en el análisis. |

### Limitaciones

La revisión cubre el diseño. Las pruebas ejercitan la base actual. La inferencia real y la clasificación quedan para las tareas operativas con autorización específica y no bloquean la revisión del diseño.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-20

- Especificación: SPEC-016
- Alcance: fases 1 a 6
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor, continuidad de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `data-model.md`, `quickstart.md` y primera ronda de revisión), `specs/index.md` y referencias normativas y técnicas de la ronda 1
- Commit revisado: b24176db0c78

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 95f85d3 HEAD`, lectura del diff | SHA correcto, árbol limpio, cambios limitados a los artefactos y al índice. Sin cambios en la normativa ni en el código examinado en la primera ronda. |
| Recuento y contraste del diseño con `tests/live_review.py` y `tests/review_trial.py` | 11 requisitos, 7 criterios y 6 tareas. El modelo distingue la vista pendiente de las respuestas guardadas y contempla la interrupción. Los comandos de la guía corresponden a las interfaces vigentes. |
| Matriz sintética en memoria con `schedule` y `recommend` para AC-005 | Con 360 revisiones y 24 planes, la comparación ordinaria elige la candidata y la emparejada conserva la vigente, también en orden inverso. La discrepancia justifica el cierre previsto. |
| Fracciones exactas para AC-006 | Pasan 8/12 en todas y 7/10 frente a 8/10. Fallan 7/12 y una diferencia de veinte puntos. |
| `./custodia test` con raíz y datos temporales | 477 pruebas correctas |
| `python3 -m unittest discover -s tests -p ARCHIVO` | Pasan `test_docs.py` (56), `test_review_trial.py` (65) y `test_review_cost.py` (59) |

### Hallazgos

- R1-01 corregido. FR-010, AC-007, T003 y el modelo exigen guardar la huella al presentar la vista y detenerse ante cambios antes de aceptar el lote pendiente.
- R1-02 corregido. La guía cubre autorización, cierre temprano, clasificación en copias con Bubblewrap, reanudación y publicación de agregados.
- R1-03 corregido. El plan refleja los recuentos comprobados.

Sin hallazgos nuevos. El alcance, las dependencias, las mitigaciones y los criterios permiten implementar y verificar el diseño por tareas.

### Limitaciones

La revisión de diseño y las simulaciones no miden el motor real. La ejecución operativa requiere autorización expresa y disponibilidad de la persona clasificadora. Esta condición no impide revisar el diseño ni realizar T001 a T004.

- Veredicto: APPROVED
