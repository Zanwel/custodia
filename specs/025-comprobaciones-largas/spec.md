# SPEC-025 · Comprobaciones largas sin cortes ni repeticiones

- Identificador: SPEC-025
- Estado: CHANGES_REQUESTED
- Tipo: Funcionalidad
- Creada: 2026-12-22
- Dependencias: ninguna
- Relacionadas: SPEC-002, SPEC-003, SPEC-006, SPEC-008, SPEC-009
- Incremento: MINOR
- Versión: pendiente

## Contexto

Custodia vigila cada sesión de OpenCode y cada comprobación con los límites de [Vigilancia y recuperación](../../docs/architecture/recovery.md#vigilante-de-sesión). Después de cada entrega ejecuta el comando de comprobación en una copia aislada, y lo repite tras un dictamen favorable de QA, como describe la [orquestación](../../docs/architecture/orchestration.md).

Un proyecto gestionado con una suite de navegador de más de 40 minutos ha mostrado que esos límites y esas repeticiones no están pensados para comprobaciones largas. Aquí solo se citan medidas agregadas y anónimas.

## Problema

1. **Se cortan esperas útiles.** `sandbox.run` corta la sesión si pasan 40 minutos sin una acción nueva (`core/sandbox.py:822`), aunque el vigilante sepa que una herramienta está trabajando. OpenCode pasa a segundo plano las órdenes largas y emite `background_wait`, que Custodia ignora. En el caso observado, una sesión que esperaba una suite de 43 minutos se cortó a los 40 y hubo que repetirla entera.
2. **Las comprobaciones tienen un tope de 60 minutos desde el inicio.** `sandbox.check` llama a `run` con `stagnant=3600` y sin lector de eventos, así que la marca de progreso nunca avanza (`core/sandbox.py:930`). La comprobación más larga del proyecto observado pasó de 30 a 44 minutos en ocho etapas. Al superar 60, ninguna entrega de etapa podría aprobarse.
3. **La misma suite se ejecuta hasta cuatro veces sobre el mismo contenido.** La ejecutan el agente de desarrollo, Custodia al recibir la entrega, el revisor y Custodia tras el dictamen. En las 24 horas observadas, las revisiones de etapa ocuparon cerca del 70 % del tiempo.
4. **El encargo induce llamadas que fallan.** `QA_ORDER` pide escribir sondas en `/tmp` (`core/office.py:749`), pero el perfil deniega `external_directory` (`core/sandbox.py:352`): las herramientas de archivos no llegan a `/tmp` y `shell` sí. Además, con el último modelo aparecen llamadas a herramientas inexistentes, como `read.read`. En esas 24 horas falló el 12 % de las llamadas: 48 por permiso y 136 por nombre, de 1.612.

## Motivación

El problema 1 ya cuesta una suite completa por corte. El 2 bloquearía el proyecto observado si su suite sigue creciendo al ritmo actual.

## Objetivos

- O1. Una sesión que espera un trabajo activo no se corta por falta de acciones nuevas.
- O2. Una comprobación que avanza puede durar más de una hora, con un tope conocido.
- O3. Custodia no repite en QA una comprobación larga que ya superó sobre el mismo contenido.
- O4. El encargo indica qué herramienta llega a cada ruta y sus nombres exactos.

## Alcance

- `sandbox.Watchdog`, `sandbox.Reply`, `sandbox.run` y `sandbox.check`.
- La comprobación de `Office.check_delivery` y el registro de su resultado en la tarea.
- El encargo y la continuación de las sesiones locales de implementación y revisión.
- Las pruebas y la documentación de `docs/` que describen esos comportamientos.

## Fuera de alcance

- Ampliar los permisos de los agentes. Permitir `external_directory` exige una especificación de Seguridad según el principio III.7.
- Traducir o corregir las llamadas con nombres inexistentes en la pasarela.
- Los límites de Claude Code y Codex, y las sesiones de documentación y de escalado.
- La configuración de estos límites en el panel, la CLI o la API.
- El tamaño de las suites de los proyectos gestionados, el orden y el peso de sus tareas.
- La forma de ver capturas con `read` fijada por SPEC-009.

## Comportamiento existente relevante

- `Watchdog.check` distingue generando, prefill, herramienta y esperando. Corta a los 60 minutos sin pedir nada al modelo durante una herramienta y a los 15 minutos sin actividad.
- `Reply.feed` releva la sesión al superar dos horas sin entregar (`SESSION_CAP`), al terminar un paso que no cierra la respuesta.
- En QA, `check_delivery` ejecuta el comando solo tras un dictamen `OK` o `DONE` y lo repite una vez en otra copia si falla. Esa repetición, de SPEC-002, se conserva.
- `verify_qa_base` comprueba que el original no cambió durante la revisión.
- La auditoría final y el modo vigilancia siempre ejecutan su comprobación.

## Historias de usuario

- HU1. Como responsable, quiero que una suite larga termine sin que Custodia la corte, para no perder horas de motor.
- HU2. Como responsable, quiero que una suite larga ya superada no se repita sobre el mismo contenido, para que el proyecto avance antes.
- HU3. Como responsable, quiero ver en el historial cuándo se reutilizó una comprobación y cuál, para poder auditarla.

## Requisitos funcionales

- **SPEC-025-FR-001** (MUST) El tiempo en que una sesión de OpenCode está en estado «herramienta» no cuenta para el límite de 40 minutos sin acciones nuevas.
- **SPEC-025-FR-002** (MUST) Mientras OpenCode espera trabajos en segundo plano anunciados con `background_wait`, el límite sin pedir nada al modelo es de 4 horas en lugar de 60 minutos. Al terminar la espera, el límite de 60 minutos se cuenta desde ese momento.
- **SPEC-025-FR-003** (MUST) El tiempo de esa espera no cuenta para el relevo de la sesión a las dos horas.
- **SPEC-025-FR-004** (MUST) Una sesión sin peticiones ni actividad de CPU se corta a los 15 minutos, también durante una espera en segundo plano.
- **SPEC-025-FR-005** (MUST) Una comprobación se corta tras 60 minutos sin salida nueva o tras 4 horas en total, con un motivo distinto para cada caso. Se conserva el corte a los 15 minutos sin salida ni CPU.
- **SPEC-025-FR-006** (MUST) Al superar la comprobación de una entrega de desarrollo o corrección, Custodia guarda en la tarea la evidencia de esa comprobación solo si el contenido comprobado es el del checkpoint resultante.
- **SPEC-025-FR-007** (MUST) Tras un dictamen favorable de una revisión ordinaria, Custodia da por superada la comprobación sin ejecutarla si existe una [evidencia reutilizable](#definición-de-evidencia-reutilizable).
- **SPEC-025-FR-008** (MUST) Si falta cualquiera de las condiciones de la evidencia reutilizable, Custodia ejecuta la comprobación como hasta ahora.
- **SPEC-025-FR-009** (MUST) El historial anota cada reutilización con el registro de la comprobación original y su duración.
- **SPEC-025-FR-010** (SHOULD) Con una evidencia reutilizable, el encargo y la continuación de la revisión informan de que Custodia ya superó el comando completo sobre ese commit y piden pruebas focalizadas en lugar de repetirlo entero.
- **SPEC-025-FR-011** (MUST) El encargo de las sesiones locales de implementación y revisión indica que las herramientas de archivos solo alcanzan `/work` y que para `/tmp` se usa `shell`.
- **SPEC-025-FR-012** (SHOULD) Ese encargo enumera los nombres exactos de las herramientas y pide usarlos sin prefijos.

### Definición de evidencia reutilizable

Una evidencia es reutilizable si se cumplen todas estas condiciones:

1. Pertenece a la misma tarea, que está en revisión ordinaria: ni auditoría final ni modo vigilancia.
2. Su commit es el HEAD actual del proyecto.
3. Coinciden el comando de comprobación, el uso de pantalla virtual y la versión de Custodia.
4. La comprobación original duró al menos 10 minutos.
5. Terminó hace 24 horas como máximo.

## Requisitos no funcionales

- **SPEC-025-NFR-001** (MUST) No cambian los permisos, los montajes, la red ni las credenciales de los agentes y de las comprobaciones.
- **SPEC-025-NFR-002** (MUST) Un estado sin la evidencia o con una evidencia mal formada se carga sin error y se comporta como si no existiera.
- **SPEC-025-NFR-003** (MUST) Un fallo al identificar el contenido comprobado no altera el resultado de la comprobación: solo impide guardar la evidencia.

## Invariantes

- Ninguna tarea se aprueba sin un dictamen favorable de una revisión independiente y sin que Custodia haya superado el comando de comprobación sobre el contenido aprobado.
- Los agentes no pueden crear ni modificar la evidencia: solo la escribe el supervisor.
- Cada espera, cada herramienta y cada comprobación tienen un límite temporal finito, y el trabajo acumulado de una sesión sigue sujeto al relevo de dos horas.

## Casos límite

- El trabajo en segundo plano termina o se cuelga: sin CPU se aplica el límite de 15 minutos.
- El modelo consulta una y otra vez el mismo trabajo: siguen vigentes las ocho llamadas idénticas y los 40 minutos, que cuentan el tiempo de inferencia y de espera sin CPU.
- `background_wait` llega sin trabajos o con otra forma: se ignora.
- La comprobación modifica archivos: lo hace en su copia, que se descarta, y no afecta a la identidad del contenido.
- El usuario modifica el repositorio durante la comprobación: el contenido no coincide con el checkpoint y no hay evidencia.
- La entrega no cambia el contenido versionado, pero sí archivos ignorados por Git: la evidencia no los identifica. Es una limitación aceptada en [Suposiciones](#suposiciones).
- Un proyecto pausado durante días se reanuda en QA: la evidencia ha caducado y la comprobación se ejecuta.

## Escenarios de error

- Git falla al identificar el contenido: la entrega sigue su curso sin evidencia.
- El servicio se reinicia entre el desarrollo y la revisión: la evidencia persiste con la tarea.
- El servicio se reinicia antes de guardar el resultado de desarrollo: la recuperación existente vuelve a verificar la entrega.
- Una comprobación supera un límite: el resultado es un fallo técnico con reintento, como ahora.

## Criterios de aceptación

- **SPEC-025-AC-001** (SPEC-025-FR-001) Given una sesión sin acciones nuevas cuyo proceso consume CPU sin peticiones al modelo, When pasa más tiempo que el límite de falta de acciones, Then la sesión no se corta por ese motivo.
- **SPEC-025-AC-002** (SPEC-025-FR-001) Given una sesión sin acciones nuevas que sigue generando, When pasa el límite de falta de acciones, Then se corta con el motivo actual.
- **SPEC-025-AC-003** (SPEC-025-FR-002) Given un `background_wait` con un trabajo y un proceso que consume CPU, When pasan más de 60 minutos y menos de 4 horas sin peticiones, Then la sesión continúa, también justo después de terminar la espera y antes de la siguiente petición. When pasan más de 4 horas, Then se corta con un motivo que cita ese límite.
- **SPEC-025-AC-004** (SPEC-025-FR-002) Given un `background_wait` seguido de otro evento, o uno sin trabajos, When una herramienta pasa 60 minutos sin peticiones, Then se aplica el límite de 60 minutos.
- **SPEC-025-AC-005** (SPEC-025-FR-003) Given una sesión con 30 minutos de trabajo y una espera de dos horas en segundo plano, When termina un paso que no cierra la respuesta, Then no se releva. Given más de dos horas de trabajo sin contar la espera, Then se releva.
- **SPEC-025-AC-006** (SPEC-025-FR-004) Given un `background_wait` con un trabajo que no consume CPU, When pasan 15 minutos sin peticiones, Then la sesión se corta por falta de actividad.
- **SPEC-025-AC-007** (SPEC-025-FR-005) Given una comprobación que escribe salida de forma periódica, When supera el límite sin salida en tiempo total pero no el total, Then termina con su propio código. Given una que consume CPU sin escribir, When supera el límite sin salida, Then se corta con ese motivo. Given una que escribe sin terminar, When supera el total, Then se corta con el motivo del total.
- **SPEC-025-AC-008** (SPEC-025-FR-006) Given una entrega de desarrollo o de corrección que supera la comprobación, When se guarda el checkpoint con el mismo contenido, Then la tarea conserva commit, comando, pantalla, versión, momento, duración y registro. Given un archivo versionable modificado mientras corre la comprobación, Then la tarea no conserva evidencia.
- **SPEC-025-AC-009** (SPEC-025-FR-007, SPEC-025-FR-009) Given una evidencia reutilizable y un dictamen `OK`, When termina la revisión, Then la tarea queda aprobada, `sandbox.check` no se ejecuta y el historial cita el registro y la duración originales.
- **SPEC-025-AC-010** (SPEC-025-FR-008) Given una evidencia que incumple una sola condición, para cada una de ellas, When QA da un dictamen `OK`, Then `sandbox.check` se ejecuta sobre una copia limpia y decide el resultado.
- **SPEC-025-AC-011** (SPEC-025-FR-008) Given una tarea con evidencia cuyo criterio se edita o cuya siguiente entrega falla, When se inspecciona la tarea, Then la evidencia anterior ya no está.
- **SPEC-025-AC-012** (SPEC-025-FR-010) Given una evidencia reutilizable, When se compone el encargo o la continuación de la revisión, Then ambos la mencionan. Given que no lo es, Then ninguno la menciona.
- **SPEC-025-AC-013** (SPEC-025-FR-011, SPEC-025-FR-012) Given una sesión local de desarrollo, corrección, revisión o auditoría, When se compone su encargo, Then indica el alcance de las herramientas de archivos, el uso de `shell` para `/tmp` y los nombres exactos.
- **SPEC-025-AC-014** (SPEC-025-NFR-001) Given el cambio completo, When se compara con la base, Then no hay diferencias en `sandbox.profile`, `sandbox.isolated` ni `core/net.py`.
- **SPEC-025-AC-015** (SPEC-025-NFR-002) Given un estado sin evidencia y otros con valores de tipo incorrecto, When se cargan y QA da un dictamen `OK`, Then no hay error y la comprobación se ejecuta.
- **SPEC-025-AC-016** (SPEC-025-NFR-003) Given un fallo de Git al identificar el contenido, When la comprobación se supera, Then la entrega pasa a QA sin evidencia.

## Compatibilidad

- CLI, API del panel, configuración y `custodia-sdd/1`: sin cambios.
- Archivos de estado: un campo opcional nuevo en la tarea, descrito en [data-model.md](data-model.md). No requiere migración y una versión anterior lo ignora.
- Los textos del historial incorporan un aviso nuevo. No forman parte de un contrato.

## Aclaraciones

2026-12-22. El responsable pidió preparar esta especificación tras analizar la última ejecución de un proyecto gestionado. La propuesta que aceptó incluía no contar como inactividad una prueba en marcha, reutilizar el resultado de la suite si el commit no ha cambiado y reducir los errores de herramienta. La reutilización es una decisión de producto autorizada con esa respuesta.

2026-12-22. Los errores de permiso se resuelven con el encargo, sin ampliar permisos. No hace falta ninguna autorización adicional.

2026-12-22. El tope de 60 minutos de `sandbox.check` no estaba en la petición. Se incluye porque es el mismo defecto y habría bloqueado el mismo proyecto.

2026-12-22. La reutilización se limita a comprobaciones de 10 minutos o más. Las cortas se siguen repitiendo, porque la segunda ejecución detecta pruebas inestables y cuesta poco.

## Suposiciones

- Los límites de 4 horas, 10 minutos y 24 horas son valores iniciales. Se confirman observando el uso real y se pueden ajustar en otra especificación.
- La limitación de los archivos ignorados por Git es aceptable: entre la entrega y la revisión solo escribe en el original el usuario, y la caducidad acota el riesgo. La caché de herramientas compartida entre papeles tampoco se identifica.
- Los nombres inexistentes proceden del modelo en uso: en los días anteriores observados no hubo ninguno. Que el encargo los reduzca se confirmará con los registros. Por eso FR-012 es SHOULD.

## Criterios de éxito

- Una sesión local que espera una suite activa de más de 40 minutos termina sin corte.
- En una etapa cuya suite dura más de 10 minutos, Custodia ejecuta el comando completo una vez por contenido entregado, en lugar de dos.
