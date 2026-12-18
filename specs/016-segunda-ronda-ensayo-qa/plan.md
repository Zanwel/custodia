# Plan · SPEC-016

## Resumen técnico

Cambia solo herramientas de pruebas: el encargo y el recibo canónico de `tests/review_trial.py`, el saneado tolerante y la validez de la comparación de `tests/live_review.py`, y la parada y reanudación en la clasificación. No cambia `core/`.

## Contexto arquitectónico

[SPEC-010](../010-ensayo-real-revision/spec.md) aporta `conduct`, `canonical`, `unpresentable`, el estado reanudable con huella y `ask_person`. [SPEC-014](../014-decision-ensayo-qa/spec.md) aporta `sanitize`, `blind_cases`, `classify`, `metrics` y `recommend`. Una revisión inconclusa ya existe en la puntuación: permanece en el denominador.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | Las tareas solo se implementan con la especificación en `READY` |
| II. Simplicidad | Biblioteca estándar y herramientas de pruebas. Sin cambios en `core/` |
| III. Seguridad | Informes públicos con agregados. Los recibos permanecen en el directorio temporal |
| IV. Aislamiento | Comandos de proyecto y oráculo en Bubblewrap, como en SPEC-010 |
| V. Resiliencia | Parada y reanudación en la clasificación con estado conservado |
| VI. Verificación | Revisión independiente de diseño, tareas y cierre |
| VII. Compatibilidad | Sin cambios de CLI, configuración, panel, API ni estado de producción |
| VIII. Calidad | Pruebas con motor simulado y suite completa |
| IX. Trazabilidad | Seis tareas cubren siete requisitos y cuatro criterios |
| X. Autonomía | Uso del motor y clasificación por una persona pendientes de autorización expresa |
| XI. Git | Commits locales. Ningún informe de sesión entra en Git |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/review_trial.py` | Encargo de formato, recibo canónico, cota de simetría, parada y reanudación |
| `tests/live_review.py` | Saneado que descarta en vez de invalidar y recibo no presentable como inconcluso |
| `tests/test_review_trial.py`, `tests/test_review_cost.py` | Regresiones simuladas |
| `docs/development/testing.md`, `docs/development/validation.md`, contrato de SPEC-008 | Procedimiento, límites y resultado |

## Diseño propuesto

1. T001. Ajustar el encargo y `canonical` y hacer que `sanitize` descarte los segmentos con pistas o sin etiqueta y devuelva presentable si quedan Criterio y Pasos.
2. T002. Contar el rechazo no presentable como inconcluso, calcular por variante la proporción de presentables sobre los rechazos de entregas defectuosas y cerrar sin veredicto si no llega a dos tercios o la diferencia supera diez puntos. Probar con matrices permutadas que la decisión no depende del orden.
3. T003. Parar antes de la clasificación con código 1 y el número de recibos pendientes, y reanudar leyendo las respuestas por entrada estándar sin repetir mediciones. Marcar como no citable la clasificación provisional.
4. T004. Actualizar el contrato de SPEC-008, `testing.md` y la documentación con el nuevo tratamiento.
5. T005. Operativa: con la autorización registrada, piloto de recibos y ejecución completa con el motor libre hasta la parada de clasificación.
6. T006. Operativa: con las respuestas de la persona, calcular el veredicto o el cierre sin veredicto y registrarlo en `validation.md`.

## Flujo de datos

Revisión → recibo canónico → saneado → presentable o inconcluso → cota de simetría → clasificación por una persona → `classify` → `recommend` → registro de agregados.

## Interfaces y contratos

Se conservan las opciones y los códigos de `tests/live_review.py`. Cambia el tratamiento del recibo no presentable en el contrato de SPEC-008.

## Archivos relevantes

[live_review.py](../../tests/live_review.py), [review_trial.py](../../tests/review_trial.py), [contrato del ensayo](../008-revision-eficiente/contracts/ensayo.md), [registro de validación](../../docs/development/validation.md).

## Dependencias

SPEC-008, SPEC-010, SPEC-012, SPEC-013 y SPEC-014 verificadas. Sin paquetes adicionales.

## Alternativas consideradas

Seguir invalidando por un solo recibo hace imposible el veredicto. Pedir al modelo un formato JSON exigiría cambiar el contrato de notas de QA en producción. Reescribir la nota con otro modelo introduce texto de un agente sin control. Clasificar con una sesión local la hace no citable. Añadir casos más difíciles se deja fuera de alcance.

## Estrategia de implementación

Seis tareas, las cuatro primeras secuenciales sobre archivos compartidos. T005 y T006 son operativas: T005 exige motor libre y autorización, T006 exige a la persona clasificadora. En convergencia aplicar PATCH.

## Estrategia de pruebas

Recibos y matrices simulados, permutaciones, estado reanudable con interrupciones simuladas y la suite completa. El ensayo real se valida con sus controles de cobertura.

## Seguridad

Los recibos, el estado y las sesiones permanecen en el directorio temporal y no se publican.

## Privacidad

Solo datos sintéticos. El registro publica agregados.
