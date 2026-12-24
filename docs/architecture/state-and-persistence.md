# Datos

| Ruta | Contenido |
| --- | --- |
| `.local/projects.json` | Proyectos, tareas, cola, estadísticas y los últimos 1000 eventos de cada proyecto. Se escribe con reemplazo atómico |
| `.local/motor.json` | Configuración del modelo y de la cola. `auto` controla la detección, `reasoning_policy` la política y `reasoning_effort` el nivel convencional |
| `.local/reasoning-rejected.json` | Modelo y servidor que rechazaron el parámetro, si se produjo un rechazo explícito |
| `.local/live.json` y `.local/live-queue.json` | Informes opcionales de las [pruebas con inferencia real](../development/testing.md#pruebas-con-inferencia-real) |
| `.local/runs/<id>/` | Registros JSONL de cada sesión, salida de pruebas y destinos de red |
| `.local/agents/<id>/` | HOME persistente de cada papel (desarrollo, QA, documentación) y caché. Las sesiones de OpenCode no guardan instantáneas de los archivos |
| `.local/x11` | Pantalla virtual extraída de los paquetes de Ubuntu |
| `<proyecto>/.custodia/notas` | Notas del agente, excluidas de Git |

Por defecto, la raíz de proyectos es la carpeta superior a Custodia. `CUSTODIA_ROOT` cambia esa raíz para las altas nuevas y las rutas relativas. Las fichas existentes guardan rutas absolutas. `CUSTODIA_DATA` cambia la ubicación del registro, la configuración, las sesiones y los registros de ejecución. La pantalla virtual permanece en `.local/x11` dentro de Custodia.

## Documentación y ampliaciones

El campo `doc` de cada proyecto guarda el agente, la petición y el estado de la documentación. Durante una ampliación incluye el plan previo (`base` o `plan`) y lo necesario para cancelarla (`previous`). Al importar se retira `previous` y se añaden los recuentos y los supuestos. `milestones` guarda los hitos del plan importado, `history`, las tareas completadas de un plan manual sustituido, y `retired`, todos sus identificadores, que las ampliaciones posteriores no pueden reutilizar. Todos son opcionales, así que las fichas de versiones anteriores siguen siendo válidas. El [modelo de datos](../../specs/028-creacion-guiada/data-model.md) detalla los campos.

## Comprobaciones y avisos

| Campo | Contenido |
| --- | --- |
| `check_times`, en el proyecto | Duración en milisegundos de la última comprobación de cada comando, con una huella del comando como clave. Conserva las 20 más recientes |
| `check_first`, en la tarea | `true` si su última comprobación falló o terminó sin resultado. Se retira al superar una, al aprobar la tarea y al editarla |
| `checked`, en la tarea | Evidencia de una comprobación superada: commit, comando, pantalla virtual, versión, momento, duración y registro |
| `growth_total`, en el proyecto | Bytes del almacén de Git en el último aviso de tamaño total, o en una medición posterior si es menor |
| `growth_warned`, en la tarea | `["delta"]` si ya se avisó del aumento durante la tarea |

Todos son opcionales. Un campo ausente o mal formado equivale a no tener el dato: la entrega se comprueba antes de la revisión y el aviso se emite. Su uso está en la [revisión antes de una comprobación larga](orchestration.md#revisión-antes-de-una-comprobación-larga) y en el [aviso de crecimiento](orchestration.md#aviso-de-crecimiento-del-repositorio).

## Control y velocidades

`begun` indica que el usuario ha puesto en cola el plan actual. Se activa con la acción `resume` y se retira al importar documentación nueva. El panel lo usa para distinguir **Reanudar** de **Poner en cola**. Sin ese campo, un proyecto con sesiones de desarrollo se considera empezado, salvo que su plan venga de una ampliación.

`stats.inference` guarda las peticiones, los tokens en caché y, para `prefill` y `decode`, el recuento, la suma y el pico de las velocidades, con los tokens (`tokens`) y milisegundos (`ms`) de cómputo que permiten la media ponderada. Los dos últimos faltan en los datos anteriores a la versión 3.2.0.

## Productividad

El primer cierre de una tarea ordinaria de un plan manual o SDD inicia el periodo de medición del proyecto. Cada cierre guarda en `stats.productivity` el tiempo activo, los intentos y la cobertura de uso por fase. Se cuentan los turnos fallidos y las interrupciones cuyo cierre llega a guardarse. Al aprobar en QA se añade el peso de la tarea. Los acumulados siguen disponibles al rotar el historial o retirar tareas del plan.

El campo temporal de cada tarea, `productivity_cycle`, permite medir la primera sesión de QA y las vueltas a corrección de los ciclos observados desde el inicio. Se borra al aprobar. Una reapertura explícita inicia un ciclo nuevo. Un cambio de criterio o comando durante el trabajo excluye ese ciclo de ambos indicadores. Si los acumulados resultan inválidos, se descartan y el siguiente cierre empieza otro periodo. La transición de la tarea y su medición se guardan juntas.

Los cocientes se calculan para la [API de estado](../reference/api.md#get-apistate). El registro solo guarda recuentos, tiempos e indicadores de cobertura de ciclo. El [modelo de datos](../../specs/007-productividad/data-model.md) detalla los campos y sus límites.
