# Decisiones técnicas

### DEC-001 · Validar el dictamen sobre la entrega examinada

Custodia compara tipo, contenido y permiso de ejecución para las rutas versionadas. Usa una sesión nueva tras el descarte y aplica el presupuesto de recuperación técnica. El cambio observado en la copia no se convierte en un defecto del original ni se traslada a FIX. La verificación independiente del original conserva su propio ciclo.

### DEC-002 · Conservar evidencia por comprobación fallida

Copia solo esos nombres desde archivos regulares sin seguir enlaces y conserva sus rutas relativas. Limita la captura a 16 archivos y 32 MiB por comprobación. La falta de adjuntos o un fallo al guardarlos conserva el diagnóstico de la comprobación. El panel usa una referencia textual y los contenidos se consultan desde el sistema de archivos local.

### DEC-003 · Transmitir evidencia observada a la siguiente sesión

Vincula el registro del último turno con el HEAD y los criterios que quedaron al cerrar. Ordena el resumen para que los resultados y la próxima comprobación aparezcan antes de la lista de lecturas. Mantén el contexto de QA separado de las notas y registros de desarrollo.

### DEC-004 · Reutilizar evidencia de un recibo mal formateado

El analizador conserva el formato estricto. Una señal de reparación solo detecta que el agente intentó emitir un recibo favorable. El supervisor verifica la identidad antes y después de la continuación. Un recibo posterior con trabajo de herramientas sigue el recorrido ordinario y aporta sus propios comandos. Se mantienen los límites de reintento y el control independiente de la entrega.
