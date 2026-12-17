# Tareas · SPEC-009

## Orden y paralelismo

T001 → T002 → T003. Integración secuencial para comprobar cada paso sobre el anterior. Evitar escrituras paralelas en módulos y documentación compartidos.

## Implementación

### [x] T001 — Proporcionar el destino efímero e instruir a los agentes

- Estado: VERIFIED
- Requisitos: SPEC-009-FR-001, SPEC-009-FR-002
- Criterios asociados: SPEC-009-AC-001, SPEC-009-AC-002
- Dependencias: ninguna
- Archivos: `core/sandbox.py`, `core/office.py`, `core/spec.py`, `tests/test_transport.py`, `tests/test_core.py`, `docs/architecture/sandbox-and-security.md`, `docs/reference/agent-environment.md`
- Implementación: Preparar la variable en isolated y actualizar los encargos y la plantilla SDD. Describir la copia auxiliar solo en QA visual. Conservar reparación, imágenes requeridas y adjuntos.
- Aceptación: Cada uno puede leer la suya y ninguno ve la del otro ni deja la captura en el repositorio. Se reserva la variable para diagnósticos y se preservan recursos y referencias exigidos por el criterio. El modelo recibe la imagen sintética de la copia QA sin afectar al original ni a gate.
- Validación: `./custodia test`. Ejecutar tres escrituras en procesos Bubblewrap independientes. Con servidor simulado y visión, usar shell y read en la revisión y contrastar el contenido de imagen recibido con el PNG sintético. Verificar que read externo sigue denegado y gate y original quedan intactos. Probar también el aviso en caso de lectura fallida. Inspeccionar árbol, índice y objetos alcanzables tras cada checkpoint.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: a11d0651bebb
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Medir imágenes versionadas sin alterar el checkpoint

- Estado: VERIFIED
- Requisitos: SPEC-009-FR-003, SPEC-009-FR-004, SPEC-009-NFR-001
- Criterios asociados: SPEC-009-AC-003, SPEC-009-AC-004, SPEC-009-AC-006
- Dependencias: T001
- Archivos: `core/common.py`, `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`
- Implementación: Implementar lectura acotada, comparación de los dos commits y diagnóstico por evento. Conservar avisos previos.
- Aceptación: Se cuentan una alta, una actualización y 1024 bytes, excluyendo borrado y código. Hay un resumen por commit con imágenes, ninguno por el turno vacío y se mantienen los avisos físicos con sus umbrales y frecuencia propios. El commit y veredicto coinciden con el control, no se leen destinos de enlaces ni se exponen nombres y se indica medición incompleta al superar límites o fallar.
- Validación: `./custodia test`. Probar duplicados, salto de línea, mayúsculas, renombre, enlace, plazo, exceso, error, parada y cero cambios.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 89be320724f5
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Documentar y validar la adopción en repositorios existentes

- Estado: VERIFIED
- Requisitos: SPEC-009-FR-005, SPEC-009-NFR-001
- Criterios asociados: SPEC-009-AC-005, SPEC-009-AC-006
- Dependencias: T002
- Archivos: `docs/architecture/orchestration.md`, `docs/development/testing.md`, `docs/development/validation.md`, `tests/test_qa_copies.py`
- Implementación: Dar una guía sintética reproducible de diagnóstico y de salida temporal con alternativa local. Contrastar dos ramas de prueba con la misma referencia inicial.
- Aceptación: Se distingue cada caso en Git y se explica por qué cambiar solo las exclusiones no frena la actualización de la referencia ni reduce el historial. El commit y veredicto coinciden con el control, no se leen destinos de enlaces ni se exponen nombres y se indica medición incompleta al superar límites o fallar.
- Validación: `./custodia test`. Reproducir quickstart.md mediante la clase CaptureHistory y la guía en repositorios temporales y comparar la lista de blobs alcanzables antes y después sin reescritura.
- Evidencias: casos ejecutados, resultados y límites en el mensaje del commit y en el registro de validación cuando corresponda.
- Commit: 610bb4b5c074
- QA: [revisión](reviews/T003-review.md)
