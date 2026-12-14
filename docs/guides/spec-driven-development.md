# SDD en proyectos gestionados

Esta guía trata de las especificaciones de los proyectos que gestiona Custodia, con el contrato [`custodia-sdd/1`](../reference/managed-sdd-contract.md). El desarrollo del propio Custodia sigue otro procedimiento, descrito en el [flujo de trabajo](../../specs/workflow.md).

## Documentación con agentes

Custodia entrega la petición y el contrato [`custodia-sdd/1`](../reference/managed-sdd-contract.md) al agente elegido. Si la validación falla, solicita correcciones hasta alcanzar ocho intentos fallidos. Cuando el agente comunica un límite de cuota, Custodia espera hasta un minuto después de la hora de reinicio indicada si está dentro de los próximos siete días. Si falta una hora válida, espera 30 minutos.

En la ficha pulsa **Cambiar de agente** durante la espera o **Documentar** tras detener la sesión. El formulario selecciona al agente anterior si sigue disponible. Si vuelves a la misma sesión de corrección, el agente recibe los errores y las instrucciones adicionales nuevas. Cambiar de proveedor abre otra sesión con el encargo original, las instrucciones acumuladas y el trabajo que ya hay en la carpeta. Elige un agente de nube solo si quieres compartir con él ese contenido.

## Importar una especificación existente

1. Elige **Nuevo proyecto → Documentar con un agente → Carpeta existente**.
2. Selecciona **OpenCode**, deja la descripción vacía y completa el alta. También puedes usar `custodia add RUTA --mode spec` sin indicar agente.
3. Revisa las tareas importadas. La implementación queda en pausa hasta que pulses **Poner en cola**.

Solo durante esta importación inicial se acepta `"done": true` en una tarea como trabajo previo. Revisa esas marcas antes del alta. La ficha distingue el trabajo adoptado del aprobado por QA. En un plan generado por un agente, en una relectura o tras una intervención del supervisor, esa marca se ignora. La auditoría final siempre requiere una comprobación propia.

## Releer una especificación

Pausa la implementación, guarda los cambios en Git y pulsa **Releer especificación**. Si la validación falla, corrige el campo indicado y repite la operación. El plan anterior se mantiene hasta que la nueva especificación sea válida.

| Cambio | Efecto |
| --- | --- |
| Mismo identificador y mismas condiciones | Conserva la aprobación o la fase pendiente, incluidas las esperas y la sesión reanudable |
| Nuevo criterio, título, archivo previsto, indicación visual, sección de la tarea, requisito o decisión citada | La tarea afectada y sus dependientes vuelven a desarrollo |
| Cambio del comando del proyecto | Se revisan las tareas cuyo comando efectivo cambia y sus dependientes. Una tarea con prueba propia puede conservar su aprobación |
| Nueva tarea, cambio de alcance, recursos declarados o condiciones de entrega | `AUDIT` vuelve a estar pendiente. Si solo cambia `done.definition` o `done.check`, se repite únicamente la auditoría |

Custodia compara huellas SHA-256 de los campos, de las secciones Markdown vinculadas y de las dependencias transitivas. La comparación cubre las condiciones de la tarea. Si cambias la implementación fuera de Custodia y necesitas una nueva revisión, actualiza el criterio correspondiente. Un proyecto completado que vuelve a tener trabajo queda en pausa.

Los registros anteriores a las huellas conservan su avance al reiniciar. En la primera relectura o actualización por el supervisor, las tareas sin huella se vuelven a verificar porque falta información para comparar sus condiciones anteriores.
