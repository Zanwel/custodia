# Razonamiento adaptativo en Custodia

**Versión 1 · Implementada con activación explícita.** Consulta la [guía de uso](../../../docs/architecture/reasoning.md#razonamiento-del-modelo-local) y la [validación](../../../docs/development/validation.md#razonamiento-adaptativo). La comparación de rendimiento con inferencia real queda pendiente.

[Requisitos](requirements.md) · [Decisiones técnicas](architecture.md) · [Panel](design.md) · [Pruebas](testing.md) · [Plan de trabajo](tasks.md) · [Manifiesto SDD](custodia.json)

## Cómo se activa

En **Configuración → Inferencia local → Razonamiento**, elige **Adaptativo** y guarda. El panel explica qué nivel ha solicitado Custodia y por qué. Para volver al comportamiento anterior, selecciona un nivel fijo o el predeterminado del motor. El cambio se aplica al siguiente intento, incluida la reanudación tras una pausa.

| Situación | Esfuerzo solicitado si el perfil lo admite |
| --- | --- |
| Desarrollo y corrección ordinarios, incluidos los primeros reintentos | Bajo |
| Dos fallos de entrega o dos rechazos de QA de la misma tarea | Alto durante un intento de desarrollo o corrección |
| Revisión independiente de una tarea | Bajo |
| Auditoría final de un plan SDD o del modo vigilancia | Alto |
| Generación excesiva sin ninguna acción, con medición fiable | Un relevo controlado a Bajo en desarrollo o corrección |
| Documentación con OpenCode | Se conserva el ajuste previo de documentación |
| Claude Code, Codex y supervisores externos | Sin cambios |

**Ejemplo.** Una tarea falla dos veces al ejecutar su prueba. Custodia solicita Alto en el siguiente intento. El agente corrige el defecto y supera la comprobación. La revisión independiente comienza en Bajo. Si la aprueba, la tarea siguiente también empieza en Bajo. Al llegar a la auditoría final, Custodia solicita Alto.

## Qué problema resuelve

Queremos reducir el tiempo y los tokens que cuesta obtener una entrega aprobada. Un recuento elevado de razonamiento puede corresponder a trabajo útil. Para decidir cuándo intervenir, Custodia necesita distinguir una generación prolongada de una compilación, una prueba, la preparación de contexto o una respuesta válida.

La propuesta separa dos capacidades. La elección del nivel puede funcionar con las fases y los resultados de Custodia. La interrupción temprana depende de que el motor ofrezca un contador específico durante la generación. Si llega al cierre del paso, solo servirá para decidir qué hacer después.

## Alcance y límites

- Una política global opcional, con decisiones y contadores independientes por tarea. Se aplica a planes manuales, SDD y vigilancia con OpenCode local.
- Se mantienen los permisos, la cola, las comprobaciones independientes, los checkpoints y las reglas de recuperación. Los proyectos nuevos siguen en pausa.
- Quedan fuera los cambios de modelo, contexto, salida máxima, temperatura, acceso a Internet, consumo de nube y ejecución simultánea. Tampoco se pide al modelo que revele su razonamiento.
- Los umbrales de [RF-004](requirements.md#rf-004--detectar-generación-sin-acciones) son hipótesis iniciales. La primera comparación debe incluir el modo Bajo fijo para saber si la adaptación aporta valor.

## Cuándo considerar terminada la función

Los casos de [aceptación](testing.md) deben demostrar decisiones reproducibles, compatibilidad con configuraciones anteriores, recuperación sin perder trabajo y ausencia de aprobaciones prematuras. La interfaz debe explicar la decisión en español e inglés. El [ensayo de rendimiento](testing.md#ensayo-de-rendimiento) debe distinguir el resultado funcional del ahorro medido. Hasta disponer de mediciones comparables, el modo seguirá siendo opcional y no se prometerá una mejora de velocidad.
