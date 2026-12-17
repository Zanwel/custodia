# Plan · SPEC-004

## Resumen técnico

La política vive en una función pura, [`reasoning.decide`](../../core/reasoning.py), que ya resuelve el nivel al reservar el intento. El cambio sustituye, en su rama de QA ordinaria, la elección fija de Bajo por la variante que recomiende SPEC-010. La pasarela, el historial y la recuperación no se tocan. El panel lee el nivel y el motivo guardados, así que solo cambian sus textos de ayuda y, si la variante lo exige, un motivo nuevo. Antes de modificar `decide`, se congela la política anterior como referencia del banco de [SPEC-008](../008-revision-eficiente/spec.md), para que las futuras comparaciones sigan siendo comparables.

## Contexto arquitectónico

- `core/reasoning.py`: `decide` (nivel y motivo por intento) y `quality` (contadores tras evaluar). La rama `task["phase"] == "QA"` devuelve `audit` o `review`.
- `core/office.py`: reserva el turno con una copia de la configuración, guarda `decision` en el historial y aplica el cierre del intento. Las tareas llevan `weight`, `visual` y `qa`.
- `core/sandbox.py`: la pasarela aplica el nivel a las peticiones del intento.
- `web/app.js`: traducciones de fases y motivos (`efforts`, `reasons`), la ayuda de **Configuración → Inferencia local → Razonamiento** y la pista de la guía de uso.
- `tests/live_review.py`: las variantes `uniforme` y `candidata` envuelven `reasoning.decide` como política vigente. `tests/test_reasoning.py` y `tests/panel_reasoning.py` cubren la política y el panel.
- [`docs/architecture/reasoning.md`](../../docs/architecture/reasoning.md): tabla de niveles por fase.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Cambio significativo con especificación, plan, tareas, análisis y revisión independiente. Nada se implementa sin `READY` y sin la recomendación de SPEC-010. |
| II. Simplicidad arquitectónica | Una rama de una función pura. Sin estado nuevo, sin dependencias y sin selector adicional. |
| III. Seguridad y privacidad | El panel sigue en loopback. Los textos nuevos son estáticos y los valores dinámicos (nivel, motivo) se escapan como hoy. No se guardan ni publican sesiones ni texto de razonamiento. |
| IV. Aislamiento de proyectos | La decisión depende de la configuración y de la tarea del proyecto. No se comparte estado entre proyectos. |
| V. Resiliencia e integridad | Se conservan el turno único por pasarela, `QA_GATE`, el cierre por longitud, la rotación y la integridad de la copia. El nivel de un intento no cambia tras reservarse. |
| VI. Verificación independiente | La elección de nivel no concede aprobaciones. La comprobación del supervisor y el dictamen siguen separados. |
| VII. Compatibilidad | Sin migración. Las configuraciones y registros antiguos conservan su significado. |
| VIII. Calidad y pruebas | Casos de política, transporte y recuperación con servidor simulado, más la validación del panel en navegador. Sin inferencia real. |
| IX. Trazabilidad | La variante adoptada se registra en una aclaración con su evidencia. Cada tarea cita requisitos y criterios. |
| X. Autonomía controlada | La decisión de producto, qué variante adoptar, la toma la evidencia de SPEC-010 y no el implementador. |
| XI. Git y publicación | Commits locales. Publicar requiere autorización expresa del responsable. |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/reasoning.py` | La rama de QA ordinaria devuelve el nivel de la variante adoptada. La auditoría y el resto de ramas no cambian. |
| `tests/live_review.py` | La política vigente del banco pasa a ser una copia congelada de la anterior, para que la comparación siga midiendo el mismo cambio. |
| `tests/test_reasoning.py`, `tests/test_review_cost.py` y las pruebas de transporte que esperan Bajo en QA | Se actualizan a la política nueva. |
| `web/app.js` | Textos de ayuda y, si hay motivo nuevo, su traducción en español e inglés. |
| `tests/panel_reasoning.py` y `tests/panel_reasoning.cjs` | Se amplían con la revisión en curso, la antigua en Bajo y el perfil limitado. |
| `docs/architecture/reasoning.md`, `README.md`, `README.en.md`, `docs/development/validation.md` | Describen el comportamiento nuevo y lo verificado. |

## Diseño propuesto

1. **Fijar la variante.** Tras la recomendación de SPEC-010, T001 la registra en una aclaración con fecha, el commit de la auditoría y los agregados que la sustentan. Si no hay recomendación, la especificación se cancela y no se toca el código.
2. **Congelar la referencia.** El banco guarda la política anterior (`low` con motivo `review` en QA ordinaria) como `anterior`, y `vigente` pasa a ser `reasoning.decide`. Las variantes `uniforme` y `candidata` se redefinen sobre `anterior`, de modo que sus resultados históricos sigan reproduciéndose.
3. **Cambiar la rama de QA.** En `decide`, la rama de revisión ordinaria devuelve la variante adoptada con `high` y el motivo propio, y conserva la degradación a `low` con motivo `limited` si el perfil no declara Alto. Se evalúa después de las comprobaciones de política, rechazo y capacidades que ya existen, de modo que los casos `unknown` y `rejected` quedan intactos.
4. **Sin tocar `quality`.** El resultado `FAIL` de QA sigue sumando un rechazo con independencia del nivel de la revisión. `GATE` y `OK` siguen sin contarse.
5. **Panel.** La ayuda de Adaptativo dice cuándo la revisión ordinaria pide Alto, según la variante. Para la candidata añade una explicación del peso 5 o más, el carácter visual y las dos vueltas a corrección. **Ver sesión** muestra el nivel y el motivo guardados con las traducciones de `reasons`.

## Flujo de datos

```mermaid
flowchart LR
    C[Configuración y perfil] --> D[reasoning.decide]
    T[Tarea: fase, peso, visual, vueltas] --> D
    D --> R[Reserva del intento]
    R --> H[Historial: fase, nivel, motivo]
    R --> G[Pasarela: reasoning_effort]
    H --> P[Panel: Ver sesión]
```

## Interfaces y contratos

Sin cambios de CLI, API, configuración, eventos ni formatos. `decide` conserva su firma y el diccionario `policy`, `effort` y `reason`. Solo puede aparecer un motivo nuevo en el historial, que el panel traduce.

## Archivos relevantes

- `core/reasoning.py`: la decisión.
- `core/office.py`: reserva del intento y campos de la tarea.
- `tests/live_review.py`, `tests/test_review_cost.py`: referencia congelada del banco.
- `tests/test_reasoning.py`, `tests/panel_reasoning.py`: política y panel.
- `web/app.js`: textos.
- `docs/architecture/reasoning.md`: descripción vigente.

## Dependencias

SPEC-008 (banco con las variantes y la regla de decisión, `VERIFIED`) y SPEC-010 (ensayo real, `DRAFT`). Sin dependencias externas nuevas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Adoptar Alto uniforme sin ensayo, como proponía el texto legado | Sin evidencia real de que compense su tiempo. Es una decisión por intuición. |
| Adoptar la variante por riesgo sin ensayo | Igual: la simulación recomienda la candidata por construcción de los datos. |
| Subir a Muy alto tras dos rechazos | Confunde la dificultad de corregir con la de revisar y consume más del mismo presupuesto. |
| Una segunda opinión automática | Añade un turno y obliga a resolver dictámenes contradictorios. Rompe el turno único por entrega. |
| Un selector de política nuevo en el panel | Más superficie y estado para una decisión que corresponde a la evidencia. |

## Estrategia de implementación

T001 aplica la política, congela la referencia del banco y actualiza sus pruebas. T002 actualiza el panel, la documentación y el registro de validación, y depende de T001 porque los textos describen la variante adoptada. No hay paralelismo útil: ambas tareas comparten `tests/test_reasoning.py` y la documentación.

## Estrategia de pruebas

- **Política:** matriz de perfiles y tareas (Bajo y Alto, Bajo sin Alto, solo Alto, rechazo, convencional, documentación local) contra el resultado esperado de la variante adoptada, y contra `anterior` para comprobar que el resto de fases no cambia.
- **Transporte:** servidor simulado en loopback comprueba el campo recibido en cada intento y que `xhigh` no aparece.
- **Recuperación:** secuencias de rechazo, `QA_GATE`, 16.383, 16.384 y 16.385 tokens de razonamiento y cierres por longitud, con pausa y reinicio.
- **Panel:** `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles, en español e inglés a 320, 390 y 1280 píxeles.
- **Suite:** `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales.

## Seguridad

Superficie nueva: un texto de ayuda y, quizá, una traducción. Se mantienen la validación de origen, objeto y destino y el escapado de cualquier valor dinámico del panel. El nivel solicitado nunca depende de datos del modelo.

## Privacidad

La decisión usa la configuración y los campos de la tarea. No lee sesiones. Los agregados que justifican la variante se citan sin contenidos, rutas privadas ni texto de razonamiento.

## Rendimiento

La variante elegida sube el tiempo de las revisiones que pasan a Alto. El coste lo mide SPEC-010 (tiempo activo y tokens por peso correcto). Esta especificación no añade trabajo a la decisión, que es una comparación de campos.

## Concurrencia

La decisión se toma al reservar el turno, bajo el turno único de inferencia por pasarela. No hay estado compartido nuevo ni bloqueos adicionales.

## Persistencia

Sin archivos ni formatos nuevos. El historial ya guarda fase, nivel solicitado y motivo.

## Recuperación

El nivel queda fijado en la reserva y sobrevive a pausas, reinicios, continuaciones y sesiones nuevas. Un resultado tardío se evalúa con la fase y el nivel con que se reservó el intento.

## Compatibilidad

Se conservan las configuraciones antiguas y los registros en Bajo. Las comprobaciones de `unknown`, `rejected` y `limited` preceden a la variante nueva.

## Migraciones

Ninguna.

## Rollback

Volver la rama de QA ordinaria a `low` con motivo `review` restaura la política anterior sin migrar datos. Los intentos ya guardados conservan su nivel.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Alto en QA alarga cada revisión y consume plazo o contexto | La variante la decide SPEC-010 por tiempo activo por peso correcto. Si no compensa, se cancela. |
| Cambiar `decide` altera el banco de SPEC-008 y deja de ser comparable | T001 congela `anterior` y mantiene sus pruebas. |
| Un perfil sin Alto o con parámetro rechazado recibe un nivel inesperado | Las comprobaciones previas de capacidades preceden a la variante y se prueban con la matriz. |
| El texto del panel describe una regla distinta de la implementada | T002 contrasta cada texto con el nivel realmente solicitado en el servidor simulado. |
| SPEC-010 tarda o no concluye | Esta especificación no pasa a `IN_PROGRESS` sin ella y se cancela sin recomendación. |
| El campo `qa` de la tarea no cuenta lo que supone la variante por riesgo | T001 lo contrasta con `core/office.py` antes de adoptar la variante. |
