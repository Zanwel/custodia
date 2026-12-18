# Tareas · SPEC-015

## Orden y paralelismo

Una tarea obligatoria sin dependencias internas.

## Implementación

### [x] T001 — Detectar encabezados no canónicos y asignaciones históricas perdidas

- Estado: VERIFIED
- Requisitos: SPEC-015-FR-001, SPEC-015-FR-002, SPEC-015-FR-003, SPEC-015-NFR-001
- Criterios asociados: SPEC-015-AC-001, SPEC-015-AC-002, SPEC-015-AC-003, SPEC-015-AC-004
- Dependencias: ninguna
- Archivos: `tests/test_docs.py`, `docs/development/testing.md` (sección «Validación de versiones»)
- Implementación: añadir la detección de encabezados visibles no canónicos y la tabla histórica del plan, con regresiones sintéticas y documentación de su alcance.
- Aceptación: las mutaciones de AC-001 a AC-003 fallan con diagnóstico concreto y el registro íntegro y los casos de AC-004 pasan sin modificar archivos.
- Validación: `python3 -m unittest discover -s tests -p test_docs.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: cef93d09dce6
- QA: [APPROVED](reviews/T001-review.md)
