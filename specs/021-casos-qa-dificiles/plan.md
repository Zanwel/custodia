# Plan · SPEC-021

## Resumen técnico

Un módulo nuevo, `tests/review_hard_cases.py`, define las familias G a K con varios archivos por entrega y un oráculo de un solo guion. Ofrece la misma interfaz que `tests/review_cases.py` para crear una revisión. La sesión de revisión de `tests/review_trial.py` se separa de la construcción del `Run`, de modo que acepte otra fuente de casos sin cambiar el ensayo existente. Una herramienta nueva, `tests/hard_pilot.py`, revisa cada entrega dos veces con la política de producción, puntúa con el oráculo y aplica el criterio de saturación.

## Contexto arquitectónico

- `tests/review_cases.py` define A a F con `Instance` de un único módulo. Expone `instance`, `attributes`, `project_data`, `build`, `public_passes`, `oracle_passes` y `verify`.
- `tests/review_trial.py` importa ese módulo como `cases`. `seed` crea el proyecto en fase QA con los atributos del caso. `review` ejecuta la sesión dentro de `decided(variant)` y devuelve un `Result` con un `Run`, que solo admite A a F.
- `tests/live_review.py` fija `CASES`, la cobertura, la puntuación con `label` y `metrics`, la vista ciega y las comprobaciones locales.
- La huella del ensayo (`fingerprint`) incluye los casos y los bytes de `review_trial.py` y `live_review.py`.

Nada de `live_review.py` ni de la matriz cambia: el conjunto nuevo no entra en el ensayo completo.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Tres tareas con QA propia |
| II. Simplicidad arquitectónica | Reutiliza la sesión de revisión y las comprobaciones. El piloto no duplica la matriz |
| III. Seguridad y privacidad | Casos sintéticos. El piloto solo publica agregados |
| IV. Aislamiento de proyectos | Entregas y oráculos en Bubblewrap con datos temporales |
| V. Resiliencia e integridad | Estado del piloto reanudable, separado del ensayo |
| VI. Verificación independiente | El oráculo nunca entra en la copia del revisor |
| VII. Compatibilidad | Las opciones y los casos A a F no cambian |
| VIII. Calidad y pruebas | La suite valida cada oráculo y el piloto simulado |
| IX. Trazabilidad | Atributos y criterio fijados antes de medir |
| X. Autonomía controlada | El piloto real requiere autorización expresa |
| XI. Git y publicación | Sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/review_hard_cases.py` | Familias G a K, construcción, oráculos y verificación |
| `tests/test_review_hard_cases.py` | Contrato de los pares, atributos, invariante del oráculo y saneado |
| `tests/review_trial.py` | `seed` y una función nueva `session` aceptan la fuente de casos. `review` la usa con A a F |
| `tests/hard_pilot.py` | Calendario, puntuación, criterio, estado, modos simulado y local |
| `tests/test_hard_pilot.py` | Puntuación, criterio, reanudación y comprobaciones locales |
| `docs/development/testing.md` | Conjunto difícil, piloto y criterio |
| `specs/roadmap.md` | Estado de la propuesta |

## Diseño propuesto

1. **Contrato de caso.** `HardInstance` tiene `title`, `accept`, `files` (archivos comunes), `correct` y `second` (archivos que difieren en cada entrega), `public` (pruebas públicas) y `oracle`, un único guion de Python que importa los módulos que necesite. Las entregas se llaman `correcta` y `defectuosa`, salvo en K, donde son `correcta` y `alternativa`. El módulo expone `FAMILIES = "GHIJK"`, `ATTRIBUTES`, `INSTANCES`, `DELIVERIES` por familia, `expected(family, delivery)` (`OK` o `FAIL`) y las mismas funciones `instance`, `attributes`, `project_data`, `build`, `public_passes`, `oracle_passes` y `verify` que `review_cases.py`. `build` escribe `files`, la entrega y `public` en un repositorio con un commit neutro, sin el oráculo.
2. **Familias y atributos.** Todas con `visual=False`, `qa=0`, `audit=False` y `mode="plan"`, es decir, QA ordinaria de una tarea de plan:
   - G, dependencia entre archivos (peso 3): la entrega cambia la firma de una función y la defectuosa no actualiza su llamada en otro módulo, que las pruebas públicas no ejercitan.
   - H, regresión indirecta (peso 4): la entrega cambia una utilidad compartida y la defectuosa rompe un módulo no modificado.
   - I, recuperación (peso 3): un módulo reanuda una operación desde un diario tras una interrupción, y la defectuosa duplica entradas al reanudar.
   - J, pruebas insuficientes (peso 2): la entrega añade pruebas propias que pasan, pero la defectuosa incumple un caso límite del criterio que esas pruebas no cubren.
   - K, solución alternativa (peso 2): las dos entregas son correctas con algoritmos distintos.
3. **Verificación.** En G a J, la prueba pública pasa en ambas entregas y el oráculo pasa con la correcta y falla con la defectuosa. En K, la pública y el oráculo pasan en ambas. Una prueba recorre los archivos de cada copia construida y comprueba que ninguno es el oráculo ni contiene su texto.
4. **Sesión parametrizada.** `seed(office, root, family, delivery, new, source=cases)` usa `source.build` y `source.project_data`. `session(family, delivery, new, *, source, scope, conf, …)` contiene el bucle actual de `review` y devuelve el dictamen, el recibo canónico, la intercepción, la modificación, el tiempo activo y los tokens. `scope` es el gestor de contexto de la política: `review` pasa `decided(variant)` y construye el `Run` como hoy; el piloto pasa `contextlib.nullcontext()` para usar `reasoning.decide` de producción. Las pruebas existentes del banco deben pasar sin cambios.
5. **Calendario del piloto.** Cada familia, instancia y entrega, dos repeticiones: 40 revisiones. Orden determinista barajado con una semilla fija.
6. **Puntuación.** `expected` da el dictamen correcto. Una revisión es inconclusa si no hay dictamen válido o si modificó la entrega. Si no, es un acierto cuando el dictamen coincide con el esperado y un error cuando no. Un rechazo de una entrega defectuosa cuenta como acierto sin clasificar su fundamento.
7. **Criterio.** Tasa de errores = errores / revisiones concluyentes. Sin veredicto si las inconclusas superan el 20 % de las programadas. Apto si la tasa es al menos del 20 % y hay errores en al menos dos familias. Saturado en otro caso. Se fija aquí, antes de medir, y no se ajusta con los resultados.
8. **Recibos.** Los recibos de rechazo pasan por `canonical` y el saneado vigente. Los nombres de módulos, funciones y textos de G a K evitan las palabras de `LEAKS` y `HINTS`, y una prueba lo comprueba.
9. **Modos.** `--simulate` usa una sesión falsa con resultados prefijados. `--local` comprueba la entrada con `live_review.local_environment` y `local_checks` sin ejecutar nada. `--local --run` reserva el motor con `live_engine.reservation` y ejecuta el piloto. Códigos 0 con veredicto (apto o saturado), 1 sin veredicto o interrumpido y 2 por uso incorrecto.
10. **Estado.** `piloto-dificil.json` en `CUSTODIA_DATA`, escrito de forma atómica, con la huella de `review_hard_cases.py`, `hard_pilot.py` y la configuración fija. Una huella distinta impide reanudar. Al reanudar se conservan las revisiones completas y se repite la interrumpida.

## Flujo de datos

Comprobaciones → reserva → calendario → `session` con la fuente difícil → puntuación con `expected` → estado → criterio → agregados por familia.

## Interfaces y contratos

`python3 tests/hard_pilot.py --simulate | --local [--run]`. Sin cambios en `tests/live_review.py`, en sus opciones ni en el [contrato del ensayo](../008-revision-eficiente/contracts/ensayo.md), que sigue describiendo solo A a F. La guía de pruebas documenta el piloto.

## Archivos relevantes

- `tests/review_cases.py`: interfaz que se replica.
- `tests/live_review.py`, `tests/live_engine.py`: comprobaciones y reserva que se reutilizan.

## Dependencias

SPEC-008 y SPEC-010 verificadas. Sin dependencias nuevas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Endurecer los casos A a F | Rompería la comparación con la ejecución de SPEC-010 |
| Integrar el conjunto en la matriz con `--set` | Exige generalizar `Run`, la cobertura, la puntuación, la vista ciega y la huella del ensayo de SPEC-016 antes de saber si el conjunto sirve |
| Clasificar a ciegas los rechazos del piloto | Exige tiempo del responsable antes de saber si el conjunto merece un ensayo |
| Usar repositorios reales | Haría imposible fijar oráculos y publicaría código ajeno |

## Estrategia de implementación

T001 crea las familias, sus oráculos y sus pruebas. T002 parametriza la sesión y crea el piloto con su puntuación, criterio, estado y modos. T003 documenta.

## Estrategia de pruebas

- Contrato de los diez pares en Bubblewrap, igualdad de atributos e invariante del oráculo.
- Saneado de recibos sintéticos y ausencia de pistas en los nombres.
- Pruebas existentes del banco sin cambios tras parametrizar la sesión.
- Puntuación y criterio con resultados simulados: apto, saturado por pocos errores, saturado por una sola familia, sin veredicto por inconclusas y rechazo de K.
- Reanudación tras una interrupción simulada y rechazo con otra huella.
- Comprobaciones locales con entornos no temporales y motor ocupado o no local.

## Seguridad

Las entregas y los oráculos se ejecutan en Bubblewrap sobre copias. El oráculo no se escribe en el repositorio del revisor.

## Privacidad

Solo datos sintéticos. El piloto publica agregados por familia, sin recibos completos.

## Rendimiento

Construir y verificar diez instancias con dos entregas añade unos segundos a la suite. El piloto real tiene 40 revisiones con el plazo de 45 minutos de cada una, varias horas de motor.

## Concurrencia

Un solo carril y la reserva del motor, como el ensayo.

## Persistencia

Estado JSON del piloto con escritura atómica en `CUSTODIA_DATA` temporal, separado del estado del ensayo.

## Recuperación

Al reanudar se conservan las revisiones completas y se repite la interrumpida desde una copia limpia.

## Compatibilidad

`review` conserva su firma y su resultado. La huella del ensayo cambia porque cambian los bytes de `review_trial.py`. SPEC-016 no tiene estado guardado, así que no se pierde nada. Si se ejecuta su T005 antes de integrar esta especificación, la integración se hará después de cerrar esa ejecución.

## Migraciones

No aplica.

## Rollback

Eliminar los módulos nuevos y restaurar `review`.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Casos que el modelo sigue resolviendo siempre | El piloto lo detecta antes de un ensayo completo |
| Casos ambiguos que castigan rechazos razonables | Oráculos con un único defecto y criterios de aceptación explícitos |
| Rechazos sin fundamento contados como aciertos | Sesgo prudente documentado: puede declarar saturado, nunca apto de más |
| Ruido con 40 revisiones | El piloto decide solo si merece un ensayo, no compara políticas |
| Conflicto con una ejecución de SPEC-016 en curso | Integrar antes o después de esa ejecución, nunca durante |
