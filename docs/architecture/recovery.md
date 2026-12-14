# Vigilancia y recuperación

## Vigilante de sesión

Custodia estima la actividad de OpenCode a partir del tráfico de su pasarela local y de la CPU de los procesos hijos.

| Estado | Señal | Límite |
| --- | --- | --- |
| Generando | La pasarela recibió datos del servidor en los últimos 8 s | Siguen vigentes los límites de progreso y el relevo adaptativo si está activo |
| Prefill | Petición en curso sin datos recientes, incluso si el servidor ya había empezado a responder | 30 min desde el inicio de la petición |
| Herramienta | Sin petición en curso y con actividad de CPU reciente, por ejemplo durante una compilación | 60 min sin pedir nada al modelo |
| Esperando | Sin petición ni actividad reciente | 15 min desde la última señal de actividad |

Además corta la sesión si no hay acciones nuevas en 40 minutos o si se repite la misma llamada de herramienta ocho veces seguidas. Si OpenCode lleva dos horas sin entregar, Custodia abre una sesión nueva con notas al terminar el siguiente paso de trabajo que no cierre la respuesta. Los estados de la tabla son estimaciones. Para interpretar los tokens de razonamiento, consulta [Generación prolongada](reasoning.md#generación-prolongada).

## Recuperación

La recuperación de las tareas de implementación es progresiva.

1. **Continuación de la sesión.** Si se conserva el identificador, Custodia puede pedir hasta tres correcciones por falta de recibo, comprobación fallida, `OK` sin cambios, `FAIL` de desarrollo o error técnico. Al tercer error idéntico cambia de sesión.
2. **Sesión nueva** con las notas del agente (`.custodia/notas/<tarea>.md`) y un resumen automático de la anterior cuando están disponibles. El relevo de la misma entrega, fase y criterio incluye el checkpoint, el motivo del relevo y los resultados observados de los comandos recientes. Cuando OpenCode omite el código de salida, el resultado figura como desconocido. QA mantiene un contexto separado.
3. **Ronda de recuperación.** Se activa con tres relevos sin cambios, cuatro fallos de entrega o comprobación, cuatro rechazos de QA, diez reintentos técnicos o cuatro repeticiones del mismo error. Las esperas sucesivas son de 10 min, 30 min y 2 h. El nuevo encargo pide partir de las notas y avanzar en pasos pequeños y verificables.
4. **Supervisor de escalado** (opcional, desactivado por defecto). Si lo activas y está disponible, Custodia puede consultar una vez por tarea a Claude Code o Codex al entrar en recuperación. El agente recibe el error y las notas, puede examinar el repositorio y corregir la especificación, y deja recomendaciones en las notas. Esta consulta consume cuota de tu cuenta.
5. **Bloqueo.** Si la tarea vuelve a alcanzar un límite después de la tercera ronda, queda bloqueada. En SDD pueden continuar las tareas independientes. Una corrección que vuelve a QA conserva las rondas consumidas hasta que QA la apruebe. **Desbloquear** reinicia el contador. Si todo el proyecto estaba bloqueado, queda en pausa hasta que lo pongas en cola.

El historial anuncia una guía disponible si el supervisor deja contenido nuevo bajo `## Guía del supervisor` en las notas de la tarea. Si agota su cuota, el siguiente intento local espera hasta un minuto después del reinicio indicado o 30 minutos si se desconoce. Un error técnico o una respuesta sin guía nueva suponen 10 minutos de espera. Una interrupción conserva la pausa solicitada y evita repetir automáticamente la consulta de nube. Un fallo que requiere intervención bloquea la tarea.

La cola muestra la hora del siguiente reintento solo cuando todas las tareas con sus dependencias satisfechas están esperando. **Reintentar ahora** adelanta las esperas del proyecto y conserva las rondas consumidas.

Los fallos técnicos generan esperas de 10 s a 5 min. Si un reintento técnico de implementación coincide con una comprobación fallida del motor, se registra el incidente sin sumar un reintento técnico a la tarea.

Si una respuesta interactiva de QA o de auditoría termina explícitamente por límite de salida sin texto visible ni llamadas de herramienta, Custodia orienta la continuación hacia una comprobación concreta. Si ocurre otra vez sobre la misma entrega, abre una sesión nueva con un resumen de la actividad observada. Los siguientes incidentes siguen el reintento técnico. El historial registra la medida y la pausa o el reinicio conservan las medidas consumidas.

Algunos fallos requieren intervención directa. Si falta el repositorio, el HEAD cambió fuera de Custodia o aparecen cambios en el original antes de QA o durante la revisión, comprueba la carpeta, el historial y los cambios pendientes antes de reintentar.

### Contexto

OpenCode puede compactar la conversación y continuar en la misma sesión. Custodia estima que hubo una compactación si, entre eventos `step_finish`, el tamaño informado cae más del 40 % y el valor anterior superaba 4.096 tokens. Una caída menor podría pasar inadvertida y una reducción por otra causa podría contarse. Custodia releva al agente al detectar cuatro caídas en una ejecución, si OpenCode comunica un error de compactación o si un paso termina sin cerrar la respuesta y alcanza el 90 % de la ventana.

Con detección automática, Custodia consulta `/v1/models`. Si el servidor omite la ventana, se usa el valor del perfil de OpenCode o el predeterminado. Con la detección desactivada se usa la ventana que guardaste en **Inferencia local**.

### Interrupciones y reinicios

Para apagar NInfer sin dejar trabajo autorizado para el siguiente arranque, sigue estos pasos.

1. Pulsa **Pausar** en Resumen o en la ficha de cada proyecto en ejecución o en cola. También puedes usar `custodia pause ID`. Si se está generando una especificación, pulsa **Detener** en la ficha de documentación.
2. Espera a que termine **Pausando…** y comprueba **En pausa**. La pasarela cierra la conexión local incluso durante la espera del primer token. El motor decide cuándo libera sus recursos. Custodia deja terminar el guardado del checkpoint. La pausa impide que se lance un escalado pendiente de ese proyecto.
3. Apaga el motor. Puedes dejar el panel abierto. Al volver, comprueba el estado en **Configuración → Diagnóstico → Comprobar** y usa **Poner en cola** o `custodia queue ID` cuando quieras continuar.

**Apagar solo el motor conserva la cola.** Si el motor no responde, el monitor espacia las comprobaciones hasta dos minutos. El trabajo local en cola puede reanudarse solo cuando el motor vuelva a estar disponible. La documentación y el escalado con agentes de nube pueden continuar con NInfer apagado.

Una pausa solicitada no suma un fallo. Si se corta una prueba, la entrega queda pendiente de verificación. Custodia intenta continuar la sesión de OpenCode si conserva el identificador de reanudación. Si falta, abre otra sesión con el estado disponible.

Al reiniciar el servicio o el equipo, Custodia respeta las pausas guardadas y devuelve a la cola el trabajo interrumpido que seguía autorizado. Puede reconocer un checkpoint de desarrollo guardado justo antes del corte por su padre y su etiqueta. Tras una caída abrupta revisa el último checkpoint y el historial antes de asumir que se guardó toda la sesión.
