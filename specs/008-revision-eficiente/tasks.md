# Tareas · SPEC-008

## Orden y paralelismo

T001 → T002 → T003 → T004. Integración secuencial para comprobar cada paso sobre el anterior. Evitar escrituras paralelas en módulos y documentación compartidos.

## Implementación

### [x] T001 — Precisar el encargo de QA

- Estado: VERIFIED
- Requisitos: SPEC-008-FR-001, SPEC-008-FR-002, SPEC-008-NFR-001
- Criterios asociados: SPEC-008-AC-001, SPEC-008-AC-002, SPEC-008-AC-008
- Dependencias: ninguna
- Archivos: `core/office.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`
- Implementación: Incluir la pauta en la revisión ordinaria inicial y continuada. Conservar recibos y transición por resultado.
- Aceptación: Ambos exigen para FAIL el criterio incumplido, regresión demostrada o defecto de seguridad verificable, con pasos, resultado esperado y observado. La preferencia sola se informa como opcional sin pedir FIX y el defecto del caso mixto exige FAIL. Se conservan respectivamente FIX, descarte, interrupción y parada por integridad sin aprobaciones.
- Validación: `./custodia test`. Comparar encargos de auditoría y reparación con los vigentes y simular defectos aislados y mixtos.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 00909fb88310
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Reducir duplicados de contexto

- Estado: VERIFIED
- Requisitos: SPEC-008-FR-003, SPEC-008-FR-004, SPEC-008-NFR-001
- Criterios asociados: SPEC-008-AC-003, SPEC-008-AC-004, SPEC-008-AC-008
- Dependencias: T001
- Archivos: `core/office.py`, `core/spec.py`, `tests/test_session_integrity.py`, `docs/architecture/orchestration.md`
- Implementación: Deduplicar en QA antes del corte, aislar notas y orientar tras FIX sin relajar la recuperación.
- Aceptación: Aparece una sola copia del bloque, entra el distinto y permanecen criterio completo, comando, HEAD, reglas visuales y recibo. Se exige evidencia actual sin heredar notas de desarrollo, se conserva la guía del límite y se mantiene la comprobación independiente. Se conservan respectivamente FIX, descarte, interrupción y parada por integridad sin aprobaciones.
- Validación: `./custodia test`. Cubrir bloques iguales y casi iguales, límites, QA_LIMIT, SILENT y sesiones nuevas.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: b36fa3488c9f
- QA: [APPROVED](reviews/T002-review.md)

### [x] T003 — Reducir el máximo de copias simultáneas

- Estado: VERIFIED
- Requisitos: SPEC-008-FR-005, SPEC-008-NFR-001
- Criterios asociados: SPEC-008-AC-005, SPEC-008-AC-008
- Dependencias: T002
- Archivos: `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`
- Implementación: Acortar la vida de review y gate manteniendo light-git y adjuntos fuera de los árboles liberados.
- Aceptación: Ya no existe el árbol anterior, los adjuntos del primer error siguen disponibles si se guardaron y se verifican dos copias limpias. Se conservan respectivamente FIX, descarte, interrupción y parada por integridad sin aprobaciones.
- Validación: `./custodia test`. Contar árboles en modo ligero y completo y probar fallo de limpieza, enlace externo, gate repetido e interrupción.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 5f40abbe2c47
- QA: [APPROVED](reviews/T003-review.md)

### [ ] T004 — Comparar esfuerzo y calidad fuera del servicio

- Estado: IN_QA
- Requisitos: SPEC-008-FR-006, SPEC-008-FR-007, SPEC-008-NFR-001
- Criterios asociados: SPEC-008-AC-006, SPEC-008-AC-007, SPEC-008-AC-009, SPEC-008-AC-008
- Dependencias: T003
- Archivos: `tests/test_review_cost.py`, `tests/live_review.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Implementación: Crear banco simulado y entrada local que solo valida las condiciones del ensayo, según research.md y quickstart.md. Implementar elección por riesgo, controles y puntuación ciega según contracts/ensayo.md.
- Aceptación: Solicita respectivamente Bajo, Alto, Alto y Alto, con Bajo si falta Alto y auto si falta Bajo o se rechazó el parámetro. Se rechaza la recomendación de la candidata y se publican por separado calidad, tiempo, cobertura y coste por peso correcto. `--local` con entorno válido o inválido termina con código 1 sin recomendación y declara que el recorrido real no está implementado. Se conservan respectivamente FIX, descarte, interrupción y parada por integridad sin aprobaciones.
- Validación: `./custodia test`. Comprobar el par de FAIL de AC-007, falta de clasificación, orden permutado, perfil temporal ausente o incompatible y peso 4 tras reinicio. Comprobar AC-009 con el entorno válido y con el hogar real, el perfil enlazado o incompatible y el motor ocupado. Ejecutar la simulación de quickstart.md. El ensayo real queda para SPEC-010.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: a498d9c76a65
- QA: tercera ronda solicitada tras [CHANGES_REQUESTED](reviews/T004-review.md)
