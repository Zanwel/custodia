# Análisis · SPEC-004

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-004-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 16 (15 funcionales y 1 no funcional) |
| Con criterio | 16 de 16 |
| Con tarea | 16 de 16 |
| Criterios con tarea | 16 de 16 |
| Tareas sin requisitos o criterios | 0 de 4 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La propuesta legada y esta especificación no se contradicen: el contenido legado sobre comparación y ensayo pasa a SPEC-008 y SPEC-010, y lo que queda aquí es la política de producción, la explicación y la separación con la recuperación. El plan cita la rama de QA de `reasoning.decide` y las comprobaciones previas de capacidades, que coinciden con el código actual. Las dos variantes están definidas por completo en la especificación, con su tabla, y los criterios se verifican con valores. Cuál se adopta lo decide el resultado de SPEC-010 por una autorización del responsable registrada en las aclaraciones, y T001 la anota con su evidencia sin cambiar requisitos.

## Dependencias

SPEC-008 está `VERIFIED` y aporta el banco. SPEC-010 está `DRAFT`, y esta especificación no puede pasar a `IN_PROGRESS` hasta que esté `VERIFIED`. T001 → T002 → T003 → T004 en cadena. No hay ciclos.

## Hallazgos

AN-01. Cambiar `reasoning.decide` altera la política que usa el banco de SPEC-008 como referencia. FR-013 y AC-013 exigen congelar `previous` y construir las tres políticas sobre ella, de modo que el informe del banco no cambie.

AN-02. El campo `qa` sube con `FAIL` y con `QA_GATE`, como registra la investigación de SPEC-008. La especificación lo declara así y la variante candidata lo usa tal cual.

AN-03. Si SPEC-010 concluye conservar la política anterior, las tareas no se implementan y el coordinador propone al responsable cancelar la especificación, que es quien decide. Es un resultado válido, descrito en O3, los escenarios de error y los criterios de éxito.

AN-04. Cada reserva, también las continuaciones y las sesiones nuevas, vuelve a decidir. FR-011 distingue el intento reservado, que conserva su nivel, de las reservas posteriores (FR-012), que aplican la política vigente. Una pausa termina el intento y la reanudación es una reserva nueva.

Ronda 2. Se corrigen los hallazgos de la ronda 1 de la revisión de la especificación: variantes definidas, autorización del responsable, referencia del banco, definición de recomendación y cancelación, obligaciones recuperadas de la propuesta original (`xhigh`, nube, no regresión, secuencia de contadores) y criterios con valores. SPEC-010 incorpora el registro de la recomendación.

Ronda 3. Se corrigen los hallazgos de la ronda 2: los 16 requisitos son atómicos y cada criterio observa un valor, la referencia del banco es una copia literal que sirve de oráculo independiente, un reinicio descarta el intento, un cierre sin recomendación equivale a no tener recomendación, y T001 se divide en registrar la variante, congelar el banco y aplicar la política.

Ronda 4. Se corrigen los hallazgos de la ronda 3: una pausa termina el intento y la reanudación es una reserva nueva, solo el carril local reserva revisiones, el criterio de contadores se divide en tres, la base del diff es `8925a12` y la guía de uso tiene texto por variante. La revisión aprueba con seis hallazgos bajos. Se corrigen R4-02 y R4-06. Quedan como deuda aceptada R4-01 (la comparación del informe de `--simulate` no puede fallar, así que T002 y T003 la complementan con una prueba que cambie la producción y compruebe que `previous` no varía), R4-03 (la cláusula de supervisores externos de FR-006 no tiene observación propia), R4-04 (documentación local con un ajuste excluido, vigilancia y pausa inicial las cubren pruebas existentes) y R4-05 (AC-015 y AC-016 se concretan al implementar T003 y T004). Corregirlos tocaría criterios y exigiría otra ronda.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
