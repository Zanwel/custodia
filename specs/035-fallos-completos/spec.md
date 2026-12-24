# SPEC-035 · Fallos completos y límites de las comprobaciones

- Identificador: SPEC-035
- Estado: CHANGES_REQUESTED
- Tipo: Corrección
- Creada: 2026-12-24
- Dependencias: SPEC-032, SPEC-034
- Relacionadas: SPEC-002, SPEC-025
- Incremento: PATCH
- Versión: pendiente

## Contexto

Custodia ejecuta el comando de comprobación de cada tarea y, si falla, pide una corrección con un resumen del fallo. Desde SPEC-032, los encargos dicen que Custodia ejecuta «el comando completo» y piden declarar pendiente lo que este cubra. SPEC-025 corta una comprobación tras 60 minutos sin salida o 4 horas en total.

## Problema

El análisis de 19 horas de un proyecto real con la versión 3.3.1 muestra estos fallos:

- `check_diagnostic` describe solo el primer fallo de Playwright. Una suite de 46 minutos falló en 35 pruebas, el modelo recibió una y necesitó cuatro correcciones, que fallaron en 32, 15 y 5 pruebas antes de pasar. Con Vitest no nombra ninguna: resume las últimas líneas, que son recuentos y tiempos.
- Tras el dictamen favorable, esa comprobación se repitió entera aunque el resultado era claro. Falló en 34 pruebas, todas ya fallidas en la primera.
- El encargo no dice que Custodia solo ejecuta lo que incluye el comando. Varias tareas declararon la suite de navegador «pendiente para Custodia» sin que su comando la incluyera. Una rompió así las 35 pruebas y se aprobó. Otra, cuyo criterio pedía dos horas de prueba, se aprobó con 45 segundos.
- Una prueba de resistencia de dos horas por navegador no escribe nada mientras dura y suma casi 5 horas. Custodia la corta siempre, la repite y, en desarrollo, lo trata como un fallo técnico de la sesión. Los agentes no conocen los límites.

Hay dos defectos menores:

- El aviso de tamaño del repositorio conserva como referencia el mayor tamaño avisado. Si el almacén se compacta, no vuelve a avisar hasta superarlo en 1 GiB.
- El historial guarda 200 eventos, unas 9 horas de trabajo continuo. El origen de un problema nocturno ya no está por la mañana.

## Objetivos

- O1. Una corrección conoce todas las pruebas que fallaron.
- O2. Una comprobación larga con un resultado claro no se repite.
- O3. Nadie da por cubierta una prueba que Custodia no ejecuta.
- O4. Una suite con una prueba de varias horas puede terminar, y el agente sabe qué debe cumplir.

## Alcance

- El resumen de una comprobación fallida, su repetición tras el dictamen y el tratamiento de los cortes por tiempo.
- El límite total de una comprobación.
- Los textos de los encargos y las continuaciones sobre el comando.
- La referencia del aviso de tamaño y el número de eventos del historial.

## Fuera de alcance

- El límite de 60 minutos sin salida, el de 15 minutos sin salida ni CPU y los de las sesiones del agente.
- El orden entre revisión y comprobación, los umbrales y la reutilización de evidencia.
- Los cortes por tiempo durante la auditoría final y en QA del modo vigilancia, que conservan el reintento técnico.
- La lectura de otros formatos de pruebas, que conservan el resumen de las últimas líneas.
- La limpieza de datos ya guardados en `.local/`.

## Comportamiento existente relevante

- `sandbox.check` lanza `CheckFailed` con `check_diagnostic` o `CheckUnfinished` si el comando no dio un resultado.
- `Office.check_delivery` repite una vez en QA cualquier `CheckFailed` y, en una revisión ordinaria, cualquier `CheckUnfinished`. En desarrollo, `CheckUnfinished` da `RETRY`.
- El historial recorta cada evento a 420 caracteres, y la continuación de una sesión, la nota a 1800.

## Historias de usuario

- HU1. Como responsable, quiero que una corrección ataque todos los fallos a la vez, porque cada vuelta cuesta una suite.
- HU2. Como responsable, quiero que un proyecto con pruebas de varias horas pueda terminar.
- HU3. Como responsable, quiero leer por la mañana lo que pasó durante la noche.

## Requisitos funcionales

- **SPEC-035-FR-001** (MUST) Si el registro de una comprobación fallida contiene pruebas fallidas de Playwright, Vitest o `unittest`, el resumen indica cuántas pruebas distintas fallaron, describe la primera y, si hay más de una, las enumera agrupadas por archivo, con la línea y el proyecto en Playwright y con el nombre en los demás. La enumeración ocupa como máximo 1200 caracteres e indica cuántos archivos faltan si no caben todos. En los demás casos el resumen no cambia.
- **SPEC-035-FR-002** (MUST) La descripción de la primera prueba no incluye rutas de adjuntos que el agente no puede leer.
- **SPEC-035-FR-003** (MUST) La sesión que corrige una comprobación fallida recibe la enumeración completa, tanto si es nueva como si continúa otra.
- **SPEC-035-FR-004** (MUST) Tras un dictamen favorable, una comprobación que duró 10 minutos o más no se repite si fallaron 5 pruebas o más, o si, en una revisión ordinaria, se cortó por 60 minutos sin salida o por el límite total. La tarea pasa a corrección y el historial dice por qué no se repitió. Los demás fallos se repiten una vez, como hasta ahora.
- **SPEC-035-FR-005** (MUST) Si una comprobación de desarrollo o corrección se corta por 60 minutos sin salida o por el límite total, se trata como una comprobación fallida que hay que corregir, no como un fallo técnico.
- **SPEC-035-FR-006** (MUST) El motivo de esos dos cortes incluye la última línea que escribió el comando, si la hay.
- **SPEC-035-FR-007** (MUST) El límite total de una comprobación es de 8 horas.
- **SPEC-035-FR-008** (MUST) El encargo y las continuaciones de desarrollo y corrección con comando dicen que Custodia solo ejecuta ese comando, que el agente debe ejecutar las pruebas que no incluya si las pide el criterio o puede romperlas su cambio, y que no las deje pendientes para Custodia. También citan los límites de 60 minutos sin salida y de 8 horas, y piden que una prueba larga escriba su avance.
- **SPEC-035-FR-009** (MUST) El encargo y las continuaciones de una revisión ordinaria con comando dicen que la comprobación solo cubre lo que incluye ese comando y que una ejecución acortada no demuestra una duración exigida, salvo que el comando incluya la completa.
- **SPEC-035-FR-010** (MUST) Si el almacén de Git mide menos que la referencia del último aviso de tamaño total, la referencia baja a ese tamaño.
- **SPEC-035-FR-011** (MUST) El historial de un proyecto conserva los últimos 1000 eventos.
- **SPEC-035-FR-012** (MUST) La documentación describe estos comportamientos.

## Requisitos no funcionales

- **SPEC-035-NFR-001** (MUST) Se conservan la CLI, la API, la configuración y el formato del estado.
- **SPEC-035-NFR-002** (MUST) El registro de una comprobación se lee por líneas acotadas y con un máximo de 1000 pruebas en memoria, sea cual sea su tamaño.

## Invariantes

- Ninguna tarea se aprueba sin superar su comprobación y sin el dictamen favorable de QA.
- Una comprobación que no se repite nunca aprueba: siempre pasa a corrección.
- El resumen se limpia de credenciales y secuencias de control antes de guardarse, y el panel lo escapa.

## Casos límite

- La misma prueba falla en dos proyectos de Playwright: cuentan como dos y comparten la línea del archivo.
- Una suite de Vitest no carga un archivo: cuenta como una prueba y se enumera el archivo.
- El registro contiene fallos de varias herramientas: se cuentan todos.
- Una sola prueba fallida: el resumen no añade enumeración.
- Más de 1000 pruebas fallidas: el resumen dice «más de 1000».
- La comprobación falla en menos de 10 minutos con muchas pruebas: se repite, porque cuesta poco.
- La comprobación termina con un código de 124 o más, o por 15 minutos sin salida ni CPU: se repite como hasta ahora.
- El comando se corta antes de escribir nada: el motivo no cita ninguna línea.

## Escenarios de error

- El fallo era del entorno y no se repitió: la corrección lo reproduce aislado. Si no cambia nada, `NOCHANGE` y las rondas de recuperación lo acotan, como hoy tras dos fallos.
- El modelo ignora los textos: la comprobación, QA y los límites siguen decidiendo.

## Criterios de aceptación

- **SPEC-035-AC-001** (SPEC-035-FR-001, SPEC-035-FR-002, SPEC-035-NFR-002) Given registros sintéticos con el formato real de Playwright, Vitest y `unittest`, con una prueba, varias, repetidas en dos proyectos, 200 archivos y más de 1000 pruebas, When se resumen, Then el recuento, la primera prueba, los archivos, las líneas o los nombres, los proyectos, el límite de 1200 caracteres y el recuento de lo que falta son correctos, y no aparece `Error Context`. Given un registro sin esos formatos, Then el resumen es el de siempre.
- **SPEC-035-AC-002** (SPEC-035-FR-003) Given una comprobación que falla en 35 pruebas de 8 archivos, When se compone el encargo o la continuación que la corrige, Then contiene los 8 archivos y todas sus líneas.
- **SPEC-035-AC-003** (SPEC-035-FR-004) Given un dictamen favorable y una comprobación de 10 minutos o más, When falla en 5 pruebas o se corta por uno de los dos límites, Then se ejecuta una vez, la tarea pasa a `FIX` y el historial indica el motivo. When falla en 4 pruebas, dura menos, termina con código 127 o se corta por 15 minutos sin salida ni CPU, Then se repite. Given una auditoría final, When se corta por un límite, Then conserva el reintento técnico.
- **SPEC-035-AC-004** (SPEC-035-FR-005, SPEC-035-FR-006) Given una sesión de desarrollo o de corrección que entrega, When su comprobación se corta por uno de los dos límites, Then la continuación dice que la comprobación falló y cita el límite y la última línea. When termina con código 127, Then sigue siendo un fallo técnico.
- **SPEC-035-AC-005** (SPEC-035-FR-007) Given el código, When se examina el límite total, Then es de 8 horas y el motivo del corte lo cita.
- **SPEC-035-AC-006** (SPEC-035-FR-008, SPEC-035-FR-009) Given encargos y continuaciones de todas las fases y modos, con comando y sin él, When se componen, Then los de desarrollo y corrección con comando incluyen el alcance del comando y los límites, los de revisión ordinaria con comando incluyen el alcance de la comprobación, y los demás no incluyen ninguno.
- **SPEC-035-AC-007** (SPEC-035-FR-001, SPEC-035-FR-003, SPEC-035-FR-008) Given el [ensayo sintético](quickstart.md) y un modelo real, When se ejecutan sus 10 sesiones, Then al menos 4 de las 5 de corrección arreglan todas las pruebas de la enumeración y al menos 4 de las 5 de desarrollo entregan sin romper la suite que el comando no incluye.
- **SPEC-035-AC-008** (SPEC-035-FR-010) Given una referencia de 12 GiB y un almacén que baja a 1 GiB, When vuelve a superar 2 GiB, Then se emite el aviso. When baja menos de 1 GiB y vuelve al tamaño anterior, Then no se repite.
- **SPEC-035-AC-009** (SPEC-035-FR-011) Given un proyecto con 1000 eventos, When se registra otro, Then conserva los 1000 más recientes.
- **SPEC-035-AC-010** (SPEC-035-FR-012, SPEC-035-NFR-001) Given el cambio completo, When se examinan su diff y la documentación, Then no hay campos nuevos en el estado ni cambios en la CLI, la API o la configuración, y la documentación describe los comportamientos nuevos.

## Compatibilidad

Los campos `growth_total` y `events` ya existen. Una versión anterior que lea un historial de 1000 eventos lo recorta a 200 en su siguiente evento.

## Aclaraciones

- 2026-12-24. El responsable conoció los fallos y las propuestas, y pidió hacerlo todo: corregir los fallos de Custodia y los límites de las pruebas largas. Los dos defectos menores se incluyen porque figuraban en el mismo informe.
- 2026-12-24. El límite total sube de 4 a 8 horas. El corte por 60 minutos sin salida sigue acotando un comando colgado.
- 2026-12-24. El umbral de 5 pruebas separa un fallo claro de una prueba inestable. En las comprobaciones observadas, las pruebas inestables fallaron de una en una.

## Suposiciones

- Playwright, Vitest y `unittest` conservan los encabezados con que presentan cada fallo.
- 1000 eventos cubren más de un día de trabajo continuo.

## Criterios de éxito

- Una suite larga con muchas pruebas rotas por la misma causa se arregla en una o dos correcciones.
