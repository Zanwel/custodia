# Calidad de los requisitos · SPEC-007

## Claridad

- [x] CHK-001 Cada obligación MUST lleva un identificador y un escenario propio.
- [x] CHK-002 El diseño delimita los conceptos y las excepciones. Con tiempo positivo y sin aprobaciones la productividad vale cero y el coste por aprobación queda sin definir.

## Consistencia

- [x] CHK-003 El plan contrasta los once principios. Una aprobación exige la transición efectiva de QA a done. Los indicadores nunca influyen en las decisiones.

## Completitud

- [x] CHK-004 Se define la respuesta al fallo y la compatibilidad. Los datos ausentes se indican como tales. Una medición corrupta no debe bloquear ni duplicar el cierre.

## Viabilidad

- [x] CHK-005 Se reutilizan puntos existentes. `Office.finish` acumula sesiones en stats y aprobaciones en la rama QA. `Stream.stats` y `Activity.count` conocen el uso por petición. `statsCard` presenta totales.

## Verificabilidad

- [x] CHK-006 Cada escenario define una acción y un resultado observable. Usar reloj y SSE sintéticos, secuencias de finish, recarga y navegador según [comprobación](../quickstart.md).
