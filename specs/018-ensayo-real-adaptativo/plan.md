# Plan · SPEC-018

## Resumen técnico

Una herramienta de pruebas, `tests/adaptive_trial.py`, ejecuta tres escenarios con tres variantes de razonamiento en copias independientes, con el `Office` real y el motor local. Reutiliza el bucle de planes, las comprobaciones de la entrada local y la reserva del motor del banco de QA, con un estado reanudable propio. Al final aplica una regla de decisión fijada aquí y escribe solo agregados.

## Contexto arquitectónico

`tests/review_trial.py` ejecuta planes completos con `PlanOffice` en `plan()`, pero sustituye la decisión de razonamiento por la de una variante histórica mediante `decided()`. `tests/review_cases.py` define los planes `Texto` y `Numeros`, con pesos 3, 5 y 2 y oráculos reservados por paso. `tests/live_review.py` comprueba la entrada local (`local_environment`, `local_checks`) y `tests/live_engine.py` reserva el motor y comprueba su ocupación. En producción, `core/reasoning.py` decide el nivel y `core/office.py` acumula `stats.evaluation` y `stats.adaptive_effort`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Tres tareas con QA propia y la ejecución real como tarea aparte |
| II. Simplicidad arquitectónica | Reutiliza el banco y el `Office` real, sin cambiar el producto |
| III. Seguridad y privacidad | Solo agregados publicados. Datos, raíz y hogar temporales |
| IV. Aislamiento de proyectos | Planes sintéticos en Bubblewrap, sin red ni proyectos gestionados |
| V. Resiliencia e integridad | Estado reanudable con escritura atómica y huella |
| VI. Verificación independiente | Oráculos reservados que el agente no ve |
| VII. Compatibilidad | Sin cambios en la CLI, la API ni el estado de Custodia |
| VIII. Calidad y pruebas | Modo simulado completo dentro de la suite |
| IX. Trazabilidad | Regla y escenarios fijados antes de medir |
| X. Autonomía controlada | La ejecución real exige autorización expresa |
| XI. Git y publicación | Sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/review_trial.py` | Extrae el bucle de `plan()` a `run_plan()`, sin cambiar su comportamiento |
| `tests/review_cases.py` | Plan nuevo `Exigente` con criterios de casos límite |
| `tests/adaptive_trial.py` | Ejecutor, calendario, agregados, regla, estado y modos |
| `tests/test_adaptive_trial.py` | Pruebas del modo simulado, la regla y la reanudación |
| `docs/development/testing.md` | Uso del ensayo y sus límites |
| `docs/development/validation.md` | Resultado de la ejecución real |

## Diseño propuesto

1. **Variantes.** `bajo` y `muy-alto` usan la política `configured` con `reasoning_effort` `low` y `xhigh`. `adaptativo` usa la política `adaptive` de 2.7.0 sin sustituir `reasoning.decide`. Las tres comparten modelo, servidor, ventana, límite de salida, `parallel=1`, `internet=False` y escalado desactivado.
2. **Escenarios.**
   - `sencillo`: plan manual `Texto`, con pesos 3, 5 y 2, que ejercita Bajo, Alto y Muy alto por peso.
   - `auditoria`: plan SDD `Numeros`, con la auditoría final.
   - `exigente`: plan manual nuevo con tres tareas de peso 2 cuyos criterios incluyen casos límite que la prueba pública no cubre, para provocar fallos y rechazos que activen la subida.
3. **Calendario.** Tres repeticiones por escenario y variante, 27 planes. El orden de las variantes rota en cada repetición y es determinista. Cada plan tiene un plazo de dos horas y el ensayo un presupuesto total configurable de 72 horas por defecto.
4. **Bucle.** `run_plan(office, conf, limit, …)` contiene el bucle actual de `plan()`: reclamar, ejecutar, cerrar, plazo, bloqueo y turnos. `plan()` lo llama dentro de `decided()`, y el ensayo nuevo sin sustituir la decisión. Las pruebas existentes de `plan()` deben pasar sin cambios.
5. **Agregados por plan.** A partir de `stats.evaluation`: tiempo activo, tokens generados, peticiones y medidas. Además, el peso aprobado en plazo, el peso aprobado que supera el oráculo, los rechazos, el cierre (terminó, plazo, bloqueo o turnos), los relevos y `stats.adaptive_effort`.
6. **Resumen.** Por escenario y variante: mediana y rango del tiempo por unidad y de los tokens por unidad, solo cuando la cobertura de tokens es completa, peso correcto mediano y planes sin completar.
7. **Regla.** Adaptativo se compara con cada variante fija por separado.
   - *Ventaja*: en al menos dos de los tres escenarios, la mediana de tiempo por unidad, o de tokens por unidad si hay cobertura completa, es al menos un 10 % menor. En ninguno es más de un 10 % mayor. El peso correcto mediano no es menor en ningún escenario.
   - *Veto*: el peso correcto mediano es menor en algún escenario, o algún oráculo falla en un plan que la variante fija completó correctamente en todas sus repeticiones.
   - *Sin veredicto*: algún escenario tiene menos de dos repeticiones completas por variante, o el perfil degradó algún nivel de la escala.
   - *Sin ventaja*: en el resto de casos.
   El resultado son dos veredictos, frente a Bajo fijo y frente a Muy alto fijo, con su causa.
8. **Modos.** `--simulate` usa un motor falso y un reloj inyectado. `--local` comprueba la entrada local sin ejecutar nada. `--local --run` ejecuta el ensayo real. Las comprobaciones de `live_review.local_checks` se reutilizan, con el perfil que debe ofrecer los niveles `low`, `high` y `xhigh`.
9. **Estado.** JSON en `CUSTODIA_DATA` con la huella del código, del perfil y del calendario, escrito de forma atómica. Una ejecución parcial se descarta al reanudar.

## Flujo de datos

Comprobaciones → reserva del motor → calendario → copia temporal por plan → `run_plan` → agregados del plan → estado → resumen → regla → informe de agregados.

## Interfaces y contratos

`python3 tests/adaptive_trial.py --simulate | --local [--run] [--budget-hours N]`, con códigos 0 si termina con veredictos, 1 si se cierra sin veredicto o se interrumpe y 2 por uso incorrecto, como el banco de QA. Sin cambios en Custodia.

## Archivos relevantes

- `tests/review_trial.py`, `tests/review_cases.py`, `tests/live_review.py`, `tests/live_engine.py`: piezas que se reutilizan.
- `specs/001-razonamiento-adaptativo/spec/testing.md`: protocolo de partida.

## Dependencias

SPEC-012, SPEC-013 y SPEC-017 verificadas. Sin dependencias nuevas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Usar los agregados del panel de proyectos reales | No tienen contrafactual y mezclan tareas |
| Incluir Predeterminado del motor | No reproducible y alarga el ensayo |
| Cinco repeticiones | Duplica las horas de motor. Se cierra sin veredicto si la dispersión impide decidir |
| Copiar el bucle de `plan()` | Duplicaría la lógica de plazos y bloqueos |

## Estrategia de implementación

T001 extrae el bucle, añade el plan `Exigente` y el ejecutor con el modo simulado. T002 añade los agregados, la regla, el estado, las comprobaciones locales y la documentación. T003 es la ejecución real, bloqueada hasta la autorización.

## Estrategia de pruebas

Pruebas de regresión del banco de QA tras extraer el bucle. Modo simulado completo con resultados prefijados. Regla con matrices sintéticas de ventaja, empate, veto, cobertura parcial y repeticiones insuficientes. Reanudación tras una interrupción simulada. Comprobaciones locales con entornos no temporales y motor ocupado. Oráculos del plan `Exigente` con una solución correcta y otra defectuosa.

## Seguridad

Los planes se ejecutan en Bubblewrap sin red. El ensayo no toca `.local/` ni el servicio del responsable.

## Privacidad

El registro de validación solo recibe agregados. Las sesiones y el código generado quedan en los directorios temporales.

## Rendimiento

27 planes con un plazo de dos horas cada uno. Con una mediana estimada de una hora por plan, más de un día de motor. El presupuesto total corta el ensayo y lo cierra sin veredicto si se agota.

## Concurrencia

Un solo carril y la reserva del motor de `live_engine`. El ensayo se niega si el motor o el repositorio están ocupados.

## Persistencia

Estado JSON con escritura atómica en `CUSTODIA_DATA` temporal.

## Recuperación

Al reanudar se conservan los planes completos y se repite el plan interrumpido desde una copia limpia.

## Compatibilidad

`plan()` conserva su firma y su comportamiento. Sin cambios en Custodia.

## Migraciones

No aplica.

## Rollback

Eliminar la herramienta nueva y restaurar `plan()`.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Duración de más de un día | Presupuesto configurable, reanudación y autorización previa con la estimación |
| Planes demasiado fáciles para distinguir variantes | Escenario `exigente` y cierre sin veredicto si no hay diferencias |
| Perfil sin Muy alto | Las comprobaciones exigen `low`, `high` y `xhigh` |
| Regresión del banco de QA al extraer el bucle | Pruebas existentes sin cambios |
