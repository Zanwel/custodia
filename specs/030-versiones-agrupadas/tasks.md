# Tareas · SPEC-030

## Orden y paralelismo

T001 y T002 son independientes y no comparten archivos.

## Implementación

### [x] T001 — Agrupar en una versión las especificaciones sin publicar

- Estado: VERIFIED
- Requisitos: SPEC-030-FR-001, SPEC-030-FR-002, SPEC-030-FR-003, SPEC-030-FR-004, SPEC-030-FR-005, SPEC-030-FR-006, SPEC-030-FR-007, SPEC-030-FR-010, SPEC-030-FR-011, SPEC-030-NFR-001
- Criterios asociados: SPEC-030-AC-001, SPEC-030-AC-002, SPEC-030-AC-003, SPEC-030-AC-004, SPEC-030-AC-005, SPEC-030-AC-006, SPEC-030-AC-009, SPEC-030-AC-010, SPEC-030-AC-011
- Dependencias: ninguna
- Archivos: `specs/workflow.md`, `specs/qa-policy.md`, `AGENTS.md`, `docs/development/release-process.md`, `tests/test_docs.py`
- Implementación: puntos 1 a 7 del diseño de `plan.md`.
- Aceptación: la regla está en el flujo y resumida en los demás documentos, y la suite acepta y rechaza las secciones de AC-003 y AC-004.
- Validación: `./custodia test` y `git show --stat`.
- Evidencias: resultado de la suite en el mensaje del commit.
- Commit: e5f3394
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Retirar las instrucciones históricas que se cargan como vigentes

- Estado: VERIFIED
- Requisitos: SPEC-030-FR-008, SPEC-030-FR-009, SPEC-030-NFR-001
- Criterios asociados: SPEC-030-AC-007, SPEC-030-AC-008, SPEC-030-AC-009
- Dependencias: ninguna
- Archivos: `borradores/AGENTS.md`, `borradores/AGENTS.borrador.md`, `specs/001-razonamiento-adaptativo/AGENTS.md`
- Implementación: puntos 8 y 9 del diseño de `plan.md`.
- Aceptación: `borradores/` no tiene `AGENTS.md` y el de SPEC-001 describe un registro.
- Validación: `./custodia test`, `git diff -M --summary` contra el padre del commit y `git ls-files borradores`.
- Evidencias: resultado de las órdenes en el mensaje del commit.
- Commit: 2c37c10
- QA: [revisión](reviews/T002-review.md)
