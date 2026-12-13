# Constitución de Custodia

Estas reglas se aplican al desarrollo del repositorio de Custodia. Los proyectos que supervisa tienen sus propias instrucciones y permisos.

## Commits y publicación

- **Commits locales.** Puedes preparar cambios y crear commits en este repositorio sin pedir permiso. Incluye solo los archivos de la tarea y comprueba el contenido preparado antes de confirmar.
- **Push.** Pide autorización al usuario antes de cada `git push`. Indica qué commits vas a publicar, en qué remoto y en qué rama. Una petición explícita de publicar esos cambios cuenta como autorización para ese envío. La autorización de un envío anterior no se extiende al siguiente.
- **Privacidad.** El repositorio es público. Mantén fuera de Git las credenciales, los perfiles personales, los registros privados y los datos de proyectos gestionados.

## Principios de operación

El panel escucha en loopback. La implementación empieza en pausa y solo entra en la cola cuando el usuario la autoriza. La documentación tiene su propia cola.

Los agentes y los comandos de comprobación se ejecutan en Bubblewrap. Custodia conserva los bloqueos, atiende una petición de inferencia por pasarela y verifica las entregas de forma independiente. Guardar un checkpoint conserva el trabajo, pero la aprobación requiere la revisión correspondiente.

Consulta [AGENTS.md](AGENTS.md) para el flujo de desarrollo y [Operación](docs/operacion.md) para las garantías de ejecución y recuperación.
