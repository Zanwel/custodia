# Plan · SPEC-004

## Resumen técnico

La política vive en una función pura, [`reasoning.decide`](../../core/reasoning.py), que ya resuelve el nivel al reservar cada intento. El cambio sustituye, en su rama de QA ordinaria con Bajo y Alto, la elección fija de Bajo por la variante que recomiende SPEC-010 (uniforme o candidata, definidas en la tabla de [Variantes](spec.md#variantes) de la especificación). La pasarela, el historial y la recuperación no se tocan. El panel lee el nivel y el motivo guardados, así que solo cambian sus textos de ayuda y la traducción del motivo nuevo (`uniform` o `risk`). Antes de modificar `decide`, el banco de [SPEC-008](../008-revision-eficiente/spec.md) congela la política anterior como su referencia, para que `vigente` siga significando Bajo ordinario y las comparaciones sigan siendo reproducibles.

## Contexto arquitectónico

- `core/reasoning.py`: `decide` (nivel y motivo por intento) y `quality` (contadores tras evaluar). La rama `task["phase"] == "QA"` devuelve `audit` o `review`.
- `core/office.py`: cada reserva de turno, también las continuaciones y las sesiones nuevas, llama a `decide` con la configuración y la tarea de ese momento, guarda `decision` en el historial y conserva la decisión y una copia de la configuración durante el intento. Las tareas llevan `weight` (1 a 8), `visual` y `qa`, que sube con un `FAIL` o un `QA_GATE`. Solo el carril local llama a `decide`.
- `core/sandbox.py`: la pasarela aplica el nivel a las peticiones del intento.
- `web/app.js`: traducciones de fases, niveles y motivos (`efforts`, `effortReasons`), la ayuda de **Configuración → Inferencia local → Razonamiento** y la pista de la guía de uso.
- `tests/live_review.py`: `policy(nombre, original)` construye `vigente`, `uniforme` y `candidata` sobre la `decide` que recibe, y solo transforman una decisión con motivo `review`. Hoy `vigente` es la propia producción. `tests/test_review_cost.py` fija hoy que la decisión de producción no cambia. `tests/test_reasoning.py` y `tests/panel_reasoning.py` cubren la política y el panel.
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
| `core/reasoning.py` | La rama de QA ordinaria con Bajo y Alto devuelve el nivel y el motivo de la variante adoptada. La auditoría y el resto de ramas no cambian. |
| `tests/live_review.py` | Añade `previous`, copia literal de la política anterior, y `policy(nombre, original=None)` construye las tres políticas sobre ella, sin depender de la producción ni cambiar la firma. |
| `tests/test_review_cost.py` | `test_production_decision_is_untouched`, que fijaba la decisión de producción en Bajo, pasa a comprobar que coincide con la variante adoptada. El resto conserva sus resultados. |
| `tests/test_reasoning.py`, `tests/test_transport.py` (`test_delivery_and_review_levels_on_wire`) y las demás pruebas que esperan Bajo en QA | Se actualizan a la política nueva. |
| `web/app.js` | Textos de ayuda y traducción, en español e inglés, del motivo de la variante adoptada. |
| `tests/panel_reasoning.py` y `tests/panel_reasoning.cjs` | Se amplían con la revisión en curso, la antigua en Bajo y el perfil limitado. |
| `docs/architecture/reasoning.md`, `README.md`, `README.en.md`, `docs/development/validation.md` | Describen el comportamiento nuevo y lo verificado. |

## Diseño propuesto

1. **Fijar la variante.** Tras la recomendación de SPEC-010, T001 la registra en una aclaración con fecha, con la revisión final de SPEC-010 y los agregados que la sustentan. Si SPEC-010 cierra sin recomendación, no se toca el código y el coordinador propone al responsable cancelar la especificación.
2. **Congelar la referencia.** En `tests/live_review.py`, una función `previous(conf, task, rejected=False)` es una copia literal de `reasoning.decide` de la base `8925a12`, sin llamar al código de producción. `policy(nombre, original=None)` construye `vigente = previous`, `uniforme = uniform(previous)` y `candidata = candidate(previous)` e ignora `original`, que se conserva solo para no romper a los llamadores actuales ni al ejecutor que añada SPEC-010. Las tres políticas del banco no dependen de la producción y su informe es idéntico antes y después del cambio. La misma copia sirve de oráculo independiente en las pruebas de no regresión.
3. **Cambiar la rama de QA.** En `decide`, la revisión ordinaria devuelve, si el perfil declara Alto, la fila de la variante adoptada. Sin Alto conserva `low` con motivo `review`. Se evalúa después de las comprobaciones de política, rechazo, documentación local y ausencia de Bajo, así que `rejected`, `docs` y `unknown` quedan intactos. La auditoría conserva `audit` y `limited`.
4. **Sin tocar `quality`.** El resultado `FAIL` de QA sigue sumando un rechazo con independencia del nivel de la revisión. `GATE` y `OK` siguen sin contarse.
5. **Panel.** La ayuda de Adaptativo dice cuándo la revisión ordinaria pide Alto, según la variante. Para la candidata añade el peso 5 o más, el carácter visual y las dos vueltas a corrección. **Ver sesión** muestra el nivel y el motivo guardados con las traducciones de `effortReasons`, a las que se añade la del motivo de la variante. La pista de la guía de uso (`web/app.js`, líneas con «request High after repeated failures or for final audits») se actualiza con el mismo criterio. Los textos exactos están en [Textos del panel](#textos-del-panel).
6. **Reservas y continuaciones.** No hay estado nuevo. Un intento conserva la decisión con que se reservó. La orientación tras un cierre por longitud, la continuación y la sesión nueva son reservas nuevas y vuelven a decidir con la política y la tarea vigentes. La decisión es determinista para los mismos datos.

## Textos del panel

Solo se añaden los de la variante adoptada. La guía de uso sustituye su frase sobre cuándo se pide Alto.

| Elemento | Español | Inglés |
| --- | --- | --- |
| Ayuda de Adaptativo, variante uniforme | Desarrollo y corrección empiezan en Bajo. Tras dos fallos de entrega o dos rechazos de QA, piden Alto durante un intento. Toda revisión de QA pide Alto, también la auditoría final. | Development and fixes start on Low. Two delivery failures or two QA rejections trigger High for one attempt. Every QA review requests High, including final audits. |
| Ayuda de Adaptativo, variante candidata | Desarrollo y corrección empiezan en Bajo. Tras dos fallos de entrega o dos rechazos de QA, piden Alto durante un intento. La revisión de QA pide Alto en tareas de peso 5 o más, visuales o tras dos vueltas a corrección, y siempre en la auditoría final. | Development and fixes start on Low. Two delivery failures or two QA rejections trigger High for one attempt. QA requests High for tasks of weight 5 or more, visual tasks, or after two fix rounds, and always for final audits. |
| Pista de la guía de uso, variante uniforme | Elige Adaptativo en Configuración → Inferencia local → Razonamiento para empezar en Bajo y pedir Alto tras fallos repetidos y en toda revisión de QA. El cambio se aplica al siguiente intento. En Ver sesión encontrarás el nivel solicitado y el motivo. | Choose Adaptive in Settings → Local inference → Reasoning to start on Low and request High after repeated failures and on every QA review. The next attempt uses the new setting. View session shows the requested level and why. |
| Pista de la guía de uso, variante candidata | Elige Adaptativo en Configuración → Inferencia local → Razonamiento para empezar en Bajo y pedir Alto tras fallos repetidos, en las revisiones de tareas de riesgo y en la auditoría final. El cambio se aplica al siguiente intento. En Ver sesión encontrarás el nivel solicitado y el motivo. | Choose Adaptive in Settings → Local inference → Reasoning to start on Low and request High after repeated failures, on risky task reviews and for final audits. The next attempt uses the new setting. View session shows the requested level and why. |
| Clave `effortReasons.uniform` | Alto en toda revisión | High on every review |
| Clave `effortReasons.risk` | Revisión de riesgo | Risk review |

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

T001 registra la variante recomendada por SPEC-010. T002 congela la referencia del banco. T003 aplica la política y actualiza sus pruebas. T004 actualiza el panel, la documentación y el registro de validación, y depende de T003 porque los textos describen la variante adoptada. No hay paralelismo útil: comparten `tests/test_reasoning.py`, `tests/live_review.py` o la documentación.

## Estrategia de pruebas

- **Política (AC-001, AC-003, AC-004, AC-005, AC-007):** matriz de perfiles y tareas (Bajo y Alto, Bajo sin Alto, solo Alto, `xhigh` anunciado, rechazo, convencional, documentación local) contra la fila de la variante adoptada, contra una tabla literal de valores y contra `previous` en las fases que no cambian.
- **Carriles (AC-006):** una reserva de documentación y otra de escalado en nube no llaman a `decide` y guardan decisión nula, y una tarea en fase QA solo se reserva en el carril local.
- **Transporte (AC-001, AC-011, AC-012):** servidor simulado en loopback comprueba el campo recibido en cada intento y que `xhigh` no aparece. Una política cambiada durante el intento no altera su nivel, una pausa lo termina, un reinicio lo descarta, y la reserva siguiente usa la nueva. Dos proyectos no se afectan.
- **Recuperación (AC-008, AC-009, AC-010):** la secuencia de rechazos con sus contadores y la pausa y reinicio durante el segundo FIX (AC-008), un `QA_GATE` con repetición superada (AC-009), y 16.383, 16.384 y 16.385 tokens de razonamiento en una revisión Alta (AC-010).
- **Banco (AC-013):** `python3 tests/live_review.py --simulate` con la misma salida byte a byte antes y después (`cmp`), y `tests/test_review_cost.py` sin cambios salvo la prueba de la decisión de producción.
- **Panel (AC-014, AC-015):** `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles, en español e inglés a 320, 390 y 1280 píxeles.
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

El nivel queda fijado en la reserva y el intento lo conserva mientras dura, también si se pausa o se guarda otra política. Un reinicio descarta el intento: la tarea vuelve a pendiente y su resultado tardío no se evalúa. Continuaciones y sesiones nuevas son reservas nuevas con la política vigente.

## Compatibilidad

Se conservan las configuraciones antiguas y los registros en Bajo. Las comprobaciones de convencional, `rejected`, `docs` y `unknown` preceden a la variante nueva. `uniform` y `risk` son motivos nuevos en el historial. Un panel anterior omitiría el motivo desconocido sin otro efecto.

## Migraciones

Ninguna.

## Rollback

Volver la rama de QA ordinaria a `low` con motivo `review` restaura la política anterior sin migrar datos. El banco, que ya congela esa referencia, no cambia. Los intentos ya guardados conservan su nivel.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Alto en QA alarga cada revisión y consume plazo o contexto | La variante la decide SPEC-010 por tiempo activo por peso correcto. Si no compensa, se cancela. |
| Cambiar `decide` altera el banco de SPEC-008 y deja de ser comparable | T002 congela `previous` con el contrato de AC-013 y mantiene los resultados de sus pruebas. |
| Un perfil sin Alto o con parámetro rechazado recibe un nivel inesperado | Las comprobaciones previas de capacidades preceden a la variante y se prueban con la matriz. |
| El texto del panel describe una regla distinta de la implementada | T004 contrasta cada texto con el nivel realmente solicitado en el servidor simulado. |
| SPEC-010 tarda o no concluye | Esta especificación no pasa a `IN_PROGRESS` sin ella y se cancela sin recomendación. |
| `qa` sube por `FAIL` y por `QA_GATE`, y una tarea de riesgo medio puede subir a Alto tras dos vueltas que no fueron defectos del revisor | Es la señal que midió SPEC-008. El ensayo de SPEC-010 puntúa esa variante tal cual. |
| En QA el umbral observacional pasa de 8.192 a 16.384 tokens en las revisiones Altas, con lo que cambia el momento del evento «Umbral observado» | Es solo observacional y no interrumpe. AC-010 lo comprueba y la documentación lo indica. |
