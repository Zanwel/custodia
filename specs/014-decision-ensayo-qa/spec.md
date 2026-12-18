# SPEC-014 · Clasificación ciega y decisión del ensayo de QA

- Identificador: SPEC-014
- Estado: IN_PROGRESS
- Tipo: Corrección
- Creada: 2026-12-18
- Dependencias: SPEC-008
- Relacionadas: SPEC-004, SPEC-010, SPEC-012
- Incremento: PATCH
- Versión: pendiente

## Contexto

El [banco simulado](../../tests/live_review.py) compara tres políticas. [SPEC-008](../008-revision-eficiente/research.md) exige comparar costes con calidad equivalente y usar tokens solo con cobertura completa. [SPEC-010](../010-ensayo-real-revision/spec.md) utilizará el resultado en el ensayo real.

## Problema

En `397baf2` se reprodujeron tres problemas con datos sintéticos.

1. En `simulated_matrix()`, cambiar a `OK` la repetición cero del caso A defectuoso de vigente y candidata en las cuatro rondas deja cuatro falsos OK en total, uno por ronda, en cada una de ellas y cero en uniforme. El banco recomienda la candidata por tiempo. `recommend` compara primero cada alternativa con la vigente y luego ordena las admitidas solo por coste.
2. Con planes de ambas alternativas de 500 segundos, igual peso, igual calidad y 5000 tokens, omitir un dato de uniforme en la ronda dos hace ganar a candidata. Omitirlo en candidata hace ganar a uniforme. El coste desconocido se trata como infinito. En empate completo gana la primera de la lista.
3. `sanitize` dejó visibles «QA en modo alto», «QA en modo bajo» y «Modelo demo, 164 s, 8200 tokens, sesión sintética». El [contrato de clasificación](../008-revision-eficiente/contracts/ensayo.md#validación-ciega-de-los-rechazos) exige ocultar nivel, tiempo e identidad.

## Motivación

Evitar que datos incompletos, el orden de entrada o pistas en el recibo decidan una futura política de revisión.

## Objetivos

- O1. Aislar la evidencia que recibe la persona clasificadora.
- O2. Resolver la comparación entre alternativas elegibles con una regla explícita, reproducible y conservadora.

## Alcance

Clasificación, puntuación, tabla y recomendación del banco, matriz de regresión y documentación de las reglas. Las nuevas reglas se describirán en la documentación vigente conservando la evidencia histórica.

## Fuera de alcance

Activar variantes, modificar `reasoning.decide`, consumir inferencia, implementar el ejecutor real o atribuir rendimiento real a la simulación.

## Comportamiento existente relevante

Conservar la comparación contra la vigente, el descarte por regresiones, la ventaja en dos tercios de las rondas de referencia y la confirmación en casos nuevos. Distinguir una matriz inválida de una comparación válida sin ganador.

## Historias de usuario

- HU1. Como clasificador, quiero reproducir el defecto sin conocer la política evaluada.
- HU2. Como responsable, quiero saber por qué se eligió una alternativa o por qué se mantuvo la vigente.

## Requisitos funcionales

- **SPEC-014-FR-001** (MUST) Mostrar únicamente la evidencia autorizada por el contrato de clasificación. Omitir pistas sobre política, nivel, modelo, coste, ejecución e identidad. Si ocultarlas impide reproducir el defecto o hay ambigüedad, invalidar antes de solicitar respuestas. Mantener el vínculo privado entre recibo y clasificación.
- **SPEC-014-FR-002** (MUST) Tras aplicar los filtros frente a la vigente, comparar entre sí las alternativas elegibles por ronda, incluida la confirmación. Preferir la que en ninguna ronda pierda detecciones por caso, aumente falsos OK, rechazos injustificados o sin fundamento, inconclusas o reduzca peso correcto, y mejore al menos una medida. Si hay ventajas contrapuestas, conservar la vigente e indicar el conflicto.
- **SPEC-014-FR-003** (MUST) Solo con igualdad en las medidas anteriores, elegir menor tiempo activo total de planes por peso correcto total. Si empatan, comparar tokens por peso únicamente con uso válido de todos los planes de ambas alternativas. Ante empate sin resolver o cociente indefinido, conservar la vigente y explicar el motivo.
- **SPEC-014-FR-004** (MUST) Mostrar por separado cobertura de tokens de las revisiones y de los planes, con numerador y denominador. Rechazar cantidades de tokens negativas, no enteras, booleanas o no finitas. Distinguir dato ausente de cero explícito.
- **SPEC-014-FR-005** (MUST) Explicar el criterio decisivo y las regresiones mediante agregados por variante y ronda. Ante clasificación inválida o cobertura de casos incompleta, cerrar sin veredicto. Separar la ausencia de confirmación en la simulación del requisito de ronda nueva completa del ensayo real.

## Requisitos no funcionales

- **SPEC-014-NFR-001** (MUST) Obtener el mismo veredicto al permutar los datos y las alternativas manteniendo las clasificaciones correspondientes. La simulación se ejecutará sin red, sin perfiles personales y sin publicar recibos ni datos de sesión.

## Invariantes

Una sugerencia nunca cambia el servicio. Solo se puntúan detecciones reproducidas. Una revisión inconclusa permanece en el denominador. El oráculo sigue fuera del alcance del agente.

## Casos límite

Un defecto puede tratar de un «límite bajo» o de un cronómetro. Mantener esos datos funcionales cuando se pueda distinguirlos de la configuración del ensayo. Con una única alternativa elegible se conserva su evaluación frente a la vigente.

## Escenarios de error

Una clasificación ausente, una fuga de información que no se pueda eliminar o un perfil incomparable cierran con código 1. Una comparación completa y empatada termina con código 0 y `conservar la vigente`.

## Criterios de aceptación

- **SPEC-014-AC-001** (SPEC-014-FR-001, SPEC-014-NFR-001) Given los tres textos del problema, sus variantes en mayúsculas y un paso funcional sobre un límite bajo, When se forma la vista ciega, Then el texto mostrado no contiene ninguna de las pistas, el diagnóstico de invalidación no reproduce el recibo, la evidencia funcional inequívoca se conserva y los casos ambiguos se invalidan sin difundir el recibo.
- **SPEC-014-AC-002** (SPEC-014-FR-002, SPEC-014-FR-005) Given la matriz de cuatro falsos OK frente a cero descrita arriba, When se puntúa, Then gana uniforme por calidad pese a su mayor tiempo y el informe muestra, por variante y ronda, los falsos OK (uno por ronda frente a cero, 4 frente a 0 en total) y la línea de decisión con el criterio «calidad».
- **SPEC-014-AC-003** (SPEC-014-FR-002, SPEC-014-FR-005) Given dos variantes elegibles que pierden detecciones una frente a otra en casos distintos, When se comparan, Then se conserva la vigente y se identifican las medidas en conflicto.
- **SPEC-014-AC-004** (SPEC-014-FR-003, SPEC-014-FR-004, SPEC-014-NFR-001) Given calidad y tiempo iguales y un plan sin tokens entre ocho de una alternativa, When se intercambia la ausencia y se invierte el orden, Then la cobertura afectada es 7/8 y siempre se conserva la vigente. Con los ocho datos y distinto consumo gana el menor por peso. Con empate completo se conserva la vigente.
- **SPEC-014-AC-005** (SPEC-014-FR-003, SPEC-014-FR-004) Given calidad idéntica y distinta duración por peso, When faltan tokens, Then gana la más rápida. Cero cuenta como conocido, la ausencia reduce solo la cobertura correspondiente y valores inválidos en revisiones o planes interrumpen la evaluación.
- **SPEC-014-AC-006** (SPEC-014-FR-005, SPEC-014-NFR-001) Given la simulación original sin modificar, When se ejecuta sin red, Then mantiene la recomendación de candidata y la advertencia de simulación. Si se quita un control obligatorio o una clasificación, termina sin recomendación.

## Compatibilidad

Conservar las opciones y códigos de salida de la herramienta, las tablas existentes y los tres veredictos admitidos. Ampliar el informe con la cobertura de planes y la razón de decisión. Sin cambios en la CLI del supervisor, el estado o los contratos gestionados.

## Aclaraciones

2026-12-18. Se resuelve por calidad antes de coste y se conserva la vigente ante ventajas contrapuestas o empate irresoluble. La [propuesta de SPEC-004](../004-razonamiento-qa/spec.md) sigue condicionada al ensayo real. Su comparación byte a byte utilizará la salida del banco vigente al empezar esa tarea.

2026-12-18. Autorización. El responsable escribió: «termina todo. no me preguntes nada, confio en ti. estare ausente», extendiéndolo al resto de las especificaciones. Delegó así en el agente, sin consultas, la continuación y el cierre de todas las pendientes. Con esa delegación se confirma la regla propuesta: calidad antes de coste, conservar la vigente ante ventajas contrapuestas o empate irresoluble. Es una heurística del banco de pruebas, sin efecto sobre el servicio, los permisos ni la producción, de modo que no activa ningún caso reservado de X.2.

2026-12-18. Decisiones de diseño. Las pistas se eliminan por segmentos: solo se conservan los segmentos con etiqueta autorizada (Criterio, Prueba, Pasos, Esperado, Observado, Resultado). Un segmento autorizado con una pista que no sea funcional invalida la comparación sin reproducir el recibo en el diagnóstico. Son funcionales los límites o valores «bajo» o «alto» y los plazos con verbo o sustantivo de espera. Las comparaciones de tiempo y tokens usan aritmética exacta para no depender del orden de los datos.

## Suposiciones

- Las variantes comparten controles y peso comparable. Verificarlo con matrices permutadas, repeticiones ausentes y rondas de confirmación separadas.

## Criterios de éxito

Los tres casos reproducidos quedan cubiertos y la elección es independiente del orden, sin convertir ausencia de información en ventaja o penalización.
