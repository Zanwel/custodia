# Investigación · SPEC-022

## Preguntas investigadas

1. ¿Cómo se crea una release con notas propias y sin crear la etiqueta por accidente?
2. ¿Qué flujo se ejecuta al enviar una etiqueta a un commit antiguo?
3. ¿Qué commit corresponde a cada versión del registro?

## Hallazgos

| Pregunta | Hallazgo | Fuente |
| --- | --- | --- |
| 1 | `gh release create TAG --notes-file F --title T --verify-tag` crea la release y aborta si la etiqueta no existe en el remoto. `--latest=false` evita marcarla como la más reciente. `gh release edit TAG --notes-file F` actualiza las notas | [Manual de gh](https://cli.github.com/manual/gh_release_create), [gh release edit](https://cli.github.com/manual/gh_release_edit) |
| 2 | Un envío de etiqueta ejecuta los flujos definidos en el commit etiquetado. Las versiones anteriores a este flujo no lo contienen, así que necesitan `workflow_dispatch`, que se ejecuta con el flujo de la rama por defecto | [Eventos que disparan flujos](https://docs.github.com/actions/reference/events-that-trigger-workflows) |
| 3 | `git log -S` sobre `core/common.py` encuentra el commit que introduce cada versión de 2.5.0 a 2.8.1 y 2.0.0. 2.1.0 a 2.4.0 son retroactivas, asignadas en `bd8dd2e` por SPEC-011: ningún commit tuvo esas versiones, y sus secciones citan los commits de cada entrega | Historia de Git del 2026-12-21 |

## Decisiones

- Notas desde el registro, con enlaces absolutos en la etiqueta, porque los enlaces relativos no funcionan en la página de releases.
- Para las retroactivas, el commit citado que desciende de los demás: es el estado del código que entregó la versión.
- Ejecución manual desde `main` para las etiquetas antiguas.

## Riesgos

- Una sección retroactiva cuyos commits citados no forman una cadena. La herramienta falla y la versión se decide a mano en una aclaración.
