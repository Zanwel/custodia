# Plan · SPEC-012

## Resumen técnico

Añadir en `tests/live_engine.py` una comprobación compartida por las tres pruebas. Separar exclusión, compatibilidad y ocupación. Mantener el servicio sin cambios.

## Contexto arquitectónico

[El banco](../../tests/live_review.py) valida las rutas antes de importar el núcleo. [La prueba individual](../../tests/live.py) reserva con `claim`. [La cola](../../tests/live_queue.py) delega las reservas en los trabajadores de `Office`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | T001 solo tras revisión aprobada |
| II. Simplicidad | Biblioteca estándar, un auxiliar de pruebas |
| III. Seguridad | GET al puerto local validado, sin redirecciones ni credenciales |
| IV. Aislamiento | Proyectos sintéticos y Bubblewrap sin cambios |
| V. Resiliencia | Bloqueos en contexto y nueva lectura antes de reservar |
| VI. Verificación | Revisión independiente de diseño, tarea y cierre |
| VII. Compatibilidad | Mismas órdenes, salida fallida si no se acredita el requisito previo |
| VIII. Calidad | Regresiones con dobles y suite completa |
| IX. Trazabilidad | Una tarea para los cinco criterios |
| X. Autonomía | Sin motor real ni acciones sobre servicios |
| XI. Git | Commits locales revisados y sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/live_engine.py` | Lectura, clasificación, diagnóstico y bloqueos |
| `tests/live.py`, `tests/live_queue.py` | Aplicar la comprobación inicial y en la reserva |
| `tests/live_review.py` | Comprobar la disponibilidad tras validar el entorno |
| `tests/test_live_engine.py`, `tests/test_review_cost.py` | Regresiones y aislamiento de las sondas existentes |
| Guías y README | Documentar las señales necesarias y los límites |

## Diseño propuesto

1. Reutilizar `common.lock` con `ExitStack` para servidor y raíz, y los bloqueos previos de supervisores anteriores en las dos pruebas ejecutables. Tratar el conflicto o la imposibilidad de bloquear como error local. Mantenerlos desde antes de la sonda hasta el cierre de los trabajadores o la salida del banco. El banco importa el auxiliar solo después de comprobar el entorno temporal y conserva sus validaciones y la inyección de sonda.
2. Mantener la resolución habitual de configuración y validar con `common.health` el modelo y ventana. Separar fallo de catálogo de conflicto local y de ocupación. Leer métricas con `http.client` en loopback según la [investigación](research.md). Limitar a 512 KiB, detectar exceso y cuerpos HTTP incompletos, tiempo de espera de socket de 0,8 s y cierre en todos los caminos. Un error de transporte o formato da estado desconocido.
3. Ignorar comentarios y otras métricas. Examinar todas las muestras de las dos familias, incluidas series etiquetadas. Aceptar valores numéricos enteros no negativos, incluidos decimales y exponentes equivalentes, evitando redondear fracciones a cero. Si hay una muestra válida positiva, devolver ocupado. Para libre exigir al menos una muestra de actividad y que todas las presentes sean válidas y cero. El resto es desconocido.
4. En los dos ejecutores comprobar al inicio y repetir al reservar localmente, también tras interrupciones. En la cola usar una especialización de `Office` limitada a la prueba para comprobar antes de `claim` cuando el carril esté habilitado y disponible. Ante error comunicar la causa al bucle principal, impedir nuevas reservas y cerrar la cola. No confiar en excepciones que el trabajador captura y reintenta. En `live` comprobar antes de cada `claim`. En el banco basta la comprobación inicial porque aún no hay turno.
5. Presentar diagnósticos estables en español sin trazas de las condiciones previstas. Conservar `--simulate` sin red. Cubrir la nueva lectura en todos los dobles existentes de `health` para que ninguno consulte un servidor personal.

## Flujo de datos

Entorno y configuración → bloqueos → catálogo → ocupación → preparación → nueva comprobación → reserva. En el banco, tras comprobar, se conserva la salida de ejecutor ausente.

## Interfaces y contratos

Se conservan CLI y API. Los fallos previos salen con código 1. Los informes solo se reemplazan tras éxito. Sin contrato externo nuevo.

## Archivos relevantes

[Office](../../core/office.py) conserva el turno, [providers](../../core/providers.py) normaliza el destino y [testing.md](../../docs/development/testing.md) recoge el procedimiento. No se modifica el núcleo durante la tarea.

## Dependencias

SPEC-008 verificada. Sin paquetes adicionales.

## Alternativas consideradas

Reutilizar exclusivamente el monitor de rendimiento perdería la cola y exigiría métricas innecesarias. Consultar procesos del anfitrión rompería la separación entre entornos.

## Estrategia de implementación

Una tarea integrada. El auxiliar, los consumidores, las regresiones y la documentación comparten la misma decisión. En convergencia aplicar PATCH según el flujo.

## Estrategia de pruebas

Dobles de loopback con catálogo y métricas controlables, sin ruta de generación. Observar método, ruta, salida, informe y bloqueos. Simular cambios entre lecturas, reanudaciones y excepciones. Validar la simulación sin sockets. La suite y los escenarios automatizados cubren las observaciones, sin prueba manual adicional ni navegador.

## Seguridad

Usar puerto de la configuración validada y dirección IPv4 de loopback fija. Sin proxy, redirecciones ni cambios en permisos.

## Privacidad

Los diagnósticos omiten cuerpos de respuesta y rutas. Para las pruebas usar hogar, raíz, datos y perfil sintéticos.

## Rendimiento

Una lectura adicional por comprobación satisfactoria de catálogo. Los límites son por respuesta y por operación de socket. Sin sondeo continuo durante la inferencia.

## Concurrencia

Un carril local. Mantener los bloqueos al comprobar y durante la ejecución. Clientes con directorios distintos pueden competir tras la lectura. No se garantiza exclusividad global.

## Persistencia

No se persiste ocupación. Se conserva el guardado atómico de los informes.

## Recuperación

Toda invocación inicia comprobaciones nuevas. Un fallo libera la exclusión adquirida y permite reintentar sin reutilizar una muestra.

## Compatibilidad

Conservar la detección de modelo, los niveles, la selección de modos y los formatos. Sin métricas adecuadas las pruebas opcionales terminan con diagnóstico. El servicio sigue admitiendo los motores actuales.

## Migraciones

No hay estado nuevo que migrar.

## Rollback

Revertir la tarea mediante un commit posterior siguiendo el flujo de corrección. No requiere restaurar informes.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Cero parcial o redondeado | Comprobar todas las series, integridad HTTP y valores exactos |
| Fallo oculto en un trabajador | Señal explícita al bucle principal y prueba de salida |
| Consultar el motor del operador en la suite | Configuración temporal fija, puertos efímeros y dobles de red |
| Confundir lectura y reserva | Documentar la carrera con procesos externos |
