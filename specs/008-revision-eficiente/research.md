# Investigación · SPEC-008

## Preguntas y evidencias

¿Compensa aumentar esfuerzo solo en revisiones difíciles? En la base baf55a1 reasoning.decide elige Bajo ordinario y Alto en auditoría adaptativa compatible. Office.finish incrementa qa al volver a FIX tanto por FAIL como por QA_GATE. Esta señal mide vueltas de la ronda actual, sin atribuirles todas un defecto del modelo.

## Alternativas y fuentes

Comparar Bajo vigente, [Alto uniforme](../004-razonamiento-qa/spec/overview.md) y selección por riesgo. Seguir los [pares y reglas de puntuación](../004-razonamiento-qa/spec/testing.md) A a D, controles correctos y defectuosos, con auditorías E y F como control inalterado. Fijar pesos y atributos de ambas variantes de un par antes del ensayo. Incluir peso 4 y 5 y controles visuales y tras dos vueltas. El oráculo no se comparte con el agente.

## Decisión y justificación

Conservar niveles operativos mientras se compara con el mismo encargo optimizado, límites, modelo, máquina y checkpoints, cambiando solo la política. Rotar orden, tres repeticiones por combinación y sesión limpia por caso. Contar todos los programados, incluyendo inconclusos. Desglosar por caso y fase detecciones reproducidas, falsos OK, rechazos injustificados y sin fundamento, inconclusos, tiempo activo mediano y rango, tokens y cobertura. Separar dictamen y gate. Antes de puntuar los FAIL aplicar la [validación ciega](contracts/ensayo.md#validación-ciega-de-los-rechazos). Repetir planes completos desde copias independientes con el mismo plazo. Sumar solo peso aprobado que supera el oráculo y dividir tiempo y tokens de todas las sesiones por ese peso. Sin peso, informar gasto total y cocientes indefinidos. Sin cobertura completa omitir comparación de tokens.

El ejecutor del ensayo real queda en [SPEC-010](../010-ensayo-real-revision/spec.md). SPEC-008 entrega la puntuación, la regla de decisión y la simulación.

## Riesgos pendientes

Frente a la vigente, descartar cualquier variante que empeore un contador de errores o reduzca detecciones en algún caso o reduzca el peso correcto en plazo. Aplicar además la regla de decisión de SPEC-004 a cada variante frente a la vigente. A igualdad de calidad elegir menor tiempo por peso y desempatar por tokens con cobertura completa. Sin ventaja repetida en dos de tres rondas y confirmada en casos nuevos, o sin perfil comparable, conservar la vigente. Una recomendación no activa cambios.
