# SPEC-029 · Panel más claro, velocidades fiables y detección de agentes

- Identificador: SPEC-029
- Estado: IN_FINAL_REVIEW
- Tipo: Funcionalidad
- Creada: 2026-12-22
- Dependencias: SPEC-028
- Relacionadas: ninguna
- Incremento: MINOR
- Versión: 3.2.0

## Contexto

El responsable pidió cuatro mejoras tras instalar la versión 3.1.0: que Custodia detecte Claude Code cuando está instalado, que **Resumen** permita parar y reanudar el proyecto en pantalla, que la telemetría lea mejor las velocidades de Prefill y Decode, y una auditoría del panel con mejoras de diseño a criterio del coordinador. La [investigación](research.md) recoge las evidencias.

## Problema

- **Detección.** El servicio de systemd arranca con el `PATH` que escribió `custodia install`, que solo contiene los directorios de `opencode` y `node` y los del sistema. Claude Code se instala en `~/.local/bin`, así que `shutil.which("claude")` no lo encuentra. El panel dice «No instalado» también cuando falta la sesión iniciada.
- **Control.** `hero()` solo ofrece **Pausar**. Al pausar, `home()` puede cambiar de proyecto en pantalla y no hay forma de reanudar sin abrir la ficha.
- **Velocidades.** Durante la generación, llama.cpp no actualiza en `/metrics` los tokens generados: los suma al terminar cada petición. Decode marca 0 mientras el modelo escribe. Con tiempos por fragmento se muestra la media desde el inicio de la petición, no la velocidad del momento. Prefill no tiene lectura mientras procesa la entrada. Las entradas casi completas en caché (un token en 31 ms) dan cifras de Prefill sin sentido que entran en la media, y sin tiempos del servidor el primer fragmento de rol cuenta como primer token.
- **Diseño.** La [auditoría](research.md#auditoría-del-panel) detecta problemas de jerarquía, legibilidad, accesibilidad y pérdida de estado al refrescar.

## Motivación

Son los fallos que el responsable encuentra al usar el panel a diario.

## Objetivos

- O1. Claude Code, Codex y OpenCode se encuentran en sus ubicaciones de usuario habituales sin reinstalar el servicio.
- O2. El proyecto en pantalla de Resumen se detiene y se reanuda desde ahí y no cambia solo.
- O3. Los medidores muestran la velocidad del momento, distinguen una lectura viva de la última medida y no usan muestras sin significado.
- O4. El panel destaca lo que necesita atención, soporta planes largos y conserva lo que el usuario tenía abierto.

## Alcance

- Búsqueda de ejecutables de los agentes y diagnóstico en Configuración y en el asistente.
- Control del proyecto en Resumen y elección del proyecto en pantalla.
- Cálculo de velocidades en `core/telemetry.py`, `core/sandbox.py` y `/api/telemetry`, y su presentación.
- Diseño de las vistas del panel, en español e inglés, claro y oscuro, móvil y escritorio.

## Fuera de alcance

- Instalar agentes, iniciar su sesión o cambiar su configuración.
- Instalaciones cuyo ejecutable es un lanzador que apunta a otras rutas del hogar (Volta, asdf, mise, Bun y la instalación local antigua de `~/.claude/local`): dentro del aislamiento no funcionarían.
- Estimar velocidades cuando el servidor no da ni tiempos ni recuentos.
- El significado de las acciones, la cola y las autorizaciones.
- La ilustración y la identidad de marca.

## Comportamiento existente relevante

- `agents.available` exige el ejecutable y la carpeta de sesión. `Office` lo calcula al arrancar y en la acción `refresh`.
- `sandbox.agent_mounts` monta el ejecutable resuelto en solo lectura. El `PATH` del agente es fijo y no hereda el del servicio.
- `controls()` decide las acciones de la ficha según el estado. **Poner en cola** es la autorización para implementar.
- La pasarela añade `timings_per_token` solo a modelos `ninfer/`. NInfer publica los mismos contadores que llama.cpp.
- `Activity.count` guarda por proyecto `count`, `total` y `peak` de cada velocidad.
- `refresh()` sustituye el HTML de la vista si cambió, lo que cierra desplegables y quita el foco.

## Historias de usuario

- HU1. Como responsable, quiero que Custodia vea el Claude Code que ya uso, para documentar con él.
- HU2. Como responsable, quiero parar y reanudar desde Resumen, para no buscar la ficha.
- HU3. Como responsable, quiero ver a qué velocidad lee y escribe mi modelo ahora, para saber si va bien.
- HU4. Como responsable, quiero ver de un vistazo qué requiere mi atención y orientarme en un plan de cientos de tareas.

## Requisitos funcionales

### Detección

- **SPEC-029-FR-001** (MUST) Custodia busca Claude Code, Codex y OpenCode en el `PATH` y, si no están, en `~/.local/bin`, `~/.opencode/bin`, `~/.npm-global/bin` y las versiones de Node de `~/.nvm`, la más reciente primero. Node solo se busca, además del `PATH`, en esas versiones de `~/.nvm`. Fuera del `PATH`, se descarta un ejecutable si él, su destino o sus directorios pertenecen a alguien distinto del usuario o `root`, o si otros pueden modificarlos. La escritura del grupo solo se admite para el grupo principal del usuario. El `PATH` del proceso no cambia.
- **SPEC-029-FR-002** (MUST) La búsqueda se repite al arrancar, al pulsar **Comprobar** y al iniciar cada sesión, sin reinstalar el servicio. `doctor` muestra el mismo resultado.
- **SPEC-029-FR-003** (MUST) Configuración, el asistente y el diálogo **Documentar** distinguen «Disponible», «Sin sesión iniciada» (con la orden que hay que ejecutar) y «No instalado».

### Resumen

- **SPEC-029-FR-004** (MUST) La tarjeta principal ofrece la acción de control que corresponde al proyecto en pantalla: **Pausar** si está en cola o en ejecución, **Reanudar** si está en pausa y el usuario ya puso en cola su plan actual, **Poner en cola** si nunca lo hizo, **Reintentar** si está bloqueado, **Detener** o **Documentar** en la fase de documentación, y lanzar o detener un supervisor externo. Mientras se pausa muestra un estado sin acción. Un proyecto completado no la muestra. La ficha usa las mismas etiquetas. Importar una ampliación crea un plan que todavía no se ha puesto en cola.
- **SPEC-029-FR-005** (MUST) Un selector permite elegir el proyecto en pantalla o **Automático**, que conserva el criterio actual. La elección se recuerda en el navegador. Con **Automático**, actuar sobre el proyecto lo mantiene en pantalla hasta recargar o elegir otro. Un proyecto elegido que ya no existe vuelve a **Automático**. El selector no detiene la actualización de la vista.
- **SPEC-029-FR-006** (MUST) Resumen muestra un aviso por cada proyecto bloqueado, por cada documentación fallida y por el motor sin conexión cuando algún proyecto en cola o en ejecución necesita el modelo local, con acceso directo a donde se resuelve. La documentación con agentes de nube no necesita el motor. Sin avisos no ocupa espacio.

### Velocidades

- **SPEC-029-FR-007** (MUST) Durante la generación, Decode es la velocidad de una ventana reciente de la petición, calculada con los recuentos y tiempos acumulados que envía el servidor. La ventana cubre los últimos 2 s de cómputo y retrocede hasta contener al menos 8 tokens y dos puntos. Durante la lectura de la entrada, Prefill se calcula con el progreso que envíe el servidor y la misma ventana de 2 s, que retrocede hasta contener al menos dos puntos. La lectura de la entrada termina con el primer fragmento útil o con el primer token generado. Una lectura es viva mientras su fase está en curso y ha llegado un punto en los últimos 3 s o en el doble del intervalo entre los dos últimos puntos, hasta 60 s. Con varias sesiones locales, el medidor del motor suma las velocidades vivas.
- **SPEC-029-FR-008** (MUST) La pasarela pide tiempos por fragmento y progreso de la entrada a cualquier servidor. Si este rechaza la petición con 400 o 422, la repite una vez sin esos campos. Si así la acepta, no vuelve a pedirlos mientras no cambien el servidor o el modelo. El agente solo recibe la respuesta definitiva.
- **SPEC-029-FR-009** (MUST) Una petición produce lecturas cuando ha procesado al menos 256 tokens nuevos de entrada o generado al menos 16 de salida. Si no llega, se conserva la lectura anterior. Los mismos mínimos se aplican a cada lectura calculada con los contadores de `/metrics`. Cuando el servidor no informa de los tokens, se acepta su velocidad. Las cifras descartadas no entran en medias ni picos.
- **SPEC-029-FR-010** (MUST) Las medias por proyecto y de las últimas peticiones dividen los tokens entre el tiempo de cómputo cuando se conocen. Los acumulados antiguos conservan su media aritmética hasta que haya mediciones nuevas.
- **SPEC-029-FR-011** (MUST) Sin tiempos del servidor, el primer token es el primer fragmento con texto, razonamiento o llamada, y Decode divide los tokens posteriores entre el tiempo del primero al último fragmento útil.
- **SPEC-029-FR-012** (MUST) Cada velocidad indica si es viva y su antigüedad. El panel muestra atenuada la última medida con su antigüedad en texto, resalta con texto la fase en curso y conserva la última lectura de la sesión aunque hayan pasado más de cinco segundos.
- **SPEC-029-FR-013** (MUST) El contador de `/metrics` solo decide la velocidad del momento cuando no hay lecturas vivas de la pasarela y han pasado más de 2,5 s desde la última petición de Custodia. La gráfica registra las lecturas vivas de cualquier fuente y deja huecos cuando no hay actividad.
- **SPEC-029-FR-014** (SHOULD) La escala de cada medidor se ajusta a la velocidad del equipo: el menor tope de una lista fija cuyo 90 % alcanza el pico observado. No baja mientras no cambien el servidor o el modelo. Sin lecturas usa la escala actual.

### Diseño

- **SPEC-029-FR-015** (MUST) La ficha muestra primero las tareas en curso y bloqueadas en un grupo propio, tengan o no hito. Después van las pendientes, agrupadas por hito si los hay, y al final las aprobadas en desplegables, uno por hito o uno solo. Se ven como máximo 40 pendientes contadas en ese orden, y un botón muestra el resto. Un grupo sin filas visibles se oculta. Una búsqueda por identificador o título recorre todas las tareas y abre los desplegables con resultados. Los filtros muestran su recuento.
- **SPEC-029-FR-016** (MUST) Un refresco actualiza la vista aunque el foco esté en un campo de búsqueda y conserva los desplegables abiertos o cerrados por el usuario, el foco del teclado, el texto y el cursor. Solo el formulario de Configuración aplaza el refresco mientras se edita.
- **SPEC-029-FR-017** (MUST) Telemetría resume cada proyecto en una fila con sus velocidades, tokens y tiempo, y deja el detalle en un desplegable. Un proyecto sin mediciones no muestra casillas vacías.
- **SPEC-029-FR-018** (MUST) Actividad agrupa los eventos por día y permite filtrar por proyecto además de por errores.
- **SPEC-029-FR-019** (MUST) Se corrigen los demás hallazgos A-01 a A-12 de la [auditoría](research.md#auditoría-del-panel).

## Requisitos no funcionales

- **SPEC-029-NFR-001** (MUST) El panel no desborda en horizontal a 320, 360, 390 y 1280 px, en los dos idiomas. Todo texto visible pasa por la traducción y todo dato dinámico, por `esc()`.
- **SPEC-029-NFR-002** (MUST) En los temas claro y oscuro, el texto normal alcanza un contraste de 4,5:1 y los controles tienen un foco visible de 3:1. Los controles tienen nombre accesible y el estado no depende solo del color.
- **SPEC-029-NFR-003** (MUST) No cambian las reglas de montaje, el `PATH` de los agentes, las credenciales, el turno único por pasarela ni las validaciones del servidor HTTP. La búsqueda ampliada nunca hace que se monte el hogar, `~/.local`, `~/.npm-global` ni `~/.nvm` enteros.
- **SPEC-029-NFR-004** (MUST) `projects.json` y las respuestas de la API solo ganan campos. Los estados guardados por versiones anteriores se cargan.

## Invariantes

- Custodia no empieza a implementar un proyecto nuevo hasta que el usuario pulsa su acción.
- Una velocidad mostrada procede de una medición. Si no hay ninguna, se muestra un guion.

## Casos límite

- `~/.local/bin/claude` es un enlace a una versión que ya no existe: no se detecta.
- Existen dos versiones de Node con Codex: se usa la más reciente si ninguna está en el `PATH`.
- El servidor repite un recuento o reinicia sus contadores: se descartan los puntos anteriores.
- Una petición genera un solo token con tiempo cero: no produce lectura.
- El proyecto en pantalla se retira o se completa mientras se mira.
- Un plan de 225 tareas con 200 aprobadas.
- El servidor rechaza la petición por otra causa: la repetición también falla y el agente recibe ese segundo error.

## Escenarios de error

- La telemetría no responde: los medidores quedan sin lectura y el resto del panel funciona.
- La acción de control falla: el aviso muestra el motivo y el botón recupera el foco.

## Criterios de aceptación

- **SPEC-029-AC-001** (SPEC-029-FR-001) Given un hogar temporal con ejecutables en las ubicaciones admitidas y un `PATH` del sistema, When se buscan, Then se encuentran, el del `PATH` gana y el orden de Node es de mayor a menor. No se aceptan un enlace roto, un archivo sin permiso de ejecución, un directorio que otros o un grupo ajeno pueden modificar, ni uno de otro usuario. Un `node` en `~/.local/bin` no se usa. `os.environ` no cambia.
- **SPEC-029-AC-002** (SPEC-029-FR-002) Given un servicio con el `PATH` antiguo, When arranca o recibe `refresh` después de instalar Claude Code, Then `/api/state` lo marca disponible, `doctor` también, y la orden de la sesión monta ese ejecutable.
- **SPEC-029-AC-003** (SPEC-029-FR-003) Given cada combinación de ejecutable y carpeta de sesión, When se abre Configuración, el asistente o **Documentar**, Then se leen los tres estados y la orden para iniciar sesión.
- **SPEC-029-AC-004** (SPEC-029-FR-004) Given un proyecto en cada estado, incluidos uno adoptado con tareas hechas que nunca se puso en cola y uno recién ampliado, When se muestra en Resumen, Then aparece la acción indicada (en esos dos, **Poner en cola**) y al pulsarla el servidor recibe la acción correspondiente. Pausar y reanudar se completan sin salir de Resumen.
- **SPEC-029-AC-005** (SPEC-029-FR-005) Given varios proyectos, uno con marcado HTML en el nombre, When se pausa el que está en pantalla con otro en cola, Then sigue en pantalla. When se elige otro y se recarga, Then se conserva. When cambia su estado con el foco en el selector, Then la tarjeta se actualiza. When se retira, Then vuelve a Automático. El marcado se muestra como texto.
- **SPEC-029-AC-006** (SPEC-029-FR-006) Given un proyecto bloqueado con marcado HTML en el nombre, otro con la documentación fallida y el motor caído con un proyecto en cola, When se abre Resumen, Then hay tres avisos con su enlace y el marcado se muestra como texto. Con solo una documentación de nube en cola no hay aviso del motor. Sin esos casos no hay ninguno.
- **SPEC-029-AC-007** (SPEC-029-FR-007) Given un servidor simulado que genera a 100 tok/s y después a 50, When pasan 2 s de cómputo a la nueva velocidad, Then Decode marca 50 y no la media. Given uno que pasa de 10 a 4 tok/s, Then marca 4 tras 2 s. Given eventos de progreso con `timings` y `predicted_n` a 0, uno con 2000 de 8000 tokens en 500 ms y 1000 en caché, Then Prefill marca 2000 y sigue vivo hasta el primer texto. Con un solo punto en los últimos 2 s se usa también el anterior. Con dos sesiones a 40 y 60, el motor marca 100.
- **SPEC-029-AC-008** (SPEC-029-FR-008) Given un servidor que rechaza campos desconocidos con 400, When el agente hace dos peticiones, Then el servidor recibe tres, el agente recibe dos respuestas 200 y la tercera petición no lleva los campos. When cambia el modelo, Then vuelve a pedirlos. Given un servidor que rechaza ambas, Then el agente recibe el segundo error y la petición siguiente vuelve a pedirlos. La repetición conserva `reasoning_effort`.
- **SPEC-029-AC-009** (SPEC-029-FR-009) Given una petición con un token nuevo de entrada en 31 ms y otra con un token de salida en 0 ms, When terminan tras una lectura válida, con `/metrics` y sin él, Then la lectura, la media y el pico no cambian, tampoco pasados 2,5 s.
- **SPEC-029-AC-010** (SPEC-029-FR-010, SPEC-029-NFR-004) Given peticiones de 1000 tokens en 1 s y 9000 en 3 s, When se calcula la media, Then es 2500. Un proyecto guardado sin tokens ni tiempos conserva su media aritmética.
- **SPEC-029-AC-011** (SPEC-029-FR-011) Given un flujo sin tiempos cuyo primer fragmento solo lleva el rol, When termina, Then Prefill usa el instante del primer texto y Decode, el intervalo entre el primer y el último texto.
- **SPEC-029-AC-012** (SPEC-029-FR-012) Given una sesión que ejecuta una herramienta 40 s después de generar, When se consulta la telemetría, Then conserva las dos velocidades, ninguna viva, con su antigüedad, y el panel las muestra atenuadas con el texto de antigüedad. Durante la lectura y la generación, el medidor de la fase lo indica con texto.
- **SPEC-029-AC-013** (SPEC-029-FR-013) Given contadores de salida que solo crecen al terminar, When Custodia genera, Then el medidor del motor y la gráfica muestran la velocidad viva y no cero ni el salto final. Given una petición de otra aplicación, Then usan el contador. Sin actividad, la gráfica tiene un hueco y no una línea a cero.
- **SPEC-029-AC-014** (SPEC-029-FR-014) Given un pico de 70 tok/s, When se dibuja el medidor de Decode, Then el tope es 150. Con 500 es 600 y con 700 es 1200. Sin lecturas es 600.
- **SPEC-029-AC-015** (SPEC-029-FR-015) Given un plan de 225 tareas con 100 aprobadas, con hitos y sin ellos, When se abre la ficha, Then la primera fila es la tarea en curso, hay 40 pendientes visibles, el botón muestra las demás, los recuentos de los filtros suman el plan y la búsqueda encuentra una tarea aprobada por su título.
- **SPEC-029-AC-016** (SPEC-029-FR-016) Given un desplegable abierto, otro cerrado por el usuario, un botón con el foco y, aparte, un texto con el cursor a la mitad del buscador, When cambia el estado y se refresca, Then la vista muestra el estado nuevo y todo lo anterior se conserva.
- **SPEC-029-AC-017** (SPEC-029-FR-017) Given un proyecto con mediciones y otro sin ellas, When se abre Telemetría, Then el primero muestra una fila y su detalle desplegable, y el segundo, «Sin mediciones».
- **SPEC-029-AC-018** (SPEC-029-FR-018) Given eventos de dos días y dos proyectos, When se filtra por uno, Then solo se ven los suyos bajo su día. El filtro se combina con **Errores**.
- **SPEC-029-AC-019** (SPEC-029-FR-019) Given cada hallazgo de la auditoría, When se compara con el panel nuevo, Then su columna de resolución se cumple.
- **SPEC-029-AC-020** (SPEC-029-NFR-001, SPEC-029-NFR-002) Given los recorridos del panel, When se ejecutan en los cuatro anchos y los dos idiomas, Then no hay desbordes, errores ni textos sin traducir. En los dos temas, una comprobación automática da al menos 4,5:1 en los textos y 3:1 en el contorno del foco, todo control visible tiene nombre accesible y todo estado tiene texto.
- **SPEC-029-AC-021** (SPEC-029-NFR-003) Given el diff de la especificación y un hogar temporal con un `node` y un `claude` en `~/.local/bin`, When se compara la orden de aislamiento con la de un `PATH` que ya los contenía, Then ningún montaje abarca el hogar ni las carpetas excluidas, y el `PATH` de `isolated`, `Tunnel.one` y `core/httpd.py` no cambian.

## Compatibilidad

- `/api/telemetry` añade `fresh`, `age` y `phase`. `now`, `source`, `recent` y `live[].speed.streaming` conservan su nombre y su significado. `speed` ya no caduca durante la sesión.
- `stats.inference.prefill` y `decode` ganan `tokens` y `ms`. Una versión anterior los ignora.
- Cada proyecto gana en `projects.json` y `/api/state` el campo opcional `begun`: el usuario ha puesto en cola su plan actual. Sin él, un proyecto con sesiones de desarrollo se considera empezado, salvo que su último plan venga de una ampliación.
- Los servidores que no son NInfer reciben campos opcionales nuevos, con repetición si los rechazan.
- El navegador guarda `custodia.home`. Borrarlo equivale a **Automático**.

## Aclaraciones

- 2026-12-22. Petición del responsable: «Que detecte que claude esta instalado, porque no lo hace. quieo que desde resumen se pueda parar o reanudar el proyecto en pantalla. Quiero que la telemetria lea de forma mejor la velocidad decode y prefill. quiero que audites toda la interfaz del front y mejores el diseño en general a tu criterio». El diseño queda delegado en el coordinador.
- 2026-12-22. «Parar» se interpreta como **Pausar**: conserva la sesión y guarda el avance, como en la ficha.
- 2026-12-22. **Poner en cola** sigue siendo la autorización inicial. **Reanudar** solo sustituye a esa etiqueta cuando el usuario ya autorizó el proyecto antes, y ejecuta la misma acción.
- 2026-12-22. No se necesita ninguna autorización de las que la constitución reserva al responsable: no cambian los permisos de los agentes, la red, las reglas de montaje ni el turno de inferencia. La búsqueda ampliada solo decide qué ejecutable del propio usuario se usa. Un servicio que no encontraba Node montará en solo lectura la versión de `~/.nvm`, como ya hace cuando está en el `PATH`.
- 2026-12-22. Tras la primera revisión, se descarta ampliar el `PATH` del proceso: alcanzaba los montajes y anteponía carpetas del usuario al sistema.
- 2026-12-22. Al implementar, según la segunda revisión: los requisitos de propietario y permisos se aplican solo fuera del `PATH`, que ya decide el usuario (R2-02). Una petición de otra aplicación medida con `/metrics` es una lectura viva durante los 2,5 s siguientes al movimiento del contador, o hasta la muestra siguiente si se movió en la última, y entra en la gráfica (R2-01). Un proyecto sin `begun` viene de una ampliación si su documentación es de tipo `feature` y está validada (R2-03). AC-021 prohíbe los montajes generales en la orden que produce la búsqueda ampliada (R2-04).
- 2026-12-22. «Otros pueden modificarlos», en FR-001, se refiere a los tramos que llevan al ejecutable. Una carpeta con el bit adhesivo, como `/tmp`, impide que otros cambien o sustituyan lo que es del usuario, así que se admite por encima de la carpeta que contiene el ejecutable o un enlace hacia él, donde no se admite.
- 2026-12-22. Vigencia de la aprobación de la especificación: se conserva. «Fuera del `PATH`» en FR-001 incorpora la aclaración que pidió la propia revisión aprobada (R2-02), y las demás aclaraciones precisan cómo se comprueban el requisito y sus criterios sin cambiar qué se acepta, el alcance ni las tareas.
- 2026-12-22. Para cumplir FR-009 con `/metrics`, la media del motor resta las peticiones de Custodia que no llegan a los mínimos: el contador las suma, pero su cómputo no representa la velocidad. Los totales de tokens y tiempo no cambian. Es un detalle de implementación y no afecta a la aprobación.

## Suposiciones

- NInfer ignora o rechaza con 400 o 422 los campos que no conoce. El motor está apagado y no se ha comprobado. La repetición cubre los dos casos.
- Los tiempos del servidor (`predicted_ms`, `prompt_ms`) son de cómputo. Si solo da la velocidad y el recuento, el tiempo se deduce de ambos.

## Criterios de éxito

- Con la instalación actual del responsable, Claude Code aparece disponible tras actualizar y reiniciar, sin reinstalar.
- Mientras el modelo escribe, Decode deja de marcar cero.
