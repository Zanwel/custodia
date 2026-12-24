# SPEC-035 · Fallos completos y límites de las comprobaciones

- Identificador: SPEC-035
- Estado: IN_FINAL_REVIEW
- Tipo: Corrección
- Creada: 2026-12-24
- Dependencias: SPEC-032, SPEC-034
- Relacionadas: SPEC-002, SPEC-025
- Incremento: PATCH
- Versión: 3.3.2

## Contexto

Custodia ejecuta el comando de comprobación de cada tarea y, si falla, pide una corrección con un resumen del fallo. Desde SPEC-032, los encargos dicen que Custodia ejecuta «el comando completo» y piden declarar pendiente lo que este cubra. SPEC-025 corta una comprobación tras 60 minutos sin salida o 4 horas en total.

## Problema

El análisis de 19 horas de un proyecto real con la versión 3.3.1 muestra estos fallos:

- `check_diagnostic` describe solo el primer fallo de Playwright. Una suite de 46 minutos falló en 35 pruebas, el modelo recibió una y necesitó cuatro correcciones, que fallaron en 32, 15 y 5 pruebas antes de pasar. Con Vitest no nombra ninguna: resume las últimas líneas, que son recuentos y tiempos.
- Tras el dictamen favorable, esa comprobación se repitió entera aunque el resultado era claro. Falló en 34 pruebas, todas ya fallidas en la primera.
- El encargo no dice que Custodia solo ejecuta lo que incluye el comando. Varias tareas declararon la suite de navegador «pendiente para Custodia» sin que su comando la incluyera. Una rompió así las 35 pruebas y se aprobó. Otra, cuyo criterio pedía dos horas de prueba, se aprobó con 45 segundos.
- Una prueba de resistencia de dos horas por navegador no escribe nada mientras dura y suma casi 5 horas. Custodia la corta siempre, la repite y, en desarrollo, lo trata como un fallo técnico de la sesión. Los agentes de desarrollo no conocen los límites.

Hay dos defectos menores:

- El aviso de tamaño del repositorio conserva como referencia el mayor tamaño avisado. Si el almacén se compacta, no vuelve a avisar hasta superarlo en 1 GiB.
- El historial guarda 200 eventos por proyecto, unas 9 horas de trabajo continuo, y Actividad muestra 200 entre todos. El origen de un problema nocturno ya no está por la mañana.

## Objetivos

- O1. Una corrección conoce todas las pruebas que fallaron.
- O2. Una comprobación larga con un resultado claro no se repite.
- O3. Nadie da por cubierta una prueba que Custodia no ejecuta.
- O4. Una suite con una prueba de varias horas puede terminar, y el agente sabe qué debe cumplir.

## Alcance

- El resumen de una comprobación fallida, su repetición tras el dictamen y el tratamiento de los cortes por tiempo.
- El límite total de una comprobación.
- Los textos de los encargos y las continuaciones sobre el comando, también el que recibe el agente que documenta.
- La referencia del aviso de tamaño, el número de eventos del historial y su consulta en Actividad.

## Fuera de alcance

- El valor de los límites de 60 minutos sin salida y de 15 minutos sin salida ni CPU, el tratamiento de este último, que indica un proceso detenido, y los límites de las sesiones del agente.
- El orden entre revisión y comprobación, los umbrales y la reutilización de evidencia.
- La lectura de otros formatos de pruebas, que conservan el resumen de las últimas líneas.
- La limpieza de datos ya guardados en `.local/`.

## Comportamiento existente relevante

- `sandbox.check` lanza `CheckFailed` con `check_diagnostic` o `CheckUnfinished` si el comando no dio un resultado.
- `Office.check_delivery` repite una vez en QA cualquier `CheckFailed` y, en una revisión ordinaria, cualquier `CheckUnfinished`. En desarrollo, en la auditoría final y en el modo vigilancia, `CheckUnfinished` da `RETRY`.
- El historial recorta cada evento a 420 caracteres, y la continuación de una sesión, la nota a 1800.
- `Office.finish` sustituye la nota de la tarea al terminar cada sesión, así que un relevo pierde el resumen del fallo.
- Playwright presenta con el mismo encabezado las pruebas fallidas y las inestables, que pasaron al reintentar. Solo las separa la lista final.

## Historias de usuario

- HU1. Como responsable, quiero que una corrección ataque todos los fallos a la vez, porque cada vuelta cuesta una suite.
- HU2. Como responsable, quiero que un proyecto con pruebas de varias horas pueda terminar.
- HU3. Como responsable, quiero leer por la mañana lo que pasó durante la noche.

## Requisitos funcionales

- **SPEC-035-FR-001** (MUST) Si el registro de una comprobación fallida contiene pruebas fallidas de Playwright, Vitest o `unittest`, el resumen indica cuántas pruebas distintas fallaron, describe la primera y, si hay más de una, las enumera agrupadas por archivo, con la línea y el proyecto en Playwright y con el nombre en los demás. La enumeración ocupa como máximo 1200 caracteres. Si no caben todas, indica cuántas pruebas faltan de cada archivo y cuántos archivos faltan. En los demás casos el resumen no cambia.
- **SPEC-035-FR-002** (MUST) La descripción de la primera prueba no incluye rutas de adjuntos que el agente no puede leer.
- **SPEC-035-FR-003** (MUST) La sesión que corrige una comprobación fallida recibe la enumeración completa, tanto si es nueva como si continúa otra. La conservan los relevos, las interrupciones y los reinicios de Custodia hasta que la tarea se entrega o falla otra comprobación.
- **SPEC-035-FR-004** (MUST) Tras un dictamen favorable, una comprobación no se repite si se cortó por 60 minutos sin salida o por el límite total, ni si duró 10 minutos o más y fallaron 5 pruebas o más. La tarea pasa a corrección y el historial dice por qué no se repitió. Los demás fallos se repiten una vez, como hasta ahora.
- **SPEC-035-FR-005** (MUST) En cualquier fase y modo, una comprobación que se corta por 60 minutos sin salida o por el límite total se trata como una comprobación fallida que hay que corregir, no como un fallo técnico.
- **SPEC-035-FR-006** (MUST) El motivo de esos dos cortes incluye la última línea que escribió el comando, si la hay.
- **SPEC-035-FR-007** (MUST) El límite total de una comprobación es de 8 horas, también en el texto que recibe el agente que documenta.
- **SPEC-035-FR-008** (MUST) El encargo y las continuaciones de desarrollo y corrección con comando dicen que Custodia solo ejecuta ese comando, que solo pueden quedar pendientes para Custodia las pruebas que incluye y que el agente debe ejecutar las demás si las pide el criterio o puede romperlas su cambio. Le piden que no entregue con una prueba rota por su cambio: debe corregir el código o, si el criterio cambia lo que esa prueba espera, actualizar la prueba. Si la nota enumera todas las pruebas fallidas, dicen que bastan para reproducir el fallo. Si faltan pruebas en la enumeración, lo advierten y dicen cómo buscar las demás. También citan los límites de 15 minutos sin salida ni CPU, 60 minutos sin salida y 8 horas, y piden que una prueba larga escriba su avance al menos cada 5 minutos.
- **SPEC-035-FR-009** (MUST) El encargo y las continuaciones de una revisión ordinaria con comando dicen que la comprobación solo cubre lo que incluye ese comando, que el revisor obtiene la evidencia de lo demás y que una ejecución acortada no demuestra una duración exigida, salvo que el comando incluya la completa.
- **SPEC-035-FR-010** (MUST) Si el almacén de Git mide menos que la referencia del último aviso de tamaño total, la referencia baja a ese tamaño.
- **SPEC-035-FR-011** (MUST) El historial de un proyecto conserva los últimos 1000 eventos. Actividad muestra los 200 más recientes y permite ampliar la lista de 200 en 200 hasta el último conservado.
- **SPEC-035-FR-012** (MUST) La documentación describe estos comportamientos.
- **SPEC-035-FR-013** (MUST) Una prueba de Playwright que la lista final da por inestable o interrumpida no cuenta como fallida ni se describe ni se enumera.

## Requisitos no funcionales

- **SPEC-035-NFR-001** (MUST) Se conservan la CLI, la API, la configuración y el formato del estado.
- **SPEC-035-NFR-002** (MUST) El registro de una comprobación se lee por líneas acotadas y con un máximo de 1000 pruebas en memoria, sea cual sea su tamaño.

## Invariantes

- Ninguna tarea se aprueba sin superar su comprobación y sin el dictamen favorable de QA.
- Una comprobación que no se repite nunca aprueba: siempre pasa a corrección.
- El resumen se limpia de credenciales y secuencias de control antes de guardarse, y el panel lo escapa.

## Casos límite

- La misma prueba falla en dos proyectos de Playwright: cuentan como dos y comparten la línea del archivo.
- Varias pruebas de Playwright se crean en la misma línea: cada una cuenta y la línea aparece una vez, porque la orden que las repite es la misma.
- Una prueba de Playwright falla dentro de un paso: su encabezado añade el paso y la lista final no. Es la misma prueba.
- Un grupo de Vitest tiene el nombre de un archivo: el archivo de la prueba es el primero del encabezado.
- Todas las pruebas de Playwright del registro son inestables o interrumpidas: el resumen es el de las últimas líneas.
- El registro no llega a la lista final de Playwright: cuentan todas las que presenta.
- Varias subpruebas de una prueba de `unittest`: cuentan como una.
- Falla `setUpClass`: cuenta como una prueba de su clase.
- Una suite de Vitest no carga un archivo: cuenta como una prueba y se enumera el archivo.
- El registro contiene fallos de varias herramientas: se cuentan todos.
- Una sola prueba fallida: el resumen no añade enumeración.
- Más de 1000 pruebas fallidas: el resumen indica el recuento de las 1000 primeras con «al menos».
- La comprobación falla en menos de 10 minutos con muchas pruebas: se repite, porque cuesta poco.
- La comprobación termina con un código de 124 o más, o por 15 minutos sin salida ni CPU: se repite como hasta ahora.
- El comando se corta antes de escribir nada: el motivo no cita ninguna línea.
- La comprobación y su repetición fallan en pruebas distintas: la enumeración reúne las de ambas.
- Una corrección falla después por otra causa sin pruebas reconocibles: la enumeración anterior desaparece.

## Escenarios de error

- El fallo era del entorno y no se repitió: la corrección lo reproduce aislado. Si no cambia nada, `NOCHANGE` y las rondas de recuperación lo acotan, como hoy tras dos fallos.
- El modelo ignora los textos: la comprobación, QA y los límites siguen decidiendo.

## Criterios de aceptación

- **SPEC-035-AC-001** (SPEC-035-FR-001, SPEC-035-FR-002, SPEC-035-NFR-002) Given registros con el formato que Playwright, Vitest y `unittest` escriben dentro de `sandbox.check`, con sus colores, con proyectos y sin ellos, con una prueba, varias, 200 archivos y más de 1000 pruebas, When se resumen, Then el recuento, la primera prueba, los archivos, las líneas o los nombres, los proyectos, el límite de 1200 caracteres y lo que falta son correctos, y no aparece `Error Context`. Given un registro sin esos formatos, Then el resumen es el de siempre.
- **SPEC-035-AC-002** (SPEC-035-FR-003) Given una comprobación que falla en 35 pruebas de 8 archivos, When se compone el encargo o la continuación que la corrige, también tras un relevo, una pausa, una entrega sin cambios, un `FAIL` de desarrollo de 2048 caracteres, un fallo técnico o un reinicio, Then contiene los 8 archivos y todas sus líneas. When la tarea se entrega o falla otra comprobación, Then la enumeración anterior desaparece.
- **SPEC-035-AC-003** (SPEC-035-FR-004, SPEC-035-FR-005) Given un dictamen favorable, When la comprobación dura 10 minutos o más y falla en 5 pruebas, o se corta por uno de los dos límites, también en la auditoría final y en el modo vigilancia, Then se ejecuta una vez, la tarea pasa a `FIX` y el historial indica el motivo. When falla en 4 pruebas, dura menos, termina con código 127 o se corta por 15 minutos sin salida ni CPU, Then se trata como hasta ahora.
- **SPEC-035-AC-004** (SPEC-035-FR-005, SPEC-035-FR-006) Given una sesión de desarrollo o de corrección que entrega, When su comprobación se corta por uno de los dos límites, Then la continuación dice que la comprobación falló y cita el límite y la última línea. When termina con código 127, Then sigue siendo un fallo técnico.
- **SPEC-035-AC-005** (SPEC-035-FR-007) Given el código, When se examina el límite total, Then es de 8 horas y lo citan el motivo del corte y el encargo del agente que documenta.
- **SPEC-035-AC-006** (SPEC-035-FR-008, SPEC-035-FR-009) Given encargos y continuaciones de todas las fases y modos, con comando y sin él, When se componen, Then los de desarrollo y corrección con comando incluyen el alcance del comando, qué hacer con una prueba rota y los tres límites, los que llevan una enumeración completa dicen que basta para reproducir el fallo y los que la llevan incompleta, cómo buscar las demás pruebas, los de revisión ordinaria con comando incluyen el alcance de la comprobación, y los demás no incluyen ninguno.
- **SPEC-035-AC-007** (SPEC-035-FR-001, SPEC-035-FR-003, SPEC-035-FR-008) Given el [ensayo sintético](quickstart.md) y un modelo real, When se suman todas las series ejecutadas con el encargo y el guion definitivos, incluidas las de las revisiones y con 10 sesiones o más por caso, Then al menos el 80 % de las de corrección arreglan todas las pruebas de la enumeración y al menos el 80 % de las de desarrollo entregan sin romper la suite que el comando no incluye. El registro de validación incluye esas series, las anteriores con otro texto o guion, que no cuentan, y una serie de 5 sesiones por caso con el código anterior.
- **SPEC-035-AC-008** (SPEC-035-FR-010) Given una referencia de 12 GiB y un almacén que baja a 1 GiB, When vuelve a superar 2 GiB, Then se emite el aviso. When baja menos de 1 GiB y vuelve al tamaño anterior, Then no se repite.
- **SPEC-035-AC-009** (SPEC-035-FR-011) Given un proyecto con 1000 eventos, When se registra otro, Then conserva los 1000 más recientes. When se abre Actividad en un navegador de escritorio y en uno de 390 px, Then muestra 200, cada pulsación de «Mostrar más» añade 200 y el botón desaparece al llegar al último.
- **SPEC-035-AC-010** (SPEC-035-FR-012, SPEC-035-NFR-001) Given el cambio completo, When se examinan su diff y la documentación, Then no hay campos nuevos en el estado ni cambios en la CLI, la API o la configuración, y la documentación describe los comportamientos nuevos.
- **SPEC-035-AC-011** (SPEC-035-FR-013, SPEC-035-FR-004) Given un registro de Playwright con reintentos, When hay 2 pruebas fallidas y 8 inestables o interrumpidas, con pasos y sin ellos, Then el resumen cuenta, describe y enumera solo las 2, y la comprobación se repite. When todas son inestables, Then el resumen es el de las últimas líneas.

## Compatibilidad

Los campos `growth_total` y `events` ya existen. Una versión anterior que lea un historial de 1000 eventos lo recorta a 200 en su siguiente evento.

## Aclaraciones

- 2026-12-24. El responsable conoció los fallos y las propuestas, y pidió hacerlo todo: corregir los fallos de Custodia y los límites de las pruebas largas. Los dos defectos menores se incluyen porque figuraban en el mismo informe.
- 2026-12-24. El límite total sube de 4 a 8 horas. El corte por 60 minutos sin salida sigue acotando un comando colgado.
- 2026-12-24. Un corte por tiempo pasa a corrección en todas las fases y modos. Con un límite de 8 horas, reintentar la revisión repetiría además la comprobación entera.
- 2026-12-24. La enumeración viaja en la nota de la tarea, que ya existe, para no añadir campos al estado.
- 2026-12-24. El umbral de 5 pruebas separa un fallo claro de una prueba inestable. En las comprobaciones observadas, las pruebas inestables fallaron de una en una.
- 2026-12-24. La revisión de T003 repitió el ensayo y obtuvo 3 de 5 en cada caso. El encargo pedía ejecutar las pruebas ajenas al comando que el cambio puede romper, pero no decía qué hacer si fallaban, y nada indicaba que la enumeración basta para reproducir el fallo. FR-008 y AC-006 añaden las dos indicaciones. AC-007 exige registrar todas las series.
- 2026-12-24. La indicación sobre la enumeración distingue si está completa. Con pruebas sin citar, decir que basta ocultaría parte del fallo.
- 2026-12-24. AC-007 se decide con la suma de las series del texto definitivo, porque una serie de 5 depende del azar: con un 90 % de aciertos por sesión, dos series seguidas cumplen un mínimo de 4 de 5 en los dos casos el 71 % de las veces. El mínimo sigue siendo el 80 %.
- 2026-12-24. Dos sesiones del ensayo de T003 fallaron por causas ajenas a los encargos y siguen contando como fallos. Una añadió etiquetas tras el recibo, que Custodia resuelve en uso real con una continuación. La otra terminó con el código 143. Su registro no se conservó, así que solo se conoce la causa probable: el encargo viaja en los argumentos de OpenCode, y un `pkill -f` del agente con el texto de un comando que figure en él termina su propia sesión. El mecanismo se reprodujo en el aislamiento, sin modelo. Custodia lo reintenta como fallo técnico. Su corrección cambia cómo se lanza OpenCode y queda en el [roadmap](../roadmap.md).

## Suposiciones

- Playwright, Vitest y `unittest` conservan los encabezados con que presentan cada fallo, y Playwright, su lista final.
- 1000 eventos cubren más de un día de trabajo continuo.

## Criterios de éxito

- Una suite larga con muchas pruebas rotas por la misma causa se arregla en una o dos correcciones.
