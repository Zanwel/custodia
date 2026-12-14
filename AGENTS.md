# Desarrollo de Custodia

Durante la adopción de SDD, continúa [SPEC-005](specs/005-sdd-foundation/spec.md) siguiendo su [procedimiento de recuperación](specs/005-sdd-foundation/plan.md#recuperación).

Antes de trabajar, lee la [constitución](specs/constitution.md), el [README](README.md) y la [guía de operación](docs/README.md). Este repositorio contiene el supervisor genérico. No edites las aplicaciones gestionadas, los datos privados de `.local/` ni los supervisores anteriores al desarrollar Custodia.

## Garantías del supervisor

- Mantén el panel en loopback. Valida el origen, el objeto y el destino de cada acción. Excluye los secretos del HTML y escapa cualquier texto dinámico, incluidas las respuestas del modelo.
- Ejecuta los comandos de proyectos gestionados únicamente en Bubblewrap. Conserva el turno único de inferencia por pasarela, el bloqueo del repositorio, la comprobación independiente y el tratamiento de interrupciones.
- Mantén la implementación de los proyectos nuevos en pausa. La autorización para generar documentación se gestiona por separado.

## Verificación y entrega

- Usa repositorios temporales y ejecuta `./custodia test` antes de cerrar cambios. Las pruebas con inferencia real son optativas y requieren el motor libre. Consulta el [registro de validación](docs/development/validation.md) para reproducir los recorridos.
- Si modificas `web/`, comprueba los flujos afectados en navegador, incluido un ancho móvil. Registra los resultados y los límites de lo verificado.
- Puedes hacer commits locales sin pedir permiso. Antes de cada push aplica la [regla de autorización](specs/constitution.md#xi-git-y-publicación).
