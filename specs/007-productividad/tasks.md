# Tareas · SPEC-007

## Orden y paralelismo

T001 → T002 → T003. Integración secuencial para comprobar cada paso sobre el anterior. Evitar escrituras paralelas en módulos y documentación compartidos.

## Implementación

### [x] T001 — Medir intervalos y uso por turno

- Estado: VERIFIED
- Requisitos: SPEC-007-FR-001, SPEC-007-FR-002
- Criterios asociados: SPEC-007-AC-001, SPEC-007-AC-002
- Dependencias: ninguna
- Archivos: `core/telemetry.py`, `core/sandbox.py`, `core/office.py`, `tests/test_productivity.py`, `docs/integrations/inference-engines.md`
- Implementación: Instrumentar la reserva, la pasarela y ambas comprobaciones con el reloj del plan. Probar SSE repetido y límites de la atribución.
- Aceptación: En el registro efímero se observan esos cuatro tiempos, 10 s restantes y dos intentos. Se miden 12, 33 y 15 s respectivamente, sin sumarlos otra vez al turno.
- Validación: `./custodia test`. Simular metadatos y deltas vacíos previos al primer contenido útil, ausencia del primer fragmento, solape, excepción y dos intentos.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: ca2437780b1c
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Consolidar el coste al cerrar la tarea

- Estado: VERIFIED
- Requisitos: SPEC-007-FR-003, SPEC-007-FR-004, SPEC-007-FR-005, SPEC-007-FR-006, SPEC-007-NFR-001
- Criterios asociados: SPEC-007-AC-003, SPEC-007-AC-004, SPEC-007-AC-005, SPEC-007-AC-006, SPEC-007-AC-007
- Dependencias: T001
- Archivos: `core/office.py`, `tests/test_productivity.py`, `docs/architecture/state-and-persistence.md`, `docs/reference/api.md`
- Implementación: Persistir contadores y derivar ratios en snapshot. Probar reapertura, exclusiones y migración. Verificar ambas coberturas de AC-006 y los valores null y cero de dirty_pct.
- Aceptación: Aparecen 4 unidades/h, 45 min y 1500/300 tokens por aprobación. Se muestran 1/2 y una vuelta por aprobación en promedio. El descarte es 30 % y los FAIL no lo incrementan. Queda una sesión medida, sin texto ni identificadores nuevos, y las decisiones y estadísticas previas coinciden con las de control.
- Validación: `./custodia test`. Comparar estado con control y recargar tras duplicados, corrupción y 1000 cierres.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 810f9d62dc6b
- QA: [APPROVED](reviews/T002-review.md)

### [x] T003 — Presentar los resultados en Seguimiento

- Estado: VERIFIED
- Requisitos: SPEC-007-FR-001, SPEC-007-FR-002, SPEC-007-FR-003, SPEC-007-FR-004, SPEC-007-FR-005, SPEC-007-FR-006
- Criterios asociados: SPEC-007-AC-001, SPEC-007-AC-002, SPEC-007-AC-003, SPEC-007-AC-004, SPEC-007-AC-005, SPEC-007-AC-006
- Dependencias: T002
- Archivos: `web/app.js`, `web/style.css`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/frontend.md`, `docs/development/validation.md`
- Implementación: Añadir etiquetas y ayuda de unidades, cobertura, tamaños de muestra y estados vacíos. Ampliar el recorrido bilingüe.
- Aceptación: En Seguimiento se presentan los tiempos y cocientes de AC-001 a AC-005, y ambas variantes de AC-006 en ES y EN sin desbordamientos ni errores de consola.
- Validación: `./custodia test`. Ejecutar `node --check web/app.js` y quickstart.md.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 0a087b239b2d
- QA: [APPROVED](reviews/T003-review.md)
