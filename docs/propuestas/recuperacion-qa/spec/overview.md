# Recuperación de QA y diagnóstico de comprobaciones

**Estado · Implementada en Custodia**

[Requisitos](requirements.md) · [Decisiones técnicas](architecture.md) · [Pruebas](testing.md) · [Tareas](tasks.md) · [Manifiesto SDD](custodia.json)

Custodia ejecuta una comprobación independiente después de que QA apruebe una entrega. Si esa comprobación falla, el aviso actual recorta el final del registro y pide al revisor que corrija el producto, aunque su copia se descarta. En una revisión nocturna, una prueba de navegador falló en ese paso y pasó después sobre el mismo commit. El revisor dedicó una sesión a cambiar pruebas en su copia. En un intento anterior, OpenCode agotó tres veces la salida con razonamiento y sin una acción.

| Situación | Comportamiento propuesto |
| --- | --- |
| Falla la comprobación independiente tras un `OK` de QA | Repetirla una vez en una copia limpia de la misma entrega. Si vuelve a fallar, pasar ambos diagnósticos a `FIX` y contar un rechazo para la recuperación. Al cuarto rechazo se aplica la política de rondas. |
| Vigilancia sin comando de comprobación | Mantener la auditoría final independiente y validar el recibo, las acciones del revisor y la integridad del original. |
| Una prueba falla con un registro largo | Mostrar primero la prueba, la variante y la aserción o el tiempo de espera que explica el fallo. Conservar el registro local de cada ejecución. |
| Una respuesta de QA termina por longitud (`length`) sin texto ni herramientas | Pedir una sola acción concreta. Si ocurre otra vez, abrir una sesión nueva con un resumen de lo confirmado y lo pendiente. El cierre normal (`stop`) sigue su curso habitual. |

El alcance incluye la revisión ordinaria y la auditoría final de OpenCode. La mejora del diagnóstico aplica a las comprobaciones independientes de todas las fases. Se conservan las comprobaciones de desarrollo, las revisiones independientes, los checkpoints y el razonamiento configurado. El plan se refiere al supervisor y usa casos sintéticos.

La propuesta se considera terminada cuando una comprobación limpia basta para recuperar un fallo aislado tras un `OK` válido, un fallo persistente tiene una ruta de corrección verificable, el historial permite localizar el fallo y los límites de salida tienen una recuperación acotada. Los casos de [aceptación](testing.md) cubren la pausa, el reinicio y la separación de sesiones.
