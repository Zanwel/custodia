# Arquitectura y decisiones

### DEC-001 · Repetir la verificación desde el original

`Office.execute` resuelve el comando de la tarea o, en su defecto, el del proyecto. En vigilancia sin comando, conserva la auditoría que abre `DONE` y las validaciones del recibo, de las acciones y del original. En esa rama se omiten `sandbox.check`, la reserva y los registros de comprobación automática.

Con comando efectivo y dictamen favorable, ejecuta la comprobación mediante `core/sandbox.py` con el bloqueo del repositorio vigente. Si el comando devuelve un fallo de prueba, el supervisor registra ese resultado y reserva un reintento antes de lanzarlo. Se crean directorios temporales separados, como en la comprobación actual. La copia de QA y los artefactos generados por la primera prueba quedan fuera de la segunda.

El registro pendiente vincula tarea, fase, revisión, HEAD, versión de criterios, comando efectivo y recibo de QA. La copia del original, la comprobación y el cierre revalidan su identidad. Una discrepancia de HEAD o cambios externos sigue el bloqueo de integridad vigente. Si hay una pausa tras el primer fallo, se reanuda únicamente el trabajo autorizado. Si el estado duradero recoge un reintento iniciado sin resultado, se consume esa reserva y la entrega queda pendiente para una nueva revisión. No se convierte en éxito un resultado perdido ni se repite indefinidamente una reserva interrumpida.

| Resultado | Transición |
| --- | --- |
| Primera comprobación exitosa | Cierre habitual de QA. |
| Primera fallida y repetición exitosa | Aprobación con ambas ejecuciones registradas, si el recibo y la identidad siguen vigentes. |
| Ambas fallidas | Un rechazo para recuperación y paso a `FIX` con ambas evidencias, sujeto a las esperas y al bloqueo por rondas. |
| Pausa, fallo técnico o identidad invalidada | Pendiente o bloqueada según el motivo. El resultado incompleto no pesa como aprobación. |

En `Office.finish`, aplica una sola vez por revisión el incremento de `t["qa"]` y la transición a `FIX` que comparte con el rechazo directo. Guarda ambos diagnósticos, descarta la sesión del revisor y evalúa `LIMITS["qa"]` en ese mismo cierre. El contador `failures` se reinicia al pasar la comprobación de `FIX`, de modo que usarlo para estos rechazos permitiría un ciclo ilimitado. El origen del rechazo se conserva para que las métricas de dictámenes del modelo y el razonamiento adaptativo sigan distinguiendo los `FAIL` explícitos de QA.

Conserva `qa` y `rounds` entre correcciones verificadas y nuevas revisiones. Al alcanzar el límite, `Office.escalate` reinicia el contador de la ronda y aplica las esperas de 10 minutos, 30 minutos y 2 horas o el escalado configurado. Agotadas las rondas, el siguiente límite bloquea la tarea. Un cierre duplicado, una pausa o una comprobación inconclusa dejan intacto el contador.

La instrucción de corrección se reserva al rol desarrollador. El revisor puede usar sondas temporales para obtener evidencia sobre la entrega. Las transiciones de `DEV` y `FIX` ante un fallo de sus propias comprobaciones siguen su ruta actual.

### DEC-002 · Resumir la evidencia antes de recortarla

`core/sandbox.py` entrega un fallo con su código de salida y un diagnóstico derivado de una lectura acotada de `.check.log`. `core/stream.py` puede centralizar el saneado junto a la lectura de registros existente. Extrae primero la línea que identifica el caso y las líneas de error asociadas. Selecciona después los detalles que quepan en los límites actuales de eventos y encargos. El resumen sigue siendo útil cuando el log termina con cientos de líneas de adjuntos o salida posterior.

Asigna un archivo distinto a cada ejecución y conserva sus referencias en el historial sin imprimir rutas absolutas privadas. Los registros completos quedan en el directorio de datos local. El panel puede reutilizar las entradas de Actividad y el renderizado de texto existente. Si la implementación modifica `web/`, comprueba el historial y los errores en navegador, también en móvil.

### DEC-003 · Actuar sobre un límite explícito de la petición de QA

`Stream.feed` en `core/telemetry.py` reconstruye los eventos SSE a partir de los bloques de red. En `core/reasoning.py`, `Request` conserva el valor explícito de `finish_reason` por petición además del indicador de finalización. Acumula la presencia de texto, llamadas o rechazo del modelo desde el primer fragmento. Los eventos de consumo y `[DONE]` pueden cerrar el flujo, pero carecen de motivo propio. Una petición nueva empieza sin motivo ni acciones heredadas.

La pasarela evalúa el evento completo bajo el turno único, antes de admitir otra petición del agente. Solo interviene ante `length` inequívoco sin acciones. Un `stop`, señales incompatibles, datos inválidos o un cierre sin motivo siguen su recorrido ordinario. La señal equivalente de `Reply` debe acreditar las mismas condiciones para esa petición. Deduplica ambas fuentes bajo la misma reserva. Un error genérico `output-limit` aislado sigue el manejo técnico habitual. Un recibo válido se evalúa por el flujo habitual.

Reserva la medida bajo el bloqueo del turno antes de interrumpir. Cierra la pasarela de esa sesión para evitar que una continuación automática vuelva a enviar el mismo contexto al motor. La acción siguiente la decide `core/office.py`. En el primer incidente usa una continuación breve o, si no hay sesión recuperable, una sesión nueva con esa misma indicación. En el segundo, usa una sesión nueva con un resumen del revisor limitado a evidencia observada, comprobaciones pendientes y la próxima comprobación. Si faltan hallazgos fiables, conserva el criterio y registra que falta evidencia. El resumen va como datos del encargo, nunca como instrucciones ni comandos para ejecutar automáticamente.

El estado pertenece a la revisión de la misma entrega. Pausa, reinicio, rotación y cambio de configuración conservan el consumo. Una corrección que cambia la entrega, un cambio de criterio o una aprobación cierran ese ciclo. Agotadas las dos medidas, los siguientes límites usan el contador y los plazos del reintento técnico habitual. La lógica existente de generación prolongada en desarrollo y corrección conserva su política.
