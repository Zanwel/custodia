# ¿Cuánto razonamiento necesita el revisor de Custodia?

**Propuesta para el modo Adaptativo · Pendiente de implementación y de medición con un motor real.** Registro de la propuesta original. La especificación vigente es [spec.md](../spec.md).

Probaría **`high` desde la primera revisión de cada tarea**, también tras una corrección. Mantendría `low` como punto de partida para desarrollar y corregir, y `high` para la auditoría final. Reservaría `xhigh` para la comparación controlada y la selección manual cuando el perfil lo admita.

[Requisitos](requirements.md) · [Arquitectura](architecture.md) · [Panel](design.md) · [Pruebas y ensayo](testing.md) · [Tareas](tasks.md) · [Manifiesto SDD](custodia.json)

## Por qué invertir en la primera revisión

En un plan manual, una tarea puede quedar aprobada definitivamente tras una sola revisión. Si QA rechaza una entrega correcta, se puede observar el coste del ciclo de corrección y nueva revisión. Si aprueba una entrega defectuosa que supera las pruebas disponibles, el supervisor puede seguir avanzando sin recibir señal de error. Los dos rechazos que hoy elevan el esfuerzo de corrección nunca llegarán en ese caso. En SDD, la auditoría final ofrece otra oportunidad de detectar el defecto, posiblemente después de que otras tareas ya dependan de él.

Por ejemplo, una función debe limitar un entero a un intervalo cerrado y rechazar intervalos invertidos. Las pruebas públicas cubren los extremos y los valores interiores. Repetirlas deja abierta la pregunta de qué ocurre si el límite inferior supera al superior. El beneficio que buscamos con Alto es que el revisor derive esa prueba del criterio, la ejecute y comunique una reproducción precisa si falla. La respuesta se puede contrastar con una prueba de referencia oculta.

## Qué nivel probar en cada fase

La columna actual corresponde a la [política implementada](../../../core/reasoning.py) con un perfil que declara Bajo y Alto. Cada fila indica lo que se solicita al motor.

| Fase o situación | Actual | Propuesta | Razón |
| --- | --- | --- | --- |
| Desarrollo (`DEV`) y corrección (`FIX`) ordinarios | `low` | `low` | Las pruebas, el diagnóstico de QA y los reintentos permiten concentrar el esfuerzo en problemas observados. |
| Dos fallos de entrega en una fase o dos rechazos directos de la tarea | `high` | `high` | Un intento evaluable de DEV o FIX para replantear la solución. |
| Revisión independiente de tarea (`QA`), inicial y tras FIX | `low` | **`high`** | Buscar criterios sin cubrir, interacciones y regresiones antes de aprobar. |
| Auditoría final de SDD o vigilancia | `high` | `high` | Comprobar el conjunto. Evaluar por separado si Muy alto descubre defectos de integración adicionales. |
| Documentación local | Ajuste convencional compatible | Igual | Tiene su propia autorización y objetivo. |

En vigilancia, las unidades ordinarias de desarrollo se guardan sin una revisión por tarea. La revisión final llega tras `DONE`. El cambio propuesto se concentra en planes manuales y SDD.

## Cómo elegir entre Bajo, Alto y Muy alto

- **Bajo** es la referencia. Si identifica los mismos defectos con la misma fiabilidad y menor coste, conviene conservarlo para ese tipo de revisión.
- **Alto** es el candidato inicial. La revisión requiere relacionar criterios, código y pruebas. El supervisor ya gestiona ese nivel en auditoría. Su coste adicional se pagaría en cada tarea, incluidas las correctas.
- **Muy alto** merece una prueba específica en regresiones entre módulos y auditorías. Tendría que descubrir fallos que Alto deja pasar y emitir dictámenes útiles dentro del mismo plazo y límite de salida. Dos rechazos previos también pueden indicar que el revisor está funcionando bien. Usarlos para subir automáticamente a Muy alto confundiría la dificultad de corregir con la de revisar.

Un cierre por longitud sin acciones tampoco demuestra que falte razonamiento. Custodia ya orienta al revisor hacia una comprobación concreta y puede renovar su sesión. Escalar en ese punto podría consumir más del mismo presupuesto. Una segunda opinión automática añadiría otro turno y exigiría resolver dictámenes contradictorios. Este diseño mantiene un revisor por entrega y la recuperación existente.

## Qué daría por demostrado

El [registro de validación](../../../docs/development/validation.md#razonamiento-adaptativo) acredita el funcionamiento con respuestas simuladas. El nivel ideal para cada modelo sigue abierto. El [ensayo](testing.md#ensayo-con-motor-real) compara los mismos checkpoints, incluidos controles correctos, y distingue la calidad del dictamen del resultado de la comprobación automática.

La implementación candidata quedaría terminada al verificar la política, la recuperación, la compatibilidad y su presentación en ambos idiomas. Para recomendar el cambio por rendimiento o calidad en un perfil concreto se necesita además el resultado comparativo. Si el ensayo es inconcluyente, se conserva Bajo como referencia operativa y se documenta la incertidumbre.
