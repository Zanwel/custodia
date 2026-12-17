# Tareas · SPEC-011

## Orden y paralelismo

T001 → T002 → T003. Las tres comparten el registro de cambios, las cabeceras de las especificaciones o `tests/test_docs.py`, así que no avanzan en paralelo. T002 deja el repositorio con los datos de la versión retroactiva y T003 añade las comprobaciones que pasan sobre ellos.

## Implementación

### [x] T001 — Escribir la regla de versionado en el flujo y la documentación

- Estado: VERIFIED
- Requisitos: SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-006, SPEC-011-FR-007, SPEC-011-FR-013, SPEC-011-FR-014, SPEC-011-FR-015, SPEC-011-FR-019
- Criterios asociados: SPEC-011-AC-005, SPEC-011-AC-006, SPEC-011-AC-012, SPEC-011-AC-013, SPEC-011-AC-018
- Dependencias: ninguna
- Archivos: `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `AGENTS.md`, `specs/roadmap.md`, `specs/index.md`
- Implementación: añadir al flujo de trabajo la sección «Versionado», con la tabla de incrementos por tipo, el requisito de `MAJOR` para cambios incompatibles y la exclusión de cambios editoriales. Incluir la primera convergencia, la conservación de la asignación, los formatos de la cabecera y del registro con su regla de fechas, la fase 10 y los ejemplos de cancelación, integración y reapertura de AC-006, AC-012 y AC-018. Limitar la excepción de la política de QA a FR-019. Añadir el criterio 13 a la Definition of Done y su recuento. Añadir los campos a la plantilla de especificación. Reescribir el apartado «Versión» y el paso 3 de la guía de publicación y enlazar la regla desde `AGENTS.md`. Añadir a `validation.md` una nota fechada sobre el recuento de criterios junto al registro histórico. Retirar la decisión pendiente del roadmap y actualizar la nota de SPEC-004 del índice.
- Aceptación: los documentos del alcance satisfacen AC-005, AC-006, AC-012, AC-013 y AC-018 mediante el procedimiento escrito y la suite vigente.
- Validación: `python3 -m unittest discover -s tests -p test_docs.py`
- Evidencias: diff de los documentos y resultado de la suite documental. El criterio 13 de la Definition of Done encomienda a la auditoría final comprobar el diff de la primera convergencia.
- Commit: c09196ed8407, 29ed68fb1f3e
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Asignar la versión retroactiva y actualizar VERSION

- Estado: VERIFIED
- Requisitos: SPEC-011-FR-001, SPEC-011-FR-008, SPEC-011-FR-016, SPEC-011-NFR-001
- Criterios asociados: SPEC-011-AC-001, SPEC-011-AC-007, SPEC-011-AC-014, SPEC-011-AC-015
- Dependencias: T001
- Archivos: `core/common.py`, `tests/test_core.py`, `CHANGELOG.md`, `docs/reference/configuration.md`, `specs/004-razonamiento-qa/spec.md`, `specs/005-sdd-foundation/spec.md`, `specs/006-estabilidad-qa/spec.md`, `specs/007-productividad/spec.md`, `specs/008-revision-eficiente/spec.md`, `specs/009-capturas/spec.md`, `specs/010-ensayo-real-revision/spec.md`, `specs/011-versionado/spec.md`
- Implementación: organizar `CHANGELOG.md` por versión de `2.5.0` a `2.0.0` con el formato y las fechas de FR-008 y FR-016, y describir la migración en la introducción. Añadir los campos de cabecera de SPEC-004 a SPEC-011 según corresponda. Cambiar `VERSION` a `2.5.0` y actualizar `configuration.md`. Añadir a `tests/test_core.py` una prueba de ambas rutas con una misma instancia y los valores anterior y efectivo de `VERSION`. Confirmar los consumidores con `git grep`.
- Aceptación: el registro y las cabeceras se verifican por inspección según AC-007 y AC-014. La prueba comprueba el valor de versión y la igualdad de los demás campos según AC-001 y AC-015.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y diff textual de la tarea en `core/`.
- Evidencias: salida de la suite y de `git grep`, secciones y cabeceras inspeccionadas y diff textual de `core/`.
- Commit: bd8dd2eaec7c
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Comprobar la coherencia de la versión en la suite

- Estado: VERIFIED
- Requisitos: SPEC-011-FR-002, SPEC-011-FR-003, SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-008, SPEC-011-FR-009, SPEC-011-FR-010, SPEC-011-FR-011, SPEC-011-FR-012, SPEC-011-FR-017, SPEC-011-FR-018
- Criterios asociados: SPEC-011-AC-002, SPEC-011-AC-003, SPEC-011-AC-004, SPEC-011-AC-008, SPEC-011-AC-009, SPEC-011-AC-010, SPEC-011-AC-011, SPEC-011-AC-016, SPEC-011-AC-017
- Dependencias: T002
- Archivos: `tests/test_docs.py`
- Implementación: ampliar `HEADER_FIELDS` y `check_header` con `Incremento` y `Versión` y añadir las comprobaciones del plan, incluida la conservación de informes de auditoría históricos que contempla FR-010. Actualizar los árboles sintéticos y añadir los casos válidos e inválidos de AC-002 a AC-004, AC-008 a AC-011, AC-016 y AC-017.
- Aceptación: cada caso inválido falla con el mensaje que exige su criterio. Los casos válidos y el repositorio real pasan.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales.
- Evidencias: salida de la suite y relación de los casos añadidos.
- Commit: 286b7f86c0a1, cc761d84ed3a, 0756d24d204c
- QA: [revisión](reviews/T003-review.md)
