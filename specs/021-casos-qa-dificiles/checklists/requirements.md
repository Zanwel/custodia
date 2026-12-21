# Calidad de los requisitos · SPEC-021

## Claridad

- [x] CHK-001 Cada requisito expresa una sola obligación con MUST, SHOULD o MAY. FR-001 enumera las cinco familias de una misma obligación.
- [x] CHK-002 Los términos propios están definidos: par, instancia, oráculo y saturación, en el plan y en `tests/review_cases.py`.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni contradicen la constitución. El conjunto original y SPEC-016 no cambian.

## Completitud

- [x] CHK-004 Se cubren los casos límite, los escenarios de error y la compatibilidad: entrega alternativa, oráculo que no distingue y estados de versiones anteriores.

## Viabilidad

- [x] CHK-005 Los requisitos se pueden cumplir ampliando el contrato de `tests/review_cases.py` y las opciones de `tests/live_review.py`.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta: resultado de `verify`, resultados simulados, clasificación del piloto y recibos saneados.
