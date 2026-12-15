# Investigación · SPEC-006

## Preguntas investigadas

1. ¿Qué ocurrió durante la noche del 14 al 15 de diciembre de 2026 y dónde se perdió el tiempo?
2. ¿Por qué el revisor modifica archivos versionados y qué modifica?
3. ¿Qué parte de los dictámenes descartados era utilizable?
4. ¿Qué recursos consumió el servicio y por qué?
5. ¿Una copia con `.git` superficial conserva lo que necesita el revisor y la comprobación?

## Fuentes y método

Los datos son privados (constitución III.5). Esta investigación recoge medidas agregadas y no cita proyectos, tareas, rutas ni sesiones. La orden es de solo lectura y sirve para repetir las medidas sobre cualquier proyecto propio:

- Historial del proyecto: `.local/projects.json`, campo `events` de cada proyecto, que conserva los últimos 200 eventos.
- Sesiones: `.local/runs/<id>/*.jsonl`, un evento JSON por línea con `type` (`tool_use`, `text`, `step_finish`), `timestamp` y los argumentos de cada herramienta. El recibo de cada sesión es la última línea `CUS|<tarea>|<resultado>|…` de sus textos.
- Servicio: `journalctl --user -u custodia-local.service --since <fecha>`, que informa de los arranques, la CPU y el pico de memoria al detenerse.
- Repositorio gestionado: `git count-objects -vH`, `git cat-file --batch-all-objects --batch-check` y `git diff-tree -r` para medir los objetos nuevos de cada checkpoint.

## Alternativas

| Alternativa | Ventajas | Inconvenientes |
| --- | --- | --- |
| A. Clasificar por extensión y conservar el dictamen si solo cambian documentos o imágenes | Sin configuración. Alinea el código con SPEC-003 RF-001. Aprovecha la comprobación independiente | Una lista de extensiones es una heurística. Un documento puede ser dato de una prueba |
| B. Restaurar los archivos modificados y conservar siempre el dictamen | Mínimo cambio | Reabre el hueco que cierra SPEC-003: un revisor aprobaría una entrega que él mismo modificó |
| C. Dejar la copia de solo lectura para los documentos (permisos) | Evita el cambio en origen | El revisor puede cambiar los permisos. Rompe pruebas que escriben documentos o imágenes versionados |
| D. Montar el original en solo lectura y la copia como capa superpuesta | Garantía fuerte | Amplía montajes del sandbox: requiere una especificación de Seguridad (III.7) |
| E. Solo reforzar el encargo | Sin riesgo de seguridad | No es una garantía: el revisor ya ignoró la advertencia 21 veces |
| F. Configuración por proyecto de las rutas toleradas | Preciso | Nueva configuración (II.3) y trabajo del usuario en cada proyecto |

Para el coste de las copias:

| Alternativa | Ventajas | Inconvenientes |
| --- | --- | --- |
| G. Copia sin `.git` | La más ligera | Rompe `git diff`, `git status` y las comprobaciones que consultan Git |
| H. `.git` con `alternates` hacia el original | Casi sin coste | El sandbox tendría que montar el almacén original: amplía montajes (III.7) |
| I. `.git` superficial de profundidad 2 | Conserva `status`, `diff` con el padre y `log`. No amplía montajes. Sin configuración | Las órdenes que lean más de dos commits fallan. Hay que reconstruirlo en cada ejecución |
| J. Mantener la copia completa y subir el límite de `/tmp` | Sin código | Mueve el problema. El crecimiento continúa y la copia sigue tardando |

## Evidencias

### Cronología de la noche

- El servicio arrancó con el código nuevo de integridad a las 23:43 del 14 de diciembre. El proyecto estaba en pausa desde las 14:57. Se puso en cola a la 01:18.
- La tarea observada terminó su desarrollo a las 01:53 y entró en QA. La primera sesión de QA se descartó a las 02:08. Hasta las 12:20 hubo 21 descartes consecutivos, con una 22.ª sesión interrumpida por la pausa de las 12:23.
- Entre las 23:41 del 13 y la 01:19 del 15, el historial conservado recoge 13 revisiones de QA: 10 aprobaron la entrega y 3 la rechazaron por defectos del producto, que se corrigieron en una sola vuelta de corrección. La mediana fue de 12 minutos, con un máximo de 62 minutos en una revisión de etapa. Antes de la comprobación de integridad, la QA funcionaba de forma normal.
- Los arranques del equipo a las 20:57, 23:23, 23:32 y 23:43 se produjeron con el proyecto en pausa y no perdieron trabajo.

### Sesiones de QA de la tarea (22 sesiones)

| Medida | Valor |
| --- | --- |
| Sesiones descartadas con recibo válido | 19 (10 `FAIL`, 9 `OK`) |
| Sesiones descartadas sin recibo (límite de salida) | 2 |
| Sesión interrumpida por la pausa | 1 |
| Sesión activa total | 8,4 h |
| Duración por sesión | de 4 a 56 min |
| Pasos de modelo | 1230 |
| Sesiones que escribieron un documento o una imagen versionados | 19 (cota inferior: herramientas de escritura y redirecciones de shell) |
| Sesiones que editaron código del producto o una prueba versionada | 2 |
| Rondas de recuperación consumidas | 2 de 3 |

Un archivo de seguimiento fue el primer archivo que difería en los 21 eventos. El evento solo nombra uno, de modo que otros cambios, incluido el de código, no se veían en el historial.

### Origen de la escritura

Las instrucciones permanentes del proyecto gestionado ordenan anotar las decisiones en un archivo versionado y actualizar el relevo y la evidencia «tras cada unidad». El encargo de Custodia añade «Respeta las instrucciones locales compatibles» (`core/office.py:400`) y, solo al final, «Conserva los archivos versionados de la copia» (`core/office.py:373`). Los recibos de las sesiones descartadas terminan indicando que el revisor actualizó la evidencia y el relevo, de modo que entendió que debía escribirlos.

### Por qué no se frenó el bucle

- El descarte entra en la rama de reintento técnico (`core/office.py:1786`) y suma `retries`.
- `signature` (`core/office.py:448`) solo normaliza dígitos, y la ruta alterna entre tres archivos. El contador `same` solo llegó a cuatro con cuatro descartes seguidos del mismo archivo.
- Cada escalada (`core/office.py:1814`) devuelve los contadores a cero y programa una espera. La causa no desaparece al esperar.

### Recursos

- El servicio estuvo 12 h 42 min activo, consumió 12 h 7 min de CPU y alcanzó 9,1 GiB de memoria y 3,2 GiB de intercambio. La máquina dispone de 50 GiB de memoria y 16 GiB de intercambio, y `/tmp` es `tmpfs` de 25 GiB.
- El repositorio gestionado tiene 63 commits, 4,42 GiB de objetos sueltos (4502, ningún paquete) y 0,44 GiB versionados en HEAD. Cada checkpoint añadió entre 217 y 282 MiB de objetos nuevos (ocho últimos) porque unos 130 archivos de imagen se regeneran con bytes distintos en cada ejecución de las pruebas.
- `Office.execute` copia el árbol entero, `.git` incluido, a `/tmp` (`core/office.py:1559`). `check_delivery` hace otra copia por intento (`core/office.py:1435`) y una revisión con una repetición puede mantener tres copias a la vez.

### Copia con `.git` superficial

Medida en un repositorio sintético de 5 commits de 8 MiB de datos aleatorios cada uno (46 MiB), creado en una carpeta temporal y eliminado después:

| Copia | Tamaño de `.git` |
| --- | --- |
| Completa | 46 MiB |
| `git clone --depth 1 --no-local file://…` | 7,8 MiB |
| `--depth 2` | 16 MiB |

Con la copia de `.git` de profundidad 2, más el índice y `info/exclude` del original, `git status`, `git log` y `git diff HEAD~1 --stat` funcionaron y el HEAD coincidía con el original. `git cat-file -t HEAD~2` falló, como se espera. Sin el índice copiado, `git status` informa de todo como borrado: el índice es imprescindible.

## Decisión

- Clasificar por extensión (A), con el contador de descartes y el encargo reforzado.
- Copia con `.git` superficial de profundidad 2 (I) solo cuando el almacén supera 1 GiB, con retroceso a la copia completa.
- Descartadas B, C, D, E (como única medida), F, G, H y J.

## Justificación

A reproduce lo que SPEC-003 RF-001 pidió y mantiene la comprobación independiente como garantía de aprobación. B y C no ofrecen una garantía real. D y H exigen ampliar permisos. E ya falló. F traslada el trabajo al usuario. I conserva los comandos de Git y evita copiar historial.

## Riesgos pendientes

- Una comprobación del proyecto que lea más de dos commits fallaría en una copia ligera y se vería como un fallo de la entrega. Se mitiga con el umbral de 1 GiB y el retroceso, y se documenta. Si ocurre, la causa sería visible en el registro de la comprobación.
- Un documento versionado puede ser una entrada de las pruebas. La comprobación independiente se ejecuta sobre el original, así que el efecto sería un dictamen favorable que no cambia el resultado de las pruebas. Se vigila con la medida de descartes por entrega.
- La lista de extensiones puede necesitar ajustes. Está concentrada en una constante.
