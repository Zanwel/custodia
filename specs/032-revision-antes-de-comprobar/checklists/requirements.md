# Calidad de los requisitos · SPEC-032

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con MUST y un resultado observable en el estado, el historial o el encargo.
- [x] CHK-002 «Comprobación larga» tiene un único umbral, el de SPEC-025.

## Consistencia

- [x] CHK-003 FR-002 conserva la invariante de aprobación de SPEC-025 y el principio VI.4.
- [x] CHK-004 FR-011 declara qué parte de SPEC-006-FR-010 sustituye. FR-012 no contradice SPEC-009, que informa cuando la medición no está disponible sin una pausa.

## Completitud

- [x] CHK-005 Se cubren el comando desconocido, el fallo previo, la edición, el reinicio, la vigilancia, la auditoría y la tarea sin comando.
- [x] CHK-006 Se cubren el encargo inicial y la continuación de cada fase.

## Viabilidad

- [x] CHK-007 El camino de QA sin evidencia ya existe y tiene pruebas. El recibo ya admite 2048 caracteres.

## Verificabilidad

- [x] CHK-008 Cada criterio se comprueba con Git real, agentes simulados y duraciones inyectadas, sin inferencia ni cuota.
- [x] CHK-009 El efecto en un modelo real no es un requisito: se declara en las suposiciones.
