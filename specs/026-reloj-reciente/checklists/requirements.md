# Calidad de los requisitos · SPEC-026

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con MUST: FR-001 fija desde cuándo cuenta el límite y NFR-001 limita el cambio.
- [x] CHK-002 «Espera en segundo plano» y «última petición» tienen el sentido de SPEC-025.

## Consistencia

- [x] CHK-003 FR-001 conserva el límite de SPEC-025 y su cómputo tras cerrar una espera.

## Completitud

- [x] CHK-004 Se cubren el equipo recién arrancado, la sesión sin esperas y la sesión que ya cerró una.

## Viabilidad

- [x] CHK-005 El diseño se probó en una copia temporal: `test_core`, `test_long_checks`, `test_audit` y `test_qa_recovery` pasan con el reloj desplazado.

## Verificabilidad

- [x] CHK-006 AC-001 usa un reloj simulado, así que su resultado no depende del equipo. AC-002 se comprueba con dos órdenes.
