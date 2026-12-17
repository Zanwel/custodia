# Modelo de datos · SPEC-007

## Entidades y relaciones

En projects.json, stats.productivity contiene since_ms (época UTC del primer cierre), approved, weight, eligible_first, first, fixes, dirty_out y tres bloques DEV, FIX y QA. Cada bloque acumula turns, active_ms, copy_ms, agent_ms, check_ms, retry_ms, git_ms, other_ms, attempts, tools, wait_first_ms, generation_ms, outside_ms, split_turns, requests, known_in, known_out, input y output. Los tiempos internos solo suman turnos con desglose completo. known_in y known_out cuentan peticiones con uso válido, incluidos ceros explícitos. Entrada neta según Activity, descontando caché informada. No añadir de nuevo la caché.

## Restricciones y validación

Solo enteros de 0 a 2^53−1, excluidos booleanos. Validar forma, límites, suma de tiempos externos igual al total, internos como máximo agent_ms, first ≤ eligible_first ≤ approved, coberturas ≤ solicitudes y dirty_out ≤ salida QA. Descartar el bloque de proyecto completo si falla, iniciar periodo nuevo en el siguiente cierre e invalidar muestras de tarea anteriores.

## Transiciones e integridad

Cada tarea guarda opcionalmente productivity_cycle con since_ms del periodo, qa_turns, fixes y complete (booleano). Crear al primer cierre observado del ciclo. Es completo si se inicia en DEV con qa a cero o desde una reapertura explícita registrada desde el inicio. Si se empieza a medir en QA o FIX o falta información previa, excluir el ciclo de first y del promedio de vueltas. Incrementar qa_turns por cierre QA, fixes solo al pasar de QA a FIX. Al aprobar sumar peso y aprobación, y para ciclos completos sumar eligible_first, fixes y first si qa_turns vale uno. Borrar ciclo al aprobar, crear uno nuevo al reabrir. Invalidar complete al cambiar criterio o comando en curso o ante ciclo corrupto o de otro periodo. Las migraciones y escrituras comparten la transacción de Office. Sin datos previos se empieza vacío.
