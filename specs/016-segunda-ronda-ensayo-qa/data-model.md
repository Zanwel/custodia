# Estado privado del ensayo

Mantener el formato de SPEC-010 y añadir una lista ordenada de resultados del piloto de viabilidad. Cada posición corresponde al calendario fijo del plan. Guardar variante, familia, repetición, duración y resultado (sin rechazo, presentable o no presentable). Validar que sea un prefijo de hasta 36 posiciones, sin mediciones principales hasta superar ambos pilotos.

El piloto temporal completo contiene tres duraciones de revisión y una de plan. Exigir números finitos no negativos, excluidos booleanos. Validar filas de medición con los tipos de Run y Plan, claves únicas del calendario y recibos de texto. Ante errores de formato, conservar los bytes y devolver código 1.

Incluir en la configuración fija una huella automática de los archivos de código del ensayo que contienen la extracción y el saneado. Esto puede invalidar estados también por cambios editoriales. Para las respuestas, calcular el resumen de la lista ordenada de claves privadas y textos mostrados, semilla y huella, serializada en JSON determinista. Conservar la separación entre persona y sesión provisional. Descartar respuestas desactualizadas para decidir, reemplazándolas solo tras validar un lote completo. Un resultado anterior nunca sirve como entrada.

Guardar el resumen de la vista humana pendiente antes de leer la entrada. Si el resumen previo (pendiente o clasificado) difiere, publicar solo la vista ciega nueva en el canal privado, actualizar el resumen pendiente y cerrar con código 1 sin consumir el lote. Al reanudar, el resumen pendiente tiene precedencia sobre la clasificación obsoleta. Sustituir las respuestas y retirar el pendiente en la misma escritura atómica. Un EOF conserva el pendiente.
