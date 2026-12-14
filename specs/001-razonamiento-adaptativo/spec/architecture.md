# Decisiones técnicas

La referencia de partida es el [ciclo de una tarea](../../../docs/architecture/orchestration.md#ciclo-de-una-tarea). El módulo [reasoning.py](../../../core/reasoning.py) aplica la política y procesa las mediciones de cada intento.

### DEC-001 · Separar la política del parámetro del motor

En `core/common.py`, distinguir `reasoning_policy` con valores `configured` o `adaptive` del ajuste actual `reasoning_effort`. Si falta la política, usar `configured`. Conservar el valor convencional al activar Adaptativo. Validar ambos campos en el servidor antes de guardar. Mantener el significado independiente de `auto` en la detección de modelo y en el esfuerzo.

En `core/providers.py`, resolver las variantes para el modelo y destino elegidos. El modelo puede anunciar niveles y luego ignorarlos. La interfaz solo puede garantizar qué valor envía la pasarela. Si se detecta otro modelo o destino, reevaluar capacidades y aplicar las salvaguardas actuales para los valores manuales.

En `core/office.py`, tomar la decisión al reservar el turno. Usar una copia de la configuración de ese intento. En `core/sandbox.py`, reutilizar la pasarela que aplica `reasoning_effort`. La palabra `adaptive` nunca debe viajar al motor. En el modo delegado, respetar el comportamiento actual de la pasarela sin añadir el campo.

### DEC-002 · Estado por tarea y control de concurrencia

| Ámbito | Estado mínimo | Vigencia |
| --- | --- | --- |
| Configuración | Política elegida y esfuerzo convencional | Hasta que el usuario los cambie |
| Tarea | Identidad de criterios, fase de entrega, fallos de entrega, rechazos de QA, intervención usada y orientación pendiente | Hasta el cierre o sustitución de esa unidad de trabajo |
| Intento | Identificador de ejecución, período de motor, revisión de configuración, fase, nivel solicitado y motivo | Inmutable desde la reserva hasta el cierre |
| Petición | Contador acumulado, identificación del paso y señales de herramienta, contenido, finalización o incertidumbre | Se descarta al cerrar la petición |

Para SDD utilizar la huella de la tarea, para el plan manual su identificador y revisión y para vigilancia el ciclo actual de la unidad continua. Los registros antiguos empiezan sin estado adaptativo. Una relectura idéntica no repone el cupo de intervención. Cambiar de modelo descarta decisiones de nivel pendientes del anterior y conserva el límite de intervenciones de la tarea.

Los contadores se actualizan con el resultado definitivo de `Office.finish`, incluido el resultado de la comprobación independiente. No utilizar directamente `failures`, `qa`, `stalls` o `same` como contadores adaptativos. Sus reinicios y finalidades son distintos.

La reserva y la conciliación se hacen bajo el bloqueo de estado. Las llamadas al motor, el cierre de conexiones y Git se ejecutan sin mantener ese bloqueo global. Conservar la reserva del repositorio hasta el cierre. Comparar el identificador de ejecución al recibir resultados tardíos. Un cambio de preferencias no modifica peticiones ya iniciadas ni permite a una sesión antigua reactivar una política deshabilitada.

### DEC-003 · Medir sin leer el razonamiento

| Fuente | Uso permitido | Límite |
| --- | --- | --- |
| `step_finish` de OpenCode, `part.tokens.reasoning` | Registrar el contador final del paso y detectar excesos al cierre | Se recibe después del trabajo de generación del paso |
| Eventos de la pasarela con contador de razonamiento acumulado y semántica conocida | Detectar un umbral en directo si el paso y su finalidad están identificados | El dato puede faltar o llegar solo al final |
| `tool_use`, llamada de herramienta en curso, texto visible, recibo y finalización | Inhibir el corte y resolver el resultado normal | Guardar únicamente las señales necesarias |
| `timings.predicted_n`, tokens de salida, `/metrics` y actividad de CPU | Mantener las mediciones y el vigilante actuales | No identifican por sí solos tokens de razonamiento |

Procesar únicamente enteros no negativos. Rechazar booleanos, valores decrecientes, lecturas sin atribución y mensajes incompletos. Un contador acumulado repetido no añade tokens. No estimar tokens por caracteres ni contar fragmentos de texto. Si no puede distinguirse una petición del agente de una compactación interna, inhibir el corte.

Para el histórico, preferir el contador final del paso. Si falta y existe una correspondencia inequívoca entre paso y petición, usar el contador final de la pasarela. Los parciales de una petición interrumpida se etiquetan como parciales. Registrar cobertura y fuente. Evitar el doble recuento entre las dos rutas y mantener intacta la medición actual de tokens del proyecto.

### DEC-004 · Separar el relevo de la pausa y del error

El vigilante actual considera activa una conexión que sigue entregando bytes. El detector propuesto complementa ese control y se evalúa únicamente en generación elegible. No altera los límites de inactividad, herramientas repetidas, tiempo de sesión o compactaciones.

1. Al cruzar el umbral, revisar que la ejecución sigue vigente y que no existe pausa, parada global, herramienta activa o cierre normal. Reservar de forma persistente el único relevo antes de pedir la cancelación. Si falla la persistencia, inhibir la acción.
2. Distinguir la causa del cierre de `STOP`, `RETRY` y de una rotación por contexto. Compartir la vía de interrupción de la pasarela, el guardado de trabajo parcial y la liberación de recursos. Una desconexión provocada por esa vía no debe convertirse en un segundo error.
3. Ante una carrera prevalecen las garantías de integridad del repositorio, la parada del usuario y los resultados finales ya aceptados. Si se reservó el relevo antes de una pausa, conservar la marca para evitar duplicarlo. La orientación solo se entrega tras una reanudación autorizada y si la política sigue activa.
4. Si el servicio se reinicia durante el cierre, conciliar el checkpoint con el mecanismo de recuperación existente. No aprobar, repetir la cancelación ni iniciar una sesión al margen de la cola. Las notas de desarrollo jamás pasan a QA.

### DEC-005 · Explicar una decisión sin prometer que el motor la aplicó

Exponer en la instantánea del panel la política, el esfuerzo solicitado, un motivo de una lista cerrada y el estado de la medición. La vista global muestra preferencias. Cada sesión refleja su propia decisión. Las causas deben ser traducibles y estar separadas de cualquier texto del proveedor.

Limitar el historial a cambios de nivel, degradaciones de compatibilidad e intervenciones. Agrupar avisos repetidos por tarea y limitar los eventos con la política de retención existente. Los contadores son por sesión y por proyecto. No se crea un flujo adicional de registros ni se envían métricas fuera del equipo.
