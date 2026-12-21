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
| `tests/review_cases.py` | Plan nuevo `Exigente` con sus oráculos y soluciones de referencia de los tres planes |
| `tests/adaptive_trial.py` | Ejecutor, calendario, agregados, regla, estado y modos |
| `tests/test_adaptive_trial.py` | Pruebas del modo simulado, la regla y la reanudación |
| `docs/development/testing.md` | Uso del ensayo y sus límites |
| `docs/development/validation.md` | Resultado de la ejecución real |

## Diseño propuesto

1. **Variantes.** La configuración base es la de la entrada local: `motor.json` temporal con política `adaptive`, que exige `live_review.local_checks`, y un perfil que debe ofrecer `low`, `high` y `xhigh`. De ella se derivan las tres variantes cambiando solo dos campos: `bajo` (`reasoning_policy="configured"`, `reasoning_effort="low"`), `muy-alto` (`configured`, `xhigh`) y `adaptativo` (`adaptive`, la política de 2.7.0 sin sustituir `reasoning.decide`). Las tres comparten modelo, servidor, ventana, límite de salida, `parallel=1`, `internet=False` y escalado desactivado.
2. **Escenarios.**
   - `sencillo`: plan manual `Texto`, con pesos 3, 5 y 2, que ejercita Bajo, Alto y Muy alto por peso.
   - `auditoria`: plan SDD `Numeros`, con la auditoría final.
   - `exigente`: plan manual nuevo de tres tareas de peso 2 sobre un módulo `fechas.py`: `dias_entre(a, b)` con años bisiestos y orden invertido, `normalizar(texto)` con formatos `AAAA-MM-DD` y `DD/MM/AAAA` y `ValueError` en fechas imposibles, y `semana_iso(fecha)` en los límites de año. Los criterios enumeran esos casos; las pruebas públicas que pide la tarea no los imponen, de modo que una primera entrega ingenua pasa las pruebas y falla en QA o en el oráculo.
3. **Comprobación de los oráculos.** Cada plan tiene una solución de referencia en `tests/review_cases.py`. La suite comprueba que el oráculo de cada paso pasa con ella y, en `exigente`, que falla con una solución ingenua que supera las pruebas públicas. Antes de reservar el motor, `--local` vuelve a ejecutar los oráculos sobre la referencia en Bubblewrap y se niega si alguno falla.
4. **Calendario.** Tres repeticiones por escenario y variante, 27 planes. El orden de las variantes rota en cada repetición y es determinista. La repetición `r` de cada variante forma un trío emparejado. Cada plan tiene un plazo de dos horas y el ensayo un presupuesto total configurable de 72 horas por defecto.
5. **Bucle.** `run_plan(office, conf, limit, …)` contiene el bucle actual de `plan()`: reclamar, ejecutar, cerrar, plazo, bloqueo y turnos. `plan()` conserva su comprobación de política y lo llama dentro de `decided()`. El ensayo nuevo lo llama con la configuración de la variante, sin sustituir la decisión. Las pruebas existentes de `plan()` deben pasar sin cambios. Un observador envuelve `reasoning.decide` sin alterar su resultado. Cuenta las decisiones con motivo `fallback`, `limited` o `unknown` (degradadas) y, en Adaptativo, las subidas: decisiones de una fase de trabajo con motivo `failure`, `failures`, `rejection` o `rejections`, que son las que elevan el nivel por encima del que corresponde al peso de la tarea.
6. **Unidad y agregados por plan.** La unidad aprobada es el peso aprobado en plazo que además supera el oráculo (peso correcto). Por plan: tiempo activo, tokens generados, peticiones y medidas de `stats.evaluation`; peso aprobado, peso correcto, rechazos, cierre (terminó, plazo, bloqueo o turnos), relevos, decisiones degradadas y coste por nivel (en Adaptativo, `stats.adaptive_effort`; en las fijas, el total en su nivel). Tiempo por unidad = tiempo activo / peso correcto. Tokens por unidad = tokens generados / peso correcto, solo con cobertura completa de tokens. Una *ejecución terminada* es un plan que llegó a su cierre (terminó, plazo, bloqueo o turnos) y quedó guardado en el estado; una ejecución interrumpida por el operador o por el motor no lo es y se repite al reanudar. Una ejecución terminada con peso correcto 0 es un *plan sin completar*: no tiene coste por unidad y su consumo se informa aparte, pero cuenta en el peso correcto mediano.
7. **Resumen.** Por escenario y variante: mediana y rango del tiempo y de los tokens por unidad, peso correcto mediano, planes sin completar, fallos de oráculo y, en Adaptativo, subidas de nivel. Un escenario sin subidas en Adaptativo se informa como límite: «el escenario no provocó subidas de nivel».
8. **Regla.** Adaptativo se compara con cada variante fija por separado, escenario a escenario:
   - *Métrica*: el tiempo activo por unidad. Es la única que decide, porque está medida en todos los planes. Los tokens por unidad se resumen e informan junto al resultado, sin votar.
   - *Voto de un trío*: Adaptativo gana el trío si su tiempo por unidad es menor que el de la variante fija, o si la fija tiene peso correcto 0 y Adaptativo no. Pierde en el caso simétrico. Si ambas tienen peso correcto 0 o el mismo tiempo, el trío es neutro.
   - *Escenario favorable*: la mediana del tiempo por unidad de Adaptativo, sobre sus ejecuciones terminadas con peso correcto, es al menos un 10 % menor que la de la fija y Adaptativo gana al menos dos de los tres tríos.
   - *Escenario desfavorable*: esa mediana es más de un 10 % mayor y Adaptativo pierde al menos dos tríos.
   - *Regresión*: el peso correcto mediano de Adaptativo es menor, o un oráculo falla en un trío en el que la variante fija lo superó.
   Resultado: *sin veredicto* si las mediciones son insuficientes (algún escenario tiene menos de dos ejecuciones terminadas por variante) o no válidas (hay decisiones degradadas); si no, *veto* si hay alguna regresión; si no, *ventaja* con al menos dos escenarios favorables y ninguno desfavorable; si no, *sin ventaja*. Son dos resultados, frente a Bajo fijo y frente a Muy alto fijo, con su causa.
9. **Modos.** `--simulate` usa un motor falso y un reloj inyectado. `--local` comprueba la entrada y los oráculos sin ejecutar nada. `--local --run` ejecuta el ensayo real. Ninguno modifica `tests/live_review.py`: se llaman sus funciones `local_environment` y `local_checks` tal como están, y después se exige `xhigh` en los niveles que resuelve Custodia.
10. **Estado.** JSON en `CUSTODIA_DATA` con la huella de `adaptive_trial.py`, `review_cases.py`, `review_trial.py`, `live_review.py`, `live_engine.py`, la configuración base y el calendario, escrito de forma atómica. Una ejecución parcial se descarta al reanudar.
11. **Informe.** `report(results)` genera el texto de agregados para el registro de validación a partir del resumen y los resultados de la regla. Solo incluye números, nombres de escenario y variante, causas y límites. No recibe rutas, recibos, sesiones ni código, y una prueba lo comprueba con datos simulados que los contienen.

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
| Cinco repeticiones | Duplica las horas de motor. Con tres, una diferencia que no se repite en la mayoría de los tríos da sin ventaja |
| Copiar el bucle de `plan()` | Duplicaría la lógica de plazos y bloqueos |

## Estrategia de implementación

T001 extrae el bucle, añade el plan `Exigente` y el ejecutor con el modo simulado. T002 añade los agregados, la regla, el estado, las comprobaciones locales y la documentación. T003 es la ejecución real, bloqueada hasta la autorización.

## Estrategia de pruebas

Pruebas de regresión del banco de QA tras extraer el bucle. Oráculos de los tres planes con su referencia y, en `exigente`, con la solución ingenua. Modo simulado completo con resultados prefijados. Regla con matrices sintéticas de ventaja consistente, empate, ventaja sin mayoría emparejada, tríos con peso correcto 0, tiempo menor con tokens mayores, regresión, Adaptativo con peso correcto 0 en dos de tres ejecuciones terminadas (veto, no sin veredicto), repeticiones insuficientes y decisiones degradadas. Resumen de un escenario sin subidas y conteo de una primera subida por un rechazo. Informe sin rutas, recibos, sesiones ni código. Reanudación tras una interrupción simulada. Comprobaciones locales con entornos no temporales y motor ocupado. Oráculos del plan `Exigente` con una solución correcta y otra defectuosa.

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

Al reanudar se conservan las ejecuciones terminadas y se repite la interrumpida desde una copia limpia.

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
| Planes demasiado fáciles para distinguir variantes | Escenario `exigente`. Sin diferencias consistentes el resultado es sin ventaja |
| Perfil sin Muy alto | Las comprobaciones exigen `low`, `high` y `xhigh` |
| Regresión del banco de QA al extraer el bucle | Pruebas existentes sin cambios |
| Conflicto con SPEC-016 o SPEC-021 en `tests/review_trial.py` | Cambia la huella del ensayo de SPEC-016, que no tiene estado guardado. Se integra antes o después de una ejecución de su T005, nunca durante. SPEC-021 extrae la sesión de `review` y esta el bucle de `plan`: la segunda en integrarse se rebasa sobre la primera y repite las pruebas del banco |
| `Exigente` no provoca subidas | Se informa como límite del escenario |
