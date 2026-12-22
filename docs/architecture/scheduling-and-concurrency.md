# Cola

La cola persiste en disco. Cada carril libre busca el primer proyecto compatible que tenga trabajo listo y que esté libre. Usa **Subir**, **Bajar** o **Dar prioridad** para cambiar ese orden. En **Configuración → Proyectos locales simultáneos** puedes elegir entre uno y cuatro proyectos. El valor predeterminado es uno. Cada pasarela local atiende una petición de inferencia a la vez.

Los controles de orden mueven únicamente los proyectos de **En espera**, incluida la documentación pendiente. Los proyectos pausados y las sesiones activas conservan su sitio. Custodia reserva el directorio del repositorio durante las operaciones de alta y relectura y durante cada turno, incluida la comprobación y el checkpoint. Si otra instancia de Custodia mantiene esa reserva, el alta o la relectura avisa de la ocupación. El planificador busca otro proyecto sin consumir intentos. El bloqueo es cooperativo y no impide cambios manuales de otros programas.

- En **SDD**, una tarea puede avanzar si todas sus dependencias están verificadas. Mientras otra tarea espera o está bloqueada, el plan puede seguir por una rama independiente.
- En **plan manual**, se atiende la primera tarea pendiente. En **vigilancia**, el agente elige el próximo trabajo a partir del plan del repositorio.
- Si no hay trabajo listo en un proyecto, el carril busca el siguiente. Si un proyecto queda bloqueado, **Si un proyecto se bloquea** permite seguir con el siguiente, que es el valor predeterminado, o pausar los demás, tanto los que esperan como los que están en ejecución.

La implementación solo entra en la cola cuando la autorizas. Un proyecto documentado puede esperar en pausa todo el tiempo que quieras.

En un plan manual pausado o bloqueado, **Editar criterio** modifica la primera tarea pendiente o bloqueada. Antes de guardar se comprueban su identificador, la versión del criterio, el comando y el texto. Si otra pestaña ya lo cambió, vuelve a abrir el editor para ver la versión actual.
