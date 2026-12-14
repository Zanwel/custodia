# Plan de desarrollo

Los cambios T001 a T006 están implementados. El [registro de validación](../../../docs/development/validation.md#razonamiento-adaptativo) recoge la evidencia y sus límites. Los identificadores corresponden al [manifiesto](custodia.json). Las rutas de código y pruebas se resuelven desde la raíz de Custodia.

## M1 · Selección del esfuerzo

### T001 · Configuración y capacidades

Definir la compatibilidad con los ajustes actuales, la validación del modo nuevo y la selección permitida por perfil. Cubrir C01 y C07, incluidos los cambios de modelo con detección automática.

### T002 · Decisión al reservar el turno

Aplicar la tabla por fase y los dos contadores de calidad. Aislar el estado por proyecto, intento y versión de tarea. Cubrir C02 a C06, C14 y C15. Verificar en la petición saliente qué nivel se solicitó.

## M2 · Detección e intervención

### T003 · Medición atribuible al paso

Separar muestras en directo, contadores finales y cobertura desconocida. Comprobar con señales simuladas los casos C08 a C11 y C16, inicialmente sin interrumpir procesos. Esta tarea puede avanzar en paralelo a T002.

### T004 · Relevo seguro y orientación

Integrar el detector con la vía de interrupción, la conciliación de Git y la recuperación. Cubrir C08 a C14 con especial atención a los cruces de pausa, parada global y cierre normal. Verificar las garantías de QA y el máximo de una intervención.

## M3 · Experiencia y verificación

### T005 · Panel y mensajes bilingües

Aplicar el [diseño](design.md) y comprobar C01, C07, C16 y C17. Mantener la selección manual disponible, mostrar el motivo por sesión y distinguir las mediciones parciales. Registrar las comprobaciones en navegador.

### T006 · Regresión y evaluación

Completar la matriz C01 a C17, actualizar las guías de uso y registrar los límites de las pruebas. Preparar la comparación de rendimiento. Si no se ejecuta con el motor real, registrar el ahorro como pendiente de medición.

## Auditoría final

Tras completar T006, la auditoría independiente que genera el contrato SDD deberá comprobar la matriz, la compatibilidad con la configuración anterior y la posibilidad de abandonar el modo sin perder avances. Las pruebas deben conservar la separación entre desarrollo y QA.
