# Calidad de los requisitos · SPEC-028

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con MUST. Los huecos detectables se enumeran con su regla en una tabla.
- [x] CHK-002 Ampliación, plan previo, hueco de decisión y repaso están definidos en el glosario.

## Consistencia

- [x] CHK-003 FR-012 y NFR-001 no se contradicen: las reglas de detalle se aplican a la documentación que genera Custodia y no a la importada.
- [x] CHK-004 FR-005 y la adopción de tareas con `"done": true` son compatibles: solo cuentan las marcas que ya tenía el manifiesto de una carpeta que Custodia no gestionaba. El agente no puede añadir otras.
- [x] CHK-005 X.3 se conserva con NFR-002.

## Completitud

- [x] CHK-006 Se cubren carpeta sin código, `spec/` de otra herramienta, manifiesto anterior válido y no válido, modos de vigilancia y manual, ventana mínima y repositorio grande.
- [x] CHK-007 Se cubren cuota, reinicio, repaso fallido, árbol con cambios y agente no disponible.
- [x] CHK-008 Compatibilidad de estado, API y versión anterior.

## Viabilidad

- [x] CHK-009 `claim` no depende del modo del proyecto en la fase de documentación, así que un proyecto de vigilancia o manual puede documentarse sin cambiar de modo. Comprobado en `core/office.py`.
- [x] CHK-010 Las huellas guardadas en las tareas completadas son la referencia única: `extend` exige que coincidan con el repositorio y `problems` compara con ellas.

## Verificabilidad

- [x] CHK-011 Cada criterio indica entrada y observación. Los del panel se comprueban con un recorrido automático.
- [x] CHK-012 La calidad real de la documentación de un modelo de frontera no se mide aquí porque consumiría cuota externa. Queda como limitación.
