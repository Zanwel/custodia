# Modelo de datos · SPEC-025

## Entidades

| Entidad | Campos | Archivo |
| --- | --- | --- |
| Tarea (`tasks[]` de un proyecto) | `checked`: diccionario opcional con la evidencia de la última comprobación superada en desarrollo o corrección | `projects.json` |
| Resultado de una sesión (`out`, en memoria) | `checked`: la evidencia candidata. `reused`: la evidencia usada en una revisión | No se persiste |

Campos de `checked`:

| Campo | Tipo | Contenido |
| --- | --- | --- |
| `head` | cadena | Commit del checkpoint comprobado |
| `command` | cadena | Comando de comprobación ejecutado |
| `display` | booleano | Si se usó la pantalla virtual |
| `version` | cadena | `VERSION` de Custodia al comprobar |
| `at` | entero | Momento en que terminó, en milisegundos desde 1970, como `now()` |
| `ms` | entero | Duración de `sandbox.check` en milisegundos |
| `log` | cadena | Nombre del registro `*.check.log`, sin ruta |

## Relaciones

`checked` pertenece a una tarea. Es independiente de `handoff`, `dirty`, `qa_gate` y `qa_output`, que tienen otra duración.

## Restricciones

- `at` y `ms` son enteros no negativos y no booleanos.
- `log` es un nombre de archivo sin separadores.
- La evidencia no contiene salida del comando ni rutas personales.

## Esquemas

No hay contrato ejecutable nuevo. La estructura anterior la comprueba `valid_checked`, en `core/office.py`.

## Validaciones

- Lectura: `reusable_check(p, t)` devuelve `None` si la evidencia falta, no pasa `valid_checked` o incumple una condición de la [definición](spec.md#definición-de-evidencia-reutilizable). `migrate_task` no la exige.
- Escritura: `Office.finish` la guarda con el resto de la tarea.

## Transiciones de estado

| Suceso | Efecto en `checked` |
| --- | --- |
| Turno DEV o FIX con resultado `OK` en modo `plan` o `spec`, comprobación superada y sin cambios versionables posteriores al checkpoint | Se sustituye |
| Cualquier otro final de un turno DEV o FIX | Se elimina |
| Acción `edit` sobre la tarea | Se elimina |
| Relectura de la especificación con la misma huella | Se conserva. El comando se vuelve a comparar al reutilizar |
| Relectura con otra huella | Se elimina, porque la tarea se crea de nuevo |
| Turno de QA que no aprueba, pausa o reinicio | Se conserva |
| Tarea aprobada | Se elimina |

## Migraciones

Ninguna. Las tareas existentes empiezan sin evidencia. Una versión anterior de Custodia ignora el campo. `/api/state` lo devuelve con el resto de la tarea.

## Integridad

`persist` escribe el estado con reemplazo atómico. El archivo está fuera de los montajes de los agentes. Un valor corrupto equivale a no tener evidencia y la comprobación se ejecuta.
