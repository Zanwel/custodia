# Revisión · SPEC-016

## Ronda 1 · 2026-12-20

- Especificación: SPEC-016
- Alcance: T004, documentación de FR-006, FR-007, AC-003 y AC-004
- Fecha: 2026-12-20
- Revisor: subagente de Codex con contexto nuevo respecto del autor
- Modelo: GPT-6
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `quickstart.md`, `data-model.md` y revisiones de T002 y T003), normativa de QA y cambios de `610e0b5b6b07` en `docs/development/testing.md`, `docs/development/validation.md` y `specs/008-revision-eficiente/contracts/ensayo.md`
- Commit revisado: 3ff1462b1c67

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check f307358 HEAD` y lectura del diff | SHA correcto, árbol limpio, sin errores de formato. T003 verificada y cambios limitados al alcance documental. |
| Contraste con `tests/live_review.py` y `tests/review_trial.py` | El contrato recoge los filtros exactos, el tratamiento de los controles, el emparejamiento y el veto. La guía describe pilotos, límites, privacidad y recuperación. El registro distingue las simulaciones de la medición pendiente. |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` | Código 0, 60/60 presentables por variante y advertencia de simulación. |
| `conduct` con motor y entradas simulados | 36 medidas de viabilidad, 360 revisiones y 24 planes. Sin respuestas informa de 180 pendientes. La clasificación provisional se declara no citable. La reanudación por entrada estándar no repite mediciones. |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas |
| `./custodia test` con raíz y datos temporales | 486 pruebas correctas |

### Hallazgos

Sin hallazgos. El material público conserva los resultados históricos y limita la evidencia nueva a agregados de validación sintética.

### Limitaciones

La medición real y la clasificación humana requieren la autorización y disponibilidad previstas para T005 y T006. Queda pendiente comprobar el resultado operativo de AC-004. La documentación de T004 refleja esta situación y puede aceptarse.

- Veredicto: APPROVED
