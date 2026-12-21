# Plan · SPEC-020

## Resumen técnico

Una orden de desarrollo, `python3 tests/vigencia.py`, recorre las especificaciones activas, toma la última ronda aprobada de cada revisión y lista los commits posteriores que cambian su alcance. Reutiliza los analizadores de `tests/test_docs.py` y consulta Git en modo de solo lectura. Solo informa: no forma parte de `./custodia test`, que sí ejecuta sus pruebas.

## Contexto arquitectónico

`tests/test_docs.py` ya interpreta las tareas (`parse_tasks`), las rondas (`review_rounds`), el commit revisado (`reviewed_commit`), los campos (`field`) y el índice (`ROW`). La [política de QA](../qa-policy.md#invalidación) enumera los cambios que no invalidan. El [flujo](../workflow.md#trazabilidad) describe hoy la comprobación manual con `git diff`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Dos tareas con QA propia |
| II. Simplicidad arquitectónica | Un módulo de pruebas con la biblioteca estándar y Git |
| III. Seguridad y privacidad | Solo lee el repositorio. No muestra contenido de archivos, solo rutas y SHA |
| IV. Aislamiento de proyectos | No toca proyectos gestionados ni `.local/` |
| V. Resiliencia e integridad | No escribe archivos ni el índice de Git |
| VI. Verificación independiente | Ayuda al coordinador a pedir rondas nuevas. No sustituye al revisor |
| VII. Compatibilidad | Sin cambios en la CLI ni en los formatos |
| VIII. Calidad y pruebas | Pruebas con repositorios temporales |
| IX. Trazabilidad | Relaciona revisiones, commits y archivos |
| X. Autonomía controlada | La decisión sobre cada candidato sigue siendo del coordinador |
| XI. Git y publicación | Sin operaciones de escritura en Git |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/vigencia.py` | Orden nueva de comprobación |
| `tests/test_vigencia.py` | Pruebas con repositorios temporales |
| `specs/workflow.md` | Trazabilidad y convergencia remiten a la orden |
| `docs/development/testing.md` | Uso y límites |
| `specs/roadmap.md` | Retira la propuesta atendida |

## Diseño propuesto

1. **Especificaciones activas.** Leer `specs/index.md` y quedarse con las filas en `DRAFT`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `IN_PROGRESS`, `IN_FINAL_REVIEW` o `BLOCKED`. Las verificadas, canceladas y sustituidas se omiten.
2. **Aprobaciones vigentes.** Por cada informe de `reviews/`, tomar la última ronda. Solo cuenta si su veredicto es `APPROVED`: si no, se informa `sin aprobación vigente` y no se compara. El commit revisado debe existir y ser antecesor de `HEAD`; si falta o no lo es, se informa un error de esa revisión.
3. **Alcance.**
   - Tarea: las rutas entre comillas invertidas del campo `Archivos` y la expresión «ambos README», que equivale a `README.md` y `README.en.md`, más la propia sección de la tarea en `tasks.md`. Una ruta que termina en `/` cubre la carpeta. Si no queda ninguna ruta, es un error de esa revisión.
   - Especificación: los artefactos de la carpeta salvo `reviews/`.
   - Auditoría final: los artefactos de la carpeta salvo `reviews/` más la unión de los campos `Archivos` de todas sus tareas.
4. **Candidatos.** `git rev-list --reverse SHA..HEAD -- rutas` da los commits. Para cada commit y archivo se descarta el cambio si:
   - el commit contiene la línea `Revisión editorial: APPROVED`;
   - el archivo es un informe de `reviews/`;
   - en `tasks.md`, solo cambian casillas y líneas `Estado`, `Commit`, `QA` y `- Bloqueo:`. En una revisión de tarea se compara solo su sección; en las de especificación y auditoría, el archivo entero. Se compara el texto antes y después del commit sin esas líneas;
   - en `spec.md`, solo cambian las líneas `- Estado:` y `- Bloqueo:`, que son campos del [registro de QA](../workflow.md#commits-e-integración), o además `- Versión:` en una revisión de tarea o de especificación;
   - en `specs/index.md`, solo cambia la fila de la especificación;
   - en una revisión de tarea o de especificación, es un ajuste de versionado: la asignación `VERSION` de `core/common.py`, la fila `Versión` de `docs/reference/configuration.md` o los encabezados de versión de `CHANGELOG.md`. En la auditoría final estos cambios y `- Versión:` son candidatos, porque la política le reserva la primera asignación y el recálculo que cambia el incremento.
   Cualquier otra línea modificada convierte el cambio en candidato. Un borrado o un renombrado se informa con la ruta original. Un commit de fusión se compara con su primer padre.
5. **Salida.** Una línea por revisión: `vigente`, `sin aprobación vigente`, `candidatos` con los SHA cortos y las rutas, o `error` con el motivo. Código 0 sin candidatos ni errores, 1 con candidatos y 2 con algún error o uso incorrecto. El 2 prevalece sobre el 1.

## Flujo de datos

Índice → carpetas activas → informes → última ronda aprobada → alcance → `git rev-list` → `git show` del archivo antes y después → clasificación → informe.

## Interfaces y contratos

Orden `python3 tests/vigencia.py [--root RUTA]`, con la raíz del repositorio por defecto. Sin cambios en la CLI de Custodia.

## Archivos relevantes

- `tests/test_docs.py`: analizadores que se reutilizan por importación.
- `specs/qa-policy.md`: lista de cambios no invalidantes.

## Dependencias

Ninguna nueva. Git ya es un requisito del entorno.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Hacer fallar `./custodia test` | Exigiría registrar en un formato nuevo cada decisión del coordinador |
| Comparar el árbol completo desde el commit revisado | Señalaría cada tarea posterior de la misma especificación |
| Clasificar por el mensaje del commit | Un commit de registro puede incluir cambios de contenido, como el caso R1-03 de SPEC-017 |

## Estrategia de implementación

T001 implementa la orden y sus pruebas. T002 actualiza el flujo, la guía de pruebas y el roadmap, y depende de T001 para citar la orden real.

## Estrategia de pruebas

`tests/test_vigencia.py` crea repositorios temporales con un índice, una especificación activa, una tarea aprobada y commits posteriores de cada clase. Comprueba el código de salida, la clasificación, los errores, las carpetas, los borrados, las fusiones y que el árbol y el índice de Git no cambian. Una prueba ejecuta la orden sobre el repositorio real y solo afirma la duración y la inmutabilidad, porque su código de salida depende del estado de las especificaciones activas.

## Seguridad

No ejecuta código del repositorio. Las rutas proceden de los artefactos y se pasan a Git como argumentos tras `--`.

## Privacidad

Solo muestra rutas versionadas y SHA.

## Rendimiento

Una llamada a `rev-list` por revisión y dos `git show` por archivo afectado. Menos de cinco segundos de reloj sobre el repositorio actual, sin margen adicional en la prueba.

## Concurrencia

No aplica: es de solo lectura.

## Persistencia

No aplica: no guarda estado.

## Recuperación

No aplica: cada ejecución es independiente e idempotente.

## Compatibilidad

Sin cambios en contratos. Los informes antiguos sin `Commit revisado` se informan como error de esa revisión.

## Migraciones

No aplica.

## Rollback

Eliminar la orden y restaurar el texto del flujo.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Falsos positivos por tareas posteriores | Se informan como candidatos y decide el coordinador |
| Rutas escritas sin comillas invertidas | Se documenta el formato y la equivalencia de «ambos README» |
| Cambios de formato en `test_docs.py` | Se importan sus funciones en lugar de copiarlas |
