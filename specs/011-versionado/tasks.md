# Tareas · SPEC-011

## Orden y paralelismo

T001 → T002 → T003. Las tres comparten el registro de cambios, las cabeceras de las especificaciones o `tests/test_docs.py`, así que no avanzan en paralelo. T002 deja el repositorio con los datos de la versión retroactiva y T003 añade las comprobaciones que pasan sobre ellos.

## Implementación

### [ ] T001 — Escribir la regla de versionado en el flujo y la documentación

- Estado: PENDING
- Requisitos: SPEC-011-FR-003, SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-008, SPEC-011-FR-009
- Criterios asociados: SPEC-011-AC-007, SPEC-011-AC-008
- Dependencias: ninguna
- Archivos: `specs/workflow.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `AGENTS.md`, `specs/roadmap.md`
- Implementación: añadir al flujo de trabajo una sección «Versionado» con la tabla de incrementos por tipo, la justificación de `MINOR` o `MAJOR` por encima del tipo, el momento de asignación en el commit de cierre, el recálculo al integrar ramas paralelas y la exclusión de los cambios editoriales, y los campos `Incremento` y `Versión` en el formato de la cabecera. Añadir el criterio 13 a la Definition of Done y corregir su recuento y el de `validation.md`. Añadir los campos a la plantilla de especificación. Reescribir el apartado «Versión» de la guía de publicación y añadir a `AGENTS.md` una línea que enlace la regla. Retirar la decisión pendiente del roadmap.
- Aceptación: cada documento enlaza o repite la regla, la Definition of Done lista 13 criterios y ninguno dice ya que la versión no se incrementa.
- Validación: `python3 -m unittest discover -s tests -p test_docs.py`
- Evidencias: diff de los documentos y resultado de la suite documental.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Asignar la versión retroactiva y actualizar VERSION

- Estado: PENDING
- Requisitos: SPEC-011-FR-001, SPEC-011-FR-006, SPEC-011-FR-010, SPEC-011-NFR-001
- Criterios asociados: SPEC-011-AC-001, SPEC-011-AC-005, SPEC-011-AC-009, SPEC-011-AC-010
- Dependencias: T001
- Archivos: `core/common.py`, `CHANGELOG.md`, `docs/reference/configuration.md`, `specs/004-razonamiento-qa/spec.md`, `specs/005-sdd-foundation/spec.md`, `specs/006-estabilidad-qa/spec.md`, `specs/007-productividad/spec.md`, `specs/008-revision-eficiente/spec.md`, `specs/009-capturas/spec.md`, `specs/010-ensayo-real-revision/spec.md`, `specs/011-versionado/spec.md`
- Implementación: reorganizar `CHANGELOG.md` en secciones por versión de `2.4.0` a `2.0.0` con la especificación enlazada y sus commits, según FR-010. Añadir `Incremento` a las cabeceras de SPEC-004 a SPEC-011 y `Versión` a las verificadas. Cambiar `VERSION` a `2.4.0` y su valor en `configuration.md`. Confirmar con `grep` que ningún consumidor interpreta la versión ni depende de `2.0.0`.
- Aceptación: `CHANGELOG.md` tiene las siete secciones en orden descendente, las cabeceras de SPEC-005 a SPEC-009 llevan sus versiones, `VERSION` es `2.4.0`, la API devuelve ese valor y el diff de `core/` se limita al valor de la constante.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y `git diff --stat core/`.
- Evidencias: salida de la suite, de `grep` y del diff de `core/`.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Comprobar la coherencia de la versión en la suite

- Estado: PENDING
- Requisitos: SPEC-011-FR-002, SPEC-011-FR-003, SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-007
- Criterios asociados: SPEC-011-AC-002, SPEC-011-AC-003, SPEC-011-AC-004, SPEC-011-AC-006
- Dependencias: T002
- Archivos: `tests/test_docs.py`
- Implementación: ampliar `HEADER_FIELDS` y las comprobaciones con `Incremento` y `Versión`, y añadir la comprobación de coherencia del plan: `VERSION` SemVer e igual a la primera sección del registro, incremento válido y no inferior al del tipo, justificación en Compatibilidad para los superiores, versión y sección para cada especificación `VERIFIED` no legada, saltos consecutivos coherentes con el incremento y valor citado en `configuration.md`. Añadir pruebas con árboles sintéticos para cada caso de AC-002, AC-003 y AC-006, válidos e inválidos.
- Aceptación: cada caso inválido falla con un mensaje que nombra el elemento, el valor esperado y el encontrado, los válidos pasan y el repositorio real pasa.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales.
- Evidencias: salida de la suite y relación de los casos añadidos.
- Commit: pendiente
- QA: pendiente
