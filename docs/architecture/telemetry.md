# Telemetría

En **Resumen**, los medidores aparecen en la parte inferior de la tarjeta del proyecto, junto al avance y los tokens generados. Prefill mide el procesamiento de la entrada y Decode la generación de la respuesta. Debajo de cada cifra se lee si el modelo está leyendo o escribiendo. Una medida que ya no es actual aparece atenuada y con su antigüedad, también al empezar una fase nueva. Pulsa los medidores para abrir **Telemetría**. **Motor local** muestra las características del modelo y las sesiones en curso.

**Proyectos**, la ficha del proyecto y la cola muestran las dos velocidades junto al avance de cada sesión local. El panel consulta la telemetría cada segundo y comprueba el identificador de proyecto y el inicio de la sesión. Un guion indica que falta una medición.

## Velocidad del momento

La pasarela pide al servidor los tiempos de cada fragmento y el progreso de la entrada, con el tratamiento que describe [Pasarela](../integrations/inference-engines.md#pasarela).

- **Prefill** divide los tokens nuevos de entrada entre el tiempo de cómputo. Excluye los leídos de la caché. Se actualiza mientras el servidor informa del progreso y termina con el primer texto o token generado.
- **Decode** cubre los últimos 2 segundos de cómputo y al menos 8 tokens. Sigue los cambios de ritmo en lugar de mostrar la media de la petición.
- Una lectura es viva mientras su fase está en curso y el servidor ha enviado datos en los últimos 3 segundos, o en el doble del intervalo entre los dos últimos si llegan más separados, hasta 60 segundos.
- Al terminar queda la media de la petición con su antigüedad. Una petición con menos de 256 tokens nuevos de entrada o de 16 de salida no cambia la lectura, la media ni el pico.
- Si el servidor no da tiempos, Prefill usa el tiempo hasta el primer fragmento útil y Decode, el que va del primero al último.
- Con varias sesiones, el medidor del motor suma sus velocidades vivas.

`GET /api/telemetry` entrega `target` (el motor medido, que reinicia la escala al cambiar), `now`, `fresh` (viva o no), `age` (segundos) y `phase` (`prefill`, `decode` o nulo) para el motor, y los mismos datos en `speed` para cada sesión local.

## Medidores

| Medidor | Topes de la escala en tok/s | Sin lecturas | Efecto de fuego desde |
| --- | --- | ---: | ---: |
| Prefill | 1.000, 2.500, 5.000, 10.000, 20.000 y 50.000 | 10.000 | 8.000 tok/s |
| Decode | 60, 150, 300, 600, 1.200 y 3.000 | 600 | 480 tok/s |

La escala usa el menor tope cuyo 90 % alcanza la velocidad más alta observada desde que se abrió el panel. No baja mientras no cambien el servidor o el modelo.

Cada medidor activa, solo con una lectura viva, su propio brillo cálido con partículas ascendentes. Con movimiento reducido solo cambia el color. Por encima del máximo se completa el arco y la cifra central sigue mostrando la velocidad medida.

- **Velocidad del motor** muestra la velocidad viva de las sesiones de Custodia. Los contadores de `/metrics` de llama.cpp o NInfer dan los totales y la velocidad de otras aplicaciones cuando Custodia no tiene peticiones abiertas ni terminadas en los últimos 2,5 s. La gráfica deja huecos sin actividad. La media, los picos, los tokens y los tiempos cubren el período medido. Cambiar de puerto o de modelo inicia un período nuevo, incluso al volver al motor anterior. Las peticiones anteriores conservan sus totales en el proyecto de origen. Si el servidor reinicia sus contadores, se reinicia la referencia de `/metrics`.
- Si falta `/metrics`, el panel calcula medias y picos con las mediciones disponibles de las últimas 50 peticiones.
- **Sesiones activas** muestra fase, tarea, duración y estado. En sesiones locales incluye las velocidades, las peticiones terminadas y los tokens de esa sesión.
- **Por proyecto** muestra una fila por proyecto con sus velocidades medias, los tokens y el tiempo activo. Al desplegarla aparecen los picos, la caché, las sesiones y los costes. Un proyecto sin datos indica **Sin mediciones**. La media divide los tokens de cada fase entre su tiempo de cómputo y el pico es el máximo de las peticiones locales. Los datos guardados antes de la versión 3.2.0 solo permiten la media aritmética, que se mantiene hasta que haya mediciones nuevas. Los fragmentos parciales actualizan los medidores sin añadir muestras a la media. Custodia guarda estos acumulados al cerrar cada sesión. Las sesiones antiguas sin mediciones no se pueden reconstruir.

Los tokens del proyecto incluyen la documentación y la implementación con sus revisiones. La entrada local excluye las lecturas de caché, que se muestran aparte. Los contadores de sesiones y errores corresponden al ciclo de desarrollo y revisión.

**Razonamiento** muestra los tokens informados, los pasos medidos y la fuente. Por ejemplo, «4/5 pasos medidos» deja un paso sin cuantificar. Se prioriza el dato final de OpenCode y se usa la pasarela cuando hay una correspondencia inequívoca. Los parciales se indican aparte. Un cero es una medición válida. Un guion indica que falta el dato. Evita sumar el razonamiento a los tokens de salida, porque sus recuentos pueden solaparse.

**Por proyecto** divide el tiempo activo y los tokens generados en intentos cerrados de desarrollo, corrección y QA entre el peso nuevo aprobado durante el mismo período. Incluye intentos fallidos y excluye la documentación y el peso previo a la medición. Sin aprobaciones se muestra un guion. El coste en tokens también requiere datos de todas las peticiones. Los acumulados mezclan los ajustes usados en el proyecto. Para comparar políticas, utiliza [copias independientes](../../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento).

**Coste por nivel solicitado** desglosa los mismos intervalos de los intentos locales con política adaptativa según el nivel que pidió Custodia al reservar el intento, aunque la política cambie durante la sesión. Cada nivel muestra intentos cerrados, tiempo activo, tokens generados con su cobertura, rechazos de QA y peso aprobado en una QA de ese nivel por hora activa del mismo nivel. «Sin peticiones» y un guion distinguen la ausencia de datos de un cero medido. El motor puede aplicar otro nivel interno y la tasa no mide el rendimiento completo de la tarea ni prueba que un nivel sea mejor. La contabilidad empieza en el primer cierre tras actualizar y excluye el trabajo manual, la documentación y la nube.
