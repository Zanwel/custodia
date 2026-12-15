# Modelo de datos · SPEC-006

## Entidades

| Entidad | Campos | Archivo |
| --- | --- | --- |
| Tarea (`tasks[]` de un proyecto) | `dirty`: entero opcional, descartes consecutivos de QA por cambios de producto o pruebas sobre la misma entrega | `projects.json` |
| Resultado de una sesión (`out`, en memoria) | `qa_dirty`: booleano existente. Nuevos: `qa_changes`, lista de pares `(ruta, clase)` de la comparación, y `qa_verdict`, el dictamen descartado | No se persiste |
| Tarea (campos existentes que se usan) | `head` de la entrega se obtiene de `p["head"]`. `qa_output` se conserva sin cambios | `projects.json` |

El contador `dirty` se guarda junto al `head` al que pertenece: `dirty = {"count": N, "head": "<sha>"}`. Con un `head` distinto del actual, el valor se trata como cero.

## Relaciones

`dirty` pertenece a una tarea en fase QA. No se relaciona con `rounds`, `retries` ni `same`: los incrementa y los reinicia un código distinto.

## Restricciones

- `count` es un entero de 0 a 3. Al llegar a 3 la tarea se bloquea.
- `head` es el SHA completo del commit de la entrega revisada.
- La clase de una ruta es `seguimiento` o `producto`.
- El motivo del bloqueo cita como máximo cinco rutas y se recorta con `stream.clean`.

## Esquemas

No hay contrato ejecutable nuevo. El campo opcional se valida al leerlo: un valor que no sea un diccionario con `count` entero y `head` texto se descarta y la tarea empieza con contador cero.

## Validaciones

- Lectura: `migrate_task` (`core/office.py:166`) no lo exige. El código lo lee con una función que devuelve cero si falta o si no es un diccionario con `count` entero y `head` texto.
- Escritura: se escribe junto con el resto de la tarea mediante `persist`, con reemplazo atómico.

## Transiciones de estado

```mermaid
stateDiagram-v2
    [*] --> Cero
    Cero --> Uno: descarte por producto o pruebas
    Uno --> Dos: descarte
    Dos --> Bloqueada: tercer descarte
    Uno --> Cero: dictamen utilizable o HEAD nuevo
    Dos --> Cero: dictamen utilizable o HEAD nuevo
    Bloqueada --> Cero: Desbloquear o Reanudar
```

Un descarte por cambios solo de seguimiento no cambia el contador, porque el dictamen se conserva.

## Migraciones

No hay. Un `projects.json` anterior no tiene el campo y se interpreta como cero. Una versión anterior de Custodia que lea un estado nuevo ignora el campo, porque no valida las claves desconocidas de una tarea.

## Integridad

La escritura es atómica (`common.write`). Si el servicio se reinicia entre dos descartes, el contador se conserva. Si el estado se corrompe, se descarta el campo, nunca la tarea.
