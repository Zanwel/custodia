# Plan · SPEC-026

## Resumen técnico

`Watchdog.resumed` empieza en `float("-inf")` en lugar de `0`. Es menor que cualquier instante, así que `max` devuelve la última petición mientras no se cierre una espera.

## Contexto arquitectónico

El vigilante de `core/sandbox.py` se describe en [Vigilancia y recuperación](../../docs/architecture/recovery.md). Su comportamiento documentado no cambia.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | La corrección de código sigue esta especificación |
| II. Simplicidad arquitectónica | Cambia un valor inicial, sin ramas nuevas |
| III. Seguridad y privacidad | Sin cambios |
| IV. Aislamiento de proyectos | Sin cambios de permisos, montajes ni red |
| V. Resiliencia e integridad | Se conservan los límites del vigilante |
| VI. Verificación independiente | Revisión de especificación, de tarea y auditoría final con revisores de contexto nuevo |
| VII. Compatibilidad | Sin contratos afectados |
| VIII. Calidad y pruebas | Prueba de regresión con reloj simulado, que no depende del equipo |
| IX. Trazabilidad | La tarea cita requisitos y criterios |
| X. Autonomía controlada | No necesita autorizaciones |
| XI. Git y publicación | Commits locales; la publicación sigue sujeta a autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/sandbox.py` | Valor inicial de `Watchdog.resumed` |
| `tests/test_core.py` | Prueba de regresión en `LongWaits` |

## Diseño propuesto

1. En `Watchdog.__init__`, `self.resumed = float("-inf")`, con un comentario que explique que ninguna espera ha terminado.
2. En `LongWaits`, una prueba con el reloj simulado en 300 segundos, sin esperas y con la última petición 99.999 segundos atrás, que espera el motivo de los 60 minutos.

## Flujo de datos

No aplica: el valor vive en memoria durante una sesión.

## Interfaces y contratos

No aplica: sin cambios de CLI, API, configuración, eventos ni formatos.

## Archivos relevantes

- `core/sandbox.py`: `Watchdog.__init__`, `Watchdog.follow` y `Watchdog.check`.
- `tests/test_core.py`: `LongWaits` y `Cases.test_watchdog_tool_is_alive`, que se conserva.

## Dependencias

SPEC-025, que introdujo `resumed`. Está verificada.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Cambiar solo la prueba para que no use instantes negativos | El código seguiría usando como «ninguna» un instante válido del reloj |
| Usar `None` y una condición en `check` | Añade una rama para el mismo resultado |

## Estrategia de implementación

Una sola tarea, T001.

## Estrategia de pruebas

La prueba nueva falla con el valor `0` y pasa con el nuevo. Además se ejecuta la suite con el reloj monótono desplazado a 300 segundos, que reproduce el fallo de la integración continua en un equipo encendido hace más tiempo.

## Seguridad

No aplica: no cambia ninguna superficie.

## Privacidad

No aplica: no se leen ni guardan datos.

## Rendimiento

No aplica.

## Concurrencia

No aplica: solo usa el valor el hilo que vigila la sesión.

## Persistencia

No aplica.

## Recuperación

Sin cambios.

## Compatibilidad

Se conservan todos los contratos.

## Migraciones

No aplica.

## Rollback

Revertir el commit de T001.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Otra prueba depende del tiempo de encendido | La suite completa se ejecuta también con el reloj desplazado |
| El cambio altera el límite tras una espera | Las pruebas de `LongWaits` de SPEC-025 lo cubren y se conservan |
