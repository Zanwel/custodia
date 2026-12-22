# Modelo de datos · SPEC-028

## `projects.json`

Todos los campos son opcionales. Su ausencia equivale al comportamiento anterior.

| Entidad | Campo | Contenido |
| --- | --- | --- |
| Proyecto | `milestones` | Lista de `{id, title}` del manifiesto importado, en su orden |
| | `history` | Tareas completadas de un plan manual sustituido: lista de `{id, title}` |
| | `retired` | Todos los identificadores de ese plan. Las ampliaciones posteriores no los reutilizan |
| Tarea | `milestone` | Identificador del hito, o cadena vacía |
| Documentación (`doc`) | `kind` | `new` o `feature`. Sin el campo se trata como `new` |
| | `details` | Diccionario con las indicaciones no vacías: `stack`, `must`, `avoid`, `style` |
| | `base` | Plan previo: `{ids, done, marked, tasks, assumptions}`. `ids` reúne los identificadores de requisitos, decisiones, hitos y tareas. `done` relaciona cada tarea completada con su huella. `marked` lista las que ya declaraban `"done": true`. `tasks` es una lista de `{id, title, status}`. `assumptions` es la huella de la sección `## Supuestos` anterior. Ausente si no había manifiesto válido |
| | `plan` | Solo al ampliar un plan manual: lista de `{id, title, status, accept}` de sus tareas |
| | `reserved` | Copia de `retired` al empezar una ampliación. Ausente si el proyecto no viene de un plan manual |
| | `adopt` | `true` si la carpeta tenía plan previo pero Custodia no la gestionaba. Entonces `done` contiene exactamente las tareas de `marked`, y la importación las adopta |
| | `review` | Ausente hasta la primera validación correcta, `pending` hasta que una sesión de repaso termina con `OK`, `passed` desde entonces |
| | `summary` | `{requirements, decisions, milestones, tasks}`: recuentos del plan importado |
| | `assumptions` | Texto de `## Supuestos`, hasta 4.000 caracteres |
| | `previous` | Solo durante una ampliación de un proyecto gestionado: `{doc, head}` con la documentación anterior, o `null`, y el commit inicial. Se elimina al importar o cancelar |

El proyecto conserva `mode`, `tasks`, `status`, `goal` y `check` mientras dura la ampliación. Solo cambia `stage` a `docs`, así que cancelar no necesita restaurarlos.

## API

| Acción | Campos | Resultado |
| --- | --- | --- |
| `create` | Los actuales y, en modo `spec` con agente, `stack`, `must`, `avoid` y `style`, de hasta 4.000 caracteres cada uno | Identificador |
| `extend` | `id`, `agent`, `prompt` (1 a 20.000 caracteres), las cuatro indicaciones, `start` (predeterminado verdadero), `baseline` | Identificador |
| `discard` | `id` | Identificador |
| `inspect` | `path`, o `id` de un proyecto gestionado | Los campos actuales y, si la carpeta existe sin Git, `empty`. Si existe, también `survey`: `{files, code, tests, languages}`. `languages` es una lista de `[nombre, archivos]`. Cuenta los archivos versionados y los nuevos no ignorados. Sin Git recorre la carpeta sin seguir enlaces ni entrar en directorios ocultos o de dependencias |

`/api/state` añade `progress.milestones`: lista de `{id, title, done, total, weight_done, weight_total, percent}`.

## Restricciones

- `extend` exige `stage` igual a `build`, estado `paused`, `blocked` o `done` y ninguna sesión activa ni escalado pendiente. En un proyecto SDD, además, un manifiesto válido cuyas huellas coincidan con las de las tareas completadas.
- `discard` exige `stage` igual a `docs`, la clave `previous` y un estado de documentación distinto de `running` y `stopping`. Los commits posteriores a `previous.head` deben ser de documentación o de cancelación de Custodia.
- `append`, `edit`, `unblock` y `reload` se rechazan en la fase de documentación.

## Compatibilidad

Una documentación guardada por una versión anterior carece de `kind`, `base` y `review`: se comprueba como proyecto nuevo sin plan previo y pasa por el repaso.
