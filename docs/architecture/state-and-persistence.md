# Datos

| Ruta | Contenido |
| --- | --- |
| `.local/projects.json` | Proyectos, tareas, cola, estadísticas y eventos. Se escribe con reemplazo atómico |
| `.local/motor.json` | Configuración del modelo y de la cola. `auto` controla la detección, `reasoning_policy` la política y `reasoning_effort` el nivel convencional |
| `.local/reasoning-rejected.json` | Modelo y servidor que rechazaron el parámetro, si se produjo un rechazo explícito |
| `.local/live.json` y `.local/live-queue.json` | Informes opcionales de las [pruebas con inferencia real](../development/testing.md#pruebas-con-inferencia-real) |
| `.local/runs/<id>/` | Registros JSONL de cada sesión, salida de pruebas y destinos de red |
| `.local/agents/<id>/` | HOME persistente de cada papel (desarrollo, QA, documentación) y caché |
| `.local/x11` | Pantalla virtual extraída de los paquetes de Ubuntu |
| `<proyecto>/.custodia/notas` | Notas del agente, excluidas de Git |

Por defecto, la raíz de proyectos es la carpeta superior a Custodia. `CUSTODIA_ROOT` cambia esa raíz para las altas nuevas y las rutas relativas. Las fichas existentes guardan rutas absolutas. `CUSTODIA_DATA` cambia la ubicación del registro, la configuración, las sesiones y los registros de ejecución. La pantalla virtual permanece en `.local/x11` dentro de Custodia.
