# SDD en proyectos gestionados

Esta guía trata de las especificaciones de los proyectos que gestiona Custodia, con el contrato [`custodia-sdd/1`](../reference/managed-sdd-contract.md). El desarrollo del propio Custodia sigue otro procedimiento, descrito en el [flujo de trabajo](../../specs/workflow.md).

## Empezar un proyecto o ampliar uno

El asistente **Nuevo proyecto** tiene tres pasos: **Punto de partida**, **Encargo** y **Documentación**.

| Punto de partida | Cuándo usarlo | Qué necesita |
| --- | --- | --- |
| **Proyecto nuevo** | Tienes una idea y ninguna carpeta | Un nombre y la descripción de lo que quieres construir |
| **Ampliar un proyecto** | Quieres añadir una funcionalidad a algo que ya existe | Un proyecto de Custodia en pausa, bloqueado o completado, u **Otra carpeta…**, y la descripción de lo que quieres añadir |

En **Indicaciones opcionales** puedes fijar tecnologías, lo imprescindible, los límites y el estilo. Lo que no indiques lo decide el agente y lo deja escrito en los supuestos.

Al ampliar una carpeta, Custodia la examina y muestra cuántos archivos tiene y en qué lenguajes. Solo te pide inicializar Git o guardar los cambios pendientes en un commit si hace falta. Si la carpeta no tiene código, la documenta como un proyecto nuevo.

## Documentación con agentes

Quien implementa es un modelo local que no debería tener que decidir nada. Por eso Custodia pide al agente que cierre cada decisión y comprueba el resultado.

**Qué recibe el agente.** Tu petición y tus indicaciones, la ventana de contexto y los permisos del modelo que implementará, el contrato [`custodia-sdd/1`](../reference/managed-sdd-contract.md), un ejemplo de tarea completa y la lista de decisiones que debe cerrar. En una ampliación recibe también un mapa del repositorio, el plan actual con lo que está completado y los identificadores libres.

**Qué rechaza Custodia.** Devuelve al agente la lista de problemas si una tarea nueva:

- No tiene en `spec/tasks.md` los apartados Objetivo, Leer antes, Pasos, Interfaces, Casos límite, Pruebas y Fuera de la tarea, o Pasos no es una lista numerada.
- No declara sus archivos, su comando de prueba y su hito, o pesa más de 5.
- Contiene expresiones abiertas como «por decidir», «o similar» o «a criterio del implementador».
- No cabe en el texto que recibirá el modelo local.

También la rechaza si faltan los supuestos, si cambia algo ya aprobado, si da trabajo por hecho, si modifica archivos ajenos a la documentación o si [sustituye un requisito](#ampliar-un-proyecto-gestionado) que no existía, por otro de menor prioridad o que todavía cita una tarea pendiente. Estas reglas se aplican solo a lo que genera un agente. Una especificación importada se valida con el [contrato](../reference/managed-sdd-contract.md#validación).

**El repaso.** Cuando la documentación es válida por primera vez, la ficha muestra **Repasando**: otra sesión del mismo agente la relee como si fuera el modelo local y cierra los huecos que encuentre. Con Claude Code o Codex, el repaso también consume cuota. Hasta que termina no se importa el plan ni se guarda el commit.

**Antes de autorizar la implementación**, lee en la ficha **Lo que el agente ha supuesto**. Si algo no es lo que quieres, pulsa **Añadir funcionalidad** y descríbelo. El avance se muestra por hitos.

Si la validación falla, Custodia solicita correcciones hasta alcanzar ocho intentos fallidos. Cuando el agente comunica un límite de cuota, Custodia espera hasta un minuto después de la hora de reinicio indicada si está dentro de los próximos siete días. Si falta una hora válida, espera 30 minutos.

En la ficha pulsa **Cambiar de agente** durante la espera o **Documentar** tras detener la sesión. El formulario selecciona al agente anterior si sigue disponible. Si vuelves a la misma sesión de corrección, el agente recibe los errores y las instrucciones adicionales nuevas. Cambiar de proveedor abre otra sesión con el encargo original, las instrucciones acumuladas y el trabajo que ya hay en la carpeta. Elige un agente de nube solo si quieres compartir con él ese contenido.

## Ampliar un proyecto gestionado

Pausa el proyecto y pulsa **Añadir funcionalidad** en su ficha. Mientras se documenta, el plan anterior sigue a la vista y no se puede modificar.

| Proyecto | Qué ocurre al terminar la documentación |
| --- | --- |
| SDD | Las tareas aprobadas se conservan. Entran en el plan las nuevas y `AUDIT` vuelve a estar pendiente |
| Plan manual | Pasa a ser SDD. Las tareas completadas quedan en el historial de la ficha y el agente incluye las pendientes en el plan nuevo |
| Vigilancia | Pasa a ser SDD con el plan nuevo |

Si la ampliación cambia algo que ya funcionaba, el agente crea un requisito con la línea `Sustituye a: RF-001`. La auditoría final deja de exigir el antiguo.

Si Custodia pide **Releer especificación**, los documentos cambiaron después de aprobarse las tareas. Reléelos antes de ampliar.

**Cancelar ampliación** devuelve el proyecto al plan que tenía. El borrador sin confirmar queda en `git stash` y el confirmado, en el historial, porque Custodia lo deshace con otro commit. Si hay commits tuyos posteriores, la cancelación se rechaza para que los revises.

## Importar una especificación existente

1. Elige **Nuevo proyecto → Otras formas de empezar → Importar una especificación**.
2. Indica la carpeta que contiene `spec/custodia.json` y completa el alta. También puedes usar `custodia add RUTA --mode spec` sin indicar agente.
3. Revisa las tareas importadas. La implementación queda en pausa hasta que pulses **Poner en cola**.

Se acepta `"done": true` en una tarea como trabajo previo en tres casos: al importar, al documentar una carpeta que Custodia no gestionaba y al ampliar un proyecto de vigilancia. En los dos últimos, solo si la marca ya estaba en el manifiesto. Revisa esas marcas antes del alta. La ficha distingue el trabajo adoptado del aprobado por QA. Si el agente que documenta añade la marca, Custodia rechaza la documentación. En una relectura o tras una intervención del supervisor, la marca se ignora. La auditoría final siempre requiere una comprobación propia.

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
