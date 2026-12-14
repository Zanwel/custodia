# Requisitos

### RF-001 · Resolver el fallo de comprobación posterior a QA

- Con un recibo favorable válido de QA y un fallo del comando efectivo, Custodia repite la comprobación completa **una vez** en una nueva copia temporal del original, con el mismo HEAD, criterio y comando. También se aplica a la auditoría final.
- El comando de la tarea tiene prioridad sobre el del proyecto. En vigilancia, si faltan ambos, la auditoría se resuelve con el recibo, las acciones exigidas al revisor y las comprobaciones de integridad. Se omite la ejecución automática y su reintento.
- Si pasa la segunda ejecución y el `OK` sigue vigente, Custodia aprueba la tarea y registra ambos resultados. El evento describe un fallo observado que no se repitió. No atribuye una causa.
- Si ambas ejecuciones fallan, la revisión suma **un único rechazo a efectos de recuperación** y pasa a `FIX` con ambos diagnósticos, aunque los errores difieran. El historial conserva el dictamen favorable del revisor y el origen del fallo. Una corrección verificada vuelve a QA independiente.
- Los rechazos directos y las parejas de comprobaciones fallidas comparten el contador de la tarea. Se conserva al volver de `FIX` a QA y al reiniciar. Cada cuatro rechazos se aplica la siguiente ronda de recuperación. Tras agotar las tres rondas, otros cuatro rechazos bloquean la tarea. Una repetición exitosa suma cero rechazos.
- Las incidencias técnicas de lanzamiento, una interrupción o una comprobación sin resultado concluyente conservan la tarea pendiente y siguen la recuperación correspondiente. La pausa y los problemas de integridad tienen precedencia sobre la aprobación.

### RF-002 · Dar un diagnóstico de prueba que permita actuar

- Prioriza el nombre de la prueba, archivo y línea cuando estén disponibles, variante o navegador, y el error principal. Incluye esperado y recibido o el tiempo de espera si el registro los proporciona. Coloca esa información antes de las rutas a adjuntos o los totales.
- Cubre al menos los fallos de Playwright y la salida genérica de un comando. Para formatos desconocidos, usa el código de salida y un extracto acotado y legible. La salida vacía sigue dando un diagnóstico.
- El historial y el agente reciben el mismo motivo principal. Cada ejecución de una comprobación conserva su propio registro local. El historial permite distinguir la primera ejecución del reintento.

### RF-003 · Recuperar una revisión que agota la salida sin actuar

- Conserva por petición interactiva de QA o auditoría el motivo explícito de cierre, incluso si los eventos SSE llegan fragmentados. Solo `finish_reason=length` o su equivalente inequívoco de OpenCode activa la recuperación cuando toda la respuesta carece de texto visible y llamadas de herramienta.
- Distingue `length` de `stop` y de un cierre sin motivo conocido. Los datos de consumo y el marcador `[DONE]` conservan el motivo observado. Una respuesta incompleta o con señales contradictorias queda fuera del detector.
- Ante el primer límite, cierra el turno y da un encargo breve de una sola comprobación pendiente al próximo intento, conservando el identificador de sesión si está disponible. Ante el segundo, inicia una sesión de QA nueva con el criterio original, la evidencia anterior disponible y una acción concreta.
- Usa como máximo una continuación enfocada y un relevo por revisión de la misma entrega. Después aplica la recuperación técnica existente. Registra el límite, la medida tomada y el motivo.
- Un cierre normal, con herramientas o con texto visible sigue su tratamiento habitual. La política aplica con cualquier ajuste de razonamiento y conserva el modelo, la ventana, el esfuerzo configurado y la salida máxima.

### RNF-001 · Conservar integridad, privacidad y recuperación

- Ejecuta las sesiones y pruebas en Bubblewrap. Conserva el turno único por pasarela, el bloqueo del repositorio y la verificación del HEAD y del estado del original antes de aceptar un resultado.
- Conserva el presupuesto de recuperación y la identidad de la entrega tras la pausa y el reinicio. Un registro anterior sin los nuevos campos sigue siendo utilizable. Las acciones tardías se descartan.
- La aprobación exige QA independiente, un recibo válido y las acciones requeridas. Cuando hay comando efectivo, exige además que la comprobación pase en una copia del original. Solo vigilancia admite omitir el comando.
- El panel sigue en loopback. Valida cualquier referencia a registros por proyecto y ejecución. Sanea los extractos, oculta secretos y trata el contenido dinámico como texto en HTML. Los resúmenes para QA excluyen las notas de desarrollo, el razonamiento interno, los adjuntos y los registros brutos.
