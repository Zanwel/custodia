# Tareas · SPEC-005

[Especificación](spec.md) · [Plan](plan.md) · [Análisis](analysis.md)

Las validaciones de suite se ejecutan sobre el conjunto de cada lote antes de su revisión. Los criterios compartidos se comprueban en cada tarea por la parte entregada y en conjunto al converger. Una casilla `[x]` significa que la tarea tiene una revisión independiente `APPROVED`. El implementador puede llevar el estado hasta `IMPLEMENTED`. Mientras no exista `tests/test_docs.py` (T008), los enlaces se comprueban con la orden provisional de [quickstart.md](quickstart.md#3-enlaces-y-anclas).

## Orden y paralelismo

```mermaid
flowchart LR
    T001 --> T002 & T003 & T007
    T002 & T006 --> T007
    T007 --> T012
    T002 --> T004 & T005 & T006
    T003 --> T004 & T005
    T005 & T006 & T007 --> T008
    T007 --> T009 & T010
    T002 & T003 & T007 --> T011
    T009 & T010 & T011 --> T012
    T004 & T008 & T012 --> T013
    T013 --> T014
```

- T002 y T003 pueden avanzar en paralelo, al igual que T009, T010 y T011.
- Solo el coordinador edita los archivos compartidos, de uno en uno: `docs/README.md` (lo crea T007 y lo amplían T009 a T012), `specs/index.md`, `spec.md` y este archivo.
- `AGENTS.md` cambia en T001 (enlace a la constitución), T007 (enlaces de `docs/`) y T013 (reescritura). Los README cambian en T001, T007 y T012.

## Gobierno

### [x] T001 — Ratificar la constitución y retirar la de la raíz

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-001, SPEC-005-FR-002, SPEC-005-FR-003, SPEC-005-FR-004, SPEC-005-FR-049, SPEC-005-FR-050, SPEC-005-FR-051, SPEC-005-FR-052
- Criterios asociados: SPEC-005-AC-001, SPEC-005-AC-002, SPEC-005-AC-003, SPEC-005-AC-004, SPEC-005-AC-060, SPEC-005-AC-061, SPEC-005-AC-062, SPEC-005-AC-063
- Dependencias: ninguna
- Archivos: `specs/constitution.md`, `constitution.md`, `AGENTS.md`, `README.md`, `README.en.md`, `docs/sdd.md`, `specs/001-razonamiento-adaptativo/AGENTS.md`, `specs/002-recuperacion-qa/AGENTS.md`, `specs/003-integridad-y-continuidad/AGENTS.md`, `specs/004-razonamiento-qa/AGENTS.md`, `specs/005-sdd-foundation/analysis.md`
- Implementación: limitar el cambio de la propuesta aprobada a ratificar la versión 1.0.0 con la fecha del commit y retirar la remisión a la raíz, insertar en AGENTS.md una referencia provisional a SPEC-005 y a la recuperación del plan, eliminar `constitution.md` de la raíz y apuntar todos los enlaces a `specs/constitution.md`. En `docs/sdd.md` se aplica la reescritura R3.
- Aceptación: la constitución ratificada contiene los principios I a XI, el gobierno completo y la correspondencia regla a regla de `analysis.md`. No queda ningún enlace a la ruta anterior.
- Validación: `./custodia test` y la comprobación de enlaces de [quickstart.md](quickstart.md#3-enlaces-y-anclas).
- Evidencias: resultado de ambas órdenes en el registro del lote.
- Commit: 4ad04470ea01
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Escribir el flujo de trabajo

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-005, SPEC-005-FR-006, SPEC-005-FR-007, SPEC-005-FR-008, SPEC-005-FR-009, SPEC-005-NFR-011, SPEC-005-FR-033, SPEC-005-FR-034, SPEC-005-FR-035, SPEC-005-FR-036, SPEC-005-FR-037, SPEC-005-FR-038, SPEC-005-FR-039, SPEC-005-FR-040
- Criterios asociados: SPEC-005-AC-005, SPEC-005-AC-006, SPEC-005-AC-007, SPEC-005-AC-008, SPEC-005-AC-009, SPEC-005-AC-043, SPEC-005-AC-044, SPEC-005-AC-045, SPEC-005-AC-046, SPEC-005-AC-047, SPEC-005-AC-048, SPEC-005-AC-049, SPEC-005-AC-050, SPEC-005-AC-051
- Dependencias: T001
- Archivos: `specs/workflow.md`
- Implementación: crear `specs/workflow.md` con el ámbito, los cambios que requieren especificación, la numeración y la reserva de números, los artefactos, los identificadores y formatos (trasladados de la sección de formatos de [plan.md](plan.md#formatos-legibles-por-la-prueba)), las 12 fases, los estados con sus diagramas, la marca `LEGACY` de las carpetas anteriores a la adopción, el progreso, la gestión de cambios, las convenciones de commit e integración, el trabajo paralelo, la reanudación, los bloqueos y el relevo entre agentes.
- Aceptación: cada transición de las tablas aparece en su diagrama y viceversa. Las reglas no contradicen la constitución.
- Validación: `./custodia test`, comprobación de enlaces y lectura cruzada con la constitución.
- Evidencias: lista de transiciones comparada con los diagramas en la revisión.
- Commit: 9dbda67ee6e0, ed8ad526f4e9, 85c0c7129b7e, 69a4fbc2f633
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Escribir la política de QA

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-010, SPEC-005-FR-011, SPEC-005-FR-012
- Criterios asociados: SPEC-005-AC-010, SPEC-005-AC-011, SPEC-005-AC-012
- Dependencias: T001
- Archivos: `specs/qa-policy.md`
- Implementación: crear `specs/qa-policy.md` con los roles, la independencia, las entradas, las dimensiones, el modo de solo revisión, los tipos de revisión, el registro, los veredictos, las severidades, la vinculación al commit, la invalidación y el encargo neutral.
- Aceptación: el encargo neutral sirve para cualquier proveedor y nombra los documentos que el revisor debe leer, porque algunos subagentes arrancan sin las instrucciones del proyecto.
- Validación: `./custodia test`, comprobación de enlaces y lectura cruzada con la constitución y el flujo.
- Evidencias: comparación de los campos del registro con el [registro del anexo](criteria.md#registro-de-qa) en la revisión.
- Commit: 133a7744aaf4, debbb9891cb4
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Escribir la Definition of Ready y la Definition of Done

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-013, SPEC-005-FR-014
- Criterios asociados: SPEC-005-AC-013, SPEC-005-AC-014
- Dependencias: T002, T003
- Archivos: `specs/definition-of-ready.md`, `specs/definition-of-done.md`
- Implementación: una tabla por documento con cada criterio del [anexo](criteria.md) y la evidencia que lo acredita, enlazando la fase del flujo que la produce.
- Aceptación: 13 y 12 criterios con su evidencia. La Definition of Done excluye el push.
- Validación: `./custodia test`, comprobación de enlaces y recuento de criterios.
- Evidencias: recuento de criterios en la revisión.
- Commit: a750ba47c723, 92d5acbcc086
- QA: [revisión](reviews/T004-review.md)

### [x] T005 — Crear las plantillas

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-015
- Criterios asociados: SPEC-005-AC-015
- Dependencias: T002, T003
- Archivos: `specs/templates/spec-template.md`, `specs/templates/plan-template.md`, `specs/templates/tasks-template.md`, `specs/templates/research-template.md`, `specs/templates/data-model-template.md`, `specs/templates/quickstart-template.md`, `specs/templates/checklist-template.md`, `specs/templates/analysis-template.md`, `specs/templates/review-template.md`
- Implementación: crear las nueve plantillas con las secciones del [anexo](criteria.md#plantillas-y-artefactos) y los formatos de `specs/workflow.md`, con marcadores `SPEC-NNN` y `TNNN` y ejemplos sintéticos breves.
- Aceptación: cada plantilla cubre los apartados que le corresponden. Los formatos de línea coinciden con `specs/workflow.md`.
- Validación: `./custodia test`, comprobación de enlaces. Desde T008, `./custodia test` comprueba los formatos.
- Evidencias: correspondencia entre campos del anexo y secciones de cada plantilla en la revisión.
- Commit: 3c4706aa4421, 0d37680d56aa, 1de5dcf50448
- QA: [revisión](reviews/T005-review.md)

### [x] T006 — Crear el índice, el roadmap y la guía de specs/

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-016, SPEC-005-FR-017, SPEC-005-FR-018
- Criterios asociados: SPEC-005-AC-016, SPEC-005-AC-017, SPEC-005-AC-018
- Dependencias: T002
- Archivos: `specs/README.md`, `specs/index.md`, `specs/roadmap.md`
- Implementación: registrar 001 a 005 en el índice, recoger en el roadmap licencia, versiones, canales de seguridad y conducta, SPEC-004, medición de SPEC-001, perfiles, exclusión de CLAUDE.local.md y automatización de la invalidación, con sus fuentes, y explicar la estructura en `specs/README.md`.
- Aceptación: el índice coincide con las carpetas y con el estado de `spec.md`. Cada entrada del roadmap cita su fuente.
- Validación: `./custodia test`, comprobación de enlaces y comparación del índice con `ls specs`.
- Evidencias: comparación en la revisión.
- Commit: ac628dc30464, a6f95c944966
- QA: [revisión](reviews/T006-review.md)

## Documentación

### [x] T007 — Trasladar docs/ y reescribir los enlaces

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-021, SPEC-005-FR-022, SPEC-005-FR-025, SPEC-005-FR-026, SPEC-005-FR-031, SPEC-005-NFR-001, SPEC-005-NFR-012, SPEC-005-NFR-002, SPEC-005-NFR-010
- Criterios asociados: SPEC-005-AC-021, SPEC-005-AC-022, SPEC-005-AC-025, SPEC-005-AC-026, SPEC-005-AC-031, SPEC-005-AC-033, SPEC-005-AC-064, SPEC-005-AC-034, SPEC-005-AC-042
- Dependencias: T001, T002, T006
- Archivos: `docs/operacion.md`, `docs/entorno.md`, `docs/sdd.md`, `docs/validacion.md` y sus destinos según la [tabla de traslados](plan.md#tabla-de-traslados), `docs/README.md`, `README.md`, `README.en.md`, `AGENTS.md`, el Markdown de `specs/001` a `specs/004`, los scripts y borradores de `borradores/`, `specs/README.md`, `specs/index.md`, `specs/workflow.md`, `specs/definition-of-done.md`, `tasks.md` y `tests/test_core.py`
- Implementación: ejecutar el script de traslado y de enlaces, aplicar R1, R2, R4 y R5, crear `docs/README.md` con los documentos trasladados y cambiar la ruta de `tests/test_core.py:714`.
- Aceptación: la conservación da cero pérdidas tras excluir R1 a R3, no hay enlaces rotos y los recursos no cambian.
- Validación: `./custodia test` y las comprobaciones de enlaces, conservación, contrato y no regresión de [quickstart.md](quickstart.md).
- Evidencias: salida de cada comprobación en el registro del lote.
- Commit: 48aae396f616
- QA: [revisión](reviews/T007-review.md)

### [x] T008 — Añadir la prueba documental

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-032, SPEC-005-FR-004, SPEC-005-FR-015, SPEC-005-FR-016, SPEC-005-FR-025, SPEC-005-FR-031, SPEC-005-NFR-003, SPEC-005-NFR-005, SPEC-005-NFR-008, SPEC-005-NFR-010, SPEC-005-FR-046, SPEC-005-FR-047, SPEC-005-FR-048
- Criterios asociados: SPEC-005-AC-032, SPEC-005-AC-004, SPEC-005-AC-015, SPEC-005-AC-016, SPEC-005-AC-025, SPEC-005-AC-031, SPEC-005-AC-035, SPEC-005-AC-037, SPEC-005-AC-040, SPEC-005-AC-042, SPEC-005-AC-057, SPEC-005-AC-058, SPEC-005-AC-059
- Dependencias: T005, T006, T007
- Archivos: `tests/test_docs.py`
- Implementación: escribir las comprobaciones de la [estrategia de pruebas](plan.md#estrategia-de-pruebas) como funciones que devuelven incidencias, probarlas sobre el repositorio y, en negativo, sobre árboles temporales; cada defecto se comprueba por separado con sus aserciones. Las comprobaciones que necesitan el historial se omiten sin repositorio Git o en un clon superficial.
- Aceptación: todas pasan sobre el repositorio, cada caso negativo detecta su defecto y el tiempo añadido es inferior a 5 s.
- Validación: `./custodia test`, `python3 -m unittest -v tests.test_docs` y `uvx ruff check tests/test_docs.py tests/test_core.py` si Ruff está disponible.
- Evidencias: recuento de pruebas, tiempo y resultado de Ruff en el registro del lote.
- Commit: d44f5fc1e580
- QA: [revisión](reviews/T008-review.md)

### [x] T009 — Escribir la referencia de CLI, API, configuración y glosario

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-023
- Criterios asociados: SPEC-005-AC-023
- Dependencias: T007
- Archivos: `docs/reference/cli.md`, `docs/reference/api.md`, `docs/reference/configuration.md`, `docs/reference/glossary.md`, `docs/README.md`
- Implementación: derivar cada documento de `custodia`, `core/httpd.py`, `core/office.py` y `core/common.py`, con la ruta del código fuente de cada dato y enlaces a los documentos que ya describen el comportamiento.
- Aceptación: cada orden, opción, ruta, acción, campo y variable coincide con el código y ninguno es inventado.
- Validación: `./custodia test`, `./custodia --help` y contraste con el código.
- Evidencias: lista de elementos contrastados en la revisión.
- Commit: 66a348cf9155
- QA: [revisión](reviews/T009-review.md)

### [x] T010 — Completar la arquitectura y las integraciones

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-024, SPEC-005-NFR-011, SPEC-005-FR-041, SPEC-005-FR-042, SPEC-005-FR-043
- Criterios asociados: SPEC-005-AC-024, SPEC-005-AC-043, SPEC-005-AC-052, SPEC-005-AC-053, SPEC-005-AC-054
- Dependencias: T007
- Archivos: `docs/architecture/overview.md`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/frontend.md`, `docs/architecture/sandbox-and-security.md`, `docs/integrations/coding-agents.md`, `docs/integrations/inference-engines.md`, `docs/README.md`
- Implementación: añadir los diagramas de contexto y componentes y las filas de `core/common.py` y `core/artifacts.py` al final de la tabla de `overview.md`, un diagrama de secuencia a `orchestration.md`, un diagrama de recuperación a `recovery.md`, y escribir el panel, los límites de confianza y las integraciones a partir de `web/`, `core/httpd.py`, `core/agents.py`, `core/providers.py`, `core/telemetry.py` y `core/sandbox.py`.
- Aceptación: los diagramas corresponden al código. `docs/integrations/` describe la supervisión de agentes y enlaza `agent-environment.md` en lugar de repetirlo.
- Validación: `./custodia test` y contraste con el código.
- Evidencias: correspondencia entre diagramas y módulos en la revisión.
- Commit: e3bd3a4e16d0
- QA: [revisión](reviews/T010-review.md)

### [x] T011 — Escribir la documentación de desarrollo

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-026, SPEC-005-FR-027, SPEC-005-FR-028, SPEC-005-FR-029, SPEC-005-NFR-006
- Criterios asociados: SPEC-005-AC-026, SPEC-005-AC-027, SPEC-005-AC-028, SPEC-005-AC-029, SPEC-005-AC-038
- Dependencias: T002, T003, T007
- Archivos: `docs/development/setup.md`, `docs/development/coding-standards.md`, `docs/development/release-process.md`, `docs/development/claude-code.md`, `docs/development/codex.md`, `docs/development/opencode.md`, `docs/README.md`
- Implementación: describir el entorno de desarrollo con datos temporales, las convenciones observadas en el código, la publicación y el uso de cada proveedor según el [anexo](criteria.md#guías-de-proveedores), con las opciones comprobadas en la documentación oficial.
- Aceptación: las guías de proveedor enlazan las reglas comunes sin redefinirlas, presentan los modelos como orientativos e indican la versión consultada.
- Validación: `./custodia test` y contraste con la documentación oficial.
- Evidencias: fuentes y versiones citadas en cada guía.
- Commit: af2a50a3793d
- QA: [revisión](reviews/T011-review.md)

### [x] T012 — Completar el índice de docs/, los ADR, los archivos de comunidad y los README

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-025, SPEC-005-FR-030, SPEC-005-FR-031, SPEC-005-NFR-009, SPEC-005-FR-044, SPEC-005-FR-045
- Criterios asociados: SPEC-005-AC-025, SPEC-005-AC-030, SPEC-005-AC-031, SPEC-005-AC-041, SPEC-005-AC-055, SPEC-005-AC-056
- Dependencias: T007, T009, T010, T011
- Archivos: `docs/README.md`, `docs/adr/README.md`, `docs/adr/0000-template.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `README.md`, `README.en.md`
- Implementación: crear el procedimiento y la plantilla de ADR y los archivos de comunidad, obtener el historial para `CHANGELOG.md` con `git log` y reescribir las secciones de documentación y contribución de ambos README.
- Aceptación: el índice de `docs/` está completo, `CHANGELOG.md` solo recoge commits reales y `SECURITY.md` refleja el estado real del canal privado.
- Validación: `./custodia test` y `git log --format='%h %ad %s' --date=short`.
- Evidencias: comparación de `CHANGELOG.md` con el historial en la revisión.
- Commit: f72a99c6a2f3
- QA: [revisión](reviews/T012-review.md)

### [x] T013 — Reescribir AGENTS.md y crear CLAUDE.md

- Estado: VERIFIED
- Requisitos: SPEC-005-FR-019, SPEC-005-FR-020, SPEC-005-NFR-006
- Criterios asociados: SPEC-005-AC-019, SPEC-005-AC-020, SPEC-005-AC-038
- Dependencias: T004, T008, T012
- Archivos: `AGENTS.md`, `CLAUDE.md`
- Implementación: reescribir `AGENTS.md` con los 15 contenidos y el orden de lectura del [anexo](criteria.md#entrada-común), sin texto con la forma `@ruta`, y crear `CLAUDE.md` con la importación de `AGENTS.md`.
- Aceptación: `AGENTS.md` no supera 150 líneas y enlaza los documentos responsables. `CLAUDE.md` no contiene reglas.
- Validación: `./custodia test` y `wc -l AGENTS.md`.
- Evidencias: correspondencia entre los 15 contenidos y las secciones de `AGENTS.md` en la revisión.
- Commit: d92649db4f49
- QA: [revisión](reviews/T013-review.md)

## Verificación final

### [x] T014 — Validar la adopción y registrar el resultado

- Estado: VERIFIED
- Requisitos: SPEC-005-NFR-001, SPEC-005-NFR-012, SPEC-005-NFR-003, SPEC-005-NFR-004, SPEC-005-NFR-007, SPEC-005-NFR-008
- Criterios asociados: SPEC-005-AC-033, SPEC-005-AC-064, SPEC-005-AC-035, SPEC-005-AC-036, SPEC-005-AC-039, SPEC-005-AC-040
- Dependencias: T013
- Archivos: `docs/development/validation.md`
- Implementación: ejecutar todas las comprobaciones de [quickstart.md](quickstart.md), pedir a un agente nuevo que responda las 13 preguntas de reanudación usando solo el repositorio y registrar los resultados y sus límites en `docs/development/validation.md`.
- Aceptación: las comprobaciones pasan y el registro recoge resultados reales, las respuestas del agente nuevo y las limitaciones.
- Validación: las órdenes de [quickstart.md](quickstart.md).
- Evidencias: el propio registro y la salida de las órdenes en el registro del lote.
- Commit: 48ba30627cf4
- QA: [revisión](reviews/T014-review.md)
