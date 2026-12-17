# Análisis · SPEC-004

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-004-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 6 (5 funcionales y 1 no funcional) |
| Con criterio | 6 de 6 |
| Con tarea | 6 de 6 |
| Criterios con tarea | 7 de 7 |
| Tareas sin requisitos o criterios | 0 de 2 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La propuesta legada y esta especificación no se contradicen: el contenido legado sobre comparación y ensayo pasa a SPEC-008 y SPEC-010, y lo que queda aquí es la política de producción, la explicación y la separación con la recuperación. El plan cita la rama de QA de `reasoning.decide` y las comprobaciones previas de capacidades, que coinciden con el código actual. La variante adoptada no está fijada porque depende del resultado de SPEC-010, y esa decisión se registra en T001 con su evidencia.

## Dependencias

SPEC-008 está `VERIFIED` y aporta el banco. SPEC-010 está `DRAFT`, y esta especificación no puede pasar a `IN_PROGRESS` hasta que esté `VERIFIED` con una recomendación. T002 depende de T001. No hay ciclos.

## Hallazgos

AN-01. Cambiar `reasoning.decide` altera la política vigente que usa el banco de SPEC-008 como referencia. T001 lo resuelve congelando `anterior` y redefiniendo las variantes sobre ella.

AN-02. La variante por riesgo supone que el campo `qa` de la tarea cuenta las vueltas a corrección. T001 lo contrasta con `core/office.py` antes de adoptarla.

AN-03. Si SPEC-010 no recomienda ninguna variante, las tareas no se implementan y la especificación se cancela. Es un resultado válido, descrito en O3, los escenarios de error y los criterios de éxito.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
