# Proyectos gestionados

## Estados de un proyecto

| Estado | Significado |
| --- | --- |
| En pausa | La implementación está detenida. Los proyectos nuevos empiezan así |
| En cola | Autorizado. Espera su turno o un reintento programado |
| En ejecución | Tiene una sesión activa |
| Pausando… | Se ha solicitado la interrupción. Custodia cierra la sesión y guarda el avance antes de liberar el turno |
| Bloqueado | No quedan tareas que puedan avanzar con el orden o las dependencias actuales |
| Completado | Todas las tareas aprobadas, incluida la auditoría cuando corresponda |

La documentación tiene su propio estado y puede estar en marcha mientras la implementación está en pausa. **Empezar a documentar ahora** está marcado inicialmente, tanto en un proyecto nuevo como en una [ampliación](spec-driven-development.md#ampliar-un-proyecto-gestionado). En la terminal, `custodia add RUTA --mode spec --agent opencode --prompt "…"` también encola la documentación. Puedes detenerla en la ficha con **Detener**.

Mientras la ficha indica **Deteniendo…**, Custodia está cerrando la sesión. Al volver a **Borrador** puedes documentar de nuevo, cancelar la ampliación o retirar la ficha. Si reinicias el servicio durante una parada solicitada, la documentación queda en borrador.

## Supervisores externos

Los repositorios con un supervisor propio heredado (`supervision/runner.py` y `.watch/lock`) aparecen en el panel para consultar su progreso. **Lanzar supervisor** y **Detener supervisor** permiten controlar ese proceso con comprobaciones de bloqueo e identidad. Mientras uno de ellos se ejecuta, Custodia no inicia sesiones locales para evitar competir por la GPU.
