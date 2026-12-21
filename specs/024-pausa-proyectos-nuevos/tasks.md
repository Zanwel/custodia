# Tareas · SPEC-024

## Orden y paralelismo

Una sola tarea, sin dependencias.

## Implementación

### [x] T001 — Mover la regla de pausa a las garantías del supervisor

- Estado: VERIFIED
- Requisitos: SPEC-024-FR-001, SPEC-024-FR-002, SPEC-024-NFR-001
- Criterios asociados: SPEC-024-AC-001, SPEC-024-AC-002, SPEC-024-AC-003
- Dependencias: ninguna
- Archivos: `AGENTS.md`
- Implementación: los dos puntos del diseño de `plan.md`.
- Aceptación: la regla figura solo en «Garantías del supervisor», con el significado de X.3 y su enlace.
- Validación: `./custodia test`, `grep -n "pausa" AGENTS.md` y `git show --stat`.
- Evidencias: salida de la suite y de la búsqueda en el mensaje del commit.
- Commit: 8a8af6941d68
- QA: [revisión](reviews/T001-review.md)
