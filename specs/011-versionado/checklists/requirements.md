# Calidad de los requisitos · SPEC-011

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con prioridad MUST: FR-001 la fuente de la versión, FR-002 y FR-003 los campos de la cabecera, FR-004 y FR-005 el incremento y su justificación, FR-006 y FR-007 la asignación y su conservación, FR-008 el registro, FR-009 a FR-012 cuatro comprobaciones de la suite, FR-013 la integración concurrente, FR-014 y FR-015 la documentación y la Definition of Done, FR-016 la asignación retroactiva, FR-017 y FR-018 dos comprobaciones más de la suite y FR-019 los cambios no invalidantes de la política de QA.
- [x] CHK-002 Los términos propios están definidos: versión del producto frente a la de la constitución, legada, incremento, commit de convergencia, versión base y secciones que agrupan especificaciones legadas o cambios sin especificación.

## Consistencia

- [x] CHK-003 La regla no contradice la constitución: su versión es independiente y no se modifica. Los cambios editoriales siguen sin pasar por especificación ni por versión.

## Completitud

- [x] CHK-004 Se cubren la cancelación con y sin versiones posteriores, `MAJOR` para cualquier tipo con cambios incompatibles, las ramas paralelas, la reapertura tras una auditoría con el mismo incremento o con otro y las reglas de compatibilidad de la API y de las cabeceras.

## Viabilidad

- [x] CHK-005 Se reutilizan `HEADER_FIELDS`, `check_spec` y las pruebas con árboles sintéticos de `tests/test_docs.py`. `VERSION` ya se muestra en el panel y no tiene otros consumidores.

## Verificabilidad

- [x] CHK-006 Las tareas acreditan criterios con las evidencias disponibles en su orden de ejecución. La auditoría final comprueba el diff de convergencia como evidencia adicional del criterio 13.
