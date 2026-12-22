# Calidad de los requisitos · SPEC-025

## Claridad

- [x] CHK-001 Cada requisito expresa su obligación con MUST o SHOULD y cifra sus límites: 15 minutos, 40 minutos, 60 minutos y 4 horas.
- [x] CHK-002 «Evidencia reutilizable» tiene una definición propia con cinco condiciones. «Herramienta» y «esperando» son los estados de la tabla del vigilante.

## Consistencia

- [x] CHK-003 FR-007 y FR-008 son complementarios. La reutilización conserva la revisión independiente de VI.4 y NFR-001 respeta III.7.

## Completitud

- [x] CHK-004 Se cubren los trabajos colgados, los recibos con trabajos pendientes, los eventos mal formados, los cambios durante la comprobación, los reinicios, la caducidad, los archivos ignorados y los estados anteriores.

## Viabilidad

- [x] CHK-005 `background_wait`, la medida de CPU por proceso y el orden del checkpoint se comprobaron con prototipos, OpenCode 2.6.6 y un modelo simulado. El resto usa funciones existentes y Git.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación: un corte con su motivo, un campo del estado, el número de ejecuciones, un evento o el texto del encargo. Los límites se reducen en las pruebas para no esperar horas.
