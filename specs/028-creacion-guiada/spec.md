# SPEC-028 · Creación guiada y documentación sin decisiones abiertas

- Identificador: SPEC-028
- Estado: IN_PROGRESS
- Tipo: Funcionalidad
- Creada: 2026-12-22
- Dependencias: SPEC-027
- Relacionadas: SPEC-008, SPEC-024
- Incremento: MINOR
- Versión: pendiente

## Contexto

En el modo **Documentar con un agente**, Claude Code, Codex u OpenCode escribe una especificación [`custodia-sdd/1`](../../docs/reference/managed-sdd-contract.md) y un modelo local la implementa tarea a tarea. El modelo local es menos capaz: rinde bien si cada tarea dice exactamente qué hacer y falla cuando tiene que decidir.

## Problema

1. El alta mezcla tres modos, dos ubicaciones y tres agentes en un único formulario. No distingue entre empezar un proyecto y ampliar uno que ya funciona.
2. El encargo de `spec.authoring_prompt` (`core/spec.py`) es el mismo para una carpeta vacía y para un repositorio con código: «documentar por completo el proyecto descrito abajo». No informa del modelo que implementará, de su ventana, de lo que verá en cada sesión ni del estado del repositorio.
3. Un proyecto que ya superó la documentación no admite otra: `document` exige `stage == "docs"` (`Office.project_action`). Para añadir una funcionalidad hay que editar la especificación a mano.
4. `spec.validate` comprueba la estructura, no el detalle. Una tarea con la sección «Hacer.» y sin archivos ni prueba propia es válida, y el modelo local tiene que inventar el resto.
5. El encargo del implementador recorta las secciones citadas a 9.000 caracteres (`spec.context`) aunque el modelo tenga una ventana de 262.144 tokens. Además, `spec.sections` da por terminada una sección ante una línea `# comentario` dentro de un bloque de código, así que el implementador pierde el resto sin aviso.
6. El agente que documenta puede modificar código del producto y el checkpoint lo guarda sin comprobarlo.
7. El manifiesto declara hitos, pero Custodia los descarta y el panel no muestra el avance de cada uno.

## Motivación

El responsable quiere que un modelo de frontera deje la documentación tan cerrada que el modelo local no decida nada, tanto en proyectos nuevos como en ampliaciones, y que Custodia pueda seguir el progreso.

## Objetivos

- O1. Dos puntos de partida claros: proyecto nuevo y ampliación de uno existente.
- O2. El agente que documenta recibe todo lo que Custodia sabe del implementador, del repositorio y del plan.
- O3. Custodia rechaza la documentación con huecos de decisión que pueda detectar y pide un repaso de los que no.
- O4. Una ampliación conserva el trabajo aprobado y el código existente.
- O5. El avance se ve por hitos.

## Alcance

- El asistente de alta del panel, la ficha del proyecto y su ayuda.
- Las acciones `create`, `inspect`, la nueva `extend` y la nueva `discard`.
- El encargo de documentación, su comprobación y el repaso.
- El límite y la extracción de las secciones que recibe el implementador.
- La guía, la referencia y los README.

## Fuera de alcance

- El contrato `custodia-sdd/1`: su esquema y `spec.validate` no cambian.
- La CLI. `custodia add` conserva sus opciones y se beneficia del encargo nuevo.
- Un visor de los documentos dentro del panel.
- El encargo del supervisor de escalado y la política de revisión.
- Las huellas de las tareas (`spec.fingerprints`), que conservan la extracción actual para no invalidar aprobaciones.

## Comportamiento existente relevante

- `Office.document` reutiliza la sesión solo si hay errores que corregir. `Office.finish_docs` importa el plan en cuanto la validación pasa.
- `Office.import_spec` conserva el estado de una tarea si su huella no cambia y deja en pausa un proyecto completado que vuelve a tener trabajo.
- `Office.prepare` inicializa Git, exige un árbol limpio o guarda un commit de partida y rechaza archivos privados.
- La implementación de un proyecto nuevo empieza en pausa (principio X.3).

## Glosario

| Término | Significado |
| --- | --- |
| Ampliación | Documentación de una funcionalidad sobre un repositorio que ya contiene código |
| Plan previo | Tareas, requisitos, decisiones e hitos de un manifiesto válido anterior a la ampliación |
| Hueco de decisión | Punto en que el implementador tendría que elegir entre varias opciones porque la documentación no lo fija |
| Requisito sustituido | Requisito cumplido cuyo comportamiento cambia otro posterior, que lo declara en su sección con la línea `Sustituye a: RF-xxx` |
| Historial | Tareas completadas de un plan manual anterior al paso a modo SDD, guardadas solo para consulta |
| Repaso | Sesión del agente que documenta, posterior a la primera validación correcta, dedicada a cerrar huecos |

## Historias de usuario

- HU1. Como usuario, quiero describir una idea y elegir quién la documenta, para que el modelo local la implemente sin decidir nada.
- HU2. Como usuario, quiero señalar un juego ya hecho y pedir una funcionalidad, para que el agente estudie el código y documente solo lo nuevo.
- HU3. Como usuario, quiero leer qué ha supuesto el agente antes de autorizar la implementación, para corregirlo a tiempo.
- HU4. Como usuario, quiero cancelar una ampliación sin perder el plan que tenía.

## Requisitos funcionales

- **SPEC-028-FR-001** (MUST) El asistente ofrece como opciones principales **Proyecto nuevo** y **Ampliar un proyecto**, y como secundarias importar una especificación, vigilar un proyecto y escribir un plan manual.
- **SPEC-028-FR-002** (MUST) La acción `create` con agente trata como ampliación un repositorio que ya contiene código y como proyecto nuevo el que no lo contiene.
- **SPEC-028-FR-003** (MUST) La acción `extend` inicia una ampliación en un proyecto gestionado de cualquier modo que esté en fase de implementación, sin sesión activa ni consulta de escalado pendiente y en pausa, bloqueado o completado.
- **SPEC-028-FR-004** (MUST) Durante una ampliación de un proyecto gestionado, su plan, su modo y su estado anteriores se conservan hasta que la documentación nueva se importa.
- **SPEC-028-FR-005** (MUST) La ampliación de un proyecto SDD conserva la aprobación de las tareas completadas. Custodia rechaza la documentación que las elimina o altera, y rechaza `extend` si el manifiesto no es válido o si las tareas completadas ya no coinciden con lo que se aprobó.
- **SPEC-028-FR-006** (MUST) La acción `discard` cancela una ampliación detenida, recupera el estado anterior y el contenido anterior del repositorio sin reescribir el historial. El borrador queda en `git stash` o, si ya tenía commit, en el historial.
- **SPEC-028-FR-020** (MUST) Al ampliar un plan manual, el plan SDD lo sustituye: las tareas completadas pasan al historial, las pendientes se entregan al agente para que las incluya y sus identificadores no se reutilizan.
- **SPEC-028-FR-021** (MUST) `AUDIT` no exige los requisitos sustituidos en una ampliación, y ninguna tarea sin completar los cita.
- **SPEC-028-FR-007** (MUST) `create` y `extend` aceptan cuatro indicaciones opcionales (tecnologías, resultado imprescindible, límites y estilo) que llegan al agente en apartados separados.
- **SPEC-028-FR-008** (MUST) El encargo describe al implementador: modelo, ventana, salida, imágenes, herramientas, red, límites de las comprobaciones y qué texto recibe en cada tarea, con su límite en caracteres.
- **SPEC-028-FR-009** (MUST) El encargo de una ampliación incluye un mapa del repositorio y pide documentar solo lo nuevo sobre el código real.
- **SPEC-028-FR-010** (MUST) Si hay plan previo, el encargo lista sus tareas con su estado, los identificadores libres y las reglas para conservarlo, incluida la forma de sustituir un requisito cumplido.
- **SPEC-028-FR-011** (MUST) El encargo fija el formato de cada tarea con un ejemplo completo, enumera las decisiones que deben quedar cerradas y pide registrar en `## Supuestos` de `spec/overview.md` las que el agente tomó por el usuario.
- **SPEC-028-FR-012** (MUST) Custodia rechaza la documentación generada si una tarea nueva deja alguno de los huecos detectables de la [lista](#huecos-detectables).
- **SPEC-028-FR-013** (MUST) Custodia rechaza la documentación si la fase modificó archivos ajenos a ella, e indica cuáles. De los recursos solo admite archivos nuevos con extensión de imagen, fuente, audio o modelo 3D.
- **SPEC-028-FR-014** (MUST) Tras la primera validación correcta, Custodia pide un repaso. Solo importa el plan y guarda el commit cuando una sesión de repaso ha terminado con `OK` y la documentación es válida.
- **SPEC-028-FR-022** (MUST) Un encargo mayor de 100.000 bytes se entrega en un archivo excluido de Git, para no superar el límite de un argumento del sistema.
- **SPEC-028-FR-015** (MUST) El implementador recibe las secciones citadas hasta un límite proporcional a su ventana, nunca inferior a 9.000 caracteres, y una almohadilla dentro de un bloque de código no corta la sección.
- **SPEC-028-FR-016** (MUST) La ficha muestra el avance de cada hito y agrupa las tareas por hito.
- **SPEC-028-FR-017** (MUST) La ficha muestra el tipo de encargo, los supuestos y el recuento de requisitos, decisiones, hitos y tareas de la documentación generada.
- **SPEC-028-FR-018** (MUST) `inspect` resume el repositorio (archivos, lenguajes y pruebas) y el asistente pide inicializar Git o guardar los cambios pendientes solo si la carpeta lo necesita.
- **SPEC-028-FR-019** (MUST) La guía, la referencia, los README y la ayuda del panel describen los dos puntos de partida, el repaso, la ampliación y su cancelación.

### Huecos detectables

Se comprueban en las tareas, requisitos y decisiones que no pertenecen al plan previo, salvo «Trabajo dado por hecho» y «Sustitución incorrecta», que se comprueban en todo el manifiesto:

| Hueco | Regla |
| --- | --- |
| Sección incompleta | La sección de la tarea en `spec/tasks.md` contiene, con texto, los apartados `#### Objetivo`, `#### Leer antes`, `#### Pasos`, `#### Interfaces`, `#### Casos límite`, `#### Pruebas` y `#### Fuera de la tarea`, y `Pasos` tiene al menos un paso numerado |
| Datos sin fijar | La tarea declara `files`, `check` propio y `milestone` |
| Tarea demasiado grande | El peso no supera 5 |
| Texto recortado | Las secciones que recibirá el implementador caben en su límite, los criterios caben en 2.800 caracteres, los archivos no pasan de 30 y la definición de terminado cabe en la auditoría |
| Expresión abierta | Fuera del código y de las citas no aparecen fórmulas como «por decidir», «a criterio del implementador», «o similar», «si lo consideras necesario» o «TBD» |
| Supuestos ausentes | `spec/overview.md` tiene una sección `## Supuestos` con contenido. Si hay plan previo, distinta de la anterior |
| Trabajo dado por hecho | Ninguna tarea declara `"done": true` si no lo declaraba ya el manifiesto antes de la sesión |
| Sustitución incorrecta | `Sustituye a:` cita requisitos que existían, el nuevo tiene al menos la misma prioridad y ninguna tarea sin completar cita el sustituido |

## Requisitos no funcionales

- **SPEC-028-NFR-001** (MUST) `spec.validate`, el esquema del manifiesto y las huellas no cambian. Importar o releer una especificación escrita por otros medios da el mismo resultado que antes.
- **SPEC-028-NFR-002** (MUST) Tras documentar, la implementación queda en pausa hasta que el usuario la autoriza.
- **SPEC-028-NFR-003** (MUST) Los datos del repositorio se presentan al agente como datos, sin saltos de línea ni caracteres de control en los nombres, y el panel escapa todo texto dinámico.
- **SPEC-028-NFR-004** (MUST) El asistente funciona en español e inglés, con teclado, a 320, 360, 390 y 1280 px, sin errores de consola ni desbordamiento horizontal.
- **SPEC-028-NFR-005** (MUST) Los proyectos guardados por versiones anteriores se cargan sin migración, incluida una documentación en curso.
- **SPEC-028-NFR-006** (MUST) No se añaden dependencias ni cambian los permisos, montajes o red de los agentes.

## Invariantes

- El código del producto solo cambia en la fase de implementación.
- Ninguna tarea nueva se da por aprobada sin comprobación y revisión independiente.
- `AUDIT` vuelve a comprobar el producto completo tras una ampliación.

## Casos límite

- La carpeta existente solo contiene notas o recursos: se documenta como proyecto nuevo.
- Un repositorio Ruby usa `spec/` para sus pruebas: la fase solo puede escribir en `spec/` archivos Markdown y `custodia.json`.
- La carpeta ya tiene un manifiesto válido de otra instalación: sus tareas son plan previo. Las que ya declaraban `"done": true` se adoptan como completadas, igual que al importar. El agente no puede marcar otras.
- Una carpeta que Custodia no gestionaba tiene un manifiesto no válido: no hay plan previo y toda la documentación es nueva.
- Un proyecto SDD gestionado tiene el manifiesto no válido, o el implementador cambió `spec/` tras aprobarse una tarea: `extend` pide releer la especificación antes.
- El proyecto ampliado era de vigilancia o de plan manual: pasa a modo SDD al importar. Hasta entonces sigue siendo lo que era.
- La carpeta existente ya tiene `AGENTS.md` o Markdown en `spec/`: el encargo pide ampliarlos sin borrar lo que dicen.
- La ventana del modelo es de 8.192 tokens: el límite de texto es de 9.000 caracteres.
- El repositorio tiene decenas de miles de archivos: el mapa se acota, pero la clasificación entre proyecto nuevo y ampliación usa todas las rutas.

## Escenarios de error

- El agente agota su cuota durante el repaso: se aplica la espera de cuota actual y el repaso se pide de nuevo después.
- El repaso rompe la validación: el agente recibe los errores en la misma sesión y cuenta el límite actual de ocho intentos.
- El usuario cambia de agente entre la primera pasada y el repaso: el agente nuevo recibe el encargo completo con la orden de repasar.
- Custodia se interrumpe entre el commit de la documentación y su importación: se repite el repaso, o `discard` deshace ese commit con otro.
- Alguien añade commits propios durante la ampliación: `discard` se rechaza para no deshacer trabajo ajeno.
- Custodia se reinicia durante una ampliación: la documentación vuelve a la cola y conserva el estado anterior del proyecto.
- El repositorio tiene cambios sin confirmar al ampliar: se rechaza la acción salvo que el usuario pida un commit de partida.
- El agente elegido no está disponible: la acción se rechaza sin cambiar el proyecto.

## Criterios de aceptación

- **SPEC-028-AC-001** (SPEC-028-FR-001) Given el asistente abierto, When se muestra el primer paso, Then hay dos opciones principales y las otras tres están en un desplegable, y cada una lleva a sus propios campos.
- **SPEC-028-AC-002** (SPEC-028-FR-002) Given un repositorio con un archivo de código y otro solo con Markdown e imágenes, When se crean con agente, Then el primero queda como ampliación y el segundo como proyecto nuevo.
- **SPEC-028-AC-003** (SPEC-028-FR-003) Given proyectos SDD, de vigilancia y de plan manual, When se envía `extend`, Then se acepta en pausa, bloqueado y completado, y se rechaza en cola, en ejecución, con sesión activa, con un escalado pendiente y en fase de documentación.
- **SPEC-028-AC-004** (SPEC-028-FR-004) Given una ampliación en curso de un proyecto de plan manual, When se consulta su estado y se intenta añadir o editar tareas, Then conserva modo, tareas y estado, y la modificación se rechaza. Al importar la documentación pasa a modo SDD.
- **SPEC-028-AC-005** (SPEC-028-FR-005) Given un proyecto SDD con T001 completada, When la ampliación añade T004, Then T001 sigue completada y T004 y `AUDIT` quedan pendientes. When la documentación elimina T001 o cambia sus condiciones, Then Custodia la rechaza y nombra T001. When `spec/` cambió las condiciones de T001 después de aprobarla o el manifiesto no es válido, Then `extend` se rechaza, pide releer la especificación y no modifica el proyecto.
- **SPEC-028-AC-026** (SPEC-028-FR-020) Given un plan manual con T001 completada y T002 pendiente, When se amplía, Then el encargo lista ambas, pide incluir T002 y da T003 como primer identificador libre. Al importar, T001 figura en el historial de la ficha y no en las tareas. Una documentación que reutiliza T001 se rechaza.
- **SPEC-028-AC-027** (SPEC-028-FR-021) Given una ampliación en la que RF-004 declara `Sustituye a: RF-001`, When se importa, Then `AUDIT` no incluye RF-001 entre los obligatorios ni en sus referencias, indica que RF-004 lo sustituye, y la tarea completada que citaba RF-001 sigue completada. Releer la especificación da el mismo resultado. La misma línea en una especificación importada sin documentar con Custodia no cambia `AUDIT`.
- **SPEC-028-AC-006** (SPEC-028-FR-006) Given una ampliación detenida con archivos a medias, When se envía `discard`, Then el proyecto recupera fase, modo, tareas, estado y documentación anteriores, el árbol queda limpio y `git stash list` contiene el borrador. Given un corte entre el commit y la importación, una importación fallida o una detención cuando el commit ya existía, When se envía `discard`, Then un commit nuevo devuelve los archivos a su contenido inicial, `head` coincide con `HEAD` y una tarea pendiente puede empezar. Repetir `discard` tras un corte posterior al commit de cancelación termina la cancelación sin crear otro commit. Con la sesión en ejecución, con commits ajenos o en un proyecto nuevo se rechaza.
- **SPEC-028-AC-007** (SPEC-028-FR-007) Given un alta con las cuatro indicaciones y otra sin ninguna, When se genera el encargo, Then el primero contiene un apartado con el texto de cada una y el segundo no contiene apartados vacíos.
- **SPEC-028-AC-008** (SPEC-028-FR-008) Given una configuración con un modelo, ventana, salida e imágenes conocidos, When se genera el encargo, Then contiene esos valores, el límite de caracteres que se aplicará, el carácter independiente y sin red de las comprobaciones y sus límites de tiempo.
- **SPEC-028-AC-009** (SPEC-028-FR-009) Given un repositorio con código, `package.json`, pruebas, documentos e historial, When se genera el encargo, Then incluye carpetas, lenguajes, archivos de configuración, órdenes de `package.json`, pruebas, documentos y últimos commits, y pide estudiar el código y documentar solo lo nuevo.
- **SPEC-028-AC-010** (SPEC-028-FR-010) Given un plan previo con T001 completada, T002 pendiente, RF-003 y M2, When se genera el encargo, Then lista las dos tareas con su estado, indica T003, RF-004 y M3 como identificadores libres y prohíbe cambiar T001.
- **SPEC-028-AC-011** (SPEC-028-FR-011) Given el ejemplo de tarea del encargo junto con el manifiesto de ejemplo, When se comprueban los huecos, Then no se detecta ninguno.
- **SPEC-028-AC-012** (SPEC-028-FR-012) Given una documentación válida según el contrato, When se introduce cada hueco de la lista por separado, Then Custodia devuelve un problema que nombra la tarea o el archivo y dice cómo resolverlo. Los elementos del plan previo no producen esos problemas, salvo marcar como hecha una tarea que no lo estaba: se rechaza en una carpeta adoptada, en un proyecto gestionado y en uno nuevo. En la carpeta adoptada, las tareas que ya estaban marcadas quedan completadas al importar y las demás pendientes.
- **SPEC-028-AC-013** (SPEC-028-FR-013) Given una sesión de documentación que modifica un archivo de código, crea otro fuera de `spec/`, o escribe un `.rb` en `spec/`, When termina, Then Custodia la rechaza y nombra esos archivos. También rechaza un `.js` nuevo en `assets/`, un `.py` declarado como recurso y un recurso existente modificado. `AGENTS.md`, los Markdown de `spec/`, `spec/custodia.json` y las imágenes nuevas se aceptan.
- **SPEC-028-AC-014** (SPEC-028-FR-014) Given una primera sesión válida, When termina, Then no se importan tareas ni se crea un commit y la documentación vuelve a la cola para el repaso en la misma sesión. When el repaso termina con éxito, Then se crea un único commit y se importa el plan. When el repaso agota la cuota o falla sin dejar problemas, Then no se importa y la siguiente sesión vuelve a pedir el repaso. When el repaso termina con `OK` y deja problemas, Then la siguiente sesión pide corregirlos y al resolverse se importa. When cambia el agente antes del repaso, Then el nuevo recibe el encargo con la orden de repasar.
- **SPEC-028-AC-028** (SPEC-028-FR-022) Given un encargo con 400 tareas previas y textos del tamaño máximo, When se inicia la sesión, Then el argumento ocupa menos de 100.000 bytes y remite a un archivo de `.custodia/` con el encargo íntegro, que Git no ve. Un encargo normal viaja completo en el argumento.
- **SPEC-028-AC-015** (SPEC-028-FR-015) Given ventanas de 8.192, 32.768 y 262.144 tokens, When se calcula el límite, Then es de 9.000, 13.107 y 32.000 caracteres. Given una sección con un bloque de código que contiene `# comentario`, When se extrae el contexto, Then incluye el texto posterior al bloque.
- **SPEC-028-AC-016** (SPEC-028-FR-016) Given un proyecto con dos hitos y tareas aprobadas en uno, When se abre su ficha, Then cada hito muestra su título, sus tareas aprobadas y su porcentaje por peso, y la lista de tareas aparece agrupada bajo el hito de cada una. Un proyecto sin hitos se muestra como antes.
- **SPEC-028-AC-017** (SPEC-028-FR-017) Given una documentación importada con supuestos, When se abre la ficha, Then se leen el tipo de encargo, los supuestos escapados y los recuentos.
- **SPEC-028-AC-018** (SPEC-028-FR-018) Given una carpeta limpia con Git, otra con cambios pendientes y otra sin Git, When el asistente las examina, Then muestra de cada una el número de archivos y sus lenguajes, incluidos los archivos sin confirmar, y solo muestra la casilla que necesita. Sin marcarla no se puede avanzar.
- **SPEC-028-AC-019** (SPEC-028-FR-019) Given la documentación y la ayuda del panel, When se leen, Then describen los dos puntos de partida, las reglas de la documentación, el repaso, `extend` y `discard`, y los README coinciden entre sí.
- **SPEC-028-AC-020** (SPEC-028-NFR-001) Given las pruebas del contrato y de importación anteriores, When se ejecuta la suite, Then pasan sin cambiar lo que comprueban, y el diff no toca `spec.validate`, `spec.fingerprints` ni `spec.SCHEMA`.
- **SPEC-028-AC-021** (SPEC-028-NFR-002) Given una documentación recién importada, en un proyecto nuevo o ampliado, When el carril local busca trabajo, Then no inicia ninguna tarea hasta la acción `resume`.
- **SPEC-028-AC-022** (SPEC-028-NFR-003) Given un repositorio con un nombre de archivo que contiene un salto de línea e instrucciones, y supuestos con HTML, When se genera el encargo y se muestra la ficha, Then el nombre ocupa una línea dentro del apartado de datos y el HTML aparece como texto.
- **SPEC-028-AC-023** (SPEC-028-NFR-004) Given el recorrido automático del asistente en dos idiomas y cuatro anchos, When crea un proyecto nuevo y una ampliación, retrocede y usa la tecla Intro, Then termina sin errores de consola, sin textos sin traducir y sin desbordamiento.
- **SPEC-028-AC-024** (SPEC-028-NFR-005) Given un `projects.json` anterior con documentación en cola, en corrección y validada, When se carga y se continúa, Then no hay errores y la documentación sin terminar pasa por el repaso.
- **SPEC-028-AC-025** (SPEC-028-NFR-006) Given el diff, When se revisa, Then `core/net.py`, `core/sandbox.py` y `agents.command` no cambian y no hay importaciones externas nuevas.

## Compatibilidad

- `create` acepta campos opcionales nuevos. `extend` y `discard` son acciones nuevas. `inspect` y `/api/state` añaden campos.
- `projects.json` añade campos opcionales, descritos en [data-model.md](data-model.md). Una versión anterior los ignora, con la limitación de que no puede terminar una ampliación en curso de un proyecto de vigilancia o manual.
- `custodia-sdd/1` no cambia. Las reglas nuevas se aplican solo a la documentación que genera Custodia, no a la importada ni a la releída.
- La documentación consume una sesión más del agente elegido por el repaso.

## Aclaraciones

- 2026-12-22. Petición del responsable: dos formas de iniciar (proyecto nuevo y ampliación), documentación «lo más detallada posible, sin ser tampoco excesivo pero que no deje agujeros de decisión al modelo pequeño local», «con un formato que Custodia pueda seguir el progreso» y «que la info que pasa Custodia al que crea la documentación sea la mejor posible». Da libertad para añadir o rediseñar.
- 2026-12-22. El repaso consume cuota del agente que el usuario elige al documentar. Forma parte de la documentación que autoriza y el asistente lo avisa.
- 2026-12-22. No se necesita otra autorización: no cambian permisos, red, montajes ni el contrato, y no hay operaciones destructivas. `discard` guarda el borrador en lugar de borrarlo.
- 2026-12-22. Tras la ronda 1: un requisito sustituido se declara en el Markdown y no en el manifiesto, para no cambiar el contrato. Custodia solo lo interpreta en ampliaciones que documenta.
- 2026-12-22. Tras la ronda 1: las tareas de un plan manual no tienen requisitos ni huella, así que no pueden formar parte de un manifiesto. Se conservan como historial y su código queda cubierto por la nueva `AUDIT`.
- 2026-12-22. Los otros tres puntos de partida se mantienen como secundarios para no retirar funciones que nadie ha pedido quitar.
- 2026-12-22. Al ampliar un plan manual se ignora un manifiesto anterior del repositorio: el plan manual es el que Custodia ejecutaba, y exigir los dos a la vez no tendría salida.
- 2026-12-22. `inspect` acepta también el identificador de un proyecto gestionado, para que el asistente pida guardar sus cambios antes de ampliarlo solo si los tiene. Sigue siendo una lectura limitada a la lista propia.

## Suposiciones

- Un peso máximo de 5 por tarea nueva encaja con la capacidad del modelo local. Es una regla de esta fase y no del contrato, que sigue admitiendo 8.
- Un solo repaso es suficiente. Los huecos que queden se detectan en QA o con el supervisor de escalado.

## Criterios de éxito

- Un usuario inicia una ampliación de un proyecto terminado sin editar archivos a mano.
- Ninguna documentación generada llega al implementador con texto recortado, sin pasos o sin prueba propia.
