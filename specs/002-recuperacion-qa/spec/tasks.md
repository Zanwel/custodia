# Plan de implementación

### T001 · Extraer y conservar el diagnóstico de las comprobaciones

Implementa RF-002 y aplica RNF-001 al formar el extracto. Prioriza el fallo concreto de Playwright, ofrece una salida útil para comandos genéricos y conserva un registro distinto por ejecución. Comprueba los casos C06 y C07. Esta tarea proporciona la evidencia que usa T002.

### T002 · Repetir una comprobación fallida de QA en una copia limpia

Implementa RF-001 con los límites de RNF-001. Repite la comprobación de la misma entrega sin otra sesión de QA. Si falla de nuevo, entrega los dos diagnósticos a `FIX` y cuenta un rechazo para las rondas de recuperación. En vigilancia sin comando, conserva la auditoría y omite la comprobación automática. Comprueba C01 a C05 y C12 a C14.

### T003 · Recuperar QA cuando la respuesta agota la salida sin actuar

Implementa RF-003 con los límites de RNF-001. Conserva el motivo de cierre por petición incluso con eventos SSE fragmentados. Distingue `length` sin acciones de `stop`, orienta el siguiente intento y releva una vez si se repite el límite. Conserva la política de razonamiento y la recuperación técnica. Comprueba C08 a C12 y C15 con OpenCode y un motor simulado.
