# SPEC-012 · Disponibilidad del motor antes de las pruebas de inferencia

- Identificador: SPEC-012
- Estado: IN_SPEC_REVIEW
- Tipo: Corrección
- Creada: 2026-12-18
- Dependencias: SPEC-008
- Relacionadas: SPEC-010
- Incremento: PATCH
- Versión: pendiente

## Contexto

Las [pruebas opcionales](../../docs/development/testing.md) comparten un motor con otros procesos. El [banco de QA](../008-revision-eficiente/contracts/ensayo.md) exige que esté libre. Su ejecutor real sigue en [SPEC-010](../010-ensayo-real-revision/spec.md).

## Problema

En `397baf2` un servidor simulado anunció el modelo correcto y una petición activa en `llamacpp:requests_processing`. [engine_probe](../../tests/live_review.py) devolvió `free=True` y `--local` anunció condiciones correctas antes de salir con código 1 por falta de ejecutor. Solo había comprobado dos bloqueos en carpetas temporales. [health](../../core/common.py) consulta el catálogo de modelos y la ventana, sin medir ocupación. [live](../../tests/live.py) y [live-queue](../../tests/live_queue.py) también pueden encontrar libres sus propios bloqueos mientras otro cliente usa el motor.

## Motivación

Evitar que una prueba opcional compita con trabajo en curso o induzca al operador a creer que el motor está reservado.

## Objetivos

- O1. Distinguir disponibilidad del modelo, exclusión local y actividad ajena.
- O2. Detener la prueba antes de generar cuando falten garantías de disponibilidad.

## Alcance

Comprobaciones previas de las tres entradas, diagnóstico en español, pruebas con servidores simulados y guía de operación de los ensayos.

## Fuera de alcance

Modificar el planificador del servicio, detener procesos ajenos, cambiar permisos, ejecutar el ensayo de SPEC-010 o consumir inferencia para comprobar disponibilidad.

## Comportamiento existente relevante

Los bloqueos de servidor y raíz siguen siendo necesarios. La [telemetría](../../core/telemetry.py) ya consulta contadores del motor. El modo `--simulate` funciona sin red.

## Historias de usuario

- HU1. Como operador, quiero saber por qué no puede comenzar una prueba para conservar la ejecución que ya está en curso.

## Requisitos funcionales

- **SPEC-012-FR-001** (MUST) Verificar los bloqueos aplicables y la compatibilidad del modelo por separado de la ocupación. Un bloqueo en conflicto, un servicio activo detectado o un motor ocupado impiden iniciar la inferencia.
- **SPEC-012-FR-002** (MUST) Clasificar la ocupación como libre, ocupado o desconocido. Una petición en curso o en espera implica ocupado. Exigir un contador de actividad válido para declarar libre y considerar también la cola cuando el servidor la publique. Ante estado desconocido, cerrar la prueba con diagnóstico y sin generación.
- **SPEC-012-FR-003** (MUST) Comprobar de nuevo la disponibilidad justo antes del primer turno y al reanudar una prueba interrumpida. Mantener los bloqueos propios durante la ejecución y liberarlos al salir. No presentar una muestra puntual como reserva exclusiva frente a clientes externos.
- **SPEC-012-FR-004** (MUST) Diferenciar en la salida bloqueo local, motor incompatible o inaccesible, ocupación, estado desconocido y ejecutor ausente. Conservar el informe anterior si no se inicia la prueba.

## Requisitos no funcionales

- **SPEC-012-NFR-001** (MUST) La comprobación usará consultas de lectura acotadas al motor configurado en loopback. Las regresiones solo usarán dobles y datos temporales, sin descubrir perfiles personales, consultar motores reales, emitir solicitudes de generación ni intervenir en servicios ajenos.

## Invariantes

El operador conserva el control del motor. Un resultado libre no autoriza por sí solo el uso de inferencia. Se conservan el turno único por pasarela y el aislamiento de cada proyecto.

## Casos límite

Un servidor puede anunciar un modelo mientras procesa otra petición. El contador explícito cero es válido. Un contador ausente, negativo, fraccionario o no finito carece de valor probatorio. Una señal positiva de ocupación prevalece sobre datos incompletos.

## Escenarios de error

Si cambia la ocupación entre la preparación y el inicio, se abandona sin reservar trabajo nuevo. Si falla la consulta, se informa de la incertidumbre sin intentos de generación de prueba.

## Criterios de aceptación

- **SPEC-012-AC-001** (SPEC-012-FR-001, SPEC-012-FR-002) Given carpetas temporales libres y un servidor simulado compatible con una petición activa o en cola, When se prueba cada entrada, Then se informa de ocupación, la salida es fallida, el servidor recibe cero solicitudes de generación y el banco no emite recomendación.
- **SPEC-012-AC-002** (SPEC-012-FR-002, SPEC-012-FR-004) Given métricas ausentes, inválidas o con tiempo de espera agotado, When se valida el motor, Then se informa de ocupación desconocida y se conserva un informe anterior de prueba byte a byte.
- **SPEC-012-AC-003** (SPEC-012-FR-001, SPEC-012-FR-004) Given un motor simulado libre, When se fuerza por separado un bloqueo, un modelo ausente y una preparación válida, Then los dos primeros se distinguen y solo la última supera la comprobación. Mientras falte el ejecutor, `--local` sale con código 1 y explica esa causa.
- **SPEC-012-AC-004** (SPEC-012-FR-003, SPEC-012-NFR-001) Given una sonda simulada que pasa de libre a ocupado, When se inicia o reanuda la prueba, Then no arranca ningún agente, los bloqueos vuelven a estar disponibles y solo constan consultas de lectura al servidor de prueba.
- **SPEC-012-AC-005** (SPEC-012-FR-003, SPEC-012-NFR-001) Given un turno simulado en curso, When otra ejecución intenta adquirir sus mismos bloqueos, Then no puede hasta el cierre normal o por error. Con la red deshabilitada `--simulate` sigue terminando correctamente.

## Compatibilidad

Se conservan las órdenes, sus opciones, los informes existentes y la API. Las pruebas opcionales se abstendrán si el motor no permite verificar su ocupación. Documentar este límite antes de su adopción.

## Aclaraciones

2026-12-18. El responsable excluyó el uso de su motor local. La validación de esta corrección se limita a simulación. Antes de aprobar el diseño se debe confirmar el tratamiento propuesto para motores sin métricas de ocupación.

2026-12-18. Al iniciar el trabajo se mantiene la decisión de FR-002 para las pruebas opcionales. Sin señal verificable se sale sin generar. Es la aplicación del requisito previo de motor libre, sin excepciones ni cambios al servicio. El responsable pidió comenzar por esta especificación. No se requieren autorizaciones adicionales de X.2 para esta corrección. La ejecución real sigue excluida.

La detección de servicio se limita a los bloqueos del entorno seleccionado. Un proceso en otra raíz que usa el mismo motor solo es observable por sus métricas. La reanudación cubre relanzar el script y retomar un turno con sesión interrumpida. El banco aún no reserva turnos. La [investigación](research.md) fija las señales admitidas y los límites.

## Suposiciones

- Los motores compatibles pueden comunicar ocupación por separado del catálogo. El plan debe identificar qué señales son fiables y cómo se acota su lectura.

## Criterios de éxito

Las tres entradas rechazan el caso reproducido y las condiciones indeterminadas sin generar tráfico de inferencia ni afectar al servicio.
