# Análisis · SPEC-004

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-004-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 10 (9 funcionales y 1 no funcional) |
| Con criterio | 10 de 10 |
| Con tarea | 10 de 10 |
| Criterios con tarea | 10 de 10 |
| Tareas sin requisitos o criterios | 0 de 2 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La propuesta legada y esta especificación no se contradicen: el contenido legado sobre comparación y ensayo pasa a SPEC-008 y SPEC-010, y lo que queda aquí es la política de producción, la explicación y la separación con la recuperación. El plan cita la rama de QA de `reasoning.decide` y las comprobaciones previas de capacidades, que coinciden con el código actual. Las dos variantes están definidas por completo en la especificación, con su tabla, y los criterios se verifican con valores. Cuál se adopta lo decide el resultado de SPEC-010 por una autorización del responsable registrada en las aclaraciones, y T001 la anota con su evidencia sin cambiar requisitos.

## Dependencias

SPEC-008 está `VERIFIED` y aporta el banco. SPEC-010 está `DRAFT`, y esta especificación no puede pasar a `IN_PROGRESS` hasta que esté `VERIFIED` con una recomendación. T002 depende de T001. No hay ciclos.

## Hallazgos

AN-01. Cambiar `reasoning.decide` altera la política que usa el banco de SPEC-008 como referencia. FR-008 y AC-008 exigen congelar `anterior` y construir las tres políticas sobre ella, de modo que el informe del banco no cambie.

AN-02. El campo `qa` sube con `FAIL` y con `QA_GATE`, como registra la investigación de SPEC-008. La especificación lo declara así y la variante candidata lo usa tal cual.

AN-03. Si SPEC-010 concluye conservar la política anterior, las tareas no se implementan y el coordinador propone al responsable cancelar la especificación, que es quien decide. Es un resultado válido, descrito en O3, los escenarios de error y los criterios de éxito.

AN-04. Cada reserva, también las continuaciones y las sesiones nuevas, vuelve a decidir. FR-007 distingue el intento reservado, que conserva su nivel, de las reservas posteriores, que aplican la política vigente.

Ronda 2. Se corrigen los hallazgos de la ronda 1 de la revisión de la especificación: variantes definidas, autorización del responsable, referencia del banco, definición de recomendación y cancelación, obligaciones recuperadas de la propuesta original (`xhigh`, nube, no regresión, secuencia de contadores) y criterios con valores. SPEC-010 incorpora el registro de la recomendación.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
