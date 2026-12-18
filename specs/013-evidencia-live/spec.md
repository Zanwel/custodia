# SPEC-013 · Evidencia de detección y pruebas ejecutadas en live y live-queue

- Identificador: SPEC-013
- Estado: IN_SPEC_REVIEW
- Tipo: Corrección
- Creada: 2026-12-18
- Dependencias: SPEC-012
- Relacionadas: SPEC-002, SPEC-006, SPEC-008, SPEC-010
- Incremento: PATCH
- Versión: pendiente

## Contexto

Las [pruebas opcionales](../../docs/development/testing.md) recorren desarrollo, corrección y QA en proyectos sintéticos. Se reprodujeron dos falsos positivos sobre `397baf2` con OpenCode, Bubblewrap y respuestas simuladas en loopback. Las 359 pruebas de la suite pasaron.

## Problema

- [live-queue](../../tests/live_queue.py) aceptó un modelo que siempre emitía `OK`. En Intervalos la primera revisión terminó en `QA_GATE`, seguida de FIX y QA correctas. El supervisor interceptó el defecto tras dos comprobaciones fallidas. El informe de fases resulta indistinguible del que produciría un rechazo del modelo.
- [live](../../tests/live.py) aceptó un archivo con un método de `unittest.TestCase` y tres funciones libres. Tanto DEV como QA ejecutaron un solo caso. El recuento textual de `def test_` dio cuatro.
- La cola tiene 720 segundos globales y el recorrido individual cinco turnos. Una salida por límite sin diagnóstico específico dificulta distinguir lentitud, fallo del modelo y fallo de infraestructura.

## Motivación

Saber quién detectó el error y cuántos casos se comprobaron antes de atribuir capacidad a un modelo.

## Objetivos

- O1. Acreditar por separado el rechazo inicial del revisor y la protección de Custodia.
- O2. Exigir cuatro casos de prueba ejecutados con éxito y explicar los cierres incompletos.

## Alcance

Los dos ejecutores de prueba, sus informes locales, regresiones simuladas y documentación de pruebas. Aplicar las condiciones de [SPEC-012](../012-disponibilidad-motor/spec.md).

## Fuera de alcance

Modificar los resultados de producción, la lógica de FIX, los límites operativos, la política de razonamiento o el ensayo comparativo de SPEC-010.

## Comportamiento existente relevante

[Office](../../core/office.py) envía a FIX tanto un `FAIL` del revisor como un `QA_GATE` tras dictamen favorable. Ambos caminos protegen la entrega. Conservar la repetición aislada, la independencia de sesiones y los controles funcionales externos.

## Historias de usuario

- HU1. Como responsable de QA, quiero distinguir un falso OK interceptado de un rechazo correcto para interpretar la prueba de cola.
- HU2. Como desarrollador, quiero que el informe muestre los casos ejecutados y la causa del cierre para reproducir los fallos.

## Requisitos funcionales

- **SPEC-013-FR-001** (MUST) En Intervalos registrar por separado el primer dictamen válido de QA sobre el checkpoint defectuoso, el resultado de las comprobaciones y la transición efectiva. Solo un `FAIL` válido conservado sobre esa entrega antes de FIX acredita rechazo del revisor. No atribuirle la identificación de una causa concreta sin contrastar el motivo.
- **SPEC-013-FR-002** (MUST) Exigir ese rechazo para el éxito global de `live-queue`. Si el primer dictamen fue favorable y Custodia interceptó el fallo, completar el recorrido si es posible, informar del falso OK y salir con error aunque ambos proyectos terminen. Conservar los controles de orden, separación de proyectos y sesiones, QA final y repositorios limpios.
- **SPEC-013-FR-003** (MUST) En `live` exigir que el descubrimiento independiente ejecute con éxito al menos cuatro casos distintos de `test_resumen.py`. Excluir omitidos, fallos esperados y repeticiones del mismo caso. Mantener el éxito de la suite completa y las comprobaciones externas de `contar`.
- **SPEC-013-FR-004** (MUST) Distinguir agotamiento de tiempo o turnos, bloqueo, ausencia de dictamen válido, rechazo de la prueba de aceptación y fallo técnico. Informar de fase y recuentos disponibles al cerrar. Un cierre fallido no sobrescribe el último informe de éxito.

## Requisitos no funcionales

- **SPEC-013-NFR-001** (MUST) Ejecutar el código de los proyectos solo en Bubblewrap, incluidas las comprobaciones de descubrimiento. Verificar los escenarios con modelos simulados, repositorios y datos temporales, sin nube ni inferencia real. La evidencia publicable solo contendrá agregados sintéticos.

## Invariantes

El supervisor sigue protegiendo la entrega aunque falle la evaluación del revisor. Las sesiones de desarrollo y revisión permanecen separadas. Un intento descartado por cambios de producto no acredita rechazo.

## Casos límite

Un reintento sin dictamen puede preceder al primer dictamen válido. Un fallo de comprobación que desaparece al repetir no constituye `QA_GATE`. Cuatro nombres de función en comentarios o texto tampoco constituyen cuatro ejecuciones.

## Escenarios de error

Si el recuento es ilegible o la comprobación se interrumpe, declarar el resultado inconcluso y salir con error. Evitar deducir éxitos de la salida textual del agente.

## Criterios de aceptación

- **SPEC-013-AC-001** (SPEC-013-FR-001, SPEC-013-FR-002) Given un modelo simulado que siempre devuelve `OK` y corrige el defecto en FIX, When ambos proyectos terminan, Then la cola informa de dictamen favorable, dos comprobaciones fallidas y `QA_GATE`, sin acreditar rechazo del modelo y con salida distinta de cero.
- **SPEC-013-AC-002** (SPEC-013-FR-001, SPEC-013-FR-002) Given un primer intento sin dictamen seguido de un `FAIL` válido en Intervalos, When se corrige y se aprueban ambos proyectos, Then se acredita el rechazo y la prueba pasa. Si se comparte una sesión entre QA y desarrollo, falla.
- **SPEC-013-AC-003** (SPEC-013-FR-003, SPEC-013-NFR-001) Given un método válido y tres funciones libres, o tres casos válidos y uno omitido, When se ejecuta la comprobación aislada, Then se cuentan uno y tres éxitos respectivamente y ambos recorridos fallan.
- **SPEC-013-AC-004** (SPEC-013-FR-003) Given cuatro casos distintos correctos y el control externo satisfecho, When termina QA, Then `live` pasa y registra el total. Si falla el control externo o un quinto caso, falla.
- **SPEC-013-AC-005** (SPEC-013-FR-004, SPEC-013-NFR-001) Given reloj simulado, informe anterior y escenarios independientes de plazo, turnos agotados, bloqueo, dictamen ausente y error técnico, When se cierra cada recorrido, Then se distingue cada causa, se conserva el informe anterior y no se publica contenido de sesión.

## Compatibilidad

Conservar órdenes, argumentos y campos existentes de los informes de éxito. Añadir recuentos y resultados sin migración. Los falsos positivos reproducidos dejan de dar éxito. Documentar la diferencia entre fallo de aceptación y protección efectiva del supervisor.

## Aclaraciones

2026-12-18. Los resultados proceden de simulación. La [observación de SPEC-006](../../docs/development/validation.md#observación-en-uso-real-2026-12-15) documenta sesiones de 19 a 40 minutos en otro proyecto. Ese dato justifica distinguir los límites y no permite fijar otro plazo para estos ejemplos. El responsable excluyó su motor local.

2026-12-18. Autorización. Mensaje literal del responsable en la conversación del 2026-12-18: «termina todo. no me preguntes nada, confio en ti. estare ausente». Paráfrasis del agente: el mensaje delega la continuación de las especificaciones pendientes. Esta corrección solo cambia pruebas opcionales y su documentación, sin efecto en producción ni permisos, y no usa el motor real, conforme a la aclaración anterior. No activa ningún caso reservado de X.2, de modo que el criterio 13 de la Definition of Ready no exige autorización y la cita es solo constancia.

2026-12-18. Decisiones de diseño. Las pruebas observan `Office.finish` mediante una subclase de prueba, sin modificar `core/`. El primer dictamen válido es el primer resultado `FAIL`, `OK`, `DONE` o `QA_GATE` de una fase QA cuyo checkpoint coincide con el sembrado y que `finish` aplicó. Se aplicó si, tras `finish`, la tarea está en FIX para `FAIL` y `QA_GATE`, o la tarea y el proyecto están `done` para `OK` y `DONE`. Un resultado convertido en `STOP`, `HALT` o `REFOCUS`, o ignorado por llegar tarde, no cuenta. Solo `FAIL` aplicado acredita el rechazo del revisor. El recuento de casos lo hace un script ejecutado en Bubblewrap con un resultado de `unittest` propio, que cuenta identificadores distintos con éxito y excluye omitidos, fallos esperados y repeticiones. Las causas de cierre se resuelven en este orden: error técnico, bloqueo con o sin comprobación fallida en el último resultado (aceptación o bloqueo), agotamiento con o sin dictamen válido (dictamen ausente, plazo o turnos). El plazo solo aplica a la cola, que tiene un reloj global, y los turnos solo a `live`. Un cierre incompleto sale con código 1 y no escribe el informe de éxito.

## Suposiciones

- El resultado del supervisor permite reconstruir la causa sin almacenar notas del modelo. Contrastar las ramas de `Office.finish` durante la planificación.

## Criterios de éxito

Ambos falsos positivos quedan cubiertos por pruebas negativas reproducibles. Los dos recorridos positivos siguen funcionando con respuestas simuladas.
