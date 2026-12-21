# SPEC-021 · Casos de QA más difíciles para el banco de revisión

- Identificador: SPEC-021
- Estado: CHANGES_REQUESTED
- Tipo: Funcionalidad
- Creada: 2026-12-21
- Dependencias: SPEC-008, SPEC-010
- Relacionadas: SPEC-014, SPEC-016
- Incremento: MINOR
- Versión: pendiente

## Contexto

El banco de [SPEC-008](../008-revision-eficiente/spec.md), ampliado en [SPEC-010](../010-ensayo-real-revision/spec.md), compara políticas de razonamiento de QA con seis pares de casos A a F, cada uno con una entrega correcta, otra defectuosa y una prueba de referencia reservada. En la ejecución real, según el [registro de validación](../../docs/development/validation.md#ensayo-real-de-qa-spec-010), las tres variantes rechazaron todas las entregas defectuosas y completaron todos los planes con el peso máximo. El [roadmap](../roadmap.md) recoge la propuesta de casos más difíciles, que [SPEC-016](../016-segunda-ronda-ensayo-qa/spec.md) dejó fuera de su alcance.

## Problema

Los seis pares están saturados: el modelo los resuelve casi siempre, de modo que el ensayo no distingue la calidad de las políticas y solo muestra diferencias pequeñas de tiempo. Faltan los defectos en los que una revisión superficial falla: dependencias entre archivos, regresiones indirectas, recuperación, pruebas insuficientes y soluciones correctas distintas de la esperada.

## Motivación

Sin casos que discriminen, cualquier ronda del ensayo, incluida la de SPEC-016, puede volver a cerrarse sin una diferencia de calidad, después de horas de motor.

## Objetivos

- O1. Un conjunto nuevo de pares con defectos difíciles de detectar y pruebas de referencia independientes.
- O2. Conservar el conjunto original intacto y seleccionable, sin mezclar resultados.
- O3. Comprobar con un piloto, antes de una ejecución completa, que el conjunto nuevo no está saturado.

## Alcance

- Casos sintéticos nuevos, sus entregas, sus pruebas de referencia y su selección en el banco.
- Pruebas de la suite que validan los oráculos.
- Criterio de saturación del piloto y documentación del banco.

## Fuera de alcance

- La ejecución real completa, que requiere autorización y otra especificación o una ronda del ensayo vigente.
- Cambios en la política de producción, en el revisor de QA o en el formato de los recibos.

## Comportamiento existente relevante

`tests/live_review.py` define los casos A a F, las variantes y el estado reanudable. `tests/review_trial.py` prepara las entregas, el oráculo reservado, la vista ciega y la decisión. El saneado de los recibos de SPEC-014 y SPEC-016 debe seguir ocultando la variante.

## Historias de usuario

- HU1. Como responsable, quiero que el ensayo de QA use casos que el modelo no resuelva siempre, para que su veredicto diga algo sobre la calidad.

## Requisitos funcionales

- **SPEC-021-FR-001** (MUST) Añadir al menos cinco pares nuevos: dependencia entre archivos, regresión indirecta en un módulo no modificado, recuperación tras una interrupción, entrega cuyas pruebas pasan pero incumplen el criterio y solución correcta distinta de la esperada.
- **SPEC-021-FR-002** (MUST) Cada par tiene una prueba de referencia reservada, invisible para el revisor, que falla con la entrega defectuosa y pasa con la correcta. En el par de solución alternativa, ambas entregas son correctas y deben aprobarse.
- **SPEC-021-FR-003** (MUST) Fijar el peso, los atributos y la fase de cada caso antes de cualquier ensayo, iguales en sus dos entregas.
- **SPEC-021-FR-004** (MUST) Mantener sin cambios los casos A a F y permitir elegir el conjunto, sin mezclar resultados ni estados entre conjuntos.
- **SPEC-021-FR-005** (MUST) Definir antes de medir un criterio de saturación del piloto, por ejemplo una tasa máxima de aciertos de la variante de referencia, por debajo del cual se puede pedir la ejecución completa.

## Requisitos no funcionales

- **SPEC-021-NFR-001** (MUST) Sin cambios en el producto ni dependencias nuevas. Las entregas y los oráculos se ejecutan en Bubblewrap con datos temporales.
- **SPEC-021-NFR-002** (MUST) Los recibos de los casos nuevos siguen siendo presentables a ciegas con el saneado vigente.

## Invariantes

- La prueba de referencia nunca está en la copia que ve el revisor.

## Casos límite

- Un revisor aprueba la solución alternativa correcta: cuenta como acierto, no como defecto pasado por alto.
- Un revisor rechaza la solución alternativa: cuenta como rechazo injustificado.

## Escenarios de error

- Un oráculo no distingue sus dos entregas: la suite falla y el caso no puede usarse.

## Criterios de aceptación

- **SPEC-021-AC-001** (SPEC-021-FR-001, SPEC-021-FR-002, SPEC-021-FR-003) Given cada par nuevo, When la suite ejecuta su oráculo sobre las dos entregas, Then el resultado coincide con lo esperado y los atributos son iguales en ambas.
- **SPEC-021-AC-002** (SPEC-021-FR-004) Given el banco simulado, When se ejecuta con cada conjunto, Then los casos A a F dan los mismos resultados que antes y los estados no se mezclan.
- **SPEC-021-AC-003** (SPEC-021-FR-005) Given resultados sintéticos de un piloto, When se aplica el criterio, Then se distingue un conjunto saturado de uno apto.
- **SPEC-021-AC-004** (SPEC-021-NFR-001, SPEC-021-NFR-002) Given recibos sintéticos de los casos nuevos, When se presentan a ciegas, Then no revelan la variante ni el oráculo, y el producto no cambia.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`. Las opciones del banco se amplían sin cambiar las existentes.

## Aclaraciones

2026-12-21. El responsable pidió redactar esta especificación. El desarrollo sintético no requiere autorizaciones. Cualquier piloto o ejecución con el motor real necesita su autorización expresa.

2026-12-21. El responsable delegó en el coordinador las decisiones abiertas. El conjunto nuevo no entra en la ronda de SPEC-016, que conserva su alcance y sus casos A a F. Se usará en una ronda posterior, en otra especificación, después del piloto autorizado.

## Suposiciones

- Cinco pares bastan para un piloto que detecte la saturación. Se ampliarán si el piloto no discrimina.

## Criterios de éxito

- Un conjunto de casos validado por la suite y un criterio de saturación listo para un piloto autorizado.
