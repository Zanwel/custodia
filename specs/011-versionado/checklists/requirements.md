# Calidad de los requisitos · SPEC-011

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con prioridad MUST: FR-001 la fuente de la versión, FR-002 los campos de la cabecera, FR-003 y FR-004 el incremento, FR-005 el momento de asignación, FR-006 el registro, FR-007 las comprobaciones, FR-008 la integración concurrente, FR-009 la documentación y FR-010 la asignación retroactiva.
- [x] CHK-002 Los términos propios están definidos: incremento, versión, tipo, commit de cierre, versión base y especificaciones legadas que comparten versión.

## Consistencia

- [x] CHK-003 La regla no contradice la constitución: su versión es independiente y no se modifica. Los cambios editoriales siguen sin pasar por especificación ni por versión.

## Completitud

- [x] CHK-004 Se cubren los casos límite (especificaciones canceladas, `MAJOR`, ramas paralelas, vuelta a revisión), los escenarios de error de cada comprobación y la compatibilidad de la API y de las cabeceras.

## Viabilidad

- [x] CHK-005 Se reutilizan `HEADER_FIELDS`, `check_spec` y las pruebas con árboles sintéticos de `tests/test_docs.py`. `VERSION` ya se muestra en el panel y no tiene otros consumidores.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta con valores: las versiones retroactivas, los saltos de `2.1.1` a `2.3.0`, los casos válidos e inválidos de incremento y la coincidencia de `VERSION`, registro y configuración.
