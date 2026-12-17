# Tareas · SPEC-011

## Orden y paralelismo

T001 → T002 → T003. Las tres comparten el registro de cambios, las cabeceras de las especificaciones o `tests/test_docs.py`, así que no avanzan en paralelo. T002 deja el repositorio con los datos de la versión retroactiva y T003 añade las comprobaciones que pasan sobre ellos.

## Implementación

### [ ] T001 — Escribir la regla de versionado en el flujo y la documentación

- Estado: PENDING
- Requisitos: SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-006, SPEC-011-FR-007, SPEC-011-FR-013, SPEC-011-FR-014, SPEC-011-FR-015, SPEC-011-FR-019
- Criterios asociados: SPEC-011-AC-005, SPEC-011-AC-006, SPEC-011-AC-012, SPEC-011-AC-013
- Dependencias: ninguna
- Archivos: `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `AGENTS.md`, `specs/roadmap.md`, `specs/index.md`
- Implementación: añadir al flujo de trabajo una sección «Versionado» con la tabla de incrementos por tipo, las líneas de justificación, la asignación en el commit de convergencia, la conservación de la versión en los estados posteriores y su retirada por cancelación, el recálculo al integrar ramas paralelas con su ejemplo y la exclusión de los cambios editoriales, y los campos `Incremento` y `Versión` en el formato de la cabecera y en la fase 10. Declarar en la política de QA como administrativos y no invalidantes los cambios de FR-019. Añadir el criterio 13 a la Definition of Done y su recuento. Añadir los campos a la plantilla de especificación. Reescribir el apartado «Versión» y el paso 3 de la guía de publicación y añadir a `AGENTS.md` una línea que enlace la regla. Añadir a `validation.md` una nota fechada sobre el recuento de criterios, sin reescribir el registro. Retirar la decisión pendiente del roadmap y actualizar la nota de SPEC-004 del índice.
- Aceptación: cada documento enlaza o repite la regla, la Definition of Done lista 13 criterios, el flujo asigna la versión en el commit de convergencia con su ejemplo de recálculo y ninguno de esos documentos dice que la versión no se incrementa. `CHANGELOG.md` conserva esa frase hasta T002.
- Validación: `python3 -m unittest discover -s tests -p test_docs.py`
- Evidencias: diff de los documentos y resultado de la suite documental. AC-005 se observa en el commit de convergencia de esta especificación y lo comprueba la auditoría final.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Asignar la versión retroactiva y actualizar VERSION

- Estado: PENDING
- Requisitos: SPEC-011-FR-001, SPEC-011-FR-008, SPEC-011-FR-016, SPEC-011-NFR-001
- Criterios asociados: SPEC-011-AC-001, SPEC-011-AC-007, SPEC-011-AC-014, SPEC-011-AC-015
- Dependencias: T001
- Archivos: `core/common.py`, `tests/test_core.py`, `CHANGELOG.md`, `docs/reference/configuration.md`, `specs/004-razonamiento-qa/spec.md`, `specs/005-sdd-foundation/spec.md`, `specs/006-estabilidad-qa/spec.md`, `specs/007-productividad/spec.md`, `specs/008-revision-eficiente/spec.md`, `specs/009-capturas/spec.md`, `specs/010-ensayo-real-revision/spec.md`, `specs/011-versionado/spec.md`
- Implementación: reorganizar `CHANGELOG.md` en secciones por versión de `2.5.0` a `2.0.0`, con su línea de incremento, las especificaciones enlazadas y sus commits, y corregir su línea 5. Añadir `Incremento` a las cabeceras de SPEC-004 a SPEC-011 y `Versión` a SPEC-005 a SPEC-009 y a las que siguen pendientes. Cambiar `VERSION` a `2.5.0` y su valor en `configuration.md`. Añadir a `tests/test_core.py` la prueba de `/api/state` y `/api/ping`. Confirmar con `grep` que ningún consumidor interpreta la versión ni depende de `2.0.0`.
- Aceptación: `CHANGELOG.md` tiene las siete secciones retroactivas y la base en orden descendente, las cabeceras de SPEC-005 a SPEC-009 llevan sus versiones, `VERSION` es `2.5.0`, la API devuelve ese valor y `git diff --stat core/` muestra solo el valor de la constante.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales, y `git diff --stat core/`.
- Evidencias: salida de la suite, de `grep` y del diff de `core/`.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Comprobar la coherencia de la versión en la suite

- Estado: PENDING
- Requisitos: SPEC-011-FR-002, SPEC-011-FR-003, SPEC-011-FR-004, SPEC-011-FR-005, SPEC-011-FR-009, SPEC-011-FR-010, SPEC-011-FR-011, SPEC-011-FR-012, SPEC-011-FR-017, SPEC-011-FR-018
- Criterios asociados: SPEC-011-AC-002, SPEC-011-AC-003, SPEC-011-AC-004, SPEC-011-AC-007, SPEC-011-AC-008, SPEC-011-AC-009, SPEC-011-AC-010, SPEC-011-AC-011, SPEC-011-AC-016
- Dependencias: T002
- Archivos: `tests/test_docs.py`
- Implementación: ampliar `HEADER_FIELDS` y `check_header` con `Incremento` y `Versión`, y añadir la comprobación de coherencia del plan con sus mensajes. Actualizar los árboles sintéticos de la suite con los campos nuevos. Añadir pruebas con árboles sintéticos para cada caso de AC-002 a AC-004, AC-007 a AC-011 y AC-016, válidos e inválidos.
- Aceptación: cada caso inválido falla con un mensaje que nombra el elemento, el valor esperado y el encontrado, los válidos pasan y el repositorio real pasa.
- Validación: `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales.
- Evidencias: salida de la suite y relación de los casos añadidos.
- Commit: pendiente
- QA: pendiente
