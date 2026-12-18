# Plan · SPEC-013

## Resumen técnico

Añadir un auxiliar `tests/live_evidence.py` con el registro de dictámenes, el recuento de casos en Bubblewrap y el diagnóstico de cierre, y aplicarlo en `live-queue` y `live`. No cambia `core/`.

## Contexto arquitectónico

[LiveOffice](../../tests/live_queue.py) ya especializa `claim`. [live](../../tests/live.py) llama a `claim`, `execute` y `finish`. [Office.finish](../../core/office.py) aplica el resultado de cada sesión y manda a FIX tanto un `FAIL` como un `QA_GATE`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | T001 a T003 solo tras revisión aprobada |
| II. Simplicidad | Biblioteca estándar y un auxiliar de pruebas |
| III. Seguridad | Informes con agregados sin contenido de sesión |
| IV. Aislamiento | El recuento se ejecuta con `sandbox.check` en Bubblewrap |
| V. Resiliencia | Un cierre fallido conserva el último informe de éxito |
| VI. Verificación | Revisión independiente de diseño, tareas y cierre |
| VII. Compatibilidad | Mismas órdenes y campos, con campos añadidos |
| VIII. Calidad | Regresiones con dobles y suite completa |
| IX. Trazabilidad | Tres tareas cubren los cinco criterios |
| X. Autonomía | Sin motor real ni nube |
| XI. Git | Commits locales y sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/live_evidence.py` | Registro de `finish`, evidencia del primer dictamen, recuento y diagnóstico |
| `tests/live_queue.py` | Registrar y exigir el rechazo, y diagnosticar el cierre |
| `tests/live.py` | Exigir cuatro casos distintos y diagnosticar el cierre |
| `tests/test_live_evidence.py` | Regresiones |
| `docs/development/testing.md`, `docs/development/validation.md` | Condiciones de éxito y límites |

## Diseño propuesto

1. T001. `Witness` es una función que anota, por cada llamada a `finish`, el proyecto, la fase, el resultado, el checkpoint, la fase siguiente y si había comprobaciones fallidas (`QA_GATE`). `LiveOffice.finish` anota antes de delegar y lee la fase siguiente después. `rejection(events, project, seed_head)` devuelve el primer dictamen válido de QA sobre ese checkpoint, el resultado de las comprobaciones y la transición. `main` conserva el recorrido y la separación de sesiones. Si el primer dictamen no es `FAIL`, imprime el falso OK y sale con error al final sin escribir `live-queue.json`. Con `FAIL` añade al informe la evidencia agregada (`first_verdict`, `checks_failed`, `transition`).
2. T002. `count_cases(work, stop, log)` ejecuta con `sandbox.check` un script que descubre `test_resumen.py`, ejecuta cada caso con un resultado propio y escribe `CASOS_OK=<json>` en el registro del comprobador. Lee solo ese marcador. `live` exige cuatro identificadores distintos con éxito tras la sesión final y lo registra como `cases` en el informe. Un marcador ausente o ilegible es inconcluso y sale con error.
3. T003. `diagnose` aplica el orden de la aclaración de `spec.md` y produce una línea con causa, fase y recuentos, sin texto de sesión. `live` y `live-queue` reciben el reloj y la espera como parámetros para simularlos. Un cierre incompleto sale con código 1 y no escribe el informe.

## Flujo de datos

Sesión → `finish` → evento agregado → evidencia y diagnóstico → informe local solo si hay éxito.

## Interfaces y contratos

Se conservan órdenes, argumentos y campos existentes. Se añaden campos de recuento y evidencia.

## Archivos relevantes

[office.py](../../core/office.py) define `QA_GATE`. [SPEC-012](../012-disponibilidad-motor/spec.md) aporta las condiciones previas ya aplicadas.

## Dependencias

SPEC-012 verificada. Sin paquetes adicionales.

## Alternativas consideradas

Modificar `Office` para exponer el motivo del rechazo cambiaría producción. Contar `def test_` es el defecto que se corrige. Deducir el dictamen del texto del agente contradice el requisito.

## Estrategia de implementación

Tres tareas secuenciales sobre archivos compartidos. En convergencia aplicar PATCH.

## Estrategia de pruebas

Llamadas sintéticas a `finish` como en las pruebas de `Office`, un recuento real en Bubblewrap sobre proyectos temporales, relojes simulados y escenarios independientes de cierre. La suite completa y la simulación del banco.

## Seguridad

Los informes y diagnósticos omiten notas, rutas y sesiones del modelo.

## Privacidad

Solo datos sintéticos.

## Rendimiento

Un recuento adicional por ejecución de `live`.

## Concurrencia

El registro de eventos se protege con el bloqueo de `Office`, ya que `finish` se llama desde los trabajadores.

## Persistencia

Solo se guarda el informe de éxito, de forma atómica y con los campos añadidos.

## Recuperación

Un cierre fallido no modifica el informe anterior y permite repetir.

## Compatibilidad

Los campos existentes no cambian. Los dos falsos positivos dejan de dar éxito.

## Migraciones

No hay estado que migrar.

## Rollback

Revertir con un commit posterior.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Confundir `QA_GATE` con rechazo del revisor | Solo `FAIL` sobre el checkpoint sembrado acredita rechazo |
| Contar casos repetidos o ajenos | Identificadores distintos de `test_resumen` con éxito |
| Dependencia del texto del agente | Datos de `finish` y marcador del comprobador aislado |
| Exposición de sesiones en el diagnóstico | Solo causa, fase y contadores |
