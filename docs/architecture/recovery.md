# Vigilancia y recuperación

## Vigilante de sesión

Custodia estima la actividad de OpenCode a partir del tráfico de su pasarela local y de la CPU de sus herramientas. Omite el consumo del propio proceso `opencode`, que tiene picos aunque no trabaje, y suma el de los procesos hijos ya terminados.

| Estado | Señal | Límite |
| --- | --- | --- |
| Generando | La pasarela recibió datos del servidor en los últimos 8 s | Siguen vigentes los límites de progreso y el relevo adaptativo si está activo |
| Prefill | Petición en curso sin datos recientes, incluso si el servidor ya había empezado a responder | 30 min desde el inicio de la petición |
| Herramienta | Sin petición en curso y con actividad de CPU reciente, por ejemplo durante una compilación | 60 min sin pedir nada al modelo, o 4 h si OpenCode espera un trabajo en segundo plano |
| Esperando | Sin petición ni actividad reciente | 15 min desde la última señal de actividad |

Además corta la sesión si no hay acciones nuevas en 40 minutos o si se repite la misma llamada de herramienta ocho veces seguidas. El tiempo en estado «herramienta» no cuenta para esos 40 minutos. Si OpenCode lleva dos horas sin entregar, Custodia abre una sesión nueva con notas al terminar el siguiente paso de trabajo que no cierre la respuesta. Las esperas en segundo plano no cuentan en esas dos horas. Los estados de la tabla son estimaciones. Para interpretar los tokens de razonamiento, consulta [Generación prolongada](reasoning.md#generación-prolongada).

OpenCode pasa a segundo plano las órdenes largas y lo anuncia con el evento `background_wait`. Mientras el trabajo consuma CPU, la sesión puede esperarlo hasta 4 horas. Si deja de consumirla, se aplica el límite de 15 minutos. Si lo último que emitió la sesión es un recibo, la espera conserva los límites de 40 y 60 minutos.

La comprobación independiente tiene sus propios límites, porque no usa el modelo ni emite acciones.

| Situación de la comprobación | Límite |
| --- | --- |
| Sin salida ni CPU | 15 min |
| Con CPU, pero sin salida nueva | 60 min |
| Duración total | 8 h |

Usa comandos que escriban su avance: una orden que termina en `| tail` no muestra nada hasta el final y una suite larga puede agotar los 60 minutos sin salida. Lo mismo ocurre con una sola prueba de varias horas, porque muchas herramientas no escriben nada hasta que termina.

### Comprobación sin resultado

Una comprobación termina sin resultado (`sandbox.CheckUnfinished`) si su comando empezó a ejecutarse y superó un límite, acabó con un código de 124 o más, como el 127 de un programa que falta, o lo interrumpió una señal. `sandbox.check` lo sabe porque el aislamiento escribe una marca justo antes del comando.

| Situación | Resultado |
| --- | --- |
| Superó los 60 minutos sin salida nueva o la duración total, en cualquier fase y modo | Cuenta como fallida y no se repite, porque el comando o sus pruebas deben cambiar. Tras un dictamen favorable, la tarea pasa a corrección. En desarrollo o corrección, continúa la misma sesión. El motivo cita el límite y la última línea del registro, salvo que ocupe más de 8 KB |
| Sin resultado por otra causa, durante el desarrollo o la corrección | Fallo técnico. Se reintenta en la misma sesión, con el motivo |
| Sin resultado por otra causa, tras el dictamen favorable de una QA ordinaria | Cuenta como fallida. Se repite una vez y, si vuelve a ocurrir, la tarea pasa a corrección. Reintentar la revisión no serviría, porque QA no puede corregir la entrega |
| Sin resultado por otra causa, en la auditoría final o en el modo vigilancia | Fallo técnico con reintento |
| El comando no llegó a ejecutarse, por ejemplo porque Bubblewrap no arrancó | Fallo técnico con reintento, en todas las fases |

## Recuperación

La recuperación de las tareas de implementación es progresiva.

1. **Continuación de la sesión.** Si se conserva el identificador, Custodia puede pedir hasta tres correcciones por falta de recibo, comprobación fallida, `OK` sin cambios, `FAIL` de desarrollo o error técnico. Al tercer error idéntico cambia de sesión.
2. **Sesión nueva** con las notas del agente (`.custodia/notas/<tarea>.md`) y un resumen automático de la anterior cuando están disponibles. El relevo de la misma entrega, fase y criterio incluye el checkpoint, el motivo del relevo y los resultados observados de los comandos recientes. Cuando OpenCode omite el código de salida, el resultado figura como desconocido. QA mantiene un contexto separado.
3. **Ronda de recuperación.** Se activa con tres [relevos sin avance](#relevos-sin-avance), cuatro fallos de entrega o comprobación, cuatro rechazos de QA, diez reintentos técnicos o cuatro repeticiones del mismo error. Las esperas sucesivas son de 10 min, 30 min y 2 h. El nuevo encargo pide partir de las notas y avanzar en pasos pequeños y verificables.
4. **Supervisor de escalado** (opcional, desactivado por defecto). Si lo activas y está disponible, Custodia puede consultar una vez por tarea a Claude Code o Codex al entrar en recuperación. El agente recibe el error y las notas, puede examinar el repositorio y corregir la especificación, y deja recomendaciones en las notas. Esta consulta consume cuota de tu cuenta. Si desactivas el supervisor o eliges otro, la consulta que siguiera en cola se retira y la tarea vuelve al agente local. La que ya está en ejecución termina.
5. **Bloqueo.** Si la tarea vuelve a alcanzar un límite después de la tercera ronda, queda bloqueada. También la bloquean [tres descartes seguidos](#cambios-en-la-copia-de-revisión) de la revisión de QA. En SDD pueden continuar las tareas independientes. Una corrección que vuelve a QA conserva las rondas consumidas hasta que QA la apruebe. **Desbloquear** reinicia el contador. Si todo el proyecto estaba bloqueado, queda en pausa hasta que lo pongas en cola.

El historial anuncia una guía disponible si el supervisor deja contenido nuevo bajo `## Guía del supervisor` en las notas de la tarea. Si agota su cuota, el siguiente intento local espera hasta un minuto después del reinicio indicado o 30 minutos si se desconoce. Un error técnico o una respuesta sin guía nueva suponen 10 minutos de espera. Una interrupción conserva la pausa solicitada y evita repetir automáticamente la consulta de nube. Un fallo que requiere intervención bloquea la tarea.

La cola muestra la hora del siguiente reintento solo cuando todas las tareas con sus dependencias satisfechas están esperando. **Reintentar ahora** adelanta las esperas del proyecto y conserva las rondas consumidas.

Los fallos técnicos generan esperas de 10 s a 5 min. Si un reintento técnico de implementación coincide con una comprobación fallida del motor, se registra el incidente sin sumar un reintento técnico a la tarea.

Si una respuesta interactiva de QA o de auditoría termina explícitamente por límite de salida sin texto visible ni llamadas de herramienta, Custodia orienta la continuación hacia una comprobación concreta. Si ocurre otra vez sobre la misma entrega, abre una sesión nueva con un resumen de la actividad observada. Los siguientes incidentes siguen el reintento técnico. El historial registra la medida y la pausa o el reinicio conservan las medidas consumidas.

Algunos fallos requieren intervención directa. Si falta el repositorio, el HEAD cambió fuera de Custodia o aparecen cambios en el original antes de QA o durante la revisión, comprueba la carpeta, el historial y los cambios pendientes antes de reintentar.

Custodia no adopta por su cuenta un commit ajeno: bloquea la tarea y avisa. Al pulsar **Reintentar**, `Office.adopt_head` continúa desde el HEAD actual y anota en el historial los dos commits. En SDD vuelve a leer antes la especificación, como **Releer especificación**. Si no es válida, muestra los errores y el proyecto sigue bloqueado.

### Relevos sin avance

Un relevo es una sesión que termina sin entregar. Los relevos seguidos sin avance se cuentan en `stalls`, y el tercero abre una ronda de recuperación.

| Resultado | Cuenta como avance |
| --- | --- |
| `ROTATE`, por contexto | Cualquier cambio guardado |
| `YIELD`, sin comando de comprobación | Cualquier cambio guardado |
| `YIELD` de desarrollo o corrección, con comando | Un cambio que no sea solo de [seguimiento](#cambios-en-la-copia-de-revisión): código, pruebas, configuración, o un archivo nuevo, borrado, sustituido por un enlace o con otro permiso de ejecución |

Así, un agente que en cada sesión solo añade unas líneas a su evidencia no puede repetir las mismas pruebas sin límite. Los cambios se guardan igualmente. Una cadena que crea un archivo o modifica código en cada relevo sigue contando como avance.

Tras un `YIELD` sin avance, la nota de la tarea avisa a la sesión siguiente de que ese relevo no cambió código ni pruebas. Si hay trabajo guardado, le pide entregar con `OK` si el criterio está cumplido. El aviso se conserva al abrir una ronda y lo sustituye el resultado del turno siguiente. El historial muestra la nota original del agente.

### Cambios en la copia de revisión

La revisión de QA trabaja en una copia que se descarta. Al terminar, Custodia compara con el original todos los archivos versionados y clasifica cada diferencia.

| Diferencia | Clase | Efecto |
| --- | --- | --- |
| Cambio de contenido de un documento (`.md`, `.markdown`, `.rst`, `.adoc`) o de una imagen (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`), con el comando de comprobación definido | Seguimiento | El dictamen `OK` o `FAIL` se conserva y los cambios se descartan. La comprobación corre en una copia limpia del original. El historial anota cuántos archivos de seguimiento tocó la revisión |
| Cualquier otra: código, pruebas, configuración, `.txt`, un archivo borrado, sustituido por un enlace o con otro permiso de ejecución, o cualquier cambio si la entrega no tiene comando de comprobación | Producto o pruebas | Se descarta el dictamen y se abre una revisión limpia |

Un dictamen descartado se anota en el historial con el dictamen que se perdió, el total de archivos y hasta cinco rutas, con las de producto o pruebas primero y recortadas por la izquierda. La revisión siguiente recibe esas rutas y la orden de no modificarlas, pero no el dictamen descartado, para que no condicione su criterio. Una sesión sin recibo que modificó código o pruebas también cuenta como descarte. El encargo de QA prohíbe modificar archivos versionados, incluidos los relevos y las notas que las instrucciones del proyecto pidan actualizar. Esa orden prevalece sobre esas instrucciones.

Custodia cuenta los descartes consecutivos de una misma entrega en el campo opcional `dirty` de la tarea. Al tercero bloquea la tarea sin programar rondas de recuperación: el motivo nombra la causa, el número de descartes y las últimas rutas, y las tareas independientes pueden continuar. El contador se reinicia con un dictamen utilizable (`OK`, `DONE`, `FAIL` o un fallo de la comprobación), con otro HEAD, criterio o comando, y al usar **Desbloquear** o **Reanudar** sobre la tarea. **Desbloquear** y **Reanudar** vacían además la nota de una tarea bloqueada por descartes. Los resultados sin dictamen ni cambios de producto, como una sesión sin recibo, no suman ni reinician. Un estado anterior sin el campo se carga sin migración.

### Contexto

OpenCode puede compactar la conversación y continuar en la misma sesión. Custodia estima que hubo una compactación si, entre eventos `step_finish`, el tamaño informado cae más del 40 % y el valor anterior superaba 4.096 tokens. Una caída menor podría pasar inadvertida y una reducción por otra causa podría contarse. Custodia releva al agente al detectar cuatro caídas en una ejecución, si OpenCode comunica un error de compactación o si un paso termina sin cerrar la respuesta y alcanza el 90 % de la ventana.

Con detección automática, Custodia consulta `/v1/models`. Si el servidor omite la ventana, se usa el valor del perfil de OpenCode o el predeterminado. Con la detección desactivada se usa la ventana que guardaste en **Inferencia local**.

### Interrupciones y reinicios

Para apagar NInfer sin dejar trabajo autorizado para el siguiente arranque, sigue estos pasos.

1. Pulsa **Pausar** en Resumen o en la ficha de cada proyecto en ejecución o en cola. También puedes usar `custodia pause ID`. Si se está generando una especificación, pulsa **Detener** en la ficha de documentación.
2. Espera a que termine **Pausando…** y comprueba **En pausa**. La pasarela cierra la conexión local incluso durante la espera del primer token. El motor decide cuándo libera sus recursos. Custodia deja terminar el guardado del checkpoint. La pausa impide que se lance un escalado pendiente de ese proyecto.
3. Apaga el motor. Puedes dejar el panel abierto. Al volver, comprueba el estado en **Configuración → Diagnóstico → Comprobar** y usa **Reanudar** o `custodia queue ID` cuando quieras continuar.

**Apagar solo el motor conserva la cola.** Si el motor no responde, el monitor espacia las comprobaciones hasta dos minutos. El trabajo local en cola puede reanudarse solo cuando el motor vuelva a estar disponible. La documentación y el escalado con agentes de nube pueden continuar con NInfer apagado.

Una pausa solicitada no suma un fallo. Si se corta una prueba, la entrega queda pendiente de verificación. Custodia intenta continuar la sesión de OpenCode si conserva el identificador de reanudación. Si falta, abre otra sesión con el estado disponible.

Al reiniciar el servicio o el equipo, Custodia respeta las pausas guardadas y devuelve a la cola el trabajo interrumpido que seguía autorizado. Puede reconocer un checkpoint de desarrollo guardado justo antes del corte por su padre y su etiqueta. Tras una caída abrupta revisa el último checkpoint y el historial antes de asumir que se guardó toda la sesión.

### Ampliaciones interrumpidas

Durante una ampliación el proyecto conserva su plan, y `doc.previous` guarda la documentación y el commit anteriores.

- Si Custodia se reinicia durante una sesión, la documentación vuelve a la cola y `doc.review` indica si toca la primera pasada o el repaso.
- Si el corte llega entre el commit de la documentación y la importación, la siguiente sesión repasa de nuevo y la importa.
- `discard` puede repetirse tras un corte: guarda los cambios sin confirmar en `git stash`, deshace los commits de documentación con otro commit y restaura la ficha. Nunca reescribe el historial.

## Flujo de recuperación

Los diagramas reflejan `Office.finish`, `Office.escalate`, `Office.settle` y `Office.recover` en `core/office.py`. Los umbrales proceden de `LIMITS`, `ROUNDS` y `DIRTY_LIMIT`. Los números de las tablas anteriores son la referencia. Si el código cambia, el código prevalece.

### Después de cada sesión

```mermaid
flowchart TD
    fin["Office.finish<br/>resultado de la sesión"] --> tipo{"Resultado"}
    tipo -->|"OK o DONE"| ok["Reinicia contadores<br/>DEV pasa a QA o QA aprueba"]
    tipo -->|"STOP"| stop["Conserva la sesión<br/>no suma fallo"]
    tipo -->|"YIELD, ROTATE o REFOCUS"| nueva["Sesión nueva con notas<br/>stalls aumenta si no hubo avance"]
    tipo -->|"FAIL o QA_GATE en QA"| corr["qa aumenta<br/>pasa a FIX con sesión nueva"]
    tipo -->|"HALT"| halt["Tarea bloqueada<br/>requiere revisión"]
    tipo -->|"QA_DIRTY"| sucia["dirty aumenta"]
    sucia -->|"al tercer descarte"| halt
    sucia -->|"antes"| fallo
    tipo -->|"SILENT, RETRY, GATE, NOCHANGE o FAIL de desarrollo"| fallo["Suma retries o failures<br/>follow: continuar la sesión"]
    fallo --> same{"nudges menor que 3<br/>y same menor que 3"}
    same -->|"sí"| cont["Misma sesión con corrección"]
    same -->|"no"| nueva
    nueva --> lim
    corr --> lim
    cont --> lim
    lim{"stalls 3, failures 4, qa 4,<br/>retries 10 o same 4"} -->|"alcanzado"| esc["Office.escalate"]
    lim -->|"no"| set["Office.settle"]
    esc --> set
```

### Rondas de recuperación

```mermaid
flowchart TD
    esc["Office.escalate<br/>reinicia contadores y sesión"] --> r{"rounds al menos 3"}
    r -->|"sí"| bloq["Tarea bloqueada<br/>continúan las independientes"]
    r -->|"no"| sub["rounds aumenta<br/>reason RECOVERY"]
    sub --> h{"Supervisor activo, disponible<br/>y sin consulta previa"}
    h -->|"sí"| asis["assist en cola<br/>Office.assist en el carril de nube"]
    h -->|"no"| espera["Espera ROUNDS<br/>10 min, 30 min o 2 h"]
    asis --> fin["finish_assist<br/>guía, cuota agotada o fallo técnico"]
    fin -->|"guía lista"| local["Reintento local"]
    fin -->|"LIMIT"| cuota["Espera hasta la hora de reinicio<br/>quota_retry"]
    fin -->|"fallo o sin guía"| e10["Espera de 10 min"]
    cuota --> local
    e10 --> local
    espera --> local
```

### Tras un corte

```mermaid
flowchart TD
    ini["Office.__init__<br/>lee projects.json"] --> d["Documentación en ejecución<br/>vuelve a la cola"]
    ini --> a["Escalado en ejecución<br/>queda detenido"]
    ini --> p{"Proyecto en ejecución"}
    p -->|"pausa solicitada"| pausa["Estado paused"]
    p -->|"sin pausa"| cola["Estado queued<br/>tareas running pasan a pending"]
    cola --> rec["Office.recover"]
    rec --> h{"HEAD distinto y fase no QA"}
    h -->|"etiqueta Custodia · tarea · fase y padre igual a la base"| adopt["Adopta el checkpoint<br/>wip y nota de nueva verificación"]
    h -->|"en otro caso"| nada["No cambia el HEAD registrado"]
```

El vigilante de sesión de la primera tabla es `sandbox.Watchdog` y se ejecuta dentro de `sandbox.run`. El detector de compactación y el relevo por tiempo (`SESSION_CAP`) están en `core/sandbox.py`.
