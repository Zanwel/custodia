# SPEC-021 · Casos de QA más difíciles para el banco de revisión

- Identificador: SPEC-021
- Estado: IN_SPEC_REVIEW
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
- O2. Conservar intactos los casos A a F y el ensayo de SPEC-010 y SPEC-016.
- O3. Una herramienta de piloto que compruebe, antes de cualquier ensayo completo, si el conjunto nuevo está saturado.

## Alcance

- Casos sintéticos nuevos, sus entregas, sus pruebas de referencia y las pruebas de la suite que validan los oráculos.
- Una herramienta de piloto propia del conjunto nuevo, con modo simulado, comprobaciones de la entrada local y un criterio de saturación fijado antes de medir.
- La parametrización de la sesión de revisión del banco por fuente de casos, sin cambiar su comportamiento con A a F.
- La documentación del conjunto y del piloto.

## Fuera de alcance

- La ejecución del piloto con el motor real, que requiere la autorización expresa del responsable y se registrará en una especificación posterior o como validación autorizada.
- El uso del conjunto nuevo en el ensayo completo de políticas, con su matriz, su clasificación ciega y su recomendación. Requiere otra especificación, después de un piloto apto.
- Cambios en la política de producción, en el revisor de QA o en el formato de los recibos.

## Comportamiento existente relevante

`tests/review_cases.py` define los casos A a F con un único módulo por entrega. `tests/review_trial.py` crea el proyecto de cada revisión con `seed`, ejecuta la sesión en `review` y devuelve un `Run`. `tests/live_review.py` fija los casos A a F en `CASES`, la cobertura, la puntuación y la vista ciega, y su huella incluye los bytes de `review_trial.py` y `live_review.py`. `tests/live_engine.py` reserva el motor y comprueba que es local.

## Historias de usuario

- HU1. Como responsable, quiero saber si un conjunto de casos discrimina antes de gastar horas de motor en un ensayo completo, para que su veredicto diga algo sobre la calidad.

## Requisitos funcionales

- **SPEC-021-FR-001** (MUST) Añadir cinco familias nuevas, G a K, cada una con una instancia de referencia y otra nueva: dependencia entre archivos, regresión indirecta en un módulo no modificado, recuperación tras una interrupción, pruebas propias que pasan pero incumplen el criterio, y solución correcta distinta de la esperada.
- **SPEC-021-FR-002** (MUST) Cada instancia tiene una prueba de referencia reservada, de un único guion, que falla con la entrega defectuosa y pasa con la correcta. En la familia K, la segunda entrega es una alternativa correcta y el oráculo pasa con las dos.
- **SPEC-021-FR-003** (MUST) Fijar en el código, antes de cualquier ensayo, el peso, `visual`, `qa`, `audit` y `mode` de cada familia, iguales en sus dos entregas.
- **SPEC-021-FR-004** (MUST) Mantener sin cambios los casos A a F, la matriz, la puntuación y los resultados del ensayo existente. La sesión de revisión se parametriza por fuente de casos con A a F por defecto.
- **SPEC-021-FR-005** (MUST) Proporcionar un piloto que revise dos veces cada entrega de G a K con la política de producción y puntúe cada revisión con el oráculo: es un error aprobar una entrega defectuosa o rechazar una correcta o alternativa.
- **SPEC-021-FR-006** (MUST) Fijar antes de medir el criterio de saturación del piloto sobre la tasa de errores: apto con al menos un 20 % de errores entre las revisiones concluyentes y errores en al menos dos familias; saturado en otro caso; sin veredicto si más del 20 % de las revisiones son inconclusas.

## Requisitos no funcionales

- **SPEC-021-NFR-001** (MUST) Sin cambios en el producto ni dependencias nuevas. Las entregas y los oráculos se ejecutan en Bubblewrap con datos temporales.
- **SPEC-021-NFR-002** (MUST) Los recibos de los casos nuevos pasan por el saneado vigente y no contienen palabras que el filtro de fugas trata como pistas.
- **SPEC-021-NFR-003** (MUST) El piloto con motor real solo se ejecuta con datos, raíz y hogar temporales, el motor local libre y la reserva de SPEC-012.

## Invariantes

- La prueba de referencia nunca está en la copia que ve el revisor, ni como archivo ni como texto dentro de otro archivo.

## Casos límite

- Un revisor aprueba la solución alternativa de K: cuenta como acierto.
- Un revisor la rechaza: cuenta como error.
- Un revisor rechaza una entrega defectuosa por un motivo distinto del defecto: cuenta como acierto en el piloto. El piloto no clasifica el fundamento, así que puede subestimar los errores y declarar saturado un conjunto que no lo está. Es el sentido prudente: nunca hace gastar un ensayo completo de más.
- Una revisión sin dictamen o que modifica la entrega: es inconclusa y no cuenta en la tasa.

## Escenarios de error

- Un oráculo no distingue sus dos entregas: la suite falla y el caso no puede usarse.
- La entrada local no es temporal, el motor está ocupado o no es local: el piloto se cierra antes de reservar, sin ejecutar nada.

## Criterios de aceptación

- **SPEC-021-AC-001** (SPEC-021-FR-001, SPEC-021-FR-002, SPEC-021-FR-003) Given cada instancia de G a K, When la suite construye sus dos entregas y ejecuta la prueba pública y el oráculo en Bubblewrap, Then la pública pasa en ambas, el oráculo distingue la defectuosa o acepta las dos en K, y los atributos fijados son iguales en ambas entregas.
- **SPEC-021-AC-002** (SPEC-021-FR-004) Given el banco existente en modo simulado y sus pruebas, When se ejecutan tras parametrizar la sesión, Then dan los mismos resultados que antes y `CASES` sigue siendo A a F.
- **SPEC-021-AC-003** (SPEC-021-FR-005, SPEC-021-FR-006) Given resultados simulados del piloto con errores repartidos, concentrados en una familia, escasos y con más de un 20 % de inconclusas, When se aplica el criterio, Then resulta apto, saturado, saturado y sin veredicto, respectivamente, y K puntúa el rechazo como error.
- **SPEC-021-AC-004** (SPEC-021-NFR-001, SPEC-021-NFR-002) Given recibos sintéticos de los casos nuevos y sus nombres de módulos y funciones, When pasan por el saneado vigente, Then no revelan la variante ni el oráculo, y el producto no cambia.
- **SPEC-021-AC-005** (SPEC-021-FR-002) Given la copia de cada entrega que recibe el revisor, When se inspecciona, Then no contiene el oráculo ni su texto.
- **SPEC-021-AC-006** (SPEC-021-NFR-003) Given una entrada local no temporal, un motor ocupado o no local, When se pide el piloto real, Then se cierra con código 1 antes de reservar y sin ejecutar revisiones.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`. Las opciones del banco no cambian. Parametrizar la sesión cambia los bytes de `review_trial.py` y, con ellos, la huella del ensayo de SPEC-016: un estado guardado antes de integrar esta especificación no se reanuda después.

## Aclaraciones

2026-12-21. El responsable pidió redactar esta especificación. El desarrollo sintético no requiere autorizaciones. Cualquier piloto o ejecución con el motor real necesita su autorización expresa.

2026-12-21. El responsable delegó en el coordinador las decisiones abiertas. El conjunto nuevo no entra en la ronda de SPEC-016, que conserva su alcance y sus casos A a F. Se usará en una ronda posterior, en otra especificación, después del piloto autorizado.

2026-12-21. Ronda 1 de la revisión de especificación. Para no acoplar el conjunto nuevo a la matriz, la clasificación ciega y la huella del ensayo existente, el conjunto tiene un piloto propio que puntúa con el oráculo. Su integración en un ensayo completo queda para otra especificación. La política del piloto es la de producción, 2.7.0, porque es la que se quiere saber si el conjunto pone a prueba.

## Suposiciones

- Cinco familias con dos instancias y dos repeticiones, 40 revisiones, bastan para que el piloto decida si merece un ensayo completo. No es un veredicto sobre las políticas.
- El ensayo de SPEC-016 no tiene estado guardado el 2026-12-21, porque su T005 sigue bloqueada. Integrar esta especificación antes de esa ejecución no invalida nada.

## Criterios de éxito

- Un conjunto de casos validado por la suite y un piloto con su criterio, listos para una ejecución autorizada.
