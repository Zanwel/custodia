# Revisión · SPEC-012

## Ronda 1 · 2026-12-18

- Especificación: SPEC-012
- Alcance: auditoría final de T001, los cinco requisitos, los cinco criterios de aceptación y la Definition of Done
- Fecha: 2026-12-18
- Revisor: subagente de Codex con contexto nuevo, independiente de la implementación
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/definition-of-done.md`, `specs/012-disponibilidad-motor/` (especificación, plan, tareas, análisis, investigación, lista y revisiones), `specs/008-revision-eficiente/contracts/ensayo.md`, `docs/README.md`, `docs/development/setup.md`, `docs/development/testing.md`, `docs/development/coding-standards.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `README.md`, `README.en.md` y `CHANGELOG.md`
- Commit revisado: 9e7d29316576

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline`, `git diff HEAD` y `git diff --check 44d0d85 HEAD` | Commit solicitado, árbol limpio antes del informe y sin errores de formato. T001 está verificada y cita los dos commits de implementación. Las comparaciones con `fe31ce5` y `80818fb` confirman la vigencia del diseño y de la revisión de tarea. |
| Lectura del diff desde `44d0d85` y de la convergencia `9e7d293` | Cambios dentro del alcance. El incremento PATCH de 2.5.1 a 2.5.2 coincide en la cabecera, el registro, la constante y Configuración. Se actualizaron ambas guías de inicio y la documentación de pruebas. Se conservan las interfaces y el formato de los informes. |
| `python3 -m unittest discover -s tests -p test_live_engine.py` y `python3 -m unittest discover -s tests -p test_review_cost.py` | Pasaron 10 y 45 pruebas. FR-001 y AC-003 distinguen el conflicto local, la incompatibilidad del motor y la ausencia del ejecutor. FR-002 y AC-001 detectan actividad o cola en respuestas completas. Se conserva la corrección de las longitudes contradictorias de T001. |
| FR-002, FR-004 y AC-002 con servidor de loopback y 1,05 s de retraso en métricas | Las tres entradas salieron con código 1 por ocupación desconocida. Los informes conservaron sus bytes. Con una respuesta fragmentada incompleta se produjo el fallo R1-01. |
| FR-003, AC-004 y AC-005, inspección de la reserva, la cola y `Office` | Se vuelve a comprobar al reservar y al reanudar. Las regresiones acreditan el rechazo al cambiar a ocupado y la exclusión hasta el cierre normal o por error. La nueva lectura también está expuesta a R1-01. |
| Contraste con dos respuestas de `GET /metrics` en un servidor temporal | Con `Transfer-Encoding: chunked`, envié `1f\r\nllamacpp:requests_processing 0\n\r\n01d\r\nllamacpp:requests_deferred 1\n\r\n0\r\n\r\n`. El banco detectó ocupación. Al cortar justo después del primer dígito de `01d`, `busy` devolvió `False` y el banco anunció condiciones correctas. Con ese corte, `live` llamó una vez al doble de `Office.execute` y `LiveOffice` llegó al doble de `Office.claim` en la reanudación. |
| NFR-001 y principios III y IV | Consultas de lectura en loopback sin redirecciones ni credenciales. Límites de tamaño y espera por operación. Se mantienen los permisos, Bubblewrap y el aislamiento de los proyectos. Sin cambios en el panel o el servicio. |
| `python3 tests/live_review.py --simulate`, repetición sin permitir eventos de socket y comparación con `44d0d85` | Código 0 e idéntico SHA-256 de la salida en las tres ejecuciones. |
| `./custodia test` | Pasaron las 369 pruebas. La suite no detectó R1-01. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/live_engine.py:76-77`, `tests/live_engine.py:94-97` | SPEC-012-FR-002, SPEC-012-FR-004 y SPEC-012-AC-002 | La sonda acepta una respuesta fragmentada truncada como prueba de motor libre. Si solo llega el primer cero del tamaño del siguiente fragmento antes del cierre, la lectura devuelve el cuerpo parcial y la longitud queda en `None`. Así se pierde la cola y se permite reservar el turno. | Comprobar que la respuesta fragmentada terminó de forma válida antes de aceptar un cero de actividad. Ante un cierre incompleto devolver ocupación desconocida. Añadir una regresión con la respuesta completa y el corte descrito que verifique el diagnóstico, la ausencia de reservas y la conservación de los informes. |

### Limitaciones

Se usaron hogar, raíz, datos y perfiles temporales, servidores simulados y dobles de ejecución. No consulté el motor del operador ni ejecuté inferencia real. No hay recorrido de `quickstart.md` ni cambios de interfaz web que comprobar. La limitación a simulación está prevista. R1-01 impide satisfacer los puntos 1, 5 y 9 de la Definition of Done.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-012
- Alcance: auditoría final de T001 y T002, los cinco requisitos, los cinco criterios de aceptación y la Definition of Done. Verifica la corrección de R1-01
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/012-disponibilidad-motor/` (especificación, tareas y revisiones), `tests/live_engine.py`, `tests/test_live_engine.py`, `docs/development/testing.md` y `docs/development/validation.md`
- Commit revisado: e5181d878e8c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --check 44d0d85 HEAD` | HEAD es `e5181d878e8c`, árbol limpio y sin errores de formato. T001 y T002 constan como VERIFIED con revisiones APPROVED. |
| Lectura de `read_chunks`, `valid_framing`, `busy` y `occupancy` | Cada línea de tamaño tiene límite de 128 bytes y exige hexadecimal con CRLF. Se exigen los datos completos, el CRLF de cada fragmento y el cero final con su línea vacía. Cualquier otro caso devuelve `None` (ocupación desconocida). Se conserva la prioridad de una señal positiva y la exigencia de un contador de actividad válido. |
| Sonda con socket crudo y temporales (R1-01) | Respuesta completa con cola 1: `True`. Solo actividad 0 completa: `False`. Cortes tras el primer cero del tamaño del segundo fragmento, antes del delimitador final y en otras posiciones: `None` en todos. R1-01 queda corregido. |
| `python3 -m unittest discover -s tests -p test_live_engine.py` y `test_review_cost.py` | Pasaron 12 y 45 pruebas. Cubren ocupación, desconocido, bloqueo local, modelo ausente, ejecutor ausente, doble comprobación al reservar y reanudar, exclusión hasta el cierre y regresión del corte en las tres entradas. |
| `python3 tests/live_review.py --simulate` y comparación con `44d0d85` en un worktree temporal | Código 0 y mismo SHA-256 de la salida en ambas. |
| `./custodia test` | Pasaron las 371 pruebas. |
| Definition of Done y compatibilidad | Versión 2.5.2 coherente en `core/common.py`, CHANGELOG y Configuración. Estado en `specs/index.md` coherente. Documentación de pruebas y validación describe el alcance de la lectura. Órdenes, opciones e informes se conservan. |
| NFR-001 y principios III y IV | Solo lecturas acotadas en loopback, sin redirecciones ni credenciales. Sin cambios en el panel, Bubblewrap ni permisos. |

### Hallazgos

Sin hallazgos. R1-01 está corregido y no se observan regresiones.

### Limitaciones

Hogar, raíz y datos temporales con servidores y dobles simulados. No se consultó el motor del operador ni se ejecutó inferencia real, conforme a la especificación. Una lectura libre sigue siendo una muestra puntual y no reserva el motor. No hay cambios web ni recorrido de `quickstart.md` que comprobar.

- Veredicto: APPROVED
