# SPEC-016 · Segunda ronda del ensayo real de QA

- Identificador: SPEC-016
- Estado: DRAFT
- Tipo: Corrección
- Creada: 2026-12-18
- Dependencias: SPEC-008, SPEC-010, SPEC-012, SPEC-013, SPEC-014
- Relacionadas: SPEC-004, SPEC-010, SPEC-014
- Incremento: PATCH
- Versión: pendiente

## Contexto

[SPEC-010](../010-ensayo-real-revision/spec.md) entregó el ejecutor del ensayo real y lo ejecutó con el motor autorizado: se midieron las 360 revisiones y los 24 planes, pero la clasificación ciega resultó imposible y el ensayo se cerró sin veredicto. Según el [registro de validación](../../docs/development/validation.md#ensayo-real-de-qa-spec-010), ninguno de los 186 recibos de rechazo se pudo presentar a ciegas, porque el modelo escribe notas libres con soluciones, identificadores y cantidades con unidades. Un piloto con instrucciones de formato y recibo canónico dio 14 recibos presentables de 36.

## Problema

La regla de [SPEC-008](../008-revision-eficiente/contracts/ensayo.md) y [SPEC-014](../014-decision-ensayo-qa/spec.md) invalida toda la comparación si un solo recibo de rechazo no se puede presentar sin revelar la variante. Con un modelo que no se atiene al formato, esa regla hace imposible cualquier veredicto aunque la medición esté completa. El ensayo no puede responder si el Alto uniforme o la candidata mejoran a la política vigente.

## Motivación

Obtener, con la misma medición real y una persona que clasifique, un veredicto citable o una conclusión honesta de que no hay ventaja medible, sin relajar la ocultación de la variante ni puntuar texto libre de un agente.

## Objetivos

- O1. Que un recibo de rechazo no presentable no invalide la comparación entera: se trata como revisión inconclusa, con una cota de simetría entre variantes que evita sesgo.
- O2. Presentar a la persona clasificadora recibos estructurados y saneados por segmentos, sin pistas de la variante.
- O3. Que el ensayo se pueda parar en la clasificación y reanudar después, para que una persona clasifique en otro momento sin repetir la medición.
- O4. Repetir el ensayo real con el motor autorizado y registrar el veredicto o el cierre sin veredicto con su causa.

## Alcance

Instrucción de formato del recibo, saneado tolerante por segmentos, tratamiento de los rechazos no presentables, cota de simetría, parada y reanudación en la clasificación, nueva ejecución real y su registro de validación.

## Fuera de alcance

Casos más difíciles que los seis pares actuales (el motor los resuelve casi siempre, por lo que se espera un empate: se declara como límite), cambiar la política de producción, cambiar el contrato de notas de QA en producción, usar la nube o la clasificación provisional como evidencia citable, y publicar sesiones o recibos.

## Comportamiento existente relevante

`tests/review_trial.py` calcula el recibo canónico (`canonical`) y cierra sin veredicto con `unpresentable`. `tests/live_review.py` contiene `sanitize`, `blind_cases`, `classify`, `metrics` y `recommend`. El estado privado reanudable lleva una huella de lo que se mide.

## Historias de usuario

- HU1. Como responsable, quiero que el ensayo no se invalide por unos pocos recibos mal escritos, para obtener una conclusión con los datos medidos.
- HU2. Como clasificador, quiero clasificar los rechazos presentables cuando me convenga, sin repetir la medición.

## Requisitos funcionales

- **SPEC-016-FR-001** (MUST) El encargo de la revisión del ensayo exige que la nota de un `FAIL` tenga las etiquetas Criterio, Pasos, Esperado y Observado, de una frase cada una y sin identificadores, rutas, versiones ni duraciones. El recibo se reduce a esos campos, igual para todas las variantes.
- **SPEC-016-FR-002** (MUST) El saneado de un recibo conserva los segmentos etiquetados sin pistas de la variante y descarta los segmentos con pistas o sin etiqueta, en lugar de invalidar el recibo. Un recibo es presentable si conserva al menos Criterio y Pasos. Los datos funcionales (límites, cantidades) se mantienen cuando se pueden distinguir de la configuración del ensayo.
- **SPEC-016-FR-003** (MUST) Un rechazo cuyo recibo no es presentable cuenta como revisión inconclusa: permanece en el denominador, no es una detección puntuada ni un rechazo injustificado, y no invalida la comparación.
- **SPEC-016-FR-004** (MUST) La comparación solo es válida si, en cada variante, al menos dos tercios de sus rechazos de entregas defectuosas son presentables y la diferencia de esa proporción entre variantes no supera diez puntos. En otro caso el ensayo se cierra sin veredicto con la proporción de cada variante y la causa.
- **SPEC-016-FR-005** (MUST) Si falta la clasificación, el ensayo se detiene antes de calcular el veredicto con código 1, informa de cuántos recibos esperan respuesta y conserva el estado privado. Al reanudar con `--run` se leen las respuestas por entrada estándar sin repetir ninguna medición. Una configuración distinta, incluida la huella de lo que se mide, invalida el estado sin tocarlo.
- **SPEC-016-FR-006** (MUST) La clasificación de la que depende un veredicto citable la hace una persona por entrada estándar. La clasificación provisional por sesión local no produce veredicto citable y lo declara.
- **SPEC-016-FR-007** (MUST) Registrar en el [registro de validación](../../docs/development/validation.md) el resultado de la ronda: el veredicto con sus agregados, o el cierre sin veredicto y su causa, la cobertura, la proporción de recibos presentables por variante y los límites. Sin contenidos de sesión, recibos, rutas ni identificadores.

## Requisitos no funcionales

- **SPEC-016-NFR-001** (MUST) No intervenir en el servicio activo, no usar la nube, ejecutar los comandos de proyecto solo en Bubblewrap y publicar solo agregados. El uso del motor requiere la autorización del responsable registrada en las aclaraciones.

## Invariantes

El oráculo nunca es visible para el agente. Solo se puntúan detecciones reproducidas por una persona. Una revisión inconclusa permanece en el denominador. Un recibo no se puntúa a partir de su texto libre sin clasificación.

## Casos límite

Si todos los rechazos de una variante son presentables y los de otra no cumplen la cota, el ensayo cierra sin veredicto. Un recibo presentable con un campo ausente distinto de Criterio y Pasos se presenta con los campos que conserva. Una clasificación reanudada con un estado cuya huella ha cambiado se rechaza sin tocar el estado.

## Escenarios de error

Motor ocupado, perfil incompatible, clasificación ausente, entrada inválida y cobertura incompleta cierran con código 1 y conservan el estado, como en SPEC-010.

## Criterios de aceptación

- **SPEC-016-AC-001** (SPEC-016-FR-001, SPEC-016-FR-002) Given notas simuladas con las cuatro etiquetas, con soluciones propuestas y con identificadores, When se calcula el recibo y se sanea, Then el recibo solo contiene la primera frase de cada campo, los segmentos con pistas se descartan y el recibo es presentable si conserva Criterio y Pasos, con el mismo resultado para las tres variantes.
- **SPEC-016-AC-002** (SPEC-016-FR-003, SPEC-016-FR-004) Given una matriz simulada con recibos no presentables, When son menos de un tercio por variante y la diferencia entre variantes es de hasta diez puntos, Then la comparación es válida y esas revisiones constan como inconclusas en el denominador. Given una variante por debajo de dos tercios presentables o una diferencia mayor de diez puntos, When se calcula, Then cierra sin veredicto con las proporciones y la causa.
- **SPEC-016-AC-003** (SPEC-016-FR-005, SPEC-016-FR-006) Given un ensayo completo sin clasificación, When se ejecuta sin entrada, Then cierra con código 1, informa del número de recibos pendientes y conserva el estado. Given el mismo estado y las respuestas por entrada estándar, When se reanuda, Then no repite ninguna medición y emite el veredicto, y con clasificación provisional el resultado se declara no citable.
- **SPEC-016-AC-004** (SPEC-016-FR-007, SPEC-016-NFR-001) Given la ejecución real con el motor autorizado, When termina, Then el registro de validación contiene el resultado, la cobertura, la proporción de presentables por variante y los límites, sin recibos ni datos de sesión.

## Compatibilidad

Se conservan las opciones y los códigos de `tests/live_review.py`. SPEC-008 y SPEC-014 cambian solo en el tratamiento del recibo no presentable, que pasa de invalidar la comparación a inconclusa con cota de simetría. Sin cambios de CLI del supervisor, configuración, panel, API ni estado de producción.

## Aclaraciones

2026-12-18. Origen. El responsable pidió crear esta especificación y no implementarla todavía. El 2026-12-18 decidió cancelar SPEC-004 y pidió la posibilidad de terminar el ensayo, de modo que esta ronda ya no desbloquea ninguna especificación: documenta si el Alto uniforme o la candidata aportan algo con este motor.

2026-12-18. Autorización pendiente. El uso del motor del responsable para SPEC-010 se autorizó por separado. Antes de la tarea operativa hay que registrar aquí una autorización expresa para esta ronda y la disponibilidad del responsable para clasificar los recibos presentables, que se estiman en decenas.

2026-12-18. Cambio de contrato. Esta especificación modifica una decisión de SPEC-008 y SPEC-014 (un recibo no ocultable invalida la comparación). Se justifica porque el modelo local no se atiene al formato. La cota de simetría de FR-004 evita que penalizar a una variante por su estilo de nota sesgue la comparación, y se declara como límite que la ocultación por estilo no se elimina.

## Suposiciones

- Con el encargo de formato y el saneado por segmentos, una mayoría de los rechazos serán presentables. Se confirma con el piloto de T005 antes de la ejecución completa.
- Los seis pares actuales no discriminan entre variantes con este motor, por lo que lo más probable es un empate y el veredicto `conservar la vigente`.

## Criterios de éxito

Un veredicto citable con cobertura completa y clasificación por una persona, o un cierre sin veredicto con la causa medida (proporción de recibos presentables o ausencia de clasificación), sin atribuir ventaja a ninguna variante sin esa clasificación.
