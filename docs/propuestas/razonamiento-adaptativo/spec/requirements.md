# Requisitos y criterios de aceptación

## Reglas de selección

### RF-001 · Activación y compatibilidad

- Añadir **Adaptativo** al selector de razonamiento. Mantener **Predeterminado del motor** y los niveles manuales disponibles, incluido **Desactivado** si lo admite el perfil.
- Una instalación nueva o una configuración sin política conserva el comportamiento actual. Guardar y reiniciar debe respetar la selección. La detección automática del modelo es un ajuste independiente.
- El modo adaptativo conserva el último ajuste convencional para la documentación local. Si ya no es compatible con el modelo, la documentación usa el predeterminado. Mostrarlo antes de guardar.
- Guardar un cambio no interrumpe el intento en curso, no encola proyectos ni modifica perfiles personales. Salir del modo adaptativo desactiva sus intervenciones y descarta escaladas pendientes para los intentos posteriores.

### RF-002 · Selección por fase

Un intento es una invocación de OpenCode, incluso si retoma una conversación anterior. Cada intento usa un solo nivel en todas sus peticiones al modelo. Al iniciarlo se aplican estas reglas en orden.

| Prioridad | Condición | Decisión |
| --- | --- | --- |
| 1 | Agente de nube o supervisor externo | Fuera de la política |
| 2 | Selección convencional | Respetar exactamente el nivel guardado o la delegación al motor |
| 3 | Documentación local | Usar el ajuste convencional conservado |
| 4 | `QA` con marca de auditoría final | `high` |
| 5 | Cualquier otra `QA` | `low` |
| 6 | `DEV` o `FIX` después de una intervención por exceso | `low` y una instrucción breve para actuar |
| 7 | `DEV` o `FIX` con escalada pendiente por fallos | `high` durante un intento |
| 8 | Resto de `DEV` y `FIX` | `low` |

La compatibilidad de [RF-006](#rf-006--compatibilidad-del-motor) limita el valor enviado. La auditoría se reconoce por la fase de QA y la marca de auditoría, incluso en vigilancia. Corregir una auditoría rechazada es una fase `FIX`. Solo la nueva revisión final vuelve automáticamente a Alto.

### RF-003 · Subir el nivel tras fallos repetidos

Mantener dos contadores por tarea y versión de criterios, independientes de los errores globales.

1. **Entrega.** En `DEV` o `FIX` en Bajo, contar `GATE`, `FAIL` y `NOCHANGE`. Dos fallos de la misma fase habilitan Alto para el siguiente intento. Superar la comprobación o cambiar de fase reinicia este contador.
2. **Revisión.** Cada `FAIL` de QA abre una corrección. La segunda recibe Alto. Entregar una corrección a QA conserva el contador de rechazos hasta la aprobación.
3. **Consumo.** Al obtener un resultado evaluable del intento Alto por fallos, reiniciar ambos contadores. Su propio fallo no suma. Para volver a subir hacen falta dos fallos nuevos en Bajo o dos rechazos nuevos. La auditoría final no consume esta subida.
4. **Exclusiones.** Pausas, desconexiones, errores técnicos, cuotas, rotaciones, recibos ausentes y cesiones voluntarias no suman. Si interrumpen un intento Alto antes de evaluar su resultado, conservar la subida pendiente.
5. **Reinicio.** Limpiar el estado adaptativo al aprobar, cambiar criterios, desbloquear a mano o cerrar una unidad de vigilancia. Conservarlo al pausar o reiniciar el servicio.

La subida solo afecta a intentos ya autorizados. Se conservan las esperas, los límites de recuperación y los bloqueos. No se crean turnos ni consultas de nube.

## Detección e intervención

### RF-004 · Detectar generación sin acciones

**Umbrales iniciales para el ensayo.** 8.192 tokens de razonamiento en Bajo y 16.384 en Alto. Se incluye el valor exacto. Los umbrales son internos y no modifican el límite de salida del servidor.

- Evaluar cada petición por separado. Exigir un contador de razonamiento acumulado, válido, monotónico y atribuible a la petición activa del agente.
- Antes de cortar, procesar el fragmento completo. Cualquier texto visible, llamada de herramienta incluso parcial, recibo o señal de finalización inhibe el corte para esa petición.
- Excluir preparación de contexto, compactaciones, herramientas y comprobaciones independientes.
- Si el contador llega al final del paso, guardar la medición. Solo si se alcanza el umbral sin acciones ni salida útil y el intento concluye sin recibo, orientar el siguiente intento permitido. Respetar cualquier entrega válida.
- Si faltan datos o son ambiguos, conservar el vigilante habitual. La duración, los tokens totales, la velocidad y la proporción entre razonamiento y salida no justifican un corte por sí solos.

### RF-005 · Intervención automática y acotada

Solo `DEV` y `FIX` en Adaptativo admiten un relevo. QA y auditoría se limitan a observar. Documentación queda fuera del detector.

1. Al cruzar el umbral en directo, cancelar únicamente la invocación afectada. Cerrar la conexión, descartar sus peticiones en espera y esperar al cierre del agente.
2. Verificar el repositorio y guardar el avance parcial. La tarea queda pendiente en la misma fase. Si falla la integridad del repositorio, aplicar el bloqueo habitual. El relevo nunca concede una aprobación.
3. En el siguiente turno autorizado abrir una sesión nueva en Bajo con el criterio, las notas y el último resultado del rol. Añadir una sola vez «Elige una acción concreta para comprobar tu hipótesis. Si estás bloqueado, indica el impedimento y la evidencia». Para una medición tardía conservar la sesión y la recuperación que correspondan.
4. Permitir **una intervención por tarea y versión de criterios**, compartida por ambas fases y vías. Al consumirla, cancelar la subida pendiente y reiniciar los contadores adaptativos. Una segunda detección solo se registra.
5. El relevo directo conserva los contadores de recuperación y no suma fallos ni provoca consultas de nube. La vía tardía mantiene los efectos del resultado original sin duplicar intentos. Si coincide una pausa prevalece la pausa, sin reanudación automática.

### RF-006 · Compatibilidad del motor

| Niveles declarados por el perfil local | Resultado en modo adaptativo |
| --- | --- |
| Incluye `low` y `high` | Política completa. Los demás niveles quedan reservados a la selección manual |
| Incluye `low` y falta `high` | Solicitar Bajo también en los casos de Alto y mostrar la limitación |
| Falta `low` o se desconocen las capacidades | Delegar al motor, omitir la inyección de esfuerzo y desactivar los relevos adaptativos |

No sustituir automáticamente un nivel por `off`, `none`, `minimal` o `xhigh`. La lista genérica del selector manual no demuestra compatibilidad del perfil. Ante un rechazo inequívoco del parámetro por el servidor, registrar la incompatibilidad, respetar la recuperación técnica normal y delegar al motor en intentos posteriores de ese perfil hasta una nueva configuración o detección. Un error de red o una respuesta genérica no demuestran incompatibilidad.

### RF-007 · Visibilidad y control

Mostrar la política guardada, el nivel solicitado para cada sesión y el motivo de la decisión según el [diseño del panel](design.md). Distinguir la ausencia de medición de un cero informado. Los eventos relevantes deben seguir disponibles después de reiniciar. El usuario puede volver a la selección fija sin perder el plan, los avances o las aprobaciones.

## Garantías

### RNF-001 · Aislamiento y recuperación

Conservar el turno único por pasarela, el bloqueo del repositorio, Bubblewrap, la revisión independiente y la pausa inicial. Las decisiones no traspasan proyectos, tareas, roles ni períodos de motor. Las interrupciones y los resultados tardíos deben procesarse una sola vez. Una tarea pendiente conserva la exigencia de superar sus pruebas antes de avanzar.

### RNF-002 · Privacidad y medición

El detector trabaja con números y señales de presencia. No solicita, interpreta ni guarda el texto del razonamiento. La nueva telemetría y los eventos no incluyen mensajes del modelo, argumentos de herramientas, rutas personales ni credenciales. Mantener separadas las cifras de razonamiento, salida y consumo total. No sumar contadores si su cobertura puede solaparse. Las métricas nuevas deben permitir evaluar el coste por trabajo aprobado y la cobertura de las mediciones.
