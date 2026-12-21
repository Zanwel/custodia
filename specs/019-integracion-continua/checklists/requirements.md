# Calidad de los requisitos · SPEC-019

## Claridad

- [x] CHK-001 Cada requisito expresa una sola obligación con MUST, SHOULD o MAY. FR-002 agrupa la preparación de las herramientas porque comparten el mismo modo de fallo.
- [x] CHK-002 Los términos propios están definidos: flujo, trabajo, ejecutor y propuesta de cambio siguen la terminología de GitHub Actions.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni contradicen la constitución. Los envíos de prueba quedan sujetos a la regla XI.

## Completitud

- [x] CHK-004 Se cubren los casos límite, los escenarios de error y la compatibilidad: fallo de red, forks, Bubblewrap restringido, clon superficial, cancelación en `main`, integridad de las descargas y suite local sin cambios.

## Viabilidad

- [x] CHK-005 Los requisitos se pueden cumplir con ejecutores Ubuntu 24.04, según la [investigación](../research.md).

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta: resultado de la ejecución, fallo provocado, inspección del archivo, duración y órdenes documentadas.
