# Tareas · SPEC-NNN

<!--
Una casilla [x] significa que la tarea está VERIFIED con una revisión APPROVED.
El implementador solo puede llevar la tarea hasta IMPLEMENTED.
Campos y estados: specs/workflow.md. Elimina este comentario y las tareas de ejemplo.
-->

## Orden y paralelismo

T001 no depende de ninguna tarea. T002 depende de T001. Indica qué tareas pueden avanzar en paralelo y qué archivos comparten.

## Implementación

### [ ] T001 — Verbo y resultado concreto

- Estado: PENDING
- Requisitos: SPEC-NNN-FR-001
- Criterios asociados: SPEC-NNN-AC-001
- Dependencias: ninguna
- Archivos: `core/modulo.py`, `tests/test_modulo.py`
- Implementación: cambio preciso, sin decisiones de diseño pendientes.
- Aceptación: condición observable.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el mensaje del commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Verbo y resultado concreto

- Estado: PENDING
- Requisitos: SPEC-NNN-NFR-001
- Criterios asociados: SPEC-NNN-AC-002
- Dependencias: T001
- Archivos: `ruta/archivo`
- Implementación: cambio preciso.
- Aceptación: condición observable.
- Validación: orden de medición.
- Evidencias: resultado de la medición.
- Commit: pendiente
- QA: pendiente
