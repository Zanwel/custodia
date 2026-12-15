# Modelo de datos · SPEC-006

## Entidades

| Entidad | Campos | Archivo |
| --- | --- | --- |
| Tarea (`tasks[]` de un proyecto) | `dirty`: diccionario opcional `{"count": N, "identity": {...}}`, con los descartes consecutivos de QA por cambios de producto o pruebas sobre la misma entrega | `projects.json` |
| Tarea | `growth_warned`: lista opcional de umbrales ya avisados, con los valores `"delta"` y `"total"` | `projects.json` |
| Resultado de una sesión (`out`, en memoria) | `qa_dirty`: booleano existente. Nuevos: `qa_changes`, lista de `Change(path, kind)` con `kind` igual a `"seguimiento"` o `"producto"`, `qa_verdict`, el dictamen descartado, `qa_tracking`, el número de archivos de seguimiento, y `growth`, los bytes que añadió el checkpoint | No se persiste |

`identity` es el resultado de `Office.delivery_identity` (`head`, `phase`, `criterion` y `command`). El contador solo vale si su `identity` es igual a la actual. Con otra, se trata como cero. Así, un HEAD nuevo, una edición del criterio o un cambio de comando lo reinician sin código adicional.

## Relaciones

`dirty` pertenece a una tarea en fase QA. No se relaciona con `rounds`, `retries` ni `same`: los incrementa y los reinicia un código distinto. `growth_warned` pertenece a la tarea y se vacía cuando esta se aprueba.

## Restricciones

- `count` es un entero de 0 a 3. Al llegar a 3 la tarea se bloquea.
- `identity` es un diccionario con las claves de `delivery_identity`.
- La clase de una ruta es `seguimiento` o `producto`.
- El motivo del bloqueo cita como máximo tres rutas y se recorta con `stream.clean`. El tercer descarte registra además el evento del dictamen perdido con `dirty_event`.

## Esquemas

No hay contrato ejecutable nuevo. El campo opcional se valida al leerlo: un valor que no sea un diccionario con `count` entero e `identity` diccionario se descarta y la tarea empieza con contador cero.

## Validaciones

- Lectura: `migrate_task` (`core/office.py:166`) no los exige. El código lee `dirty` con una función que devuelve cero si falta, si no es un diccionario con `count` entero e `identity` diccionario o si su `identity` difiere de la actual, y lee `growth_warned` como lista vacía si falta o no es una lista.
- Escritura: se escribe junto con el resto de la tarea mediante `persist`, con reemplazo atómico.

## Transiciones de estado

```mermaid
stateDiagram-v2
    [*] --> Cero
    Cero --> Uno: descarte por producto o pruebas
    Uno --> Dos: descarte
    Dos --> Bloqueada: tercer descarte
    Uno --> Cero: dictamen utilizable o identidad nueva
    Dos --> Cero: dictamen utilizable o identidad nueva
    Bloqueada --> Cero: Desbloquear o Reanudar
```

Un dictamen utilizable es un resultado `OK`, `DONE`, `FAIL`, `GATE` o `QA_GATE`. Un dictamen que se conserva por tener cambios solo de seguimiento es utilizable y reinicia el contador. Una sesión con cambios de producto o pruebas suma un descarte aunque no tenga recibo. Un resultado sin dictamen y sin esos cambios (`SILENT`, `RETRY`, `QA_LIMIT`, `STOP` o `REFOCUS`) ni suma ni reinicia. **Reanudar** reinicia las tareas bloqueadas que reactiva y **Desbloquear** la tarea indicada.

## Migraciones

No hay. Un `projects.json` anterior no tiene el campo y se interpreta como cero. Una versión anterior de Custodia que lea un estado nuevo ignora el campo, porque no valida las claves desconocidas de una tarea.

## Integridad

La escritura es atómica (`common.write`). Si el servicio se reinicia entre dos descartes, el contador y los avisos se conservan. Si el estado se corrompe, se descarta el campo, nunca la tarea.
