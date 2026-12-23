# SPEC-032 · Revisión antes de las comprobaciones largas

- Identificador: SPEC-032
- Estado: IN_SPEC_REVIEW
- Tipo: Funcionalidad
- Creada: 2026-12-23
- Dependencias: SPEC-025
- Relacionadas: SPEC-006, SPEC-008, SPEC-009, SPEC-031
- Incremento: MINOR
- Versión: pendiente

## Contexto

El responsable pidió buscar errores y mejoras en la última ejecución real de un proyecto gestionado con pruebas de navegador, del 2026-12-23. Duró 11 horas con Custodia 3.2.2 y un motor local. Esta especificación recoge lo que se midió en sus registros. No los reproduce, porque son privados.

## Problema

| Observación | Medida |
| --- | --- |
| La suite completa se ejecuta varias veces por entrega | 5,2 horas lanzada por los agentes y 2,5 por Custodia. El encargo no dice que Custodia la ejecutará después |
| La comprobación precede a la revisión | Dos entregas pasaron una comprobación de 51 minutos y QA las rechazó en 3 y 4 minutos |
| El agente trabaja mientras corre la suite | 13,5 tok/s frente a 103 tok/s sin ella. Una pasada tuvo 5 fallos por tiempo agotado que no se repitieron con las pruebas aisladas. Las tres comprobaciones de Custodia, sin inferencia simultánea, no tuvieron ninguno |
| QA se detiene en el primer defecto | El segundo rechazo de una tarea se debía a código que no había cambiado desde antes del primero. Cada vuelta costó unas 2 horas |
| QA aprobó un incumplimiento que tenía delante | El criterio prohibía una clave de almacenamiento. El desarrollo la mantuvo por una decisión anterior del proyecto. La búsqueda del revisor mostró la clave y su dictamen afirmó lo contrario |
| El aviso de tamaño del almacén se repite en casi todas las tareas | `growth_warned` se borra al aprobar cada tarea. Con un almacén de más de 2 GiB, el aviso ocupa el historial, que guarda 200 eventos, y habla de un aumento de 0 o 1 MiB |
| Pausar anuncia una medición incompleta | `save_turn` mide las imágenes con la señal de parada ya activa, así que la medición se cancela siempre |

## Objetivos

- O1. Una entrega con una comprobación larga llega a QA sin esperarla, y la comprobación se ejecuta una vez por aprobación en el caso habitual.
- O2. Los agentes saben qué ejecuta Custodia y no repiten la suite completa ni trabajan mientras corre.
- O3. Un rechazo reúne todos los defectos que el revisor puede encontrar en esa entrega.
- O4. El historial no se llena de avisos que no aportan información nueva.

## Alcance

- El orden entre revisión y comprobación en las tareas ordinarias de los planes manuales y SDD.
- El encargo y la continuación de las sesiones locales.
- Los avisos de tamaño del almacén y de imágenes versionadas.

## Fuera de alcance

- Ampliar permisos de los agentes. La lectura de las capturas se trata en una especificación de Seguridad propia.
- El modo vigilancia y la auditoría final, que conservan su orden.
- Impedir por la fuerza que un agente ejecute la suite completa.
- Reducir la segunda ejecución tras un fallo en QA.
- Conservar la lista de defectos cuando una corrección cambia de sesión. Un relevo ya sustituía la nota del rechazo por el motivo del relevo. Queda propuesto en el [roadmap](../roadmap.md).
- Tratar como fallo una comprobación que termina sin resultado en la auditoría final o en el modo vigilancia.
- Reducir el almacén de Git de los proyectos gestionados.

## Comportamiento existente relevante

- Tras un `OK` de desarrollo o corrección, `Office.execute` guarda el checkpoint y ejecuta `check_delivery`. Si pasa, la tarea va a QA con la evidencia `checked`.
- Tras un `OK` de QA, `reusable_check` evita repetir una comprobación de 10 minutos o más. Sin evidencia reutilizable, `check_delivery` la ejecuta sobre una copia limpia, con una segunda oportunidad. Si falla dos veces, la tarea pasa a `FIX` con el resultado `QA_GATE`.
- SPEC-006-FR-010 emite un aviso por tarea y umbral. SPEC-009 describe la medición de imágenes.

## Historias de usuario

- HU1. Como responsable, quiero que un defecto que se ve en minutos no espere a una suite de una hora.
- HU2. Como responsable, quiero que la suite completa se ejecute las veces necesarias y sin competir con el modelo.
- HU3. Como responsable, quiero que cada rechazo permita corregir todo lo que falla, para reducir las vueltas.

## Requisitos funcionales

- **SPEC-032-FR-001** (MUST) Cada proyecto recuerda cuánto duró la última comprobación de cada comando. Dos comandos que solo se diferencian en el identificador de su tarea cuentan como el mismo. Una comprobación superada actualiza la duración. Una fallida solo la actualiza si duró 10 minutos o más. Una que termina sin resultado no la actualiza, porque su duración no es la del comando.
- **SPEC-032-FR-002** (MUST) Una entrega de desarrollo o corrección con recibo `OK` pasa a QA sin ejecutar la comprobación si la duración recordada es de 10 minutos o más. La comprobación se ejecuta tras el dictamen favorable, sobre una copia limpia del mismo commit.
- **SPEC-032-FR-003** (MUST) FR-002 no se aplica si la última comprobación de la tarea falló o terminó sin resultado. En ese caso, la entrega se comprueba antes de la revisión hasta que una comprobación pase. El dato se guarda al terminar cada comprobación y se conserva si el turno se interrumpe después.
- **SPEC-032-FR-004** (MUST) FR-002 no se aplica en el modo vigilancia, en las tareas de auditoría ni en las tareas sin comando.
- **SPEC-032-FR-005** (MUST) El historial indica que la entrega pasa a revisión con la comprobación pendiente y su duración prevista.
- **SPEC-032-FR-006** (MUST) Con un comando de comprobación, el encargo y la continuación de desarrollo y corrección, incluida la corrección de una auditoría, indican que Custodia lo ejecuta completo sobre la entrega. Si dura 10 minutos o más, piden no ejecutarlo entero y usar pruebas focalizadas, también donde otra indicación pida ejecutar la comprobación. Citan la duración solo si se recuerda una de 10 minutos o más. Aclaran que esa ejecución cubre las partes del criterio que piden la suite completa y que la evidencia del agente debe declararla pendiente.
- **SPEC-032-FR-007** (MUST) Cuando la comprobación está pendiente por FR-002, el encargo y la continuación de QA indican que Custodia la ejecutará tras un dictamen favorable y piden pruebas focalizadas, también donde otra indicación pida ejecutar la comprobación.
- **SPEC-032-FR-008** (MUST) El encargo y la continuación de todas las sesiones locales de desarrollo, corrección y QA piden no hacer otro trabajo mientras se ejecutan pruebas de navegador o suites largas, también si OpenCode las pasa a segundo plano. Piden repetir aislado un fallo por tiempo agotado antes de tratarlo como defecto.
- **SPEC-032-FR-009** (MUST) El encargo y la continuación de una QA ordinaria piden revisar todo el criterio antes de emitir `FAIL` y citar en el recibo todos los defectos encontrados, con el más grave primero. Admiten hasta 1800 caracteres para ese recibo e indican que ese límite prevalece sobre cualquier otro.
- **SPEC-032-FR-010** (MUST) El encargo y la continuación de una QA ordinaria piden comprobar con evidencia directa cada prohibición y restricción del criterio. Los de desarrollo, corrección y QA ordinaria indican que el criterio prevalece sobre las decisiones anteriores anotadas en el proyecto.
- **SPEC-032-FR-011** (MUST) El aviso por superar 2 GiB de almacén se emite una vez por proyecto y se repite solo cuando el almacén crece más de otro GiB desde el último aviso de tamaño total, también dentro de una misma tarea. Un aviso que solo se debe al aumento no cuenta como aviso de tamaño total. Si el aumento del punto de control no supera 128 MiB, el texto indica solo el tamaño total. El aviso por aumento conserva su regla. Sustituye a SPEC-006-FR-010 en lo que se refiere al umbral total.
- **SPEC-032-FR-012** (MUST) Una pausa no registra una medición de imágenes incompleta. Los demás motivos de medición incompleta se siguen registrando.
- **SPEC-032-FR-013** (MUST) Una comprobación termina sin resultado si su comando empezó a ejecutarse y supera un límite, acaba con un código de 124 o más o lo interrumpe una señal. En una QA ordinaria cuenta como fallida, sea cual sea su duración: se repite una vez y, si vuelve a fallar, la tarea pasa a corrección con el motivo. Si el comando no llegó a ejecutarse, sigue siendo un fallo técnico. Sustituye en ese caso al resultado que describe SPEC-025.

## Requisitos no funcionales

- **SPEC-032-NFR-001** (MUST) No cambian los permisos, los montajes, la red ni las credenciales de los agentes, ni el turno único de inferencia. No se añaden dependencias.
- **SPEC-032-NFR-002** (MUST) Los campos nuevos del estado son opcionales. Un estado sin ellos o con valores mal formados se carga sin error y se comporta como si faltaran.

## Invariantes

- Ninguna tarea se aprueba sin un dictamen favorable de una revisión independiente y sin que Custodia haya superado el comando de comprobación sobre el contenido aprobado (SPEC-025).
- La duración recordada decide el orden, nunca una aprobación. Solo la evidencia `checked` evita ejecutar una comprobación.

## Casos límite

- Primera entrega de un comando desconocido: se comprueba antes de la revisión, como ahora, y la evidencia se reutiliza en QA.
- La suite deja de ser larga: la siguiente comprobación superada actualiza la duración y se recupera el orden habitual.
- El usuario edita el criterio o el comando: se olvida que la última comprobación falló. Un comando distinto no tiene duración recordada.
- El usuario interrumpe la comprobación o el comando no llega a ejecutarse: no cambia la duración ni cuenta como fallida.
- El criterio pide ejecutar la suite completa: la ejecución de Custodia cubre esa parte.

## Escenarios de error

- La comprobación falla o termina sin resultado tras un dictamen favorable, por ejemplo porque a la entrega le falta un programa y el código es 127: Custodia la repite una vez. Si vuelve a ocurrir, la tarea pasa a corrección con el motivo y sus entregas siguientes se comprueban antes de la revisión.
- La primera comprobación de QA falla y la repetición se interrumpe: el fallo queda anotado. Si la revisión siguiente rechaza, la corrección se comprueba antes de volver a QA.
- La comprobación termina sin resultado durante el desarrollo: sigue siendo un fallo técnico con reintento, que el desarrollador recibe en su sesión.
- Custodia se reinicia con la comprobación pendiente: la tarea sigue en QA sin evidencia, así que la comprobación se ejecuta tras el dictamen.

## Criterios de aceptación

- **SPEC-032-AC-001** (SPEC-032-FR-001) Given dos tareas cuyos comandos solo se diferencian en su identificador, When la primera supera su comprobación, Then la segunda tiene una duración recordada. Given un comando distinto, Then no la tiene. When una comprobación falla antes de 10 minutos o termina sin resultado, Then la duración no cambia. When falla después de 10 minutos, Then cambia.
- **SPEC-032-AC-002** (SPEC-032-FR-002, SPEC-032-FR-005) Given una duración recordada de 51 minutos, When una entrega de desarrollo y otra de corrección terminan con `OK`, Then pasan a QA sin ejecutar la comprobación, sin `checked` y con un evento que cita los 51 minutos. When QA rechaza, Then la comprobación no se ha ejecutado. When QA aprueba, Then se ejecuta una vez sobre una copia limpia del commit y decide el resultado.
- **SPEC-032-AC-003** (SPEC-032-FR-002) Given una duración recordada menor de 10 minutos o ninguna, When termina una entrega, Then se comprueba antes de la revisión.
- **SPEC-032-AC-004** (SPEC-032-FR-003) Given una duración larga y una comprobación que falla dos veces tras un dictamen favorable, When se entrega la corrección, Then se comprueba antes de la revisión y su evidencia se reutiliza tras el dictamen. Given una entrega de desarrollo cuya comprobación falló o terminó sin resultado, When se vuelve a entregar, Then también se comprueba antes. Given un fallo de la primera comprobación de QA y una repetición interrumpida, When la revisión siguiente rechaza y se entrega la corrección, Then se comprueba antes, también si Custodia se reinició. When el usuario edita el criterio, Then se olvida el fallo.
- **SPEC-032-AC-005** (SPEC-032-FR-004) Given una duración larga, When entrega una sesión del modo vigilancia o la corrección de una auditoría, Then se comprueba antes de la revisión. Given una tarea sin comando, Then no hay comprobación ni evento de comprobación pendiente.
- **SPEC-032-AC-006** (SPEC-032-FR-006, SPEC-032-FR-008, SPEC-032-FR-010) Given sesiones de desarrollo y corrección con comando, incluidas la corrección de una auditoría y el modo vigilancia, When se componen el encargo y la continuación, Then contienen las indicaciones de FR-006, FR-008 y la prevalencia del criterio, con la duración solo si se recuerda una de 10 minutos o más. Given esa duración y una continuación por falta de recibo, Then el texto aclara que la petición de ejecutar la comprobación se cumple con pruebas focalizadas. Given una tarea sin comando, Then no anuncian una ejecución de Custodia.
- **SPEC-032-AC-007** (SPEC-032-FR-007, SPEC-032-FR-008) Given una QA con la comprobación pendiente, When se componen el encargo y la continuación, incluidas la causada por falta de recibo y la causada por el límite de salida, Then la anuncian con su duración y piden pruebas focalizadas donde se pida ejecutar la comprobación. Given una QA con evidencia reutilizable, Then muestran solo el aviso de SPEC-025. Given la revisión de una auditoría, Then no muestran ninguno de los dos avisos, y sí la indicación de FR-008.
- **SPEC-032-AC-008** (SPEC-032-FR-009, SPEC-032-FR-010) Given una QA ordinaria, When se componen el encargo y la continuación, Then admiten un `FAIL` de hasta 1800 caracteres, piden revisar todo el criterio, citar todos los defectos y piden comprobar cada prohibición, que prevalece sobre las decisiones del proyecto. Given un `FAIL` de 1800 caracteres, Then la primera sesión de corrección lo recibe entero.
- **SPEC-032-AC-009** (SPEC-032-FR-011) Given un almacén que supera 2 GiB, When varias tareas guardan puntos de control, Then hay un solo aviso y su texto no cita el aumento. When el almacén crece más de otro GiB, también dentro de la misma tarea, Then hay otro. Given un aviso por aumento con el almacén por debajo de 2 GiB, When después los supera, Then hay un aviso de tamaño total. When un punto de control supera los 128 MiB, Then el aviso cita el aumento y el total. Given un almacén de más de 2 GiB que solo crece con avisos por aumento, When supera en más de un GiB el último aviso de tamaño total, Then se cuenta desde ese aviso y no desde los de aumento.
- **SPEC-032-AC-010** (SPEC-032-FR-012) Given una sesión que se pausa con cambios, When se guarda el punto de control, Then el historial no contiene «Medición de imágenes versionadas incompleta». Given una medición que falla sin pausa, Then sí.
- **SPEC-032-AC-011** (SPEC-032-NFR-001, SPEC-032-NFR-002) Given el cambio completo, When se compara con la base, Then no hay diferencias en `core/net.py`, `core/bridge.py` ni `core/agents.py`, y en `core/sandbox.py` solo cambian `check` y su clasificación del resultado. Given un estado sin los campos nuevos y otros con valores mal formados, When se cargan y se ejecuta un turno, Then no hay error y la entrega se comprueba antes de la revisión.
- **SPEC-032-AC-012** (SPEC-032-FR-013) Given una QA ordinaria con dictamen favorable, When la comprobación termina dos veces sin resultado, por un código 127 o por superar un límite, Then se ejecuta dos veces, la tarea pasa a `FIX` con el motivo y la corrección se comprueba antes de la revisión. When la segunda pasa, Then la tarea se aprueba. When el comando no llega a ejecutarse, Then hay un fallo técnico y la tarea sigue en QA.

## Compatibilidad

Se conservan la CLI, la API, la configuración y `custodia-sdd/1`. `projects.json` gana campos opcionales, que `/api/state` incluye como el resto del proyecto. Una versión anterior los ignora. Una tarea en QA con la comprobación pendiente también funciona en la versión anterior, que ejecuta la comprobación cuando falta la evidencia.

## Aclaraciones

- 2026-12-23. El responsable pidió aplicar todas las mejoras propuestas tras el análisis. Esta especificación no necesita otra autorización: no amplía permisos y conserva la verificación independiente.
- 2026-12-23. Se incluyen los avisos de FR-011 y FR-012 porque son defectos pequeños del mismo análisis.
- 2026-12-23. El umbral de 10 minutos es el de SPEC-025 (`REUSE_MIN`), para que «comprobación larga» signifique lo mismo en los dos casos.
- 2026-12-23. La ronda 1 de la revisión detectó que una comprobación aplazada que supera un límite repetiría la revisión hasta bloquear la tarea. Se añade FR-013 y se precisan FR-001, FR-003, FR-006 a FR-009 y FR-011.
- 2026-12-23. La ronda 2 mostró que la duración no distingue ese caso: un código 127 repetía el problema en segundos. FR-013 pasa a depender de si el comando llegó a ejecutarse, lo que exige cambiar `sandbox.check`. No afecta a permisos, montajes ni límites.

## Suposiciones

- Revisar una entrega sin comprobar no debilita la garantía: el dictamen por sí solo no aprueba, y un fallo posterior devuelve la tarea a corrección.
- Un comando que termina sin resultado dos veces seguidas depende de la entrega con más probabilidad que del equipo. Si no es así, la corrección recibe el motivo y puede indicarlo.
- La causa de la lentitud simultánea es el uso compartido de GPU y CPU. No se ha aislado cuál pesa más y el diseño no depende de ello.
- Un modelo local puede ignorar una indicación del encargo. En ese caso se pierde tiempo, no garantías.

## Criterios de éxito

- En el caso medido, los dos rechazos de QA habrían llegado sin las dos comprobaciones de 51 minutos que los precedieron.
