# Tareas · SPEC-034

## Orden y paralelismo

T002 empieza cuando T001 está verificada, porque las dos modifican `core/office.py` y el ensayo final las cubre juntas. No hay tareas paralelas.

## Implementación

### [x] T001 — Aclarar que la suite pendiente no impide el OK

- Estado: VERIFIED
- Requisitos: SPEC-034-FR-001, SPEC-034-FR-002, SPEC-034-FR-006, SPEC-034-NFR-001
- Criterios asociados: SPEC-034-AC-001, SPEC-034-AC-006
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/development/validation.md`
- Implementación: puntos 1 y 2 del diseño de `plan.md`.
- Aceptación: las pruebas fallan con el recibo anterior y el ensayo, sin el aviso de T002, da al menos 9 `OK` de 10.
- Validación: `./custodia test` y el [ensayo sintético](quickstart.md)
- Evidencias: resultados en el mensaje del commit y en el registro de validación.
- Commit: b8f7043
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Contar los relevos que solo tocan documentos de seguimiento

- Estado: VERIFIED
- Requisitos: SPEC-034-FR-001, SPEC-034-FR-003, SPEC-034-FR-004, SPEC-034-FR-005, SPEC-034-FR-006, SPEC-034-NFR-001
- Criterios asociados: SPEC-034-AC-002, SPEC-034-AC-003, SPEC-034-AC-004, SPEC-034-AC-005, SPEC-034-AC-006
- Dependencias: T001
- Archivos: `core/office.py`, `tests/test_review_first.py`, `docs/architecture/recovery.md`, `docs/reference/configuration.md`, `docs/development/validation.md`, `docs/architecture/orchestration.md`
- Implementación: puntos 3 a 6 del diseño de `plan.md`.
- Aceptación: tres relevos como los del proyecto real abren una ronda de recuperación y el ensayo cumple AC-005.
- Validación: `./custodia test` y el [ensayo sintético](quickstart.md)
- Evidencias: resultados en el mensaje del commit.
- Commit: c2c18d5
- QA: [revisión](reviews/T002-review.md)
