# Tareas · SPEC-026

## Orden y paralelismo

Una sola tarea, sin dependencias.

## Implementación

### [x] T001 — Distinguir la ausencia de esperas de cualquier instante del reloj

- Estado: VERIFIED
- Requisitos: SPEC-026-FR-001, SPEC-026-NFR-001
- Criterios asociados: SPEC-026-AC-001, SPEC-026-AC-002
- Dependencias: ninguna
- Archivos: `core/sandbox.py`, `tests/test_core.py`
- Implementación: los dos puntos del diseño de `plan.md`.
- Aceptación: la prueba nueva falla con el valor anterior y pasa con el nuevo.
- Validación: `./custodia test`, la suite con el reloj monótono desplazado a 300 segundos y `git show --stat`.
- Evidencias: resultados en el mensaje del commit.
- Commit: e440086
- QA: [revisión](reviews/T001-review.md)
