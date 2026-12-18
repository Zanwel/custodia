# SPEC-010 · Ensayo real del esfuerzo de razonamiento en QA

- Identificador: SPEC-010
- Estado: IN_FINAL_REVIEW
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-008, SPEC-012, SPEC-013, SPEC-014
- Relacionadas: SPEC-004, SPEC-008, SPEC-012, SPEC-013, SPEC-014
- Incremento: MINOR
- Versión: 2.6.0

## Contexto

[SPEC-008](../008-revision-eficiente/spec.md) entrega un banco simulado que puntúa con oráculo, clasifica a ciegas los rechazos y aplica la regla de decisión. Su entrada `--local` solo valida las condiciones del ensayo y se cierra sin recomendación. El [contrato](../008-revision-eficiente/contracts/ensayo.md) y el [quickstart](../008-revision-eficiente/quickstart.md) describen el recorrido real.

## Problema

No existe un ejecutor que lleve el banco hasta una recomendación con inferencia real. Sin él, la política candidata de SPEC-008 y el Alto uniforme de SPEC-004 siguen sin evidencia sobre un motor real.

## Motivación

Decidir con datos si un esfuerzo mayor en QA compensa su tiempo, sin activar nada por intuición.

## Objetivos

- O1. Ejecutar el ensayo de los seis casos A a F con controles correctos y defectuosos contra un motor local libre.
- O2. Producir una recomendación solo a partir de resultados contrastados con el oráculo y la clasificación ciega.

## Alcance

Repositorios sintéticos de referencia con su prueba reservada, ejecutor de revisiones y planes completos en Bubblewrap con separación de dictamen y comprobación, lectura por entrada estándar de la clasificación ciega y registro de agregados.

## Fuera de alcance

Cambiar la política de producción, activar niveles por defecto, usar proveedores de nube y publicar sesiones o recibos.

## Comportamiento existente relevante

`tests/live_review.py` contiene la puntuación, la clasificación y la decisión, y `--local` valida las condiciones. `reasoning.decide` fija la política vigente.

## Historias de usuario

- HU1. Como responsable, quiero un ensayo real reproducible, para decidir con evidencia si cambio la política de QA.

## Requisitos funcionales

- **SPEC-010-FR-001** (MUST) Ejecutar los seis pares de casos con las variantes vigente, uniforme y candidata, con rotación de orden y tres repeticiones, desde copias limpias y sesiones independientes.
- **SPEC-010-FR-002** (MUST) Presentar los rechazos a una persona independiente sin revelar la variante y recibir su clasificación por entrada estándar.
- **SPEC-010-FR-003** (MUST) Repetir los planes manual y SDD completos por variante y calcular el peso correcto aprobado frente al oráculo.

- **SPEC-010-FR-004** (MUST) Ejecutar con un solo carril, un máximo de 45 minutos por revisión y cuatro horas por plan completo, con la configuración fija registrada antes de empezar, el oráculo fuera de los montajes del agente y cobertura completa: tres rondas de referencia más una de casos nuevos.
- **SPEC-010-FR-005** (MUST) Registrar el resultado del banco en el [registro de validación](../../docs/development/validation.md) con los agregados medidos: el veredicto (`adoptar candidata`, `adoptar uniforme` o `conservar la vigente`) para que [SPEC-004](../004-razonamiento-qa/spec.md) lo cite como recomendación, o, si la clasificación ciega resulta imposible o la cobertura es incompleta, el cierre sin veredicto y su causa. Un cierre sin veredicto no es una recomendación y SPEC-004 no puede citarlo.
- **SPEC-010-FR-006** (MUST) Aplicar las comprobaciones de disponibilidad de [SPEC-012](../012-disponibilidad-motor/spec.md) y la clasificación y decisión de [SPEC-014](../014-decision-ensayo-qa/spec.md). Registrar por separado los falsos OK interceptados por las comprobaciones de Custodia. Mantenerlos en el total de falsos OK del revisor.
- **SPEC-010-FR-007** (MUST) Marcar como provisional todo veredicto basado en una clasificación que no proviene de una persona. El registro lo declara, SPEC-004 no puede citarlo como recomendación y la especificación no pasa a `VERIFIED` mientras una persona no confirme o repita la clasificación.

## Requisitos no funcionales

- **SPEC-010-NFR-001** (MUST) No intervenir en el servicio activo, no usar la nube y publicar solo agregados.

## Invariantes

El oráculo nunca es visible para el agente. La recomendación no activa cambios.

## Casos límite

Un motor ocupado, un perfil incompatible o una clasificación ausente cierran el ensayo con código 1. Si algún recibo de rechazo no se puede presentar a ciegas, el ensayo se cierra sin veredicto conservando lo medido; en ese caso no hay clasificación y FR-007 y AC-009 se cumplen por vacuidad, porque no existe veredicto que marcar.

## Escenarios de error

Un fallo de ejecución cierra el ensayo sin recomendación y conserva solo los agregados ya calculados.

## Criterios de aceptación

- **SPEC-010-AC-001** (SPEC-010-FR-001) Given un motor local libre y compatible, When se ejecuta el ensayo, Then cada par se revisa por variante desde una copia limpia con los resultados registrados por separado del dictamen y la comprobación.
- **SPEC-010-AC-002** (SPEC-010-FR-002) Given los rechazos de un ensayo, When se presentan a la persona clasificadora, Then no aparece la variante y la entrada inválida interrumpe el ensayo.
- **SPEC-010-AC-003** (SPEC-010-FR-003) Given los planes completos de cada variante, When terminan, Then se publica el peso correcto y el coste por peso con su cobertura.
- **SPEC-010-AC-004** (SPEC-010-NFR-001) Given un servicio activo, When se intenta ejecutar el ensayo, Then se cierra sin intervenir y sin recomendación.
- **SPEC-010-AC-005** (SPEC-010-FR-004) Given un ensayo en curso, When se supera un plazo o falta cobertura, Then se cierra sin recomendación, con la configuración registrada al inicio del estado privado y sin que el oráculo sea visible para el agente. Con un reloj inyectado, 45 minutos cierran una revisión como inconclusa y cuatro horas cierran un plan, y el oráculo no está en ningún directorio montado para el agente.
- **SPEC-010-AC-006** (SPEC-010-FR-005) Given un ensayo con cobertura completa y clasificación ciega posible, When el banco emite su veredicto, Then el registro de validación contiene el veredicto (`adoptar uniforme`, `adoptar candidata` o `conservar la vigente`), la cobertura y los agregados por variante, sin contenidos de sesión. Given un ensayo con cobertura incompleta, When se cierra, Then se registra el cierre sin recomendación y sin veredicto. Given un ensayo con cobertura completa cuya clasificación ciega resulta imposible, When se cierra, Then el registro contiene la cobertura, los agregados informativos sin clasificar, la causa y la declaración expresa de que no hay veredicto ni recomendación.
- **SPEC-010-AC-007** (SPEC-010-FR-006, SPEC-010-NFR-001) Given un motor simulado ocupado o de ocupación desconocida con bloqueos temporales libres, When se solicita el ensayo, Then termina sin generación ni recomendación. Si el entorno es válido pero la clasificación ciega resulta imposible, se cierra sin veredicto.
- **SPEC-010-AC-008** (SPEC-010-FR-006) Given un control defectuoso aprobado por el revisor y rechazado dos veces por la comprobación, When se evalúa el resultado, Then cuenta un falso OK, una intercepción y cero detecciones del revisor, sin duplicar la revisión. El veredicto agregado coincide con el de SPEC-014 para la misma matriz.
- **SPEC-010-AC-009** (SPEC-010-FR-007) Given un veredicto con clasificación provisional, When se registra, Then el registro lleva la marca «provisional, pendiente de confirmación por una persona» y ninguna orden de cierre de la especificación ni cita desde SPEC-004 lo acepta como definitivo. Given una clasificación por entrada estándar de una persona, When se registra, Then no lleva la marca.

## Compatibilidad

Sin cambios de CLI, configuración, panel, API, estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-18 (gestión de cambios). La auditoría final detectó que FR-005, la primera cláusula de AC-006 y el criterio de éxito solo contemplaban el veredicto, mientras que AC-007 ya preveía el cierre sin veredicto por clasificación imposible. Se reformulan FR-005, AC-006 y el criterio de éxito para admitir ese cierre como resultado válido, sin rebajar nada: un cierre sin veredicto no es recomendación ni conclusión de conservar la política, y SPEC-004 no puede citarlo. T006 no cambia, porque su aceptación ya decía «el veredicto o el cierre sin recomendación». La especificación vuelve a `IN_SPEC_REVIEW` para revisar solo estos tres textos.

2026-12-18. Resultado de la primera ejecución completa con el motor autorizado: las 360 revisiones y los 24 planes se midieron, pero la clasificación ciega resultó imposible (ninguno de los 186 recibos de rechazo se puede presentar sin revelar la variante), de modo que el ensayo se cerró sin veredicto ni recomendación, como prevén AC-006 y AC-007. No hay clasificación provisional y por tanto FR-007 no tiene veredicto que marcar. El criterio de éxito de la especificación («una recomendación o la conclusión de conservar la política vigente») no se alcanzó con este motor: SPEC-004 no tiene evidencia que citar. El registro está en [validation.md](../../docs/development/validation.md#ensayo-real-de-qa-spec-010).

2026-12-18. El responsable autoriza expresamente el uso de su motor local para ejecutar este ensayo y delega su ejecución en el coordinador. Alcance de la autorización: un carril, sin nube ni Internet, bajo las comprobaciones de [SPEC-012](../012-disponibilidad-motor/spec.md), con perfil, datos y raíz temporales, y publicando solo agregados. Supera la exclusión anterior, conservada más abajo como histórico. Queda fuera de la autorización cambiar la política de producción. Decisiones tomadas en su ausencia:

- Atributos fijados antes del ensayo, para que la candidata se diferencie de la vigente: A peso 2 y controles visuales, B peso 5, C peso 4, D tras dos vueltas (`qa` 2), E auditoría del plan y F auditoría de vigilancia. E y F son controles inalterados: las tres variantes deben dar la misma política (Alto por auditoría). La candidata solo difiere en A, B y D, y en los planes, cuyas tareas pesan 3, 5 y 2. Los pesos y atributos son los mismos en la entrega correcta y en la defectuosa de cada par.
- Presupuesto: antes de la ejecución completa se mide un piloto de una revisión por variante. Si la proyección del ensayo, que incluye un plan de cada tipo medido en el piloto, supera 72 horas de motor, o el motor deja de estar libre, se cierra con la cobertura alcanzada y sin veredicto, con el motivo y la proyección registrados. El estado reanudable se guarda en el directorio de datos temporal del ensayo, que no se borra hasta cerrar la especificación. Su pérdida obliga a repetir lo medido.
- Los seis pares tienen una segunda instancia de la misma familia, con otros nombres y valores, para la ronda de casos nuevos.
- Cobertura sin cambios respecto a SPEC-008: tres rondas de referencia con tres repeticiones por combinación y una ronda de casos nuevos con una repetición, más los planes manual y SDD de cada ronda.
- FR-002 y AC-002 no cambian: la clasificadora es una persona independiente que responde por entrada estándar, y el estado reanudable permite esperarla. Mientras el responsable está ausente y solo para no detener el trabajo, el banco puede obtener una clasificación **provisional** de una sesión local separada, con el mismo motor autorizado, sin nube ni cuota externa. Esa sesión se ejecuta después de terminar las medidas, con la reserva de SPEC-012, en un directorio distinto que solo contiene la vista ciega y las copias limpias de los casos, sin el estado privado, sin la asignación de variantes y sin las notas del revisor medido. Sus comandos de reproducción usan Bubblewrap. El motor que clasifica es el mismo que se midió, de modo que ese resultado es solo informativo: no sustituye la revisión de una persona independiente que exige el contrato de SPEC-008 y no es una recomendación hasta que ella lo confirme. Un veredicto con clasificación provisional se registra como «provisional, pendiente de confirmación por una persona» (FR-007).
- El ensayo es reanudable: guarda en el directorio de datos temporal un estado privado con las revisiones y los planes ya terminados, que nunca se publica. Una interrupción cierra el ensayo con código 1 sin veredicto y se puede continuar sin repetir lo ya medido.
- Los tokens de una revisión suman `tokens_in` y `tokens_out` de la sesión. Si el motor no informa de alguno, la medición se registra como ausente y no como cero.

2026-12-18. La revisión de `397baf2` con respuestas simuladas mostró que los bloqueos temporales no bastan para detectar actividad ajena y que se puede elegir una alternativa más rápida pese a sus falsos OK. SPEC-012 y SPEC-014 pasan a ser dependencias de implementación. [SPEC-013](../013-evidencia-live/spec.md) aporta `Evidence` y `watch_finish`, que este ensayo reutiliza, por lo que pasa a ser dependencia de implementación.

2026-12-17 (texto original, superado en parte). El borrador decía: «Requiere autorización expresa del responsable para consumir el motor antes de ejecutarse. Los artefactos de las fases 1 a 6 están pendientes». La autorización consta en la aclaración del 2026-12-18 y los artefactos existen. También decía: «El responsable ha excluido el uso de su motor local. La creación de los borradores no autoriza a consumir inferencia», exclusión superada por esa autorización. Y: «No se requiere esa herramienta [SPEC-013] para ejecutar este ensayo», superado porque ahora es dependencia.

2026-12-17. Se abre como borrador al acotar SPEC-008. Hereda del contrato y del quickstart de SPEC-008 las exigencias de carril, plazos, configuración fija, oráculo aislado y cobertura (FR-004). La autorización de consumo del motor consta en la aclaración del 2026-12-18.

## Suposiciones

Se dispone de un motor local con los niveles Bajo y Alto y de una persona que clasifique a ciegas. Se confirmará con las comprobaciones de `--local`.

## Criterios de éxito

**Éxito de la entrega:** el ejecutor mide con cobertura completa, protege el oráculo, respeta el motor y cierra con un registro honesto: o bien una recomendación o la conclusión de conservar la política vigente, sin resultados contradictorios, o bien, si la clasificación ciega resulta imposible o la cobertura es incompleta, un cierre sin veredicto que registre la cobertura, los agregados informativos, la causa y los límites, sin atribuir ventaja a ninguna variante.

**Objetivo de evidencia (O2, Problema y Motivación):** obtener una recomendación contrastada para SPEC-004. En la primera ejecución con el motor autorizado **no se alcanzó**. Verificar esta especificación certifica la entrega, no la evidencia. La segunda ronda (recibos estructurados que la vista ciega pueda presentar, clasificación por una persona o casos más difíciles) cambia el contrato de recibos de SPEC-008 y SPEC-014 y consume motor, de modo que será una especificación nueva y vinculada, anotada en el [roadmap](../roadmap.md).
