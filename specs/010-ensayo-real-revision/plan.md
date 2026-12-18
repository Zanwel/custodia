# Plan · SPEC-010

## Resumen técnico

Completar el modo `--local` de `tests/live_review.py` con tres piezas nuevas de pruebas: los seis pares de repositorios sintéticos con su oráculo (`tests/review_cases.py`), el ejecutor de una revisión y de un plan completo con el `Office` real (`tests/review_trial.py`) y la clasificación ciega por entrada estándar. La puntuación, la decisión y la simulación de SPEC-008 y SPEC-014 se reutilizan sin cambios. No cambia `core/`.

## Contexto arquitectónico

[Office](../../core/office.py) ya ejecuta una sesión de QA con `claim`, `execute` y `finish`, y `reasoning.decide` fija el nivel de cada intento. [SPEC-012](../012-disponibilidad-motor/spec.md) aporta `reservation` y `available`. [SPEC-013](../013-evidencia-live/spec.md) aporta `Evidence` y `watch_finish`, que registran el dictamen aplicado. [SPEC-014](../014-decision-ensayo-qa/spec.md) aporta `sanitize`, `blind_cases`, `classify`, `metrics` y `recommend`. Las variantes se obtienen con `policy(name, reasoning.decide)` sustituyendo `reasoning.decide` durante la sesión.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | Las tareas solo se implementan con la especificación en `READY` |
| II. Simplicidad | Biblioteca estándar y herramientas de pruebas. Sin cambios en `core/` |
| III. Seguridad | Informes públicos con agregados. El oráculo y los recibos permanecen en el directorio temporal |
| IV. Aislamiento | Comandos de proyecto y oráculo en Bubblewrap. El oráculo fuera de los montajes del agente |
| V. Resiliencia | Estado reanudable y cierres con código 1 sin veredicto |
| VI. Verificación | Revisión independiente de diseño, tareas y cierre |
| VII. Compatibilidad | Sin cambios de CLI, configuración, panel, API ni estado |
| VIII. Calidad | Pruebas con motor simulado y suite completa |
| IX. Trazabilidad | Seis tareas cubren los ocho requisitos y los nueve criterios |
| X. Autonomía | Uso del motor autorizado por el responsable el 2026-12-18. Sin nube |
| XI. Git | Commits locales. Ningún informe de sesión entra en Git |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/review_cases.py` | Seis pares y sus segundas instancias, pruebas públicas y oráculo reservado |
| `tests/review_trial.py` | Ejecutor de una revisión, ejecutor de un plan, estado reanudable y orquestación |
| `tests/live_review.py` | `--local` llama al ejecutor, lee la clasificación por entrada estándar y registra el veredicto |
| `tests/test_review_trial.py` | Regresiones con un `Office` y un motor simulados |
| `docs/development/testing.md`, `docs/development/validation.md` | Procedimiento, límites y resultado agregado |

## Diseño propuesto

1. T001. `cases.build(family, delivery, dest, new=False)` crea un repositorio Git con el proyecto, su prueba pública (que pasa en ambas entregas) y un único commit con un mensaje neutro. `cases.oracle(family, new)` devuelve el script de la prueba reservada. `cases.verify(family)` comprueba en Bubblewrap que el oráculo pasa en la correcta y falla en la defectuosa, y que la prueba pública pasa en ambas. Los defectos son los de la [tabla de referencia](../004-razonamiento-qa/spec/testing.md#casos-de-referencia). Nada del repositorio, de los nombres o del mensaje revela el defecto.
2. T002. `trial.review(variant, family, delivery, new, ...)` crea una copia limpia en un directorio temporal, siembra un proyecto en fase QA (con `qa=2` en D y `audit=True` en E y F), fija un solo carril, sustituye `reasoning.decide` por la política de la variante, comprueba la disponibilidad antes de cada sesión (la reserva de los bloqueos la mantiene T005 durante todo el ensayo), exige la política adaptativa con los niveles Bajo y Alto, arma un vigilante que interrumpe la sesión al agotar el plazo, llama a `claim`, `execute` y `finish` y se detiene al primer dictamen válido aplicado con su comprobación posterior, al bloqueo o a los 45 minutos. La parada se hace dentro de `TrialOffice.finish`: tras delegar en `Office.finish` y registrar la evidencia, cierra el carril (`stop`) y marca el proyecto en pausa, de modo que FIX no llega a reclamarse ni a modificar la entrega. Una prueba comprueba que, tras `FAIL` y tras `QA_GATE`, la entrega queda con el mismo checkpoint. Los pesos y atributos de la tarea sembrada son los de la aclaración de `spec.md`. E es una tarea de auditoría en un proyecto de plan y F una tarea de auditoría en un proyecto de vigilancia. Una prueba con `Office` real y motor simulado comprueba que cada familia llega a su fase y, para A, que `visual` no exige pantalla. `Evidence` y `first_verdict` distinguen `OK`, `FAIL`, `QA_GATE` (falso OK interceptado) y sin dictamen. Devuelve un `Run` con segundos activos, tokens (ausentes si no constan) y el recibo. El oráculo vive fuera del directorio que ve el agente y solo se ejecuta tras cerrar la sesión.
3. T003. `trial.classify_stdin(runs, seed, stdin, out)` imprime la vista ciega de `blind_cases`, con la prueba de referencia de la familia, y lee una línea por rechazo. `trial.reproduce(family, new, command)` ejecuta un comando dado en una copia limpia del caso, sin variante, mediante Bubblewrap, para que la clasificadora contraste la reproducción como exige el contrato. La clasificación provisional se obtiene de una sesión local separada que solo ve la vista ciega y las copias limpias, en otro directorio sin el estado privado. El estado y el registro llevan la marca «provisional» y `recommend` no se cita desde SPEC-004 mientras la lleve. Una línea vacía, inválida o el fin de la entrada interrumpe con `Interrupted`. El resultado alimenta `classify`.
4. T004. `trial.plan(variant, kind, round, new, ...)` crea un proyecto manual (tres tareas de peso 3, 5 y 2) o SDD (especificación sintética equivalente), lo ejecuta con el bucle de `live` hasta terminar o cuatro horas, ejecuta el oráculo del plan sobre el resultado y devuelve un `Plan` con el peso de las tareas aprobadas que superan el oráculo y el tiempo y los tokens de todas las sesiones.
5. T005. `trial.conduct(...)` fija y registra la configuración en la cabecera del estado privado (`ensayo-estado.json`), calcula el orden con rotación de variantes por repetición y alternancia de los controles, ejecuta lo que falta según el estado privado, comprueba la cobertura con `check_coverage`, pide la clasificación, y calcula `recommend`. `live_review.main --local` lo invoca tras `local_checks`. Cada fallo cierra con código 1 y conserva el estado.
6. T006. Ejecutar el ensayo real, registrar en `validation.md` el veredicto, la cobertura y los agregados por variante sin contenido de sesión, y dejar constancia de los límites.

## Flujo de datos

Caso → copia limpia → sesión de QA → dictamen aplicado → oráculo → `Run` → estado privado → clasificación ciega → matriz → `recommend` → registro de agregados.

## Interfaces y contratos

Se conservan `--simulate` y `--local` y los códigos 0, 1 y 2. `--local` pasa de cerrar siempre con código 1 a producir un veredicto cuando hay cobertura completa.

## Archivos relevantes

[live_review.py](../../tests/live_review.py), [contrato del ensayo](../008-revision-eficiente/contracts/ensayo.md), [quickstart de SPEC-008](../008-revision-eficiente/quickstart.md).

## Dependencias

SPEC-008, SPEC-012, SPEC-013 y SPEC-014 verificadas. Sin paquetes adicionales.

## Alternativas consideradas

Ejecutar los comandos fuera de Bubblewrap incumple IV. Dejar el oráculo dentro del repositorio lo expone al agente. Medir con una sola repetición no cubre la variabilidad. Usar la nube como clasificadora, incluidos los agentes de QA de Claude, queda excluido por NFR-001 y por la autorización: la clasificación provisional usa una sesión local separada. Superada en la revisión de especificación (rondas 1 y 2): la propuesta inicial de un agente independiente de contexto nuevo, rechazada por chocar con NFR-001.

## Estrategia de implementación

Seis tareas secuenciales sobre archivos compartidos. T006 es operativa y depende de que el motor esté libre. En convergencia aplicar MINOR.

## Estrategia de pruebas

`Office` y motor simulados para el ejecutor y la clasificación, Bubblewrap real para los casos y el oráculo, estado reanudable con interrupciones simuladas y la suite completa. El ensayo real se valida con sus propios controles de cobertura.

## Seguridad

El oráculo, los recibos y las sesiones permanecen en el directorio temporal y no se publican. Los comandos de proyecto se ejecutan en Bubblewrap con Internet desactivado.

## Privacidad

Solo datos sintéticos. El registro publica agregados.

## Rendimiento

El ensayo completo son 360 revisiones y 24 planes con un solo carril. Su duración depende del motor y se mide en T006 con un piloto de una revisión por variante y un plan de cada tipo (manual y SDD) con la política vigente.

## Concurrencia

Un solo carril y una reserva de SPEC-012 durante todo el ensayo. Sin trabajadores paralelos.

## Persistencia

Estado privado del ensayo en el directorio de datos temporal, con escritura atómica tras cada revisión o plan.

## Recuperación

Una interrupción conserva el estado. El ensayo continúa donde se quedó sin repetir lo medido. Una configuración fija distinta invalida el estado.

## Compatibilidad

Los informes y comandos existentes no cambian.

## Migraciones

No hay estado que migrar.

## Rollback

Revertir con un commit posterior. El directorio temporal del ensayo se borra al cerrar la especificación.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| El motor tarda más de lo previsto | Estado reanudable y cierre sin veredicto con cobertura incompleta |
| El agente intenta arreglar en lugar de revisar | Instrucción de revisor y detención antes de que FIX modifique la entrega |
| El revisor deduce la variante | Vista ciega de SPEC-014 y clasificación sin asignación |
| La clasificación local provisional sustituye a la persona | Marca «provisional» obligatoria (FR-007, AC-009) y confirmación humana para verificar |
| La clasificadora local ve datos que revelan la variante | Directorio separado sin estado, sin asignación y sin notas medidas |
| Actividad ajena en el motor | Reserva y comprobaciones de SPEC-012 antes de cada sesión |
| La candidata equivale a la vigente | Pesos y atributos fijados en la aclaración. Una prueba exige que difiera en A, B y D, con `qa=2` en D |
| Duración desconocida del ensayo | Piloto con un plan de cada tipo, proyección y límite de 72 horas. Si lo supera, cierra sin veredicto y queda registrado como inviable con este motor |
| Pérdida del estado | Directorio de datos del ensayo conservado hasta cerrar la especificación |
