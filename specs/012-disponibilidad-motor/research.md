# Investigación · SPEC-012

## Preguntas investigadas

¿Cómo detectar trabajo ajeno sin generar una petición de inferencia ni leer datos privados de otro servicio?

## Alternativas

| Señal | Alcance | Límite |
| --- | --- | --- |
| Bloqueo del servidor y la raíz | Exclusión entre usuarios de las mismas rutas | No cubre otros clientes |
| Catálogo de modelos | Identidad y ventana | Un motor ocupado también responde |
| Métricas de peticiones | Trabajo actual del motor compartido | Depende del servidor y caduca inmediatamente |

## Evidencias

En `397baf2` un doble de loopback con una petición activa y un modelo compatible pasó la comprobación previa del banco. El caso se reproduce en AC-001. En `44d0d85`, `core.telemetry.scrape` requiere además cuatro contadores de rendimiento, pierde series repetidas y no devuelve la cola. Modificarlo afectaría al panel.

## Fuentes

- [Servidor de llama.cpp, GET /metrics](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), consultado el 2026-12-18. Las métricas se habilitan con `--metrics`. El modo enrutador puede exigir identificar el modelo.
- [Telemetría](../../core/telemetry.py), [configuración y bloqueos](../../core/common.py) y [sonda del banco](../../tests/live_review.py) en `44d0d85`.

## Decisión

Combinar bloqueos, catálogo y una lectura específica de `llamacpp:requests_processing` y, si está presente, `llamacpp:requests_deferred`. Usar `GET /metrics` sin parámetros. Si el servidor exige otra ruta, credenciales o parámetros, la ocupación queda sin verificar.

## Justificación

Un cero explícito en actividad permite distinguir inactividad de ausencia de señal. Toda serie pertinente debe ser interpretable. Una positiva válida indica ocupación incluso si otra carece de valor válido.

## Riesgos pendientes

La consulta no reserva el motor. Un cliente externo puede empezar después. Conservar la coordinación con el operador. No se ha comprobado el formato de ninguna instalación personal.
