# Tareas · SPEC-020

## Orden y paralelismo

T002 depende de T001 porque documenta la orden implementada. No hay trabajo en paralelo.

### [x] T001 — Listar las aprobaciones con cambios posteriores

- Estado: VERIFIED
- Requisitos: SPEC-020-FR-001, SPEC-020-FR-002, SPEC-020-FR-003, SPEC-020-FR-004, SPEC-020-FR-006, SPEC-020-NFR-001
- Criterios asociados: SPEC-020-AC-001, SPEC-020-AC-002, SPEC-020-AC-003, SPEC-020-AC-004, SPEC-020-AC-006, SPEC-020-AC-007
- Dependencias: ninguna
- Archivos: `tests/vigencia.py`, `tests/test_vigencia.py`
- Implementación: orden de solo lectura según el diseño del plan, con alcance por tipo de revisión, clasificación de cambios no invalidantes y códigos de salida 0, 1 y 2.
- Aceptación: los repositorios temporales de cada caso, incluidos los errores, las carpetas, los borrados, los renombrados, las fusiones, el versionado por tipo de revisión y las rondas sin aprobación, dan la clasificación y los códigos 0, 1 y 2 esperados, sin cambios en el árbol ni en el índice. Sobre el repositorio real, la orden termina en menos de cinco segundos sin modificarlo.
- Validación: `python3 -m unittest discover -s tests -p test_vigencia.py`, `python3 tests/vigencia.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: 762e36de6c97, 2446097c362b
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Integrar la comprobación en el flujo

- Estado: VERIFIED
- Requisitos: SPEC-020-FR-005
- Criterios asociados: SPEC-020-AC-005
- Dependencias: T001
- Archivos: `specs/workflow.md`, `specs/qa-policy.md`, `docs/development/testing.md`, `specs/roadmap.md`
- Implementación: la trazabilidad y la convergencia indican ejecutar la orden antes de pedir QA y la auditoría final y registrar la decisión sobre cada candidato en el commit que la solicita. La política de QA conserva sus reglas de invalidación y sustituye el procedimiento manual con `git diff` por un enlace a la orden, con la revisión a mano solo para lo que la orden no decide. La guía de pruebas explica uso, códigos y límites. El roadmap retira la propuesta.
- Aceptación: el flujo, la política y la guía citan la orden real y sus códigos sin copiar su procedimiento, y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: f2ad5a9efb64
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Leer rutas con tildes y espacios

- Estado: VERIFIED
- Requisitos: SPEC-020-FR-002, SPEC-020-FR-006
- Criterios asociados: SPEC-020-AC-001, SPEC-020-AC-006
- Dependencias: T001
- Archivos: `tests/vigencia.py`, `tests/test_vigencia.py`
- Implementación: hallazgos R1-01 y R1-02 de la auditoría final. La lista de cambios se lee con `-z` para que Git no cite ni escape las rutas no ASCII, y la lectura de contenidos reconoce las cabeceras `missing` y `ambiguous` de `git cat-file --batch` sin interrumpir la orden.
- Aceptación: un cambio en una ruta con tildes del alcance es candidato, y una ruta con espacios añadida o borrada se clasifica sin error y con el código que corresponde. Las demás revisiones se siguen comprobando.
- Validación: `python3 -m unittest discover -s tests -p test_vigencia.py`, `python3 tests/vigencia.py`, `./custodia test`
- Evidencias: salida de las órdenes en el commit.
- Commit: f412568a1c8f
- QA: [revisión](reviews/T003-review.md)
