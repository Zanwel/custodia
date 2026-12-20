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
