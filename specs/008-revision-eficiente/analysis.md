# Análisis · SPEC-008

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-008-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 8 (7 funcionales y 1 no funcional) |
| Con criterio | 8 de 8 |
| Con tarea | 8 de 8 |
| Criterios con tarea | 9 de 9 |
| Tareas sin requisitos o criterios | 0 de 4 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

El encargo acota los motivos de rechazo. El resultado nunca se convierte por análisis de texto. El ensayo cambia el nivel solo en su proceso y se contrasta con controles correctos y defectuosos.

## Dependencias

SPEC-007 como requisito previo de implementación. Las tareas dependen solo de la anterior, salvo T001 que inicia la secuencia.

## Hallazgos

AN-01. El riesgo de confundir la vuelta a FIX con un fallo del modelo se resuelve separando el gate del dictamen en el ensayo.

Ronda 2. El contrato define el dictamen independiente de las reproducciones y el perfil temporal de R1-01 y R1-02. El plan fija la ronda como alcance de qa para R1-03. Repetido el cruce sin variación de cobertura.

Ronda 3. Cambio de alcance de FR-007: el ejecutor real pasa a SPEC-010. Contrato, quickstart, investigación, plan y T004 se acotan. Se añade AC-009 para FR-007. Los 9 criterios tienen tarea y observación verificable. Se invalida la ronda 2 de la revisión de la especificación.

Convergencia. T001 a T004 están `VERIFIED` y cubren los 8 requisitos y los 9 criterios. T004 necesitó cinco rondas y un cambio de alcance aprobado por el responsable. Pasan las 342 pruebas de `./custodia test` con raíz y datos temporales, sin inferencia real. Los tres hallazgos bajos de la quinta ronda de T004 se corrigieron en `2955e83`, posterior a la aprobación, y los cubre la auditoría final. Quedan como deuda aceptada la profundidad de recursión de `rmtree` en Python 3.11 (T003), los dos detalles menores de T002 y la lista cerrada de pistas de variante del banco. Ningún hallazgo CRITICAL ni HIGH sigue abierto.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
