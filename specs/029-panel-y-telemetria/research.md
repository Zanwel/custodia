# Investigación · SPEC-029

## Preguntas investigadas

1. Por qué el panel no detecta Claude Code.
2. Cuándo actualizan los servidores sus contadores y qué tiempos dan durante una petición.
3. Qué problemas de diseño tiene el panel.

## Alternativas

| Alternativa | Ventajas | Inconvenientes |
| --- | --- | --- |
| Reescribir la unidad de systemd al actualizar | Corrige el `PATH` en origen | No cubre el arranque manual ni una instalación posterior de un agente, y toca un archivo que el usuario puede haber editado |
| Ampliar el `PATH` del proceso con directorios conocidos | Funciona sin reinstalar y al pulsar **Comprobar** | Cambia qué `node` se encuentra: uno en `~/.local/bin` haría montar todo `~/.local` en el aislamiento |
| Buscar cada agente en una lista de directorios si no está en el `PATH` | Lo anterior sin tocar el resto de ejecutables | Hay que mantener una lista |
| Contar fragmentos como tokens para estimar Decode | Da cifra con cualquier servidor | Falso con decodificación especulativa o fragmentos agrupados |
| Usar los tiempos acumulados de cada fragmento | Medición del propio servidor | Requiere pedirlos y tolerar un rechazo |

## Evidencias

- **Detección.** La unidad instalada contiene `PATH=<opencode>:<node>:/usr/local/bin:/usr/bin:/bin`, generado por `environment()` en `custodia`. El instalador oficial de Claude Code deja un enlace en `~/.local/bin/claude`. `/api/state` devuelve `agents.claude: false` y `command -v claude` lo encuentra en la terminal.
- **Contadores.** En `tools/server/server-context.cpp` de llama.cpp, `metrics_on_prediction` se llama desde `callback_on_reset`, al liberar la petición, y suma entonces todos los tokens generados. Los de entrada se vuelcan cuando el lote produce salida.
- **Tiempos por fragmento.** Con `timings_per_token`, cada fragmento lleva `predicted_n`, `predicted_ms` y `predicted_per_second` acumulados desde el inicio. Con `return_progress`, los fragmentos durante la lectura llevan `prompt_progress` con `total`, `cache`, `processed` y `time_ms`, en un evento con el rol y `content` nulo. Si se piden las dos cosas, esos eventos llevan también `timings`, con `predicted_n` a 0. El ejemplo de su README muestra una entrada en caché con un token nuevo en 30,958 ms: 32 tok/s.
- **Primer token.** `Stream.feed` toma como primer token cualquier fragmento que contenga `"content"`, incluido el del rol.
- **Media.** `Activity.count` suma velocidades y el panel las divide entre el número de peticiones, así que una petición de un token pesa igual que una de 9000.

## Auditoría del panel

Capturas de las ocho vistas con cinco proyectos sintéticos, a 1440 y 390 px, en claro y oscuro, y lectura de `web/app.js` y `web/style.css`.

| Id | Hallazgo | Resolución |
| --- | --- | --- |
| A-01 | El enlace de vuelta «Proyectos →» de la ficha apunta hacia delante | Flecha hacia la izquierda, delante del texto |
| A-02 | Con cuatro cifras no hay separador de miles («4200» junto a «10.000») | Separador siempre en español |
| A-03 | El porcentaje muestra dos decimales | Un decimal como máximo |
| A-04 | «Cola de trabajo» salta a dos líneas al seleccionarse | Una sola línea en todos los estados |
| A-05 | Las etiquetas de los campos emparejados no se alinean | Campos alineados por la parte superior |
| A-06 | Las líneas entre filas terminan en curva y sobresalen | Separadores rectos dentro del margen |
| A-07 | Configuración repite Claude y Codex en dos listas y no dice cómo resolver una ausencia | Una lista de agentes con estado y solución y otra de herramientas |
| A-08 | Guardar queda al final de un formulario largo sin indicar cambios pendientes | Barra de guardado visible al modificar un campo |
| A-09 | El pie lateral «Entorno local» no explica el punto de color | Estado del motor en texto |
| A-10 | El motor ocupa en Resumen seis filas de datos que apenas cambian | Cuatro filas y enlace a Configuración |
| A-11 | El foco es un halo translúcido poco visible, no hay enlace para saltar al contenido, el menú no se traduce y la vista activa no se anuncia | Contorno sólido, enlace de salto, etiqueta traducida, `aria-current` y `aria-pressed` |
| A-12 | La sesión en curso de la Cola no se puede pausar ahí | Botón de control en cada fila de En ejecución |
| A-13 | Un plan largo empieza por las tareas aprobadas | FR-015 |
| A-14 | Un refresco cierra desplegables y quita el foco | FR-016 |
| A-15 | Telemetría dedica un bloque de guiones a cada proyecto sin datos | FR-017 |
| A-16 | Actividad es una lista sin fechas ni filtro por proyecto | FR-018 |
| A-17 | Lo que está bloqueado no destaca en Resumen | FR-006 |

## Fuentes

- llama.cpp, `tools/server/server-context.cpp`, `server-task.cpp` y `README.md`, rama `master`, consultados el 2026-12-22: <https://github.com/ggml-org/llama.cpp/tree/master/tools/server>.
- La búsqueda de documentación pública de NInfer no dio resultados. Su comportamiento se deduce de los campos que ya usa Custodia.

## Decisión

Buscar los agentes en directorios conocidos, pedir tiempos y progreso con una repetición de respaldo, y calcular ventanas sobre los contadores acumulados del servidor.

## Justificación

Resuelve la instalación actual sin intervención, usa solo mediciones del servidor y no depende de cuándo actualice cada motor `/metrics`.

## Riesgos pendientes

- El comportamiento de NInfer con `return_progress` se comprobará en el primer uso real. Hasta entonces figura como no verificado en el registro de validación.
