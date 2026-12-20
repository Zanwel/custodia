# Razonamiento del modelo local

En **Configuración → Inferencia local → Razonamiento**, elige el ajuste y guarda. **Motor local** muestra esa preferencia global. **Ver sesión** muestra la fase, el nivel solicitado y el motivo del intento concreto. Guardar durante una sesión aplica el cambio al siguiente intento. Puedes adelantarlo con **Pausar** y, cuando figure **En pausa**, **Poner en cola**. Los agentes de nube mantienen su propia configuración.

**Predeterminado del motor** deja la petición intacta en cuanto a razonamiento. Para un nivel fijo, la pasarela envía `reasoning_effort`. Si el perfil de OpenCode declara variantes con ese campo, el selector ofrece los valores reconocidos. Si faltan, se muestra una lista genérica y el servidor puede ignorar o rechazar valores incompatibles. Custodia no modifica el perfil personal.

**Adaptativo** es opcional. Se activa al elegirlo y guardar. Para desactivarlo, guarda un nivel fijo o **Predeterminado del motor**. Al salir se descartan las subidas pendientes. Las configuraciones anteriores conservan su selección. La detección automática del modelo es independiente.

| Durante el trabajo local | Nivel solicitado en Adaptativo |
| --- | --- |
| Desarrollo y corrección de peso 1 o 2 | Bajo |
| Desarrollo y corrección de peso 3 o 4, o trabajo visual | Al menos Alto |
| Primera entrega fallida o primer rechazo de QA | Al menos Alto al volver a desarrollar o corregir |
| Dos fallos de entrega o dos rechazos de QA | Muy alto durante el siguiente intento evaluable sin guía de desarrollo o corrección |
| Revisión ordinaria | Alto |
| Desarrollo, corrección o revisión de peso 5 o superior | Muy alto |
| Auditoría final de SDD o vigilancia | Muy alto |
| Relevo guiado por generación prolongada | Bajo, incluso con una subida pendiente |
| Documentación de OpenCode | Último ajuste convencional guardado o predeterminado si el perfil lo excluye |

Se aplica el mayor nivel que corresponda, salvo el relevo guiado. El peso por defecto es 1. Los fallos de entrega y los rechazos de QA se cuentan por separado en cada tarea. Una prueba fallida, un `FAIL` de desarrollo o un `OK` sin cambios cuentan como fallos de entrega. Una entrega aceptada para revisión limpia esos fallos y conserva los rechazos. Al consumir una subida doble se reinician ambos contadores, aunque el intento falle. Una pausa, una desconexión, una rotación de contexto o la falta de recibo conservan la subida pendiente. La aprobación reinicia el ciclo.

Con Bajo confirmado, Custodia elige el nivel disponible más alto de la escala que no supere el objetivo. Si el perfil ofrece Bajo y Muy alto pero carece de Alto, una petición de Alto se reduce a Bajo. Si falta Bajo, el motor decide y se desactiva el relevo. Si el servidor rechaza expresamente el parámetro, Custodia aplica la recuperación técnica habitual y delega los intentos posteriores de ese perfil hasta que guardes la configuración o pulses **Detectar modelos**. Un nivel solicitado no garantiza que el motor lo aplique.

## Generación prolongada

En desarrollo y corrección, Custodia puede interrumpir una petición a partir de **8.192 tokens de razonamiento en Bajo** o **16.384 en Alto o Muy alto**. Son umbrales iniciales por petición. La pasarela exige una medición acumulada fiable durante la generación y descarta el corte ante texto visible, llamadas de herramienta, señales de cierre o datos ambiguos. La duración, la velocidad y los tokens totales por sí solos nunca activan el relevo.

El historial indica el motivo del corte. Custodia cierra la conexión, espera al agente y guarda los cambios en Git. La tarea queda pendiente en la misma fase. El siguiente intento autorizado abre una sesión nueva en Bajo con las notas y una indicación para realizar una acción concreta. Sigue siendo obligatorio superar las comprobaciones y la revisión. Si pulsas **Pausar**, el proyecto espera tu reanudación.

Si el contador llega al terminar el paso, Custodia respeta el resultado. Solo orienta el siguiente intento de recuperación cuando el agente termina sin acciones útiles ni recibo. Ambas vías comparten **una intervención por tarea y versión de criterios**. Se conserva al pausar, reiniciar o cambiar de modelo. Aprobar, modificar los criterios, desbloquear la tarea o terminar una unidad de vigilancia inicia un ciclo nuevo. QA y la auditoría solo observan. La documentación queda fuera del detector.
