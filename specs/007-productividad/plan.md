# Plan · SPEC-007

## Resumen técnico

Mostrar peso aprobado por hora activa, coste por aprobación y distribución del tiempo sin perder los intentos fallidos.

## Contexto arquitectónico

`Office.finish` acumula sesiones en stats y aprobaciones en la rama QA. `Stream.stats` y `Activity.count` conocen el uso por petición. `statsCard` presenta totales.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | Implementar solo en el alcance aprobado tras READY y con dependencias verificadas |
| II. Simplicidad | Biblioteca estándar, módulos existentes y sin servicios nuevos |
| III. Seguridad | Loopback sin acciones nuevas. Validar números finitos, renderizar valores formateados y escapados. |
| IV. Aislamiento | Bubblewrap y copias independientes. Datos sintéticos en desarrollo |
| V. Resiliencia | El cierre tardío se descarta por la reserva vigente. Tras un corte se conserva el último agregado persistido y se excluye el turno sin cierre. |
| VI. Verificación | Cada tarea requiere QA independiente. Se mantienen los controles sobre la entrega gestionada |
| VII. Compatibilidad | Campos opcionales en stats y tareas. Se preservan API anterior, estimaciones, CLI, configuración y contrato SDD. |
| VIII. Calidad | Suite completa y validaciones de cada tarea |
| IX. Trazabilidad | Cada criterio enlaza un requisito y una tarea con sus pruebas, commit e informe |
| X. Autonomía | Sin cambios en pausa inicial ni autorización de documentación |
| XI. Git | Commits locales revisados y permiso por envío remoto |

## Componentes afectados

- Medir intervalos y uso por turno en `core/telemetry.py`, `core/sandbox.py`, `core/office.py`, `tests/test_productivity.py`, `docs/integrations/inference-engines.md`.
- Consolidar el coste al cerrar la tarea en `core/office.py`, `tests/test_productivity.py`, `docs/architecture/state-and-persistence.md`, `docs/reference/api.md`.
- Presentar los resultados en Seguimiento en `web/app.js`, `web/style.css`, `tests/panel_reasoning.py`, `tests/panel_reasoning.cjs`, `docs/architecture/frontend.md`, `docs/development/validation.md`.

## Diseño propuesto

### Relojes
Desde la reserva en claim hasta la entrada válida en finish usar reloj monotónico. Acumular intervalos disjuntos alrededor de copy_repository (también en gate), sandbox.invoke, sandbox.check por intento y checkpoint, incluso al fallar, con cierre en finally. El resto incluye la preparación del encargo, comparación y limpieza. Redondear hacia abajo a ms por bloque y asignar la diferencia al resto. Los intentos cuentan llamadas a check. No sustituir el reloj de stats.

### Peticiones
Para productividad medir aparte de Stream.first el primer delta SSE con texto no vacío en content, reasoning o reasoning_content, o nombre o argumentos no vacíos de una función en tool_calls. Ignorar eventos de rol, metadatos y cadenas vacías. Si falta, aplicar desglose incompleto. Mantener sin cambios la detección anterior para las velocidades.

Stream aporta inicio, primer fragmento útil y final. Activity acumula al cierre en la pasarela local. Es una aproximación a procesamiento de entrada y generación, incluye transporte. El residual del agente incluye herramientas y orquestación. Contar usos de herramienta observados por Reply por separado, sin atribuirles todo el residual. Si falta primer fragmento, hay solape o los tiempos no caben en invoke, marcar incompleto el desglose interior del turno. Los tokens de razonamiento forman parte de la salida cuando el motor los incluye. No estimar su duración.

### Cierre
Capturar fase y condición de descarte antes de las conversiones de resultado. Excluir turnos iniciados como auditoría o vigilancia. Aplicar una sola vez dentro de _finishing, antes de persistir, con la transición real ya conocida. Incluir STOP, errores y reintentos cerrados. No reconstruir sesiones perdidas. Mantener el histórico acumulado aunque se quiten tareas.

## Flujo de datos

Stream → Activity bajo su mutex → registro efímero del turno → finish → stats → snapshot → statsCard. La vista en vivo no suma el turno abierto.

## Interfaces y contratos

[Modelo](data-model.md) y [contrato de lectura](contracts/state.md).

## Archivos relevantes

`core/telemetry.py` mide fragmentos, `core/sandbox.py` conoce las peticiones y `core/office.py` decide el resultado.

## Dependencias

SPEC-006. Sin dependencias externas nuevas.

## Alternativas consideradas

El historial solo conserva 200 eventos. Los contadores del motor pueden incluir otros procesos. Usar el cierre local de cada petición.

## Estrategia de implementación

T001 → T002 → T003. Integración secuencial para comprobar cada paso sobre el anterior.

## Estrategia de pruebas

Usar reloj y SSE sintéticos, secuencias de finish, recarga y navegador según [comprobación](quickstart.md).

## Seguridad

Loopback sin acciones nuevas. Validar números finitos, renderizar valores formateados y escapados.

## Privacidad

Sin persistir prompts, comandos, rutas, sesiones, respuestas ni nombres de herramientas en la métrica.

## Rendimiento

Espacio constante por proyecto y tarea. Comparar número de campos tras 1 y 1000 turnos. Sin escritos adicionales por fragmento.

## Concurrencia

Conservar bloqueo del repositorio y turno único. Copiar las cifras de Activity bajo su bloqueo sin llamar desde allí a Office.

## Persistencia

Usar el reemplazo atómico existente de projects.json junto con la transición.

## Recuperación

El cierre tardío se descarta por la reserva vigente. Tras un corte se conserva el último agregado persistido y se excluye el turno sin cierre.

## Compatibilidad

Campos opcionales en stats y tareas. Se preservan API anterior, estimaciones, CLI, configuración y contrato SDD.

## Migraciones

Inicialización diferida al primer cierre elegible. No convertir históricos.

## Rollback

Volver a la versión anterior ignorando los campos opcionales. Una discontinuidad de medición obliga a iniciar otro ensayo para comparar.

## Riesgos

El residual puede confundirse con tiempo puro de herramientas. Rotularlo «Agente fuera de petición». Mostrar muestra y cobertura junto a los cocientes para advertir de datos parciales.
