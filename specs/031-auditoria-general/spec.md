# SPEC-031 · Correcciones de la auditoría general

- Identificador: SPEC-031
- Estado: IN_SPEC_REVIEW
- Tipo: Corrección
- Creada: 2026-12-22
- Dependencias: SPEC-029
- Relacionadas: SPEC-028
- Incremento: PATCH
- Versión: pendiente

## Contexto

El responsable avisó de que, en la ficha de un proyecto, **Todas** solo parece mostrar las tareas pendientes, y pidió una auditoría general de la interfaz y del funcionamiento. La auditoría leyó `core/`, `web/app.js` y `custodia`, y recorrió las vistas del panel con datos sintéticos. Esta especificación corrige los fallos que se reprodujeron.

## Problema

Todos los casos se reprodujeron con repositorios temporales o con el panel sintético en Chromium.

| Fallo | Evidencia |
| --- | --- |
| **Todas** deja plegadas las aprobadas | `sift()` de `web/app.js` solo abre sus desplegables con una búsqueda o con **Aprobadas**. En un plan de 225 tareas con 100 aprobadas, **Todas 225** enseña 42 filas |
| La ficha ofrece acciones que el servidor rechaza | Durante una ampliación en documentación, `detail()` muestra **Editar criterio** e `inspect()` muestra **Desbloquear**. `Office.project_action` responde «El plan no se puede cambiar durante la fase de documentación.» **Desbloquear** aparece también en las tareas de un supervisor externo, que Custodia no puede cambiar |
| El contador de **Cola de trabajo** no cuadra con su vista | `side()` cuenta los supervisores externos en marcha, que la cola no muestra, y omite la documentación en espera, que sí muestra |
| Textos sin traducir | Con el panel en inglés, la ficha de un proyecto que ya no existe muestra en español el título y el aviso |
| **Reintentar** no sirve tras un commit ajeno | `Office.execute` bloquea la tarea y pide pulsar **Reintentar**, pero `resume` conserva el HEAD anterior. El proyecto vuelve a bloquearse con el mismo motivo cada vez |
| Un hito sin título válido interrumpe la importación | `spec.validate` lo acepta e `Office.import_spec` falla con `KeyError` o `AttributeError`. Tras una consulta de escalado, la consulta queda en ejecución hasta reiniciar |
| El escalado desactivado se ejecuta | Una consulta en cola se envía a Claude Code o Codex aunque el usuario haya desactivado el supervisor de escalado |
| **Pausar los demás** omite los proyectos en ejecución | Con dos proyectos simultáneos, `settle` solo pausa los que están en cola. El que está en ejecución vuelve a la cola y sigue tomando turnos. Si el bloqueo se debe a que no se puede reservar la carpeta, no se pausa ninguno |
| Se rechazan modelos válidos | `validate` de `core/common.py` solo admite una barra. Los identificadores como `vllm/Qwen/Qwen3-30B`, que Custodia detecta y ofrece con **Usar**, responden «Usa proveedor/modelo.» |

## Motivación

Tres de estos fallos dejan al usuario sin salida desde el panel o contradicen una elección suya: el proyecto que no se puede reintentar, el modelo que no se puede elegir y la consulta de nube que se envía tras desactivarla.

## Objetivos

- O1. **Todas** muestra todas las tareas.
- O2. El panel solo ofrece acciones que el servidor admite y sus cifras coinciden con lo que muestra.
- O3. Las indicaciones de los mensajes de error resuelven el error.
- O4. La configuración del usuario se cumple también en el trabajo que ya estaba en cola.

## Alcance

- Los nueve fallos de la tabla, sus pruebas de regresión y la documentación que describe ese comportamiento.
- Los ajustes administrativos del flujo: la fila de [index.md](../index.md) y la asignación de versión de [Versionado](../workflow.md#asignación-y-registro).

## Fuera de alcance

- El orden de las tareas de la ficha y el límite de 40 pendientes al abrirla, que fijó SPEC-029.
- Traducir los textos de los eventos que guarda el servidor.
- Instalar el servicio desde una carpeta con espacios en su ruta. Se registra en el [roadmap](../roadmap.md).
- El recorte a 2.800 caracteres del criterio de una tarea importada, que ya está documentado en el contrato.

## Comportamiento existente relevante

- SPEC-029-FR-015 ordena la ficha y SPEC-029-FR-016 conserva los desplegables que el usuario abre o cierra. Ambos siguen vigentes.
- **Releer especificación** ya adopta el HEAD actual en los proyectos SDD después de validar e importar el manifiesto.
- **Pausar** interrumpe la sesión activa y guarda el avance.

## Historias de usuario

- HU1. Como usuario del panel, quiero que **Todas** muestre todas las tareas, para revisar también lo aprobado.
- HU2. Como usuario que hace commits en un proyecto gestionado, quiero que **Reintentar** continúe desde mi commit, para no tener que retirar y volver a añadir el proyecto.
- HU3. Como usuario que desactiva el escalado, quiero que no se envíe ninguna consulta nueva, para controlar qué sale del equipo.

## Requisitos funcionales

- **SPEC-031-FR-001** (MUST) Con **Todas**, los desplegables de tareas aprobadas están abiertos, salvo los que el usuario cierre. Al pulsar **Todas**, aunque ya sea el filtro activo, se muestran todas las tareas del plan, sin el límite de 40 pendientes. Al abrir la ficha, el límite y su botón se conservan.
- **SPEC-031-FR-002** (MUST) En la fase de documentación, la ficha no ofrece **Editar criterio** ni el detalle de una tarea ofrece **Desbloquear**. Tampoco se ofrece **Desbloquear** en las tareas de un supervisor externo.
- **SPEC-031-FR-003** (MUST) El contador de **Cola de trabajo** es el número de proyectos que muestra esa vista, entre los que están en ejecución y en espera.
- **SPEC-031-FR-004** (MUST) El título y el aviso de la ficha de un proyecto que no existe siguen el idioma del panel.
- **SPEC-031-FR-005** (MUST) Al reanudar un proyecto bloqueado o con alguna tarea bloqueada cuyo repositorio tiene otro HEAD, Custodia adopta el HEAD actual y lo registra en el historial con los dos commits. En un proyecto SDD lee antes la especificación: si no es válida, rechaza la acción con el motivo y no cambia nada. Sin tareas bloqueadas, un HEAD distinto sigue bloqueando la tarea para avisar al usuario.
- **SPEC-031-FR-006** (MUST) `spec.validate` devuelve un error que nombra el hito cuando su `title` falta o no es un texto. Un título vacío o largo se sigue admitiendo.
- **SPEC-031-FR-007** (MUST) Una consulta de escalado en cola se retira si el supervisor configurado ya no es su agente. La tarea queda disponible para el agente local sin esperar, puede volver a consultar si entra otra vez en recuperación y el historial lo indica. Una consulta en ejecución no cambia.
- **SPEC-031-FR-008** (MUST) Con la política `stop`, al bloquearse un proyecto, sea cual sea el motivo, se pausan los que están en cola y los que están en ejecución. Estos cierran su sesión y guardan el avance, igual que con **Pausar**.
- **SPEC-031-FR-009** (MUST) El identificador del modelo admite varias barras y el carácter `@` después del proveedor. Se siguen rechazando los identificadores sin proveedor, sin modelo, con un segmento vacío o con `#` o espacios interiores.

## Requisitos no funcionales

- **SPEC-031-NFR-001** (MUST) No cambian los permisos de los agentes, el aislamiento, la red ni el turno único de inferencia, y no se añaden dependencias.
- **SPEC-031-NFR-002** (MUST) `./custodia test` y los tres recorridos del panel pasan en español e inglés a 320, 360, 390 y 1280 píxeles.

## Invariantes

- Custodia nunca adopta un HEAD ajeno sin una acción del usuario.
- Un proyecto pausado por el usuario no se reanuda solo.

## Casos límite

- Falta el repositorio al reintentar: el proyecto vuelve a la cola y se bloquea con su motivo, como ahora.
- El plan no tiene aprobadas: no aparece ningún desplegable.
- El supervisor cambia de Claude Code a Codex con una consulta en cola: se retira la de Claude Code.
- El usuario ya había pedido la pausa del proyecto en ejecución: no se repite la petición ni el evento.

## Escenarios de error

- Otro proceso usa el repositorio al reintentar tras un commit ajeno: la acción se rechaza con el aviso habitual y el proyecto sigue bloqueado.
- La especificación del commit ajeno no es válida: la acción muestra los errores y el proyecto sigue bloqueado.

## Criterios de aceptación

- **SPEC-031-AC-001** (SPEC-031-FR-001) Given un plan de 225 tareas con 100 aprobadas, con hitos y sin ellos, When se abre la ficha, Then se ven las 100 aprobadas y 40 pendientes con el botón del resto. When se pulsa **Todas**, recién abierta la ficha o desde otro filtro, Then se ven 225 filas y no aparece el botón. When el usuario cierra un desplegable y la vista se refresca, Then sigue cerrado.
- **SPEC-031-AC-002** (SPEC-031-FR-002) Given un plan manual con una tarea bloqueada y una ampliación en borrador, When se abren la ficha y la tarea bloqueada, Then no aparecen **Editar criterio** ni **Desbloquear**. Given el mismo plan en implementación y bloqueado, Then aparecen los dos. Given un supervisor externo con una tarea bloqueada, When se abre la tarea, Then no aparece **Desbloquear**.
- **SPEC-031-AC-003** (SPEC-031-FR-003) Given un supervisor externo en marcha, un proyecto en cola y otro con la documentación en cola, When se abre **Cola de trabajo**, Then el contador indica 2 y la vista muestra dos proyectos.
- **SPEC-031-AC-004** (SPEC-031-FR-004) Given el panel en inglés, When se abre la ficha de un identificador inexistente, Then el título es «Project» y el aviso está en inglés.
- **SPEC-031-AC-005** (SPEC-031-FR-005) Given un plan manual en cola y un commit del usuario, When llega su turno, Then se bloquea. When se pulsa **Reintentar**, Then el historial nombra los dos commits y el turno siguiente ejecuta la tarea. Given un proyecto SDD en la misma situación, Then el resultado es el mismo con una especificación válida, y con una no válida la acción se rechaza y el proyecto conserva su estado, sus tareas y su HEAD.
- **SPEC-031-AC-006** (SPEC-031-FR-006) Given un manifiesto con un hito sin título y otro con un título numérico, When se valida, Then hay un error por cada uno con su identificador, y el alta responde con ellos. Given un título vacío, Then no hay error.
- **SPEC-031-AC-007** (SPEC-031-FR-007) Given una consulta en cola para Claude Code, When se desactiva el escalado o se elige Codex, Then el carril de nube no la ejecuta, el carril local toma la tarea y el historial lo indica. When no cambia el supervisor, Then se ejecuta.
- **SPEC-031-AC-008** (SPEC-031-FR-008) Given la política `stop` y tres proyectos, dos en ejecución y uno en cola, When uno de los que están en ejecución se bloquea, Then el que espera queda en pausa, el otro recibe la señal de parada y, al cerrar el turno, queda en pausa con su sesión reanudable. When el bloqueo se debe a que no se puede reservar la carpeta, Then el resultado es el mismo.
- **SPEC-031-AC-009** (SPEC-031-FR-009) Given los identificadores `vllm/Qwen/Qwen3-30B`, `lmstudio/qwen/qwen3@q4_k_m` y `ollama/qwen3:30b`, When se validan, Then se admiten. Given `modelo`, `a/`, `/b`, `a//b`, `a/b/`, `a/b c` y `a/b#high`, Then se rechazan.
- **SPEC-031-AC-010** (SPEC-031-NFR-001, SPEC-031-NFR-002) Given la rama completa, When se examina su diff y se ejecutan la suite y los tres recorridos, Then no cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py`, y todo pasa.

## Compatibilidad

Se conservan la CLI, la API, los archivos de estado y `custodia-sdd/1`. `model` admite más valores que antes.

`custodia-sdd/1` (principio VII.3): FR-006 hace explícito que el título de un hito es un texto. Ningún manifiesto que hoy se pueda importar deja de ser válido, porque el alta, la relectura, la ampliación y el escalado ya fallaban al importar uno sin ese título. Solo cambia el fallo interno por un error que el autor puede corregir. No hace falta migración.

## Aclaraciones

- 2026-12-22. El responsable pidió la corrección de **Todas** y la auditoría. No se necesita otra autorización: ningún cambio amplía permisos ni relaja una medida de seguridad, y FR-007 aplica una elección del usuario.
- 2026-12-22. FR-008 usa la misma pausa que el botón **Pausar**. Dejar terminar el turno mostraría «Pausando…» durante un tiempo que puede ser largo y sin un botón para interrumpirlo.
- 2026-12-22. FR-001 conserva las pendientes delante de las aprobadas, como fijó SPEC-029-FR-015.

## Suposiciones

- OpenCode separa el proveedor en la primera barra y admite más barras en el modelo, como indica su [documentación de modelos](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/models.mdx).

## Criterios de éxito

- Cada fallo de la tabla tiene una prueba que falla con el código anterior y pasa con el nuevo.
