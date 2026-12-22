# Modelo de datos · SPEC-028

## `projects.json`

Todos los campos son opcionales. Su ausencia equivale al comportamiento anterior.

| Entidad | Campo | Contenido |
| --- | --- | --- |
| Proyecto | `milestones` | Lista de `{id, title}` del manifiesto importado, en su orden |
| Tarea | `milestone` | Identificador del hito, o cadena vacía |
| Documentación (`doc`) | `kind` | `new` o `feature`. Sin el campo se trata como `new` |
| | `details` | Diccionario con las indicaciones no vacías: `stack`, `must`, `avoid`, `style` |
| | `base` | Plan previo: `{ids, done, tasks}`. `ids` reúne los identificadores de requisitos, decisiones, hitos y tareas. `done` relaciona cada tarea completada con su huella. `tasks` es una lista de `{id, title, status}`. Ausente si no había manifiesto válido |
| | `adopt` | `true` si la carpeta tenía plan previo pero Custodia no la gestionaba. Permite `"done": true` en tareas del plan previo |
| | `review` | Ausente antes del repaso, `pending` mientras falta y `done` al importar |
| | `summary` | `{requirements, decisions, milestones, tasks}`: recuentos del plan importado |
| | `assumptions` | Texto de `## Supuestos`, hasta 4.000 caracteres |
| | `previous` | Solo durante una ampliación de un proyecto gestionado: `{doc}` con la documentación anterior, o `{doc: null}`. Se elimina al importar o cancelar |

El proyecto conserva `mode`, `tasks`, `status`, `goal` y `check` mientras dura la ampliación. Solo cambia `stage` a `docs`, así que cancelar no necesita restaurarlos.

## API

| Acción | Campos | Resultado |
| --- | --- | --- |
| `create` | Los actuales y, en modo `spec` con agente, `stack`, `must`, `avoid` y `style`, de hasta 4.000 caracteres cada uno | Identificador |
| `extend` | `id`, `agent`, `prompt` (1 a 20.000 caracteres), las cuatro indicaciones, `start` (predeterminado verdadero), `baseline` | Identificador |
| `discard` | `id` | Identificador |
| `inspect` | `path` | Los campos actuales y, con Git y al menos un commit, `survey`: `{files, code, tests, languages}`. `languages` es una lista de `[nombre, archivos]` |

`/api/state` añade `progress.milestones`: lista de `{id, title, done, total, weight_done, weight_total, percent}`.

## Restricciones

- `extend` exige `stage` igual a `build`, estado `paused`, `blocked` o `done` y ninguna sesión activa.
- `discard` exige `stage` igual a `docs`, la clave `previous` y un estado de documentación distinto de `running` y `stopping`.
- `append`, `edit`, `unblock` y `reload` se rechazan en la fase de documentación.

## Compatibilidad

Una documentación guardada por una versión anterior carece de `kind`, `base` y `review`: se comprueba como proyecto nuevo sin plan previo y pasa por el repaso.
