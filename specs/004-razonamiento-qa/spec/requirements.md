# Requisitos y criterios de aceptación

### RF-001 · Elegir el esfuerzo por fase

En Adaptativo, con `low` y `high` declarados, solicitar `high` para toda invocación en fase QA. Distinguir revisión ordinaria (`review`) y auditoría final (`audit`) mediante la marca de auditoría. Aplicarlo desde la primera revisión, tras una corrección y al retomar una revisión. Una invocación conserva su decisión hasta terminar.

DEV y FIX empiezan en `low`, incluso al corregir una auditoría. Tras dos fallos de entrega en la misma fase o dos rechazos directos de QA de la misma tarea, solicitar `high` para el siguiente intento evaluable de DEV o FIX. La orientación posterior al relevo adaptativo tiene prioridad y usa `low`. Cada tarea nueva comienza con sus propios contadores.

### RF-002 · Respetar capacidades y selección del usuario

| Configuración o perfil | Decisión esperada |
| --- | --- |
| Convencional, incluida configuración antigua sin política | Aplicar el ajuste guardado. Con `auto`, dejar que decida el motor. |
| Adaptativo con Bajo y Alto | Aplicar RF-001 aunque también se anuncie `xhigh`. |
| Adaptativo con Bajo y sin Alto | Pedir `low` en QA y auditoría, con motivo `limited`, incluso si existe `xhigh`. |
| Adaptativo sin Bajo confirmado, incluido un perfil con solo Alto | Delegar con motivo `unknown`. La lista genérica del selector carece de valor probatorio. |
| Rechazo explícito del parámetro en Adaptativo | Aplicar la recuperación técnica y delegar los intentos posteriores del perfil afectado con motivo `rejected` hasta guardar o detectar de nuevo. |

La delegación deja intacto el campo de razonamiento de la petición. Conservar la selección manual de Muy alto cuando corresponda. En documentación local adaptativa, usar el nivel convencional guardado si es compatible y delegar si el perfil lo excluye. Respetar la delegación por rechazo del perfil. Excluir agentes de nube y supervisores externos.

### RF-003 · Separar el dictamen de la recuperación

- Evaluar el resultado con la fase original. Cada `FAIL` directo de QA cuenta una vez para la escalada de FIX aunque el revisor esté en Alto. Una corrección ordinaria que pasa las pruebas conserva los rechazos. Solo el intento evaluable elevado de DEV o FIX consume la subida por fallos. Conservar los reinicios de estado de la [política vigente](../../001-razonamiento-adaptativo/spec/requirements.md#rf-003--subir-el-nivel-tras-fallos-repetidos).
- Si un dictamen favorable precede a dos comprobaciones fallidas, `QA_GATE` conduce a FIX y cuenta una vez para recuperación. El contador adaptativo de rechazos directos queda separado. Si la repetición pasa, aprobar una sola vez.
- Observar en QA los umbrales de razonamiento sin interrumpir por alcanzarlos. Un cierre explícito por longitud sin texto ni herramientas mantiene la [recuperación de QA](../../002-recuperacion-qa/spec/requirements.md). Conservar el nivel correspondiente en la continuación y en la sesión nueva. Un límite de salida, pausa, desconexión o rotación carece de valor como dictamen.

### RF-004 · Explicar la decisión

En configuración y ayuda, explicar cuándo se solicita Alto y cuándo dura un solo intento. En sesión e historial mostrar la fase, el nivel solicitado y el motivo guardados para ese intento. Respetar los registros históricos de QA en Bajo al actualizar. Aplicar el [diseño](design.md) en español e inglés, en escritorio y móvil.

### RF-005 · Comparar niveles sobre entregas equivalentes

Preparar casos sintéticos emparejados, un protocolo de ejecución aislada y una tabla de resultados según [Pruebas](testing.md). Distinguir aprobaciones erróneas, defectos reproducidos, rechazos injustificados y revisiones inconclusas. Desglosar tiempo y consumo por fase y perfil. Las pruebas sin motor deben verificar la clasificación de resultados, incluidos los datos ausentes. Identificar los ensayos reales pendientes.

### RNF-001 · Conservar las garantías del supervisor

Mantener el panel en loopback con validaciones de origen, objeto y destino, y texto dinámico escapado. Conservar Bubblewrap, el bloqueo de repositorio, el turno único por pasarela, el aislamiento de QA y la verificación independiente. Respetar pausas, reinicios, autorizaciones separadas y la pausa inicial. La decisión de esfuerzo por sí sola nunca crea turnos ni concede aprobaciones. Mantener modelo, contexto, límite de salida y permisos. Usar datos sintéticos y publicar solo agregados sin secretos, rutas privadas, registros brutos ni texto de razonamiento.
