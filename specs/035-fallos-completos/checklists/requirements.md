# Calidad de los requisitos · SPEC-035

## Claridad

- [x] CHK-001 Cada requisito dice en qué fase, modo y condición se aplica.
- [x] CHK-002 Los umbrales tienen un valor y un motivo.

## Consistencia

- [x] CHK-003 No contradice SPEC-034: el recibo y la obligación de declarar pendiente lo que cubre el comando se conservan.
- [x] CHK-004 Los cambios sobre SPEC-025 y SPEC-032 están declarados: el límite total, la repetición tras un resultado claro y el corte por tiempo en desarrollo.

## Completitud

- [x] CHK-005 Se cubren desarrollo, corrección, revisión ordinaria, auditoría, vigilancia y tareas sin comando.
- [x] CHK-006 Se define qué ocurre con los formatos no reconocidos y con los registros enormes.

## Viabilidad

- [x] CHK-007 Los formatos se tomaron de ejecuciones reales de Playwright 1.66, con reintentos y con `maxFailures`, de Vitest 4.1, con proyectos y sin ellos, y de `unittest`, todas con `sandbox.check`.

## Verificabilidad

- [x] CHK-008 Cada criterio se comprueba con registros sintéticos, turnos simulados, el texto compuesto o el ensayo descrito.
