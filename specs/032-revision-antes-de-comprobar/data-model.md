# Modelo de datos · SPEC-032

## Entidades

| Entidad | Campos | Archivo |
| --- | --- | --- |
| Proyecto | `check_times`: duraciones recordadas. `growth_total`: bytes del almacén en el último aviso por tamaño total | `projects.json` |
| Tarea | `check_first`: `true` si la última comprobación terminada falló o terminó sin resultado | `projects.json` |
| Resultado de una sesión (`out`, en memoria) | `deferred`: duración prevista de la comprobación que queda pendiente | No se persiste |

`check_times` es un objeto con un máximo de 20 entradas:

| Parte | Tipo | Contenido |
| --- | --- | --- |
| Clave | cadena de 16 caracteres hexadecimales | Principio del SHA-256 del comando, con el identificador de la tarea sustituido por `{id}` |
| Valor | entero no negativo | Duración en milisegundos |

## Restricciones

- Los enteros no admiten booleanos ni negativos.
- `check_first` solo cuenta si es exactamente `true`.

## Validaciones

- Lectura: un campo ausente o mal formado equivale a no tener dato.
- Escritura: `check_times` y `check_first`, al terminar cada comprobación. `growth_total`, en `Office.finish`. Un `check_times` mal formado se sustituye por uno nuevo.

## Compatibilidad

Todos los campos son opcionales. No hay migración.
