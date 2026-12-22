# SPEC-026 · Límite de una herramienta con el reloj de un equipo recién arrancado

- Identificador: SPEC-026
- Estado: IN_FINAL_REVIEW
- Tipo: Corrección
- Creada: 2026-12-22
- Dependencias: SPEC-025
- Relacionadas: SPEC-023
- Incremento: PATCH
- Versión: 2.10.1

## Contexto

[SPEC-025](../025-comprobaciones-largas/spec.md) añadió al vigilante de `core/sandbox.py` el instante en que terminó la última espera en segundo plano, `Watchdog.resumed`. El límite de 60 minutos de una herramienta cuenta desde el más reciente entre ese instante y la última petición al modelo.

## Problema

`resumed` empieza en `0` para indicar que no hubo ninguna espera, pero `0` es también un instante válido de `time.monotonic()`: el origen de ese reloj, que en Linux es el arranque del equipo. `test_watchdog_tool_is_alive` sitúa la última petición 99.999 segundos atrás. En un equipo encendido hace menos de ese tiempo el resultado es negativo, `0` pasa a ser el instante más reciente y, si el equipo lleva menos de 60 minutos encendido, el límite no actúa. La integración continua usa equipos recién arrancados y falló por eso en `main`, en el commit d5b8125, con Python 3.11 y 3.14.

El uso real no está afectado: `Activity.last_request` siempre procede de `time.monotonic()`, así que nunca es menor que `0`.

## Motivación

Un fallo permanente de la integración continua ocultaría otros y deja sin confirmar en un equipo limpio las versiones que se publiquen.

## Objetivos

- O1. La suite da el mismo resultado sea cual sea el tiempo que lleve encendido el equipo.
- O2. La ausencia de esperas no se confunde con ningún instante del reloj.

## Alcance

- El valor inicial de `Watchdog.resumed` en `core/sandbox.py` y una prueba de regresión en `tests/test_core.py`.
- Los ajustes administrativos del flujo: la fila de [index.md](../index.md) y la asignación de versión de [Versionado](../workflow.md#asignación-y-registro).

## Fuera de alcance

- Los límites y las reglas de SPEC-025, que no cambian.
- El flujo de integración continua.

## Comportamiento existente relevante

`Watchdog.check` calcula `quiet = now - max(a.last_request, self.resumed)`. `Watchdog.follow` asigna `resumed` al cerrarse una espera. Ningún otro código lo usa.

## Historias de usuario

- HU1. Como responsable de Custodia, quiero que la suite no dependa del tiempo que lleve encendido el equipo, para confiar en la integración continua.

## Requisitos funcionales

- **SPEC-026-FR-001** (MUST) Si la sesión no ha cerrado ninguna espera en segundo plano, el límite de 60 minutos de una herramienta cuenta desde la última petición al modelo, con cualquier valor del reloj monótono.

## Requisitos no funcionales

- **SPEC-026-NFR-001** (MUST) El commit de T001 solo cambia `core/sandbox.py`, `tests/test_core.py` y artefactos de esta especificación, y `./custodia test` pasa.

## Invariantes

- Tras cerrar una espera, el límite sigue contando desde ese momento, como establece SPEC-025.

## Casos límite

- Equipo encendido hace menos de 60 minutos, con la última petición situada antes del arranque por una prueba.

## Escenarios de error

- Una herramienta que trabaja y no devuelve el control en 60 minutos se corta con el mismo motivo que antes.

## Criterios de aceptación

- **SPEC-026-AC-001** (SPEC-026-FR-001) Given un reloj monótono que marca 300 segundos, una sesión sin esperas y la última petición 99.999 segundos atrás, When el vigilante comprueba una herramienta que consume CPU, Then la corta con el motivo de los 60 minutos.
- **SPEC-026-AC-002** (SPEC-026-NFR-001) Given el commit de T001, When se ejecutan `git show --stat` y `./custodia test`, Then solo cambian los archivos permitidos y la suite pasa.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-22. No se necesita ninguna autorización del responsable para la corrección. La publicación sí la requiere, según el principio XI de la [constitución](../constitution.md#xi-git-y-publicación).

## Suposiciones

- El fallo de la integración continua se debe solo a esta causa. Al ejecutar las 625 pruebas de d5b8125 con el reloj monótono desplazado a 300 segundos, solo falla `test_watchdog_tool_is_alive`, como en la integración continua.

## Criterios de éxito

- La integración continua termina en verde en el commit que se publique.
