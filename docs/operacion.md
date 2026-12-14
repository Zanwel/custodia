# Operación

## Arquitectura

El supervisor usa la biblioteca estándar de Python y ejecuta procesos externos para Git, el aislamiento, los agentes y las comprobaciones. Puede funcionar en primer plano o como servicio de usuario de systemd (`custodia-local.service`). Consulta el [inicio rápido](../README.md#inicio-rápido) para elegir cómo arrancarlo.

| Módulo | Función |
| --- | --- |
| `custodia` | Orden de línea de comandos e instalación del servicio |
| `core/update.py` | Consulta de la rama principal, actualización de la instalación y reinicio del servicio |
| `core/httpd.py` | Panel en loopback. Rutas permitidas, token por proceso, validación de origen y host |
| `core/office.py` | Proyectos, cola, carriles de trabajo, ciclo de tareas, recuperación y checkpoints |
| `core/reasoning.py` | Selección de esfuerzo por intento, detección de generación prolongada y cobertura de las mediciones |
| `core/spec.py` | Contrato SDD: validación, importación, contexto por tarea y encargo de documentación |
| `core/agents.py` | Claude Code y Codex: órdenes, análisis de eventos y límites de uso |
| `core/sandbox.py`, `core/bridge.py` | Bubblewrap, pasarela de inferencia, vigilante de sesión y pantalla virtual |
| `core/net.py` | Proxy hacia destinos públicos y pasarela de Context7 |
| `core/providers.py` | Detección de modelos locales: perfil de OpenCode, Codex y puertos habituales |
| `core/telemetry.py` | Medición de prefill y decode con `/metrics` o con los tiempos de cada petición |
| `core/stream.py` | Lectura acotada de registros de sesión para el panel |
| `core/legacy.py` | Supervisores externos heredados con `.watch` |
| `web/` | Panel sin dependencias ni servicios remotos |

Los **carriles locales** ejecutan las sesiones de OpenCode, incluida la documentación. El **carril de nube** se ocupa de la documentación con Claude Code o Codex y de las consultas al supervisor de escalado. Puede trabajar en otro proyecto mientras el motor local está ocupado o apagado. El **monitor** comprueba el estado del motor, detecta cambios de configuración, recoge telemetría y mide las esperas.

## Instalación y servicio

Ejecuta las órdenes desde el directorio de Custodia. `./custodia doctor` busca los ejecutables en el `PATH` de la terminal y comprueba que el servidor anuncia el modelo y una ventana suficiente cuando publica ese dato. Comprueba por separado que Bubblewrap funciona en tu equipo y que tienes una sesión iniciada en los agentes de nube que quieras usar. Puedes ejecutar `./custodia test` con el motor apagado.

| Si necesitas… | Usa… |
| --- | --- |
| Ver el arranque en la terminal o trabajar sin systemd | `./custodia serve` y `Ctrl+C` para salir |
| Arrancar en segundo plano con systemd de usuario | `./custodia` inicia la unidad instalada o crea una temporal si aún no la hay. `./custodia install` instala y activa la unidad permanente |
| Comprobar el panel | `./custodia status` consulta el panel en `127.0.0.1:4317`. Si elegiste otro puerto, añade `--port PUERTO` también a las órdenes que contacten con el panel |
| Comprobar qué servicio está activo | `systemctl --user status custodia-local.service` |
| Instalar la pantalla virtual opcional | `./custodia display` descarga paquetes con `apt-get` y los extrae con `dpkg-deb` |
| Retirar el servicio permanente | `./custodia uninstall` detiene la unidad, retira su archivo y el enlace de esta instalación y conserva los datos |

La instalación escribe `~/.config/systemd/user/custodia-local.service` con las rutas de Custodia, Python, la raíz de proyectos y los directorios detectados de OpenCode y Node. Si alguno cambia, comprueba los ejecutables en **Configuración → Diagnóstico** y reinstala el servicio desde la nueva ubicación. Si la orden `custodia` no se encuentra, revisa `~/.local/bin` en tu `PATH` o usa `./custodia`.

Para cambiar de puerto en primer plano, usa por ejemplo `./custodia serve --port 4400`. La instalación permanente guarda el puerto en la unidad. Para cambiarlo, pausa el trabajo y ejecuta `./custodia install --port 4400`. Usa el mismo puerto en las órdenes que contacten con el panel, como `./custodia status --port 4400`. Se admiten puertos del 1024 al 65535.

En WSL2 sin una sesión de systemd de usuario disponible, utiliza el modo en primer plano. Si usas un servicio permanente y quieres mantener el gestor de usuario al cerrar sesión, puedes habilitarlo con `loginctl enable-linger "$USER"`. El servicio necesita que la distribución esté en funcionamiento.

## Actualizar Custodia

Ejecuta `custodia update --check` para ver si hay cambios en [main de GitHub](https://github.com/Zanwel/custodia/tree/main). La consulta descarga los objetos de Git y actualiza la referencia `origin/main`. Puedes hacerla durante una sesión porque conserva los archivos de trabajo y el panel en ejecución.

Para instalar los cambios, ejecuta `custodia update`. Si cambiaste el puerto, indica el mismo que usa el panel, por ejemplo `custodia update --port 4400`. La orden actúa sobre el clon de Custodia al que apunta el ejecutable, incluso cuando la invocas desde otra carpeta.

- **Instalación.** Necesitas un clon en la rama `main` con `origin` apuntando a `Zanwel/custodia` en GitHub por HTTPS o SSH. Custodia solo admite un avance directo de Git. Si tienes commits locales que ya incluyen la última versión, los conserva. Si las ramas han divergido, hay cambios pendientes o una operación de Git en curso, revisa `git status` y el historial antes de reintentar.
- **Sesiones.** Mientras haya trabajo en curso, la actualización se detiene sin interrumpirlo. Pausa la cola y espera al cierre de los turnos para reintentar. Durante la aplicación de cambios y el reinicio se bloquea el inicio de nuevos turnos.
- **Panel.** Si el servicio de usuario está activo, Custodia verifica su proceso y su directorio, lo reinicia tras aplicar los cambios y comprueba que responde. Si estaba detenido, sigue detenido. Si usas `custodia serve`, ciérralo con `Ctrl+C` y vuelve a abrirlo después. Si falla el reinicio, el código ya está actualizado. Comprueba `systemctl --user status custodia-local.service` y los registros con `journalctl --user -u custodia-local.service`.

Si tu versión aún no reconoce `update`, espera a que terminen las sesiones y detén el panel. Desde el clon oficial limpio en `main`, ejecuta una vez `git pull --ff-only origin main` y vuelve a iniciar Custodia.

## Estados de un proyecto

| Estado | Significado |
| --- | --- |
| En pausa | La implementación está detenida. Los proyectos nuevos empiezan así |
| En cola | Autorizado. Espera su turno o un reintento programado |
| En ejecución | Tiene una sesión activa |
| Pausando… | Se ha solicitado la interrupción. Custodia cierra la sesión y guarda el avance antes de liberar el turno |
| Bloqueado | No quedan tareas que puedan avanzar con el orden o las dependencias actuales |
| Completado | Todas las tareas aprobadas, incluida la auditoría cuando corresponda |

La documentación tiene su propio estado y puede estar en marcha mientras la implementación está en pausa. **Empezar a documentar al crear** está marcado inicialmente. En la terminal, `custodia add RUTA --mode spec --agent opencode --prompt "…"` también encola la documentación. Puedes detenerla en la ficha con **Detener**.

Mientras la ficha indica **Deteniendo…**, Custodia está cerrando la sesión. Al volver a **Borrador** puedes documentar de nuevo o retirar la ficha. Si reinicias el servicio durante una parada solicitada, la documentación queda en borrador.

## Cola

La cola persiste en disco. Cada carril libre busca el primer proyecto compatible que tenga trabajo listo y que esté libre. Usa **Subir**, **Bajar** o **Dar prioridad** para cambiar ese orden. En **Configuración → Proyectos locales simultáneos** puedes elegir entre uno y cuatro proyectos. El valor predeterminado es uno. Cada pasarela local atiende una petición de inferencia a la vez.

Los controles de orden mueven únicamente los proyectos de **En espera**, incluida la documentación pendiente. Los proyectos pausados y las sesiones activas conservan su sitio. Custodia reserva el directorio del repositorio durante las operaciones de alta y relectura y durante cada turno, incluida la comprobación y el checkpoint. Si otra instancia de Custodia mantiene esa reserva, el alta o la relectura avisa de la ocupación. El planificador busca otro proyecto sin consumir intentos. El bloqueo es cooperativo y no impide cambios manuales de otros programas.

- En **SDD**, una tarea puede avanzar si todas sus dependencias están verificadas. Mientras otra tarea espera o está bloqueada, el plan puede seguir por una rama independiente.
- En **plan manual**, se atiende la primera tarea pendiente. En **vigilancia**, el agente elige el próximo trabajo a partir del plan del repositorio.
- Si no hay trabajo listo en un proyecto, el carril busca el siguiente. Si un proyecto queda bloqueado, **Si un proyecto se bloquea** permite seguir con el siguiente, que es el valor predeterminado, o pausar los demás proyectos en cola.

La implementación solo entra en la cola cuando la autorizas. Un proyecto documentado puede esperar en pausa todo el tiempo que quieras.

En un plan manual pausado o bloqueado, **Editar criterio** modifica la primera tarea pendiente o bloqueada. Antes de guardar se comprueban su identificador, la versión del criterio, el comando y el texto. Si otra pestaña ya lo cambió, vuelve a abrir el editor para ver la versión actual.

## Ciclo de una tarea

En un plan manual o SDD, una entrega habitual pasa por los siguientes pasos.

1. Custodia da prioridad a una tarea lista con trabajo iniciado. Al abrir una sesión prepara el rol, el objetivo, los criterios, las secciones SDD relevantes y las notas disponibles.
2. OpenCode trabaja en el proyecto dentro de Bubblewrap y termina con un recibo `OK`, `FAIL` o `YIELD`. El recibo favorable requiere comandos ejecutados. Si su formato falla, Custodia puede pedir solo el recibo corregido y conservar la evidencia de esa sesión para el mismo checkpoint, fase y criterio.
3. Custodia ejecuta el comando de la tarea o, en su defecto, el del proyecto, en una copia temporal sin red ni puente. La copia incluye las dependencias locales y puede incluir archivos ignorados por Git. Se excluye `.custodia`.
4. Si hay cambios, Custodia revisa los nombres de los archivos del índice y guarda un checkpoint, por ejemplo `Custodia · T001 · DEV · OK`. También puede guardar trabajo parcial tras una interrupción o un fallo. El checkpoint por sí solo no acredita la aprobación.
5. Una sesión independiente de QA revisa la entrega en otra copia, con su propio HOME y sin las notas de desarrollo. Al cierre, Custodia compara los archivos versionados con el original. Si la copia presenta cambios, descarta el dictamen y abre otra sesión de QA. El revisor puede usar sondas temporales. Después de un resultado favorable sobre la copia intacta, Custodia repite la comprobación y comprueba el estado de Git y el HEAD del original.
6. Si la comprobación posterior al dictamen favorable falla, Custodia la repite una vez en otra copia del original. Si pasa, aprueba la entrega y registra las dos ejecuciones. Si ambas fallan, suma un rechazo para las rondas de recuperación y envía los diagnósticos a corrección (`FIX`). Una corrección verificada vuelve a QA. La aprobación suma el peso de la tarea al progreso.

El porcentaje divide el peso de las tareas terminadas entre el peso total. Incluye las tareas [adoptadas como terminadas](sdd.md#importar-una-especificación-existente) y, en SDD, cuenta la auditoría en el peso total. Si las dos tareas pesan 2 y 1 y QA aprueba la primera, la barra marca 66,67 %. Los tokens pueden seguir aumentando mientras se trabaja en la siguiente entrega. Una vez que QA ha aprobado dos tareas, Custodia estima el tiempo restante con el tiempo de desarrollo y revisión por unidad de peso aprobada durante la ejecución.

En **modo vigilancia**, el agente puede actualizar los documentos de seguimiento. Cada `OK` guarda una unidad de trabajo y `DONE` abre la auditoría de QA. La comprobación automática independiente se ejecuta solo si has indicado un comando. Con un archivo de casillas `- [ ]` y `- [x]`, el porcentaje y el recuento reflejan las marcas de ese documento. Sin casillas el porcentaje queda pendiente hasta completar el proyecto.

## Vigilante de sesión

Custodia estima la actividad de OpenCode a partir del tráfico de su pasarela local y de la CPU de los procesos hijos.

| Estado | Señal | Límite |
| --- | --- | --- |
| Generando | La pasarela recibió datos del servidor en los últimos 8 s | Siguen vigentes los límites de progreso y el relevo adaptativo si está activo |
| Prefill | Petición en curso sin datos recientes, incluso si el servidor ya había empezado a responder | 30 min desde el inicio de la petición |
| Herramienta | Sin petición en curso y con actividad de CPU reciente, por ejemplo durante una compilación | 60 min sin pedir nada al modelo |
| Esperando | Sin petición ni actividad reciente | 15 min desde la última señal de actividad |

Además corta la sesión si no hay acciones nuevas en 40 minutos o si se repite la misma llamada de herramienta ocho veces seguidas. Si OpenCode lleva dos horas sin entregar, Custodia abre una sesión nueva con notas al terminar el siguiente paso de trabajo que no cierre la respuesta. Los estados de la tabla son estimaciones. Para interpretar los tokens de razonamiento, consulta [Generación prolongada](#generación-prolongada).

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

### Razonamiento del modelo local

En **Configuración → Inferencia local → Razonamiento**, elige el ajuste y guarda. **Motor local** muestra esa preferencia global. **Ver sesión** muestra la fase, el nivel solicitado y el motivo del intento concreto. Guardar durante una sesión aplica el cambio al siguiente intento. Puedes adelantarlo con **Pausar** y, cuando figure **En pausa**, **Poner en cola**. Los agentes de nube mantienen su propia configuración.

**Predeterminado del motor** deja la petición intacta en cuanto a razonamiento. Para un nivel fijo, la pasarela envía `reasoning_effort`. Si el perfil de OpenCode declara variantes con ese campo, el selector ofrece los valores reconocidos. Si faltan, se muestra una lista genérica y el servidor puede ignorar o rechazar valores incompatibles. Custodia no modifica el perfil personal.

**Adaptativo** es opcional. Se activa al elegirlo y guardar. Para desactivarlo, guarda un nivel fijo o **Predeterminado del motor**. Al salir se descartan las subidas pendientes. Las configuraciones anteriores conservan su selección. La detección automática del modelo es independiente.

| Durante el trabajo local | Nivel solicitado en Adaptativo |
| --- | --- |
| Desarrollo, corrección y revisión ordinaria | Bajo |
| Dos fallos de entrega en la misma fase o dos rechazos de QA de la misma tarea | Alto para el siguiente intento evaluable de desarrollo o corrección |
| Auditoría final de SDD o vigilancia | Alto en cada revisión final |
| Documentación de OpenCode | Último ajuste convencional guardado o predeterminado si el perfil lo excluye |

Una prueba fallida, un `FAIL` de desarrollo o un `OK` sin cambios cuentan como fallos de entrega. Una corrección que pasa las pruebas conserva los rechazos de QA hasta la aprobación. Una pausa, una desconexión, una rotación de contexto o la falta de recibo conservan una subida pendiente. Tras evaluar el intento en Alto se necesitan dos fallos nuevos para volver a subir.

Si el perfil confirma Bajo pero carece de Alto, se usa Bajo. Si falta Bajo, el motor decide y se desactiva el relevo. Si el servidor rechaza expresamente el parámetro, Custodia aplica la recuperación técnica habitual y delega los intentos posteriores de ese perfil hasta que guardes la configuración o pulses **Detectar modelos**. Un nivel solicitado no garantiza que el motor lo aplique.

#### Generación prolongada

En desarrollo y corrección, Custodia puede interrumpir una petición a partir de **8.192 tokens de razonamiento en Bajo** o **16.384 en Alto**. Son umbrales iniciales por petición. La pasarela exige una medición acumulada fiable durante la generación y descarta el corte ante texto visible, llamadas de herramienta, señales de cierre o datos ambiguos. La duración, la velocidad y los tokens totales por sí solos nunca activan el relevo.

El historial indica el motivo del corte. Custodia cierra la conexión, espera al agente y guarda los cambios en Git. La tarea queda pendiente en la misma fase. El siguiente intento autorizado abre una sesión nueva en Bajo con las notas y una indicación para realizar una acción concreta. Sigue siendo obligatorio superar las comprobaciones y la revisión. Si pulsas **Pausar**, el proyecto espera tu reanudación.

Si el contador llega al terminar el paso, Custodia respeta el resultado. Solo orienta el siguiente intento de recuperación cuando el agente termina sin acciones útiles ni recibo. Ambas vías comparten **una intervención por tarea y versión de criterios**. Se conserva al pausar, reiniciar o cambiar de modelo. Aprobar, modificar los criterios, desbloquear la tarea o terminar una unidad de vigilancia inicia un ciclo nuevo. QA y la auditoría solo observan. La documentación queda fuera del detector.

## Documentación con agentes

Custodia entrega la petición y el contrato [`custodia-sdd/1`](sdd.md) al agente elegido. Si la validación falla, solicita correcciones hasta alcanzar ocho intentos fallidos. Cuando el agente comunica un límite de cuota, Custodia espera hasta un minuto después de la hora de reinicio indicada si está dentro de los próximos siete días. Si falta una hora válida, espera 30 minutos.

En la ficha pulsa **Cambiar de agente** durante la espera o **Documentar** tras detener la sesión. El formulario selecciona al agente anterior si sigue disponible. Si vuelves a la misma sesión de corrección, el agente recibe los errores y las instrucciones adicionales nuevas. Cambiar de proveedor abre otra sesión con el encargo original, las instrucciones acumuladas y el trabajo que ya hay en la carpeta. Elige un agente de nube solo si quieres compartir con él ese contenido.

## Telemetría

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

**Por proyecto** divide el tiempo activo y los tokens generados en intentos cerrados de desarrollo, corrección y QA entre el peso nuevo aprobado durante el mismo período. Incluye intentos fallidos y excluye la documentación y el peso previo a la medición. Sin aprobaciones se muestra un guion. El coste en tokens también requiere datos de todas las peticiones. Los acumulados mezclan los ajustes usados en el proyecto. Para comparar políticas, utiliza [copias independientes](../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento).

## Datos

| Ruta | Contenido |
| --- | --- |
| `.local/projects.json` | Proyectos, tareas, cola, estadísticas y eventos. Se escribe con reemplazo atómico |
| `.local/motor.json` | Configuración del modelo y de la cola. `auto` controla la detección, `reasoning_policy` la política y `reasoning_effort` el nivel convencional |
| `.local/reasoning-rejected.json` | Modelo y servidor que rechazaron el parámetro, si se produjo un rechazo explícito |
| `.local/live.json` y `.local/live-queue.json` | Informes opcionales de las [pruebas con inferencia real](validacion.md#pruebas-con-inferencia-real) |
| `.local/runs/<id>/` | Registros JSONL de cada sesión, salida de pruebas y destinos de red |
| `.local/agents/<id>/` | HOME persistente de cada papel (desarrollo, QA, documentación) y caché |
| `.local/x11` | Pantalla virtual extraída de los paquetes de Ubuntu |
| `<proyecto>/.custodia/notas` | Notas del agente, excluidas de Git |

Por defecto, la raíz de proyectos es la carpeta superior a Custodia. `CUSTODIA_ROOT` cambia esa raíz para las altas nuevas y las rutas relativas. Las fichas existentes guardan rutas absolutas. `CUSTODIA_DATA` cambia la ubicación del registro, la configuración, las sesiones y los registros de ejecución. La pantalla virtual permanece en `.local/x11` dentro de Custodia.

## Copias de seguridad y traslado

1. **Detén el trabajo.** Pausa la implementación de cada proyecto, detén la documentación pendiente y comprueba que no hay sesiones activas. Detén el servicio con `./custodia stop` o usa `Ctrl+C` si lo ejecutas en primer plano. Confirma con `./custodia status` que el panel ha dejado de responder.
2. **Guarda el estado y los repositorios juntos.** Copia el directorio de datos efectivo, que normalmente es `.local`, y cada carpeta de proyecto completa, incluidas `.git`, `.custodia` y las dependencias necesarias sin red. Conserva los permisos y enlaces. Guarda también la versión de Custodia que generó el registro y anota las rutas absolutas, el puerto y las variables de arranque. Los datos pueden incluir instrucciones privadas, registros y sesiones de agentes. Restringe el acceso a la copia.
3. **Restaura antes de arrancar.** Recupera los repositorios en las mismas rutas y el directorio de datos correspondiente a esa copia. Si cambia la ubicación de Custodia, revisa la raíz de proyectos. Cambiar solo `CUSTODIA_ROOT` deja intactas las rutas ya registradas. Volver a añadir un proyecto en otra ruta crea una ficha nueva y no importa su historial de sesiones.
4. **Comprueba la restauración.** Ejecuta `./custodia doctor` y arranca con `./custodia serve` desde el entorno restaurado. Comprueba en el panel las rutas, el estado en pausa, el plan, el progreso y el último checkpoint de cada proyecto. Verifica las sesiones de los agentes de nube por separado si los vas a usar.
5. **Recupera el servicio si lo necesitas.** Cierra el panel en primer plano antes de ejecutar `./custodia install`. El instalador fija `CUSTODIA_ROOT` en la unidad. Si usas `CUSTODIA_DATA` fuera de la ubicación predeterminada, asegúrate de que el servicio de usuario recibe esa variable antes de arrancar. Comprueba de nuevo las fichas antes de poner proyectos en cola.

## Diagnóstico

- En **Actividad → Errores**, localiza el proyecto, su referencia `#id` y la hora del fallo. Custodia conserva los últimos 200 eventos por proyecto y aplica el filtro antes de mostrar los 200 más recientes del conjunto. Pulsa el evento para abrir la ficha.
- **Ver sesión** permite consultar la sesión más reciente. Cada tarea guarda el último resultado, los reintentos, las rondas y las compactaciones.
- Si el porcentaje se mantiene, compara las tareas aprobadas al principio y al final del intervalo. Revisa los eventos de QA, los relevos por compactación y los reintentos. Un recibo en mitad de una línea provoca una petición de corrección. Se piden hasta 900 caracteres y se toleran hasta 2048 en la descripción. Un recibo de éxito sigue exigiendo comandos ejecutados y las comprobaciones correspondientes.
- En `.local/runs/<id>/` se guardan las sesiones `.jsonl`, la salida de las comprobaciones `.check.log`, la de las repeticiones `.retry.check.log` y, si se usó el proxy, los destinos `.net.log`. Actividad muestra el archivo y el diagnóstico de cada ejecución. El diagnóstico de Playwright prioriza el caso, el navegador y la aserción. Para comunicar un fallo basta con indicar la referencia, la hora y el síntoma. Revisa cualquier fragmento que compartas por si contiene información privada.
- Tras una comprobación fallida, Custodia puede conservar `trace.zip` y `error-context.md` del árbol `test-results/` en una carpeta `.artifacts` junto a su registro. El límite es de 16 archivos y 32 MiB por comprobación. Actividad indica el nombre de la carpeta para consultarla localmente.
- Para consultar fallos del servicio, usa `journalctl --user -u custodia-local.service -n 80`. Para comprobar las dependencias y el motor, ejecuta `./custodia doctor`.

## Supervisores externos

Los repositorios con un supervisor propio heredado (`supervision/runner.py` y `.watch/lock`) aparecen en el panel para consultar su progreso. **Lanzar supervisor** y **Detener supervisor** permiten controlar ese proceso con comprobaciones de bloqueo e identidad. Mientras uno de ellos se ejecuta, Custodia no inicia sesiones locales para evitar competir por la GPU.
