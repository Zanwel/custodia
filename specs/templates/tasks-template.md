# Tareas · SPEC-NNN

<!--
Una casilla [x] significa que la tarea está VERIFIED con una revisión APPROVED.
El implementador solo puede llevar la tarea hasta IMPLEMENTED.
Campos y estados: specs/workflow.md. Elimina este comentario y las tareas de ejemplo.
Campos opcionales, al final de la tarea y en este orden:
- `- Obligatoria: no` marca el trabajo opcional, que no cuenta en el progreso. T002 lo muestra.
- `- Bloqueo: motivo y quién puede resolverlo` solo existe mientras el estado es BLOCKED.
  Lo registra el coordinador y lo retira al resolverse.
Cada tarea cita al menos un requisito y un criterio. Vincula o elimina antes del análisis la que no lo haga.
Cada requisito MUST no retirado necesita al menos una tarea obligatoria. Solo puede ser opcional una tarea
que no sea la única que cubra un requisito MUST.
-->

## Orden y paralelismo

T001 no depende de ninguna tarea. T002 depende de T001 y es opcional porque solo cubre un requisito SHOULD. Indica qué tareas pueden avanzar en paralelo, qué archivos o recursos comparten y cuáles están bloqueadas.

## Implementación

### [ ] T001 — Verbo y resultado concreto

- Estado: PENDING
- Requisitos: SPEC-NNN-FR-001, SPEC-NNN-NFR-001
- Criterios asociados: SPEC-NNN-AC-001, SPEC-NNN-AC-002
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
- Requisitos: SPEC-NNN-FR-002
- Criterios asociados: SPEC-NNN-AC-003
- Dependencias: T001
- Archivos: `ruta/archivo`
- Implementación: cambio preciso.
- Aceptación: condición observable.
- Validación: orden que comprueba la mejora.
- Evidencias: resultado de esa orden.
- Commit: pendiente
- QA: pendiente
- Obligatoria: no
