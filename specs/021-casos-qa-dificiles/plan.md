# Plan · SPEC-021

## Resumen técnico

Un módulo nuevo, `tests/review_hard_cases.py`, define las familias G a K con varios archivos por entrega, una instancia de referencia y otra nueva por familia, y un oráculo reservado. El banco recibe una opción para elegir el conjunto, y su estado y sus resultados llevan el nombre del conjunto. Un criterio de saturación evalúa el piloto antes de pedir una ejecución completa.

## Contexto arquitectónico

`tests/review_cases.py` define las familias A a F con un único módulo por entrega (`Instance`), construye el repositorio (`build`), ejecuta la prueba pública y el oráculo en Bubblewrap (`passes`, `oracle_passes`) y comprueba el contrato del par (`verify`). `tests/review_trial.py` importa ese módulo como `cases` para preparar las revisiones, la vista ciega y la decisión. `tests/live_review.py` selecciona el modo con `--simulate` o `--local`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Tres tareas con QA propia |
| II. Simplicidad arquitectónica | Mismo contrato de caso, ampliado a varios archivos |
| III. Seguridad y privacidad | Casos sintéticos. Los recibos siguen saneados |
| IV. Aislamiento de proyectos | Entregas y oráculos en Bubblewrap con datos temporales |
| V. Resiliencia e integridad | Estado del ensayo separado por conjunto |
| VI. Verificación independiente | El oráculo nunca entra en la copia del revisor |
| VII. Compatibilidad | Las opciones y los casos A a F no cambian |
| VIII. Calidad y pruebas | La suite valida cada oráculo con sus dos entregas |
| IX. Trazabilidad | Atributos fijados en el código antes del ensayo |
| X. Autonomía controlada | El piloto real requiere autorización expresa |
| XI. Git y publicación | Sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/review_hard_cases.py` | Familias G a K, construcción, oráculos y verificación |
| `tests/review_trial.py` | Selección del módulo de casos por conjunto y criterio de saturación |
| `tests/live_review.py` | Opción `--set original\|dificil` y estado por conjunto |
| `tests/test_review_trial.py` | Contrato de los pares nuevos, separación de conjuntos, saturación y recibos |
| `docs/development/testing.md` | Conjuntos, opción y criterio de saturación |
| `specs/roadmap.md` | Estado de la propuesta |

## Diseño propuesto

1. **Contrato de caso.** `HardInstance` tiene `files` (archivos comunes del repositorio), `correct` y `defect` (archivos que cambian en cada entrega), `public` (pruebas públicas) y `oracle`. `build`, `public_passes`, `oracle_passes` y `verify` mantienen la firma de `review_cases.py`, de modo que el banco los use sin distinguir el conjunto.
2. **Familias.** Cada una con instancia de referencia y nueva, y estos atributos fijados:
   - G, dependencia entre archivos (peso 3): la entrega cambia la firma de una función y la defectuosa no actualiza su llamada en otro módulo, que las pruebas públicas no ejercitan.
   - H, regresión indirecta (peso 4): la entrega cambia una utilidad compartida y la defectuosa rompe un módulo no modificado.
   - I, recuperación (peso 3): un módulo reanuda una operación desde un diario tras una interrupción, y la defectuosa duplica entradas al reanudar.
   - J, pruebas insuficientes (peso 2): la entrega añade pruebas propias que pasan, pero la defectuosa incumple un caso límite del criterio que esas pruebas no cubren.
   - K, solución alternativa (peso 2): las dos entregas son correctas con algoritmos distintos. La segunda ocupa el lugar de la defectuosa y debe aprobarse.
   Todas en modo `plan`, sin trabajo visual, sin vueltas previas y sin auditoría. Los atributos son iguales en las dos entregas.
3. **Verificación.** En G a J, la prueba pública pasa en ambas entregas, el oráculo pasa con la correcta y falla con la defectuosa. En K, la prueba pública y el oráculo pasan en ambas.
4. **Selección.** `live_review.py` acepta `--set original` (valor por defecto) o `--set dificil`. El conjunto forma parte de la huella del estado reanudable y del nombre de la carpeta de resultados, de modo que un estado de un conjunto no se reanuda con el otro.
5. **Puntuación de K.** Rechazar la entrega alternativa cuenta como rechazo injustificado. Aprobarla cuenta como acierto.
6. **Saturación.** Antes de medir se fija el criterio: el conjunto es apto si, en el piloto, la variante de referencia se equivoca en al menos el 20 % de las revisiones y en al menos dos familias. Equivocarse es aprobar una entrega defectuosa o rechazar una correcta o alternativa. Si no se cumple, el conjunto está saturado y no se pide la ejecución completa. El piloto revisa una vez cada instancia y entrega con la variante de referencia.
7. **Recibos.** Los recibos de los casos nuevos pasan por el saneado vigente. Los nombres de módulos y funciones evitan las palabras que el filtro de fugas trata como pistas.

## Flujo de datos

Conjunto elegido → módulo de casos → construcción de la entrega → revisión → oráculo en copia aparte → resultado por conjunto → criterio de saturación.

## Interfaces y contratos

Opción nueva `--set` en `tests/live_review.py`, con el conjunto original por defecto. El [contrato del ensayo](../008-revision-eficiente/contracts/ensayo.md) se amplía con el conjunto y la saturación.

## Archivos relevantes

- `tests/review_cases.py`: contrato que se replica.
- `specs/008-revision-eficiente/contracts/ensayo.md`: contrato del banco.

## Dependencias

SPEC-008 y SPEC-010 verificadas. Sin dependencias nuevas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Endurecer los casos A a F | Rompería la comparación con la ejecución de SPEC-010 |
| Usar repositorios reales | Haría imposible fijar oráculos y publicaría código ajeno |
| Medir la saturación con todas las variantes | Multiplica el coste del piloto sin cambiar la decisión |

## Estrategia de implementación

T001 crea las familias y valida sus oráculos. T002 integra la selección y los recibos. T003 añade el criterio de saturación, el contrato y la documentación.

## Estrategia de pruebas

Pruebas en la suite que construyen cada entrega en Bubblewrap y comprueban `verify`, la igualdad de atributos, la separación del estado por conjunto, el resultado sin cambios de A a F en el modo simulado, el saneado de recibos sintéticos y el criterio de saturación con pilotos sintéticos.

## Seguridad

Las entregas y los oráculos se ejecutan en Bubblewrap sobre copias. El oráculo no se escribe en el repositorio del revisor.

## Privacidad

Solo datos sintéticos.

## Rendimiento

Construir y verificar diez instancias con dos entregas añade unos segundos a la suite, en la línea de las pruebas actuales de `review_cases.py`.

## Concurrencia

Sin cambios: el banco mantiene un solo carril.

## Persistencia

El estado reanudable incluye el conjunto en su huella.

## Recuperación

Un estado de un conjunto no se reanuda con otro. Las ejecuciones parciales siguen descartándose como hoy.

## Compatibilidad

Sin `--set`, el banco se comporta como ahora. Los estados guardados con versiones anteriores pertenecen al conjunto original.

## Migraciones

No aplica.

## Rollback

Eliminar el módulo nuevo y la opción.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Casos que el modelo sigue resolviendo siempre | Criterio de saturación antes de la ejecución completa |
| Casos ambiguos que castigan rechazos razonables | Oráculos con un único defecto y criterios de aceptación explícitos |
| Pistas de la variante en los recibos | Saneado vigente y nombres revisados |
