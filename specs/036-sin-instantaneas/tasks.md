# Tareas · SPEC-036

## Orden y paralelismo

Una sola tarea.

## Implementación

### [ ] T001 — Desactivar las instantáneas de OpenCode

- Estado: IMPLEMENTED
- Requisitos: SPEC-036-FR-001, SPEC-036-FR-002, SPEC-036-FR-003, SPEC-036-FR-004, SPEC-036-NFR-001
- Criterios asociados: SPEC-036-AC-001, SPEC-036-AC-002, SPEC-036-AC-003, SPEC-036-AC-004
- Dependencias: ninguna
- Archivos: `core/sandbox.py`, `tests/test_transport.py`, `docs/architecture/state-and-persistence.md`, `docs/architecture/sandbox-and-security.md`, `docs/guides/troubleshooting.md`, `docs/development/testing.md`, `specs/roadmap.md`
- Implementación: diseño de `plan.md` y propuesta sobre la configuración del proyecto en el roadmap.
- Aceptación: la prueba con OpenCode real falla sin la opción y pasa con ella.
- Validación: `./custodia test`
- Evidencias: resultados en el mensaje del commit.
- Commit: pendiente
- QA: pendiente
