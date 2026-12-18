# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y la Definition of Ready, incluida la autorización del responsable (criterio 13)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/010-ensayo-real-revision/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `specs/definition-of-ready.md`. Contrastados con `specs/008-revision-eficiente/contracts/ensayo.md`, `specs/004-razonamiento-qa/spec/testing.md`, `tests/live_review.py`, `tests/live_evidence.py`, `tests/live_engine.py`, `tests/live_queue.py`, `core/office.py` (`claim`, `execute`, `finish`), `core/reasoning.py` y `core/sandbox.py`
- Commit revisado: f89bdd9acf8c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `f89bdd9acf8c`, árbol limpio. Se examina el commit sin worktree |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas: enlaces, índices, trazabilidad de requisitos, criterios, tareas y dependencias |
| Lectura de `core/office.py` (`claim`, `execute`, `finish`) | `finish` deja el proyecto en `queued` con la tarea en FIX tras `FAIL` o `QA_GATE`. Nada lo detiene si no lo hace el ejecutor antes del siguiente `claim` |
| Lectura de `core/reasoning.py` y `tests/live_review.py` (`candidate`, `uniform`) | La candidata solo difiere de la vigente con `weight >= 5`, tarea visual o `qa >= 2`. La uniforme solo cambia la razón `review` |
| Lectura de `core/sandbox.py` (`isolated`) | El agente solo ve `/work` y su hogar. En QA trabaja sobre una copia en un directorio temporal. Colocar el oráculo fuera de esas rutas es viable |
| Recuentos de cobertura | 6 pares × 2 entregas × 3 variantes × 3 repeticiones × 3 rondas más 36 de casos nuevos suman 360 revisiones. 2 planes × 3 variantes × 4 rondas suman 24 planes. Coinciden con el plan |
| Estado de dependencias | SPEC-008, SPEC-012, SPEC-013 y SPEC-014 figuran como `VERIFIED` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `spec.md:80-81` (aclaración sobre el clasificador), `spec.md:50`, `spec.md:73`, `plan.md:101`, `tasks.md:47-61` (T003) | SPEC-010-FR-002, SPEC-010-AC-002, SPEC-010-NFR-001 | FR-002 (MUST) y AC-002 exigen una persona independiente, y el [contrato de SPEC-008](../../008-revision-eficiente/contracts/ensayo.md) también. La aclaración la sustituye por un agente con contexto nuevo sin autorización del responsable. Un MUST no admite una desviación registrada, y la decisión afecta a una exigencia de la especificación (X.2, criterio 13). La aclaración no dice qué agente es. Un subagente de Claude consumiría cuota de nube, lo que choca con NFR-001 y con la alternativa descartada en `plan.md` ("la nube como clasificadora queda excluido"). Un agente local compartiría el único carril. Además el contrato exige que la reproducción contra la prueba de referencia se haga en una copia limpia con Bubblewrap. T003 solo imprime la vista ciega y lee líneas, y nadie ejecuta esa reproducción. La vista ciega, saneada, no permite reproducir | Reformular FR-002 y AC-002 de modo que el clasificador sea una persona o un agente independiente, y obtener la confirmación expresa del responsable. Indicar qué agente es y de dónde sale su cuota (local o autorizada). Definir quién reproduce cada rechazo y cómo, y añadir la prueba a T003. Si no se resuelve, el ensayo termina sin veredicto por AC-007 |
| R1-02 | MEDIUM | `plan.md:30` (T002), `tasks.md:26-27` | SPEC-010-FR-001, SPEC-010-FR-004, SPEC-010-O2 | El diseño dice que la sesión se detiene en el primer dictamen aplicado, pero no cómo. Según `finish`, tras `FAIL` o `QA_GATE` el proyecto queda `queued` en FIX. El mismo hilo vuelve a llamar a `claim` en cuanto `finish` devuelve el control, y `live_queue` solo sondea cada 0,5 s. Es viable, por ejemplo con una subclase que ponga `stop` o pause el proyecto dentro del `finish` envuelto, antes de volver. Ni el plan ni T002 lo piden, y ninguna aceptación comprueba que FIX no arranque ni modifique la entrega | Especificar el mecanismo de parada atómico dentro de `finish`. Añadir a T002 una prueba con `Office` simulado en la que, tras `FAIL` y `QA_GATE`, no se reserve ninguna sesión FIX y el HEAD permanezca igual |
| R1-03 | MEDIUM | `plan.md:30` (T002), `plan.md:32` (T004), `tests/live_review.py:46-54` | SPEC-010-FR-001, SPEC-010-FR-003, SPEC-010-O2 | La candidata solo difiere de la vigente cuando la tarea tiene peso 5 o más, es visual o lleva `qa >= 2`. El plan siembra `qa=1` en D y no fija el peso en ninguna fila. Los planes usan pesos 1, 2 y 3 sin tareas visuales. Si el peso es menor que 5, la candidata equivale a la vigente en las revisiones A a D y en los planes, y las diferencias serían ruido. El veredicto `adoptar candidata` o `conservar la vigente` no probaría nada sobre la candidata | Fijar en T001 y T004 pesos o atributos con los que la candidata se active y se active menos, o declarar que la comparación en esas filas solo mide ruido. Añadir una prueba que compruebe que `decide` produce niveles distintos en la variante esperada |
| R1-04 | MEDIUM | `tasks.md:26-27` (T002), `tasks.md:75-76` (T005), `spec.md:39` (FR-004), `spec.md:67` (AC-005) | SPEC-010-FR-004, SPEC-010-AC-005 | AC-005 exige que el oráculo no sea visible para el agente y que la configuración conste. Las aceptaciones de T001, T002, T004 y T005 no tienen ninguna comprobación sobre el oráculo fuera de los montajes. Tampoco indican dónde se registra la configuración fija (en el estado privado o en el registro público) ni cómo se prueban los plazos de 45 minutos y cuatro horas. El plan solo dice "plazo" sin reloj inyectable. Con el código existente se puede lograr, porque el agente ve solo `/work` y la copia de QA, pero falta la prueba | Añadir a T002 y T004 pruebas con reloj inyectado para ambos plazos. Añadir una prueba que liste los montajes o el contenido visible del agente y demuestre que el oráculo no está. Indicar en T005 dónde y cuándo se registra la configuración |
| R1-05 | MEDIUM | `plan.md:77` (Rendimiento), `plan.md:117` (Riesgos), `analysis.md:30` | SPEC-010-FR-004, SPEC-010-NFR-001 | El peor caso es muy superior a lo razonable: 360 revisiones de hasta 45 minutos y 24 planes de hasta cuatro horas con un solo carril. La duración se mide en T006 con una revisión previa, pero no hay criterio de continuar o abortar. La reserva del motor y los bloqueos se mantendrían durante días y la autorización no cubre un uso prolongado sin límite. Con el estado en el directorio temporal, un borrado del sistema pierde lo medido | Fijar un presupuesto total y un criterio de continuar o cerrar, a decidir con el responsable. Valorar un directorio de estado que sobreviva a reinicios y registrar el comportamiento si se borra |
| R1-06 | MEDIUM | `spec.md:5-9`, `spec.md:78`, `plan.md:41`, `plan.md:103`, `analysis.md:25` | SPEC-010-FR-006 | La cabecera lista como dependencias SPEC-008, SPEC-012 y SPEC-014, y SPEC-013 solo como relacionada. La aclaración del 2026-12-18 dice que no se requiere SPEC-013, pero el plan, T002 y el análisis dependen de `Evidence`, `watch_finish` y `first_verdict`, que provienen de SPEC-013 (`tests/live_evidence.py`). Los criterios 8 y 11 exigen dependencias coherentes entre cabecera y plan | Añadir SPEC-013 a las dependencias de `spec.md` y del índice, o rehacer el plan sin ella. Ajustar la frase de la aclaración |
| R1-07 | LOW | `spec.md:78-80` | SPEC-010-NFR-001 | Conviven tres textos de autorización con sentidos contrarios. El del 2026-12-18 autoriza el motor. Otro entrada del mismo día dice "El responsable ha excluido el uso de su motor local". Una más antigua dice que los artefactos de las fases 1 a 6 están pendientes. Los dos últimos están obsoletos y solo se corrigen en parte con "Sustituye a la exclusión anterior" (IX.3 impide borrarlos) | Marcar las entradas obsoletas como superadas, con su fecha, sin borrarlas |
| R1-08 | LOW | `plan.md:30` (T002) | SPEC-010-FR-001 | El plan siembra `audit=True` en E y F pero no el modo del proyecto. La vigilancia (F) y SDD (E) dependen de `p["mode"]` (`watch` y `spec`) en `execute` y en la política de turnos. Sin el modo, la fila F no se parece a una auditoría de vigilancia | Indicar el modo que se siembra en cada fila A a F |
| R1-09 | LOW | `plan.md:57` (T006), `tasks.md:80-92` | SPEC-010-AC-006 | T006 valida solo con `./custodia test`, que no ejecuta el ensayo. La evidencia depende del registro en `validation.md` y de la revisión de la tarea | Añadir a la validación de T006 la comprobación explícita del registro (cobertura, agregados, ausencia de contenidos de sesión) y el comando que lanza el ensayo con sus variables temporales |

Criterios de la Definition of Ready:

| # | Estado | Evidencia propia |
| --- | --- | --- |
| 1 | Cumple | Objetivos O1 y O2 con resultados observables |
| 2 | Cumple | Alcance y fuera de alcance delimitados |
| 3 | Cumple | 7 requisitos MUST, cada uno con criterio. La suite de documentos pasa |
| 4 | Cumple | Criterios Given/When/Then con recuentos y salidas observables, con las lagunas de R1-04 |
| 5 | No cumple | R1-01 deja abierta una decisión que afecta al diseño (clasificador) |
| 6 | Cumple | `plan.md` completo, con los reparos R1-02, R1-03 y R1-08 |
| 7 | Cumple | Seis tareas con todos los campos. La suite no informa de requisitos ni criterios sin tarea |
| 8 | No cumple | R1-06 |
| 9 | Cumple | Cinco riesgos con su mitigación. Faltan los de R1-05 |
| 10 | Cumple con reparos | Tabla de los once principios. Los principios III, IV y V quedan cubiertos solo si se resuelve R1-01 (cuota de nube) |
| 11 | Cumple | `analysis.md` sin hallazgos CRITICAL o HIGH abiertos, aunque no detectó R1-01 ni R1-06 |
| 12 | Pendiente | Depende de esta revisión |
| 13 | Cumple con reparos | La autorización del 2026-12-18 consta con fecha, alcance (un carril, sin nube ni Internet, perfil, datos y raíz temporales, solo agregados) y exclusión de la política de producción. No cubre la sustitución de la persona por un agente (R1-01) ni un uso prolongado (R1-05) |

Comprobaciones específicas:

- Detener la sesión antes de FIX: viable (R1-02), con el mecanismo sin especificar.
- Oráculo fuera de los montajes: viable porque el agente solo ve `/work` y su hogar, pero sin prueba (R1-04).
- Decisiones en ausencia del responsable: la cobertura mantiene la de SPEC-008. El estado reanudable es compatible con V.1 y V.2. El clasificador agente incumple FR-002, el contrato de SPEC-008 y NFR-001 según su implementación (R1-01). Los tokens ausentes frente a cero son coherentes con SPEC-008.
- Plazos de 45 minutos y cuatro horas: comprobables solo con reloj inyectable, que no se especifica (R1-04).
- Trazabilidad: cada requisito y criterio tiene tarea, como confirma la suite.

### Limitaciones

No se ejecutó el motor local, la nube ni el ensayo, como ordena el encargo. La viabilidad se evaluó solo por lectura del código. La autorización del responsable se comprobó únicamente como texto fechado en `spec.md`. No se ha verificado cómo se concedió, y la conversación no es fuente de verdad. Ninguna de estas limitaciones bloquea la revisión, pero R1-01 exige una decisión del responsable.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-010
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y la Definition of Ready, incluida la autorización del responsable (criterio 13)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: los de la ronda 1 más el diff `f89bdd9..bb8841b`, `specs/constitution.md` (X.2, IX.3), `specs/008-revision-eficiente/contracts/ensayo.md`, `core/reasoning.py` (`decide`) y `tests/live_review.py` (`candidate`, `uniform`)
- Commit revisado: bb8841b294fb

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `bb8841b294fb`, árbol limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas |
| Diff `f89bdd9..bb8841b` de `spec.md`, `plan.md`, `tasks.md` e `index.md` | Contrastado con cada hallazgo de la ronda 1 |
| `core/reasoning.decide` frente a `candidate` y `uniform` | En QA con `audit` la vigente ya devuelve `high` con razón `audit`. La candidata y la uniforme solo actúan sobre la razón `review`, así que E y F son idénticas en las tres variantes. En C (peso 4, sin visual ni `qa >= 2`) la candidata equivale a la vigente. Difieren la candidata en A, B y D, y la uniforme en A a D |

### Estado de los hallazgos de la ronda 1

| Id | Estado | Evidencia |
| --- | --- | --- |
| R1-01 | Parcial: sigue abierto (R2-01, R2-02, R2-03) | FR-002 y AC-002 conservan «persona independiente», lo que corrige el MUST. La clasificación provisional por agente introduce de nuevo el conflicto con NFR-001 y la autorización, y no está en ningún requisito, criterio ni tarea verificable. T003 añade `reproduce` en Bubblewrap |
| R1-02 | Resuelto | `plan.md` T002 fija la parada dentro de `TrialOffice.finish` y T002 exige que el checkpoint no cambie tras `FAIL` y `QA_GATE` |
| R1-03 | Parcial (R2-04) | Atributos fijados para A a F y prueba de que candidata y vigente difieren en al menos dos familias (se cumple con A, B y D). Los planes y las filas E y F siguen sin diferencia efectiva |
| R1-04 | Resuelto con reparo menor (R2-06) | AC-005, T002 y T004 incorporan el reloj inyectado, y T002 la ausencia del oráculo en los montajes. La configuración se registra en la cabecera de `ensayo-estado.json`, pero T005 no la comprueba |
| R1-05 | Resuelto con reparos (R2-07) | Piloto, límite de 72 horas, cierre sin veredicto y estado conservado |
| R1-06 | Resuelto | SPEC-013 consta en la cabecera de `spec.md`, en `index.md` y en el plan |
| R1-07 | No resuelto en su forma (R2-05) | Las entradas obsoletas se reescribieron en lugar de marcarse como superadas |
| R1-08 | Resuelto | La aclaración y el plan fijan E como auditoría de un proyecto de plan y F como auditoría de un proyecto de vigilancia |
| R1-09 | Resuelto | La validación de T006 incluye el piloto, `live_review.py --local` y la suite de documentos. El contenido exigido del registro consta en la aceptación |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `spec.md` aclaración «FR-002 y AC-002 no cambian», NFR-001; `plan.md` Alternativas ("la nube como clasificadora queda excluido por la autorización") y Riesgos | SPEC-010-NFR-001, SPEC-010-FR-002 | El clasificador provisional es un «agente revisor independiente de contexto nuevo», la herramienta de revisión QA, es decir, un modelo de nube con cuota externa. NFR-001 (MUST) dice «no usar la nube» y la autorización del 2026-12-18 cubre «sin nube ni Internet». El plan excluye la nube como clasificadora y a la vez la usa. Lo decide el coordinador «en ausencia» del responsable: es una decisión no prevista y un consumo de cuota que X.2 y el criterio 13 reservan al responsable. El contrato de SPEC-008 pide una persona. La memoria del proyecto añade que no se usa cuota de nube sin permiso | Elegir una opción y reflejarla de forma coherente. O el clasificador provisional es un agente local (indicando cuál, sin ocupar el carril del ensayo), o el responsable autoriza expresamente por escrito el uso de la nube para esta clasificación y se corrigen NFR-001, el plan y la autorización. O el ensayo espera a la persona. Corregir la contradicción del plan |
| R2-02 | HIGH | `spec.md` aclaración «provisional», AC-006, `tasks.md` T003, T005, T006, `specs/index.md` (SPEC-004 depende de SPEC-010) | SPEC-010-FR-002, SPEC-010-FR-005, SPEC-010-AC-006 | La salvaguarda de que el veredicto es «provisional» y de que la especificación no pasa a `VERIFIED` hasta la confirmación humana solo existe como prosa de una aclaración. Ningún requisito, criterio ni tarea la exige. AC-006 describe un registro sin marca. La marca aparece en la implementación de T003 pero no en la aceptación de T003, T005 ni T006. Las seis tareas pueden cerrarse como `[x]` con revisiones `APPROVED`, y los estados de SPEC-010 y SPEC-004 se derivan de ellas. Nada impide que SPEC-004 cite una recomendación provisional ni que SPEC-010 se dé por verificada. El contrato de SPEC-008 exige una persona y no define una variante provisional | Añadir un criterio y una aceptación comprobable: el registro y el estado llevan la marca «provisional» y SPEC-004 no puede citar un veredicto provisional. Añadir una tarea o una condición de cierre explícita (confirmación o repetición por una persona) como requisito para `VERIFIED`, o modificar el contrato de SPEC-008 mediante la gestión de cambios |
| R2-03 | MEDIUM | `spec.md` aclaración (clasificadora provisional), `plan.md` T003 | SPEC-010-FR-002, SPEC-010-NFR-001 | Se afirma que el agente «recibe únicamente la vista ciega, la prueba de referencia y un asistente», pero un subagente con herramientas propias comparte el equipo con el directorio de datos temporal, donde están `ensayo-estado.json`, los recibos y la asignación de variantes. Nada impide leerlos, y entonces la clasificación deja de ser ciega. El contrato exige que la reproducción sea con Bubblewrap, y el agente no está sujeto a esa restricción salvo que `reproduce` sea su única vía | Definir el aislamiento: el agente solo dispone de un directorio con la vista ciega y `reproduce`, sin acceso al estado ni a los recibos, o la vista se pasa por texto sin herramientas del sistema de ficheros. Añadir una comprobación a T003 |
| R2-04 | MEDIUM | `spec.md` aclaración (atributos), `plan.md` T002 y T004, `core/reasoning.py:46`, `tests/live_review.py:46-64` | SPEC-010-FR-001, SPEC-010-FR-003 | Con el código actual E y F no distinguen variantes: la vigente ya devuelve `high` con razón `audit`, y candidata y uniforme solo cambian la razón `review`. C (peso 4) tampoco distingue la candidata. Los planes usan pesos 1, 2 y 3 sin visual, por lo que la candidata equivale a la vigente salvo que una tarea llegue a `qa >= 2`. Esas filas aportan ruido, no comparación, y 3 de las 6 familias no discriminan entre vigente y candidata | Declarar en el plan que E y F miden solo la estabilidad (mismo nivel) y que C y los planes solo discriminan la uniforme, o fijar atributos que activen la candidata (por ejemplo peso 5 en C y una tarea de plan con peso 5). Añadir una prueba que fije en qué filas difieren las variantes |
| R2-05 | LOW | `spec.md` aclaraciones de 2026-12-17 y 2026-12-18 | SPEC-010-NFR-001 | La ronda 1 pidió marcar las entradas obsoletas («El responsable ha excluido el uso de su motor local», «Los artefactos de las fases 1 a 6 están pendientes», la regla de clasificación por agente) como superadas, con su fecha. El commit las reescribió o borró. IX.3 prohíbe modificar documentos para ocultar decisiones anteriores. La frase «Sustituye a la exclusión anterior de esta sección» ya no tiene referente en el texto. Git conserva el historial, pero no el documento | Restituir las entradas con una nota «Superada el 2026-12-18 por…» en lugar de eliminarlas, o añadir una referencia al commit que las contiene |
| R2-06 | LOW | `tasks.md` T005, `plan.md` Rollback y Persistencia | SPEC-010-AC-005 | T005 asocia AC-005 pero su aceptación no comprueba que la configuración quede registrada en la cabecera antes de la primera medida, ni que una configuración distinta invalide el estado, ni el cierre por el límite de 72 horas con piloto. Además Rollback dice «borrar el directorio temporal» y la aclaración dice que no se borra hasta cerrar la especificación | Añadir esas tres comprobaciones a la aceptación de T005 y alinear Rollback con la aclaración |
| R2-07 | LOW | `spec.md` aclaración «Presupuesto», `plan.md` Rendimiento | SPEC-010-FR-004, SPEC-010-AC-006 | El piloto mide una revisión por variante y no los planes, que pueden durar hasta cuatro horas cada uno (24 planes). La proyección de 72 horas queda sin base para ellos. Con 360 revisiones es probable que el ensayo cierre siempre sin veredicto, lo que dejaría inalcanzable el criterio de éxito. El plan no lo reconoce como riesgo | Incluir un plan en el piloto, o reducir la cobertura con decisión del responsable, o registrar el riesgo y qué se hace si la proyección supera el límite |

### Criterios de la Definition of Ready

| # | Estado | Evidencia propia |
| --- | --- | --- |
| 1 | Cumple | Objetivos O1 y O2 con resultados observables |
| 2 | Cumple | Alcance y fuera de alcance delimitados |
| 3 | Cumple | 7 requisitos MUST con criterio. La suite de documentos pasa |
| 4 | Cumple con reparos | Given/When/Then observables y el reloj inyectado de AC-005. Falta un criterio sobre la marca «provisional» (R2-02) |
| 5 | No cumple | R2-01 y R2-02 dejan abierta una decisión de diseño y de autorización (quién clasifica y con qué cuota) |
| 6 | Cumple con reparos | `plan.md` completo. Reparos R2-04 y R2-06 |
| 7 | Cumple con reparos | Seis tareas con todos los campos. Las aceptaciones no cubren la marca provisional ni la configuración registrada |
| 8 | Cumple | SPEC-013 consta en la cabecera, en el índice y en el plan. Dependencias entre tareas sin ciclos |
| 9 | Cumple con reparos | Riesgos con mitigación. Falta el de duración de los planes (R2-07) |
| 10 | No cumple | III y X: la clasificación por agente de nube contradice NFR-001 y la autorización (R2-01) |
| 11 | Cumple con reparos | `analysis.md` sin hallazgos abiertos, pero no detecta R2-01 ni R2-02 |
| 12 | Pendiente | Depende de esta revisión |
| 13 | No cumple | La autorización del motor consta con fecha y alcance. No consta autorización para clasificar con un agente de nube ni para sustituir a la persona. Esas decisiones figuran como «tomadas en su ausencia» por el coordinador, lo que X.2 reserva al responsable |

### Comprobaciones específicas

- Clasificación provisional por agente y FR-002/AC-002: compatible solo si la persona confirma o repite la clasificación antes del cierre, y eso no está en los artefactos (R2-02).
- Contrato de SPEC-008: exige persona y reproducción en Bubblewrap. T003 añade la reproducción, pero la figura provisional es una desviación no formalizada del contrato (R2-01, R2-02).
- Constitución: la autorización del motor es válida para el consumo local. La clasificación por un agente de nube no queda cubierta por ella (R2-01).
- El «provisional» no impide formalmente que SPEC-004 cite el veredicto ni que SPEC-010 se dé por verificada, porque las tareas pueden cerrarse sin condición de confirmación (R2-02).

### Limitaciones

No se ejecutó el motor, la nube ni el ensayo. La viabilidad se evaluó por lectura del código y la autorización solo como texto fechado en `spec.md`. Si el responsable acepta explícitamente el uso de un agente de nube para la clasificación provisional, R2-01 se reduce a un ajuste de texto.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-18

- Especificación: SPEC-010
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y la Definition of Ready, incluida la autorización del responsable (criterio 13)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: los de la ronda 2 más el diff `bb8841b..0f7eb0f`, `specs/constitution.md` (IX.3, X.2), `specs/workflow.md` (estados), `specs/008-revision-eficiente/contracts/ensayo.md`, `specs/004-razonamiento-qa/spec/testing.md`, `core/reasoning.py`, `core/office.py` (`claim`, `finish`) y `tests/live_review.py` (`candidate`, `uniform`, `recommend`)
- Commit revisado: 0f7eb0fdd597

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `0f7eb0fdd597`, árbol limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas |
| Diff `bb8841b..0f7eb0f` | Solo artefactos de SPEC-010 y su informe |
| Números del análisis y del checklist frente a `spec.md` | 7 FR + 1 NFR, 9 AC, 6 tareas: coinciden. Los recuentos 360 revisiones y 24 planes siguen coincidiendo |
| `reasoning.decide` y `candidate`/`uniform` | En QA con `audit` la vigente ya da Alto, así que E y F son idénticas en las tres variantes (coherente con «controles inalterados»). La candidata solo actúa si `weight >= 5`, tarea visual o `qa >= 2` |
| `core/office.py` | `qa` se incrementa al pasar a FIX tras un `FAIL`. Una tarea sembrada con `qa=1` no cumple `qa >= 2` |

### Estado de los hallazgos de la ronda 2

| Id | Estado | Evidencia |
| --- | --- | --- |
| R2-01 | Resuelto | La clasificación provisional pasa a una sesión local con el motor autorizado, sin nube ni cuota externa, tras las medidas y bajo la reserva de SPEC-012. Es coherente con NFR-001 y con el alcance de la autorización. El plan excluye la nube y ya no la usa. Quedan reparos en R3-05 |
| R2-02 | Parcial (R3-02) | FR-007 y AC-009 existen y las tareas T003, T005 y T006 los asocian. T006 condiciona el cierre a la confirmación de una persona. Las aceptaciones de T003 y T005 no comprueban la marca |
| R2-03 | Parcial (R3-02) | La aclaración y el plan definen un directorio sin estado privado, asignación ni notas. Ninguna aceptación de T003 comprueba ese aislamiento |
| R2-04 | Resuelto con un defecto nuevo (R3-01) | E y F se declaran controles inalterados, y los planes pesan 3, 5 y 2. Es coherente con `decide`, y con el contrato de SPEC-008 porque E y F siguen siendo casos de auditoría. La fila D queda inconsistente |
| R2-05 | Parcial (R3-04) | Las entradas del 2026-12-17 se restituyen con su marca de superadas. La decisión de la ronda 2 (agente de nube) se reescribió sin conservarla |
| R2-06 | Resuelto | La aceptación de T005 cubre configuración registrada antes de empezar, invalidación por configuración distinta y límite de 72 horas. Rollback y Persistencia coinciden con la aclaración |
| R2-07 | Resuelto con reparo (R3-03) | El piloto incluye un plan de cada tipo en `spec.md`, T005 y T006 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | MEDIUM | `plan.md` T002 («`qa=1` en D») frente a `spec.md` aclaración («D tras dos vueltas (`qa` 2)») | SPEC-010-FR-001 | Incoherencia entre los artefactos. `candidate` exige `qa >= 2` (`HARD_TURNS`) y `qa` solo se incrementa tras un `FAIL`. Con `qa=1` la candidata equivale a la vigente en D, lo que contradice «la candidata solo difiere en A, B y D». La prueba exigida de que difieren en al menos dos familias no lo detecta, porque A y B bastan | Sembrar `qa=2` en D en el plan y en T001 o T002, y hacer que la prueba de diferencia compruebe las filas esperadas (A, B, D) y la igualdad en C, E y F |
| R3-02 | MEDIUM | `tasks.md` T003 (aceptación, línea 45) y T005 (aceptación, línea 73) | SPEC-010-FR-007, SPEC-010-AC-009, SPEC-010-FR-002 | AC-009 y el aislamiento de la clasificadora local solo aparecen en la implementación. Ninguna aceptación de T003 ni de T005 exige una prueba de que un veredicto con clasificación provisional lleve la marca y uno con clasificación por entrada estándar no, ni de que el directorio de la sesión provisional no contenga el estado privado, la asignación ni los recibos del revisor medido. Solo T006 (operativa) menciona la marca | Añadir a T003 y T005 aceptaciones comprobables con un `Office` simulado: marca presente o ausente según el origen de la clasificación, y listado del directorio de la sesión provisional sin esos archivos |
| R3-03 | LOW | `plan.md` Rendimiento («se mide en T006 con una revisión previa»), `spec.md` y T006 (piloto) | SPEC-010-FR-004 | El plan conserva la formulación anterior al piloto ampliado. Además no se aclara si el plan del piloto se mide para cada variante o solo para una, lo que cambia la proyección de 72 horas | Alinear Rendimiento con el piloto de revisión y plan, e indicar con cuántos planes se proyecta |
| R3-04 | LOW | `spec.md` aclaraciones | SPEC-010-NFR-001 | La ronda 2 señaló como incumplimiento la decisión de usar un agente de nube como clasificador provisional. La corrección la sustituyó sin conservarla como superada, a diferencia de lo hecho con las entradas del 2026-12-17 (IX.3). El historial solo consta en Git y en este informe | Añadir una línea «Superada el 2026-12-18» que recuerde esa decisión y su causa |
| R3-05 | LOW | `spec.md` FR-002, FR-007 y aclaración, `specs/008-revision-eficiente/contracts/ensayo.md` | SPEC-010-FR-002, SPEC-010-FR-007 | El contrato de SPEC-008 manda interrumpir sin recomendación si no hay revisor independiente. FR-007 admite un veredicto provisional sin tocar ese contrato, y la clasificadora es el mismo motor que mide, lo que limita su independencia. No consta si la autorización del 2026-12-18 se extiende expresamente a clasificar con el motor | Declarar en la aclaración que el veredicto provisional es informativo y equivale a «sin recomendación» para SPEC-004, y que la independencia es limitada. Pedir al responsable la confirmación expresa de este uso |

### Criterios de la Definition of Ready

| # | Estado | Evidencia propia |
| --- | --- | --- |
| 1 | Cumple | Objetivos O1 y O2 con resultados observables |
| 2 | Cumple | Alcance y fuera de alcance delimitados |
| 3 | Cumple | 7 FR y 1 NFR MUST con criterio. La suite de documentos pasa |
| 4 | Cumple con reparos | AC-009 es observable, pero ninguna prueba de las tareas lo ejerce (R3-02) |
| 5 | Cumple con reparos | Sin preguntas abiertas de diseño. La clasificación provisional queda decidida (R3-05) |
| 6 | Cumple con reparos | `plan.md` completo. R3-01 y R3-03 |
| 7 | Cumple con reparos | Seis tareas con todos los campos. Las aceptaciones de T003 y T005 son incompletas (R3-02) |
| 8 | Cumple | Cabecera, índice y plan coinciden. Sin ciclos |
| 9 | Cumple | Riesgos con mitigación, incluida la clasificación provisional |
| 10 | Cumple | III y X ya no entran en conflicto: sin nube ni cuota externa |
| 11 | Cumple | `analysis.md` sin hallazgos abiertos de gravedad CRITICAL o HIGH. No detecta R3-01 |
| 12 | Pendiente | Depende de esta revisión |
| 13 | Cumple con reparos | La autorización del motor consta con fecha y alcance. El uso del motor para la clasificación provisional entra en «sin nube» pero no se cita expresamente (R3-05) |

### Comprobaciones específicas

- Clasificación provisional local frente a NFR-001 y la autorización: compatible, porque es el mismo motor, sin nube, con un carril y bajo SPEC-012. Reparo de independencia en R3-05.
- FR-007 y AC-009: verificables como criterio de registro y de proceso. Cubiertos por T003, T005 y T006 en su campo de requisitos, pero sin aceptación de prueba en T003 y T005 (R3-02). El cierre de SPEC-010 lo impide T006 y la dependencia de SPEC-004 en `VERIFIED`.
- E y F como controles inalterados: coherentes con `decide` y con la tabla de casos de referencia. La fila D no lo es (R3-01).
- Aclaraciones históricas: las del 2026-12-17 se conservan. La de la ronda 2 no (R3-04).
- Números del análisis y del checklist: coinciden con `spec.md`.

### Limitaciones

No se ejecutó el motor, la nube ni el ensayo. La viabilidad se evaluó por lectura del código. La autorización se comprobó solo como texto fechado en `spec.md`.

- Veredicto: CHANGES_REQUESTED

## Ronda 4 · 2026-12-18

- Especificación: SPEC-010
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y la Definition of Ready
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: los de la ronda 3 más el diff `0f7eb0f..5f94e78`, `specs/workflow.md` (estados y transiciones) y `specs/definition-of-ready.md`
- Commit revisado: 5f94e789c1b0

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `5f94e789c1b0`, árbol limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas |
| Diff `0f7eb0f..5f94e78` | Solo `spec.md`, `plan.md`, `tasks.md` y este informe |
| Recuentos de `analysis.md` y del checklist | Coinciden con `spec.md` (7 FR, 1 NFR, 9 AC, 6 tareas) |

### Estado de los hallazgos de la ronda 3

| Id | Estado | Evidencia |
| --- | --- | --- |
| R3-01 | Resuelto | El plan siembra `qa=2` en D y el riesgo exige que la candidata difiera en A, B y D. Coherente con la aclaración. Queda un reparo menor de redacción (R4-01) |
| R3-02 | Resuelto con reparo | La implementación de T003 y T005 exige ahora las pruebas de marca «provisional» y de aislamiento del directorio. Las líneas de Aceptación no las repiten (R4-01) |
| R3-03 | Resuelto | Rendimiento alinea el piloto con una revisión por variante y un plan de cada tipo con la política vigente |
| R3-04 | Resuelto | La decisión superada consta en Alternativas del plan, con su causa (NFR-001). Basta para IX.3 |
| R3-05 | Resuelto | La aclaración declara el veredicto provisional solo informativo, sin sustituir a la persona y sin ser recomendación. FR-007, AC-009 y T006 impiden su cita por SPEC-004 y el paso a `VERIFIED` sin confirmación humana |

### Decisión sobre R3-05

Declarar el veredicto provisional como informativo basta sin pedir ahora confirmación. La especificación no puede llegar a `VERIFIED` sin la confirmación de una persona (FR-007, T006), y SPEC-004 depende de que SPEC-010 esté `VERIFIED`. La clasificación local usa el motor ya autorizado, sin nube ni cuota externa, así que cae dentro del alcance de la autorización (un carril, sin nube, bajo SPEC-012). No cambia la política de producción ni amplía permisos. La confirmación humana sigue siendo un requisito de cierre, no de `READY`.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R4-01 | LOW | `tasks.md` T002, T003 y T005 (Aceptación) | SPEC-010-FR-007, SPEC-010-AC-009, SPEC-010-FR-001 | La marca provisional y el aislamiento solo se exigen en el campo Implementación. T002 pide «al menos dos familias» en lugar de las filas A, B y D con igualdad en C, E y F | Al implementar, trasladar esas comprobaciones a la Aceptación. No bloquea `READY` |
| R4-02 | LOW | `tasks.md` T006 (Aceptación), `specs/workflow.md` transiciones | SPEC-010-FR-007 | Se pide que la especificación «permanezca en `IN_FINAL_REVIEW`» hasta la confirmación. Una decisión pendiente de una persona corresponde a `BLOCKED` con `- Bloqueo:`. La auditoría final solo aprueba tras la confirmación | Al llegar a T006, registrar el bloqueo según Bloqueos o esperar a la persona antes de pedir la auditoría final |

### Criterios de la Definition of Ready

| # | Estado | Evidencia propia |
| --- | --- | --- |
| 1 | Cumple | Objetivos O1 y O2 observables |
| 2 | Cumple | Alcance y fuera de alcance delimitados |
| 3 | Cumple | 8 requisitos MUST con criterio. La suite de documentos pasa |
| 4 | Cumple | Nueve criterios Given/When/Then observables, incluido AC-009 |
| 5 | Cumple | Sin preguntas abiertas de diseño. Suposiciones y decisiones tomadas registradas y la clasificación provisional acotada |
| 6 | Cumple | `plan.md` con todos los apartados |
| 7 | Cumple | Seis tareas con todos los campos. Reparo menor R4-01 |
| 8 | Cumple | Cabecera, índice y tareas coherentes, sin ciclos |
| 9 | Cumple | Riesgos con mitigación, incluidos duración, clasificadora provisional y equivalencia de la candidata |
| 10 | Cumple | Tabla de constitución completa. Sin nube ni cuota externa |
| 11 | Cumple | `analysis.md` sin hallazgos CRITICAL ni HIGH abiertos |
| 12 | Cumple con esta ronda | Con veredicto `APPROVED` sobre `5f94e789c1b0`, que contiene los artefactos actuales |
| 13 | Cumple | Autorización del motor con fecha y alcance. La clasificación local entra en ese alcance y la confirmación humana queda como condición de cierre |

### Dimensiones de la política de QA

- Cobertura y trazabilidad: ocho requisitos y nueve criterios con tarea.
- Seguridad, aislamiento y privacidad: oráculo fuera de los montajes, directorio de clasificación sin estado, solo agregados.
- Resiliencia: estado reanudable, plazos con reloj inyectado, límite de 72 horas.
- Compatibilidad: sin cambios en `core/`, CLI ni panel.
- Pruebas: motor y `Office` simulados con Bubblewrap real. Los reparos están en R4-01.

### Limitaciones

No se ejecutó el motor, la nube ni el ensayo. La viabilidad se evaluó por lectura del código y de los artefactos. La autorización se comprobó solo como texto fechado en `spec.md`.

- Veredicto: APPROVED

## Ronda 5 · 2026-12-18

- Especificación: SPEC-010
- Alcance: la gestión de cambios de la primera aclaración de `spec.md` (2026-12-18): reformulación de FR-005, AC-006 y el criterio de éxito para admitir el cierre sin veredicto por clasificación ciega imposible. Aclaración de SPEC-004 (cierre sin recomendación y cancelación). Coherencia con `tasks.md`, `index.md` y `docs/development/validation.md` («Ensayo real de QA (SPEC-010)»)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md` (Gestión de cambios, Estados, Discrepancias), `specs/qa-policy.md`, `specs/008-revision-eficiente/contracts/ensayo.md`, `specs/014-decision-ensayo-qa/spec.md`, `specs/004-razonamiento-qa/spec.md`, `specs/010-ensayo-real-revision/{spec,plan,tasks,analysis}.md`, `reviews/final-review.md`, `docs/development/{validation,testing}.md`, `specs/index.md`, el diff `9089ad7..844c7aa`. La auditoría final se leyó y se valoró, no se tomó como verdad
- Commit revisado: 844c7aae9df9

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `844c7aae9df9`, árbol limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 56 pruebas correctas |
| Diff `9089ad7..844c7aa` | Solo `spec.md`, `tasks.md`, `index.md`, `specs/004-razonamiento-qa/spec.md`, `testing.md` y `final-review.md`. Sin cambios de código ni de requisitos distintos de los tres textos declarados |
| Estados | Cabecera de SPEC-010 e índice dicen `IN_SPEC_REVIEW`, SPEC-004 sigue `READY` en ambos. Las tareas T001 a T006 siguen `[x]` y `VERIFIED`. Enlaces nuevos (`final-review.md`, `validation.md#ensayo-real-de-qa-spec-010`) resuelven y la suite de documentos pasa |

### Valoración

**(a) Adaptación legítima o rebajado.** Es una adaptación legítima, con una salvedad. El texto original se contradecía con otros documentos aprobados, no solo con AC-007: el contrato de SPEC-008 declara que un recibo que no se puede ocultar invalida la comparación, SPEC-014-FR-005 exige «cerrar sin veredicto» ante clasificación inválida, y la propia SPEC-010 prevé el cierre sin recomendación en «Escenarios de error» y en AC-007. Ningún requisito de comportamiento del ejecutor se relaja: FR-001 a FR-004, FR-006, FR-007 y NFR-001 no cambian, la cobertura completa sigue exigida, y el cierre admitido exige causa, cobertura y la declaración de que no es recomendación. La implementación no era incompleta: cumple el contrato de SPEC-008 y SPEC-014, y lo que falló fue el formato de los recibos del motor, que el contrato trata como invalidación. No se cumple el punto 4 de Discrepancias («no cambies un requisito para que coincida con una implementación incorrecta») porque la implementación no es incorrecta. La salvedad es el criterio de éxito (R5-01): ahí sí se redefine el éxito después de conocer el resultado.

**(b) ¿Solo `VERIFIED` con veredicto?** No. FR-007 y AC-009 solo condicionan el paso a `VERIFIED` cuando existe una clasificación provisional, y aquí no existe. FR-005 y AC-006 admiten ahora el cierre sin veredicto. Es coherente con SPEC-004: sus requisitos citan solo el veredicto `adoptar candidata` o `adoptar uniforme`, su AC-002 prevé SPEC-010 sin recomendación (`core/reasoning.py` intacto) y la dependencia es de verificación de la entrega, no de que exista evidencia. `VERIFIED` es honesto si se declara qué se verificó: el ejecutor, los casos y el cierre limpio, y no la evidencia que pedía el Problema. `BLOCKED` no encaja: no falta ninguna decisión ni dependencia para cerrar el trabajo de esta especificación, y mantenerla bloqueada a la espera de otra ronda dejaría congelada la entrega ya construida. Una tarea T007 de segunda ronda tampoco: exige cambiar el formato de recibo de SPEC-008 y SPEC-014 y consumir otra vez el motor, fuera del alcance y de la autorización actuales.

**Recomendación concreta.** Aprobar la reformulación y llevar SPEC-010 a `VERIFIED` tras repetir la auditoría final, con tres condiciones: separar en el criterio de éxito la entrega (cumplida) de la evidencia (no obtenida) y decir expresamente que no se alcanzó (R5-01); registrar en SPEC-004 la aclaración con fecha (R5-02); y abrir como especificación nueva y vinculada (tipo Funcionalidad, `Relacionadas: SPEC-010, SPEC-004, SPEC-008, SPEC-014`) la segunda ronda con recibos estructurados o clasificación por una persona, anotándola en `specs/roadmap.md`. SPEC-004 sigue `READY`, sin cancelación automática, a la espera de ella.

**(c) SPEC-004.** La declaración «SPEC-004 no puede citarlo» está en FR-005 y en el texto de SPEC-004 (casos límite, línea de cierre sin recomendación). SPEC-004 se mantiene `READY` y la cancelación queda en manos del responsable, como pide el workflow. Correcto en fondo. Reparos de forma en R5-02.

**(d) Coherencia de estados y enlaces.** Cabecera, índice y tareas coinciden. El salto de `IN_FINAL_REVIEW` a `IN_SPEC_REVIEW` no figura en la tabla de transiciones (R5-04). T006 no cambia y es defendible: su aceptación ya decía «el veredicto o el cierre sin recomendación» y el registro lo cumple, pero conviene que la trazabilidad de AC-006 lo diga (R5-04).

**(e) Requisitos huérfanos.** FR-007 y AC-009 son condicionales a un veredicto y por eso se cumplen por vacuidad, como declara la aclaración. No hay contradicción, pero ni FR-007 ni AC-009 lo dicen (R5-05). Un caso límite de «clasificación imposible» tampoco está nombrado en «Casos límite», que solo habla de «clasificación ausente» con código 1 (R5-05).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R5-01 | MEDIUM | `spec.md`, «Criterios de éxito», Objetivo O2 y Problema | SPEC-010-FR-005 | El criterio de éxito admite ahora como éxito un cierre sin evidencia, redefinido tras ver el resultado. El Problema («llevar el banco hasta una recomendación») y la Motivación no se han tocado y quedan sin cumplir, y el mismo texto califica de «éxito» un resultado que no aporta lo que SPEC-004 espera | Dividir el criterio: éxito de entrega (ejecutor, cobertura, cierre limpio y honesto) y objetivo de evidencia (recomendación), y declarar en la especificación que este último no se alcanzó con este motor y que lo cubrirá una especificación posterior. Anotarla en `roadmap.md` |
| R5-02 | MEDIUM | `specs/004-razonamiento-qa/spec.md`, línea de cierre sin recomendación; aclaraciones; «Cancelación» | SPEC-004-FR-002 | El cambio de SPEC-004 (cierre por clasificación imposible: sin cancelación propuesta y `READY` a la espera) se hizo en una línea sin entrada fechada en sus aclaraciones, que exige el paso 2 de Gestión de cambios. «Cancelación» sigue hablando solo de «conservar la política» y O3 igual | Añadir una aclaración con fecha en SPEC-004 con el motivo y la regla, y alinear «Cancelación» con ella. No exige devolverla a revisión: precisa un caso límite sin cambiar su requisito ni su regla de variante |
| R5-03 | LOW | `specs/010-ensayo-real-revision/analysis.md` | SPEC-010-FR-005 | Gestión de cambios, paso 5, pide repetir el análisis. `analysis.md` no se ha actualizado y su «Resultado» sigue siendo el de la primera revisión | Repetir el análisis o anotar en él la fecha y que cobertura y recuentos no cambian con la reformulación |
| R5-04 | LOW | `specs/index.md`, cabecera de `spec.md`, `tasks.md` T006 | SPEC-010-AC-006 | El estado pasó de `IN_FINAL_REVIEW` a `IN_SPEC_REVIEW` sin el paso intermedio `IN_PROGRESS` que prevé la tabla de estados tras un `CHANGES_REQUESTED` de la auditoría. T006 mantiene sus criterios sin mencionar que AC-006 cambió de texto | Registrar la transición como se hizo (con la gestión de cambios como motivo) en la aclaración y anotar en T006 que AC-006 se cubre con la nueva cláusula de cierre sin veredicto |
| R5-05 | LOW | `spec.md`, FR-005, FR-007, AC-009 y «Casos límite» | SPEC-010-FR-007, SPEC-010-AC-009 | FR-005 admite también el cierre por cobertura incompleta, pero el criterio de éxito solo el de clasificación imposible, y «Casos límite» no nombra este último. FR-007 y AC-009 no dicen que sin veredicto no hay nada que marcar | Añadir a «Casos límite» la clasificación imposible (cierre sin veredicto) y una frase en AC-009 («sin veredicto no hay clasificación que marcar») |

### Limitaciones

No ejecuté el motor ni el ensayo, ni abrí el estado privado ni los recibos, ni leí `.local/`. Las cifras de `validation.md` (186 de 186, 14 de 36, agregados) se contrastan solo por coherencia interna con el resto de documentos. Esta ronda revisa los tres textos reformulados y su coherencia, no repite la auditoría de código. Tras aprobarse la ronda, SPEC-010 debe volver por `READY` e `IN_PROGRESS` a una nueva auditoría final antes de `VERIFIED`. R5-01 y R5-02 deben corregirse antes del cierre. R5-03 a R5-05 pueden corregirse en el mismo commit.

- Veredicto: APPROVED
