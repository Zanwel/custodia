# Lectura de la decisión y las métricas

La [API del panel](../../../docs/reference/api.md) conserva las rutas y la configuración de escritura. Cuando existe una decisión local, sus campos son `policy`, `effort`, `reason` y `phase`. La nube puede devolver null. Las ubicaciones son las siguientes.

| Consulta | Decisión |
| --- | --- |
| GET /api/state | `projects[].reasoning` (última), `projects[].live.reasoning` (activa), `projects[].events[].decision` (evento de razonamiento cuando cambia) |
| GET /api/session?id=ID | `reasoning` de la última sesión del proyecto |
| GET /api/telemetry | `live[].reasoning` de cada sesión activa |

En trabajo con `policy=adaptive`, `effort` es low, high, xhigh o auto y expresa el nivel solicitado. Los motivos nuevos de `reason` se traducen en el panel.

| Valor | Condición |
| --- | --- |
| intermediate | Peso 3 o 4 |
| complex | Peso desde 5, incluida QA ordinaria |
| visual | Mínimo Alto por trabajo visual |
| failure | Primer fallo de entrega |
| rejection | Primer rechazo de QA |
| fallback | Nivel objetivo no disponible, con más opciones de la escala que solo Bajo |

Se conservan routine, review, audit, failures, rejections, refocus, limited (solo Bajo disponible), unknown, rejected, docs, manual y default. Si se reduce el objetivo por el perfil se muestra limited o fallback en lugar del motivo de partida. La guía mantiene refocus.

En GET /api/state, `projects[].stats.adaptive_effort` sigue el [modelo de agregados](../data-model.md). Los clientes pueden omitir campos desconocidos. Las instantáneas antiguas pueden carecer del objeto.
