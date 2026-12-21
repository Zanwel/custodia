# Calidad de los requisitos · SPEC-021

## Claridad

- [x] CHK-001 Cada requisito expresa una sola obligación con MUST, SHOULD o MAY. FR-001 enumera las cinco familias de una misma obligación.
- [x] CHK-002 Los términos propios están definidos: par, instancia, oráculo y saturación, en el plan y en `tests/review_cases.py`.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni contradicen la constitución. El conjunto original y SPEC-016 no cambian.

## Completitud

- [x] CHK-004 Se cubren los casos límite, los escenarios de error y la compatibilidad: entrega alternativa, rechazo sin fundamento, revisiones inconclusas, oráculo que no distingue, entrada local no válida y huella del ensayo de SPEC-016.

## Viabilidad

- [x] CHK-005 Los requisitos se pueden cumplir replicando la interfaz de `tests/review_cases.py`, extrayendo la sesión de `review` y reutilizando las comprobaciones y la reserva del banco.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta: resultado de `verify`, resultados simulados, criterio del piloto, invariante del oráculo, recibos saneados y cierre por entrada no válida.
