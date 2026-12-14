# Decisiones de diseño

### DEC-001 · Resolver el nivel al reservar el intento

El punto de decisión es [`decide` en core/reasoning.py](../../../core/reasoning.py). Reutilizar la selección de Alto con su alternativa de perfil limitado para la rama de revisión ordinaria. Mantener el motivo `review` cuando se pueda pedir Alto. El motivo `audit` identifica la revisión final. Comprobar primero que la fase sea QA porque la marca de auditoría también puede existir durante FIX.

[`core/office.py`](../../../core/office.py) ya toma una copia de la configuración al reservar el turno. [La pasarela](../../../core/sandbox.py) aplica su nivel a las peticiones del intento. Mantener las comprobaciones previas de política, rechazo y capacidades. Usar los campos existentes de decisión e historial, sin migración ni selector adicional. Guardar otro nivel afecta a la siguiente reserva, incluso si retoma una conversación.

### DEC-002 · Mantener independientes los motivos para pedir Alto

El nivel de QA deriva del rol. El de DEV o FIX puede derivar de fallos previos. En `reasoning.quality` la rama de QA debe seguir precediendo al consumo de un intento elevado. La revisión tiene su propio contexto y carece de acceso a notas de desarrollo.

| Intento | Resultado | Rechazos adaptativos pendientes al cerrar |
| --- | --- | ---: |
| DEV Bajo | Supera la comprobación | 0 |
| QA Alto | Rechazo directo | 1 |
| FIX Bajo | Entrega verificada | 1 |
| QA Alto | Segundo rechazo directo | 2 |
| FIX Alto | Interrupción antes de evaluar | 2 |
| FIX Alto | Entrega verificada | 0 |
| QA Alto | Dictamen favorable y comprobación superada | 0 |

Conservar los dos mecanismos de recuperación de [Operación](../../../docs/architecture/recovery.md#recuperación). En QA, el umbral de 16.384 tokens de razonamiento en Alto es solo observacional. El cierre por longitud de salida sin acciones tiene su propio tratamiento por entrega. Un dictamen válido sigue requiriendo la integridad de la copia y el original, acciones verificables y la comprobación del supervisor si existe comando efectivo.

### DEC-003 · Aislar el efecto del esfuerzo del revisor

Tomar como referencia el inicio en QA de [tests/live_queue.py](../../../tests/live_queue.py). Ese recorrido ya incluye un defecto que detectaría el comando del supervisor. Para comparar razonamiento hacen falta también defectos que superen el comando público. Conservar la respuesta esperada y las pruebas de referencia fuera del repositorio visible, incluido su historial Git. Validar las etiquetas en copias desechables independientes.

En el ensayo aislado, configurar el esfuerzo fijo en una instancia temporal que empieza en QA y detener el caso antes de FIX. Así se puede comparar incluso `xhigh` sin introducir una regla de producción. Verificar por separado con transporte simulado que Adaptativo solicita el nivel previsto. En el ensayo de ciclo completo comparar las dos políticas adaptativas cambiando solo la decisión de QA ordinaria. Cualquier variante adicional debe limitarse al entorno de pruebas y variar una sola fase cada vez.

Los acumulados por proyecto mezclan fases y ajustes. Usar una instancia por caso y repetición, contabilizar las continuaciones y conservar el dictamen previo a la comprobación de Custodia. El ensayo utiliza las vías habituales de ejecución y permisos. Los datos de referencia y el cálculo de métricas pertenecen a las pruebas.
