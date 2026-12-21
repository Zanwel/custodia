# Revisión · SPEC-018

## Ronda 1 · 2026-12-21

- Especificación: SPEC-018
- Alcance: T001 (ejecutar los escenarios con cada variante)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/spec.md`, `tasks.md`, `tests/adaptive_trial.py`, `tests/review_trial.py`, `tests/review_cases.py`, `tests/test_adaptive_trial.py`
- Commit revisado: b303c3b4d20e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es b303c3b4d20e y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_adaptive_trial.py` | 10 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 71 pruebas, OK (el banco de QA conserva sus resultados tras extraer `run_plan()`) |
| `PYTHONPATH=. python3 tests/adaptive_trial.py --simulate` | Recorre 27 planes (3 escenarios x 3 variantes x 3 repeticiones); todos terminan y el peso correcto es completo |
| `./custodia test` | 501 pruebas, OK (1 omitida) |
| Lectura del diff de `run_plan()` | Movimiento fiel del bucle de `plan()`, sin cambio de comportamiento |
| Lectura de `variant_conf`, `schedule`, `execute`, `simulated_office` | Las variantes cambian solo política y nivel, con red desactivada, `parallel=1` y sin escalado. El calendario rota el orden en tríos consecutivos. Cada plan usa un directorio temporal nuevo. La política de producción no se sustituye |
| Oráculos | Pasan con `REFERENCE` en los tres planes. El de `Exigente` falla las tres tareas con `NAIVE`, que supera las pruebas públicas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_adaptive_trial.py` (`test_exigente_provokes_rejections_in_every_variant`) | SPEC-018-AC-001 | El nombre promete rechazos en cada variante, pero la prueba cuenta las fases FIX agregadas por proyecto y no por variante | Contar por variante o renombrar la prueba |

### Limitaciones

El modo real queda fuera del alcance de T001 y requiere autorización expresa. La simulación valida la estructura del ensayo, no la calidad de un motor real. Los agregados, la regla de decisión y la reanudación corresponden a T002.

- Veredicto: APPROVED
