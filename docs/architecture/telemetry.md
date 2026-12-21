# Telemetría

En **Resumen**, los medidores aparecen en la parte inferior de la tarjeta del proyecto, junto al avance y los tokens generados. Prefill mide el procesamiento de la entrada y Decode la generación de la respuesta. Pasa el puntero sobre los medidores para saber si la lectura es en tiempo real o de la última petición. Púlsalos para abrir **Telemetría**. **Motor local** muestra las características del modelo y las sesiones en curso.

**Proyectos**, la ficha del proyecto y la cola muestran las dos velocidades junto al avance de cada sesión local. El panel consulta la telemetría cada segundo y comprueba el identificador de proyecto y el inicio de la sesión. En NInfer solicita los tiempos durante la generación. Otros servidores pueden darlos solo al terminar. La etiqueta distingue **Tiempo real** de **Última petición**. Una lectura de proyecto caduca a los cinco segundos sin datos. Un guion indica que falta una medición.

| Medidor | Escala en tok/s | Efecto de fuego desde |
| --- | ---: | ---: |
| Prefill | 0–10.000 | 8.000 tok/s |
| Decode | 0–600 | 480 tok/s |

Cada medidor activa su propio brillo cálido con partículas ascendentes. Con movimiento reducido solo cambia el color. Por encima del máximo se completa el arco y la cifra central sigue mostrando la velocidad medida.

- **Velocidad del motor** usa los contadores de `/metrics` de llama.cpp o NInfer, que pueden incluir trabajo de otras aplicaciones. La velocidad se calcula con los tokens y segundos de cómputo de cada fase en ventanas de 2,5 s. La media, los picos, los tokens y los tiempos cubren el período medido. Cambiar de puerto o de modelo inicia un período nuevo, incluso al volver al motor anterior. Las peticiones anteriores conservan sus totales en el proyecto de origen. Si el servidor reinicia sus contadores, se reinicia la referencia de `/metrics`.
- Si falta `/metrics`, la pasarela usa los tiempos de la respuesta o el consumo y el tiempo hasta el primer token. El panel muestra la última petición y calcula medias y picos con las mediciones disponibles de las últimas 50 peticiones. El fuego se apaga a los cinco segundos.
- **Sesiones activas** muestra fase, tarea, duración y estado. En sesiones locales incluye las velocidades, las peticiones terminadas y los tokens de esa sesión.
- **Por proyecto** calcula la media aritmética y el máximo de las velocidades finales de cada petición local con datos. Los fragmentos parciales actualizan los medidores sin añadir muestras a la media. Custodia guarda estos acumulados al cerrar cada sesión. Las sesiones antiguas sin mediciones no se pueden reconstruir.

Los tokens del proyecto incluyen la documentación y la implementación con sus revisiones. La entrada local excluye las lecturas de caché, que se muestran aparte. Los contadores de sesiones y errores corresponden al ciclo de desarrollo y revisión.

**Razonamiento** muestra los tokens informados, los pasos medidos y la fuente. Por ejemplo, «4/5 pasos medidos» deja un paso sin cuantificar. Se prioriza el dato final de OpenCode y se usa la pasarela cuando hay una correspondencia inequívoca. Los parciales se indican aparte. Un cero es una medición válida. Un guion indica que falta el dato. Evita sumar el razonamiento a los tokens de salida, porque sus recuentos pueden solaparse.

**Por proyecto** divide el tiempo activo y los tokens generados en intentos cerrados de desarrollo, corrección y QA entre el peso nuevo aprobado durante el mismo período. Incluye intentos fallidos y excluye la documentación y el peso previo a la medición. Sin aprobaciones se muestra un guion. El coste en tokens también requiere datos de todas las peticiones. Los acumulados mezclan los ajustes usados en el proyecto. Para comparar políticas, utiliza [copias independientes](../../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento).

**Coste por nivel solicitado** desglosa los mismos intervalos de los intentos locales con política adaptativa según el nivel que pidió Custodia al reservar el intento, aunque la política cambie durante la sesión. Cada nivel muestra intentos cerrados, tiempo activo, tokens generados con su cobertura, rechazos de QA y peso aprobado en una QA de ese nivel por hora activa del mismo nivel. «Sin peticiones» y un guion distinguen la ausencia de datos de un cero medido. El motor puede aplicar otro nivel interno y la tasa no mide el rendimiento completo de la tarea ni prueba que un nivel sea mejor. La contabilidad empieza en el primer cierre tras actualizar y excluye el trabajo manual, la documentación y la nube.
