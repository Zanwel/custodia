# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: artefactos de las fases 1 a 6
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `specs/008-revision-eficiente/` con `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `checklists/riesgos.md`, `research.md`, `contracts/ensayo.md` y `quickstart.md`. Contraste con `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/index.md`, `specs/004-razonamiento-qa/spec/testing.md`, `specs/007-productividad/{spec,plan,data-model}.md`, `docs/README.md`, `docs/architecture/{orchestration,reasoning}.md` y `docs/development/{setup,testing}.md`.
- Commit revisado: 960e74b0a718

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15` y `git diff --check 1d15f1d..960e74b0a718 -- specs/008-revision-eficiente` | Commit solicitado, árbol limpio al inicio y sin errores de formato. El informe concurrente de SPEC-007 es ajeno al alcance. |
| `./custodia test` con datos y raíz temporales | 253 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_docs.py`, recuentos de `analysis.md` y cruce manual con tareas y criterios | 31 pruebas superadas. Siete FR y un NFR, ocho criterios y cuatro tareas enlazadas sin ciclos. SPEC-007 sigue pendiente de verificación antes de implementar. |
| AC-001 a AC-004. Lectura de `brief`, `nudge`, `Office.execute`, `spec.context` y pruebas de integridad. Sonda con dos referencias iguales de más de 4500 caracteres y otra distinta | En la base aparece dos veces la primera y queda fuera la distinta. Una marca sintética de FIX entra en el encargo de QA por la nota. El plan identifica ambos puntos de intervención y distingue la reparación del recibo. |
| AC-005 y AC-008. Lectura de `Office.check_delivery`, `Office.finish`, `changed_review_files` y pruebas de copias, recuperación e integridad | Las diferencias se materializan antes del siguiente control y los adjuntos se preservan antes de repetir. La liberación propuesta es viable sin cambiar la validación del original ni la persistencia del reintento. |
| AC-006 y AC-007. Sondas sintéticas de `reasoning.decide` y `common.configured`, lectura de `core/providers.py`, `core/sandbox.py`, pruebas de razonamiento y contraste con la puntuación de SPEC-004 | Confirmados Bajo ordinario, Alto en auditoría compatible y delegación ante rechazo o ausencia de Bajo. Con perfil externo simulado vacío, el nivel fue automático aunque la configuración temporal declarase Bajo y Alto. Quedan los problemas de verificación indicados abajo. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `research.md:13`, `contracts/ensayo.md:5`, `tasks.md:58` | SPEC-008-FR-007, SPEC-008-AC-007 | En el caso B, tanto un FAIL que reproduce el reinicio al llegar a una hora como un FAIL por una preferencia estética dan el mismo dictamen sobre la misma entrega defectuosa. La referencia oculta clasifica la entrega. Para clasificar la reproducción, SPEC-004 exige contrastarla a ciegas. El recibo solo aporta el dictamen y texto libre (`core/sandbox.py:679`). Falta definir cómo recibe el banco esa verificación independiente antes de emitir su recomendación. Contar ambos como detecciones puede hacer ganar a la variante con rechazos sin fundamento. | Especificar quién o qué valida la reproducción sin conocer la variante, cómo se introduce el resultado verificado y qué ocurre cuando falta. Añadir a T004 una simulación de ambos FAIL sobre el mismo defecto que distinga detección y rechazo sin fundamento y compruebe el efecto en la recomendación. |
| R1-02 | MEDIUM | `contracts/ensayo.md:3`, `quickstart.md:5` | SPEC-008-FR-006, SPEC-008-FR-007 | La preparación remite a la configuración ordinaria bajo CUSTODIA_DATA. En modo explícito `core/common.py:179` obtiene los niveles del perfil de OpenCode en el entorno personal (`core/providers.py:16` y `:131`). Con solo el archivo temporal, las tres variantes pueden delegar en el motor y perder la comparación. | Precisar cómo se proporciona y valida el perfil temporal compatible, sin depender de un perfil personal implícito. Simular perfiles ausente e incompatible y comprobar que el banco evita recomendar variantes sin niveles comparables. |
| R1-03 | LOW | `research.md:5`, `plan.md:40` y `:48` | SPEC-008-FR-004, SPEC-008-FR-006 | La señal `qa` cuenta vueltas de la ronda actual. `Office.escalate` la reinicia al cuarto rechazo o al alcanzar otros límites (`core/office.py:2054-2060`). Una QA tras el siguiente FIX puede llevar cero y recibir la misma indicación y nivel que una revisión inicial. | Aclarar si se pretende medir la ronda o el ciclo completo y fijar un ejemplo tras recuperación para la pauta y la decisión experimental. |

### Limitaciones

La revisión evalúa la viabilidad y verificabilidad del diseño. `tests/live_review.py` se creará en T004, por lo que la simulación de la guía queda pendiente de implementación. No se usó inferencia real. Estas limitaciones propias de la fase 7 no impiden revisar los artefactos. R1-01 impide aprobar el diseño de la comparación.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-17

- Especificación: SPEC-008
- Alcance: artefactos de las fases 1 a 6 y resolución de R1-01 a R1-03
- Fecha: 2026-12-17
- Revisor: subagente de Codex independiente, mismo revisor de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: `specs/008-revision-eficiente/` con `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `research.md`, `quickstart.md`, `contracts/ensayo.md`, ambas listas de `checklists/` y la ronda 1 de `reviews/spec-review.md`. Mismas referencias normativas y técnicas de la ronda 1, con el índice actualizado.
- Commit revisado: 5836f4018ae2

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, `git diff --check 960e74b0a718..HEAD -- specs/008-revision-eficiente` | Commit solicitado, árbol limpio al inicio y sin errores de formato. Sin cambios en normas, código ni pruebas respecto de la ronda 1. |
| `./custodia test`, `python3 -m unittest discover -s tests -p test_docs.py` y recuentos de `analysis.md`, con raíz y datos temporales | 253 pruebas y 31 comprobaciones documentales superadas. Ocho requisitos, ocho criterios y cuatro tareas con cobertura completa y sin ciclos. |
| Lectura cruzada de los criterios, las tareas y los puntos de intervención de `core/office.py` | AC-001 a AC-005 y AC-008 conservan las garantías de la primera ronda. El reinicio de `qa` en `Office.escalate` concuerda con la pauta de T002 y el caso de T004. |
| AC-006. Sonda Python con HOME temporal fijado antes de importar `core`, proveedor sintético y `common.configured` | `providers.OPENCODE` apuntó al hogar temporal. Perfil ausente o modelo distinto dieron niveles vacíos. Los perfiles con Bajo, Alto o ambos resolvieron exactamente lo declarado. Se comprobó la delegación de `reasoning.decide` ante rechazo. |
| AC-007. Contraste del contrato con el caso B de SPEC-004 y comprobación en memoria de las dos permutaciones de un par de respuestas sintéticas | En ambos órdenes se conservó la correspondencia privada entre variante y clasificación. Las reglas distinguen una detección de un rechazo sin fundamento y excluyen la recomendación si falta una respuesta o la comparación pierde validez. |

### Hallazgos

- R1-01 corregido. El contrato identifica a la persona independiente, el procedimiento ciego, las entradas admitidas y los motivos de invalidación. AC-007 y T004 cubren los dos rechazos del mismo caso.
- R1-02 corregido. El perfil temporal, la comprobación de los niveles y el tratamiento de incompatibilidades quedan definidos en el contrato y la guía de ensayo.
- R1-03 corregido. El plan distingue las vueltas de la ronda vigente del coste acumulado. Se concreta el nivel de una tarea de peso 4 sin componente visual tras recuperación.

Sin hallazgos nuevos.

### Limitaciones

La simulación completa depende del banco previsto en T004. No se usó inferencia real. Estas comprobaciones corresponden a la implementación y al ensayo opcional. SPEC-007 figura en READY y debe verificarse antes de implementar SPEC-008. Ninguna de estas condiciones impide aprobar los artefactos de diseño.

- Veredicto: APPROVED

## Ronda 3 · 2026-12-17

- Especificación: SPEC-008
- Alcance: cambio de alcance de FR-007 (el ejecutor del ensayo real pasa a SPEC-010): `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `research.md`, `contracts/ensayo.md`, `quickstart.md`, el borrador `specs/010-ensayo-real-revision/spec.md` y su fila en `specs/index.md`
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: los indicados en el alcance, más `docs/development/testing.md` y `docs/development/validation.md` (tocados por el mismo commit), las rondas 1 y 2 de este informe, `reviews/T004-review.md` (solo para contrastar el cambio de alcance), `tests/live_review.py` (solo `local_checks` y `main`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/definition-of-done.md` y las plantillas de `specs/templates/`
- Commit revisado: 7cd08daa5664

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 7cd08daa5664 y el árbol está limpio al empezar. Se revisó en el propio árbol, sin worktree. |
| `git diff a498d9c..7cd08daa5664` | 11 archivos: spec.md, plan.md, tasks.md, analysis.md, research.md, contrato, quickstart, `testing.md`, `validation.md`, el borrador SPEC-010 y el índice. No toca `core/`, `tests/` ni los archivos de T001 a T003. |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` en directorios temporales nuevos | 337 pruebas superadas, incluidas las comprobaciones documentales de `test_docs.py` (enlaces a SPEC-010, índice, cabecera y formato del borrador, cobertura de SPEC-008). |
| Búsqueda de referencias al ensayo real, `--local`, «opcional» y SPEC-010 en `specs/` y `docs/` (sin las revisiones históricas) | El contrato (línea 3), el plan (sección Experimento), la investigación, la guía de comprobación (paso 2 y resultado), T004, `testing.md` y `validation.md` remiten a SPEC-010. Quedan sin acotar `quickstart.md:5` y la sección de validación ciega del contrato (R3-02, R3-04). |
| Contraste del cambio con `tests/live_review.py` (`local_checks`, `main`) | `--local` valida entorno temporal, perfil de loopback sin enlaces, niveles, `motor.json`, `providers.OPENCODE`, disponibilidad y ocupación, y cierra siempre con 1 declarando que el recorrido no está implementado. Es coherente con el contrato y con FR-007 acotado. No existe lectura por entrada estándar ni ejecutor, como declaran `spec.md:34` y `testing.md`. |
| Gestión de cambios (`workflow.md`, pasos 1 a 7) | Aclaración con fecha, motivo, artefactos afectados y decisión del responsable (`spec.md:104`). Especificación vinculada creada (SPEC-010, en `Relacionadas` de ambas). Plan, tareas y análisis actualizados (ronda 3 de `analysis.md`). Estado `IN_SPEC_REVIEW` en `spec.md` e índice, en el mismo commit. T001 a T003 siguen `VERIFIED`: el cambio no toca sus requisitos, archivos ni criterios. T004 sigue `IN_PROGRESS`. Faltan el criterio del nuevo apartado de FR-007 (R3-01) y el registro de las aprobaciones afectadas (R3-05). |
| Borrador SPEC-010 frente a `templates/spec-template.md` | Cabecera y secciones del formato, estado `DRAFT`, dependencia de SPEC-008, requisitos con prioridad y cuatro criterios Given/When/Then con su requisito. La aclaración declara las fases 1 a 6 pendientes y la necesidad de autorización expresa. No se presenta como aprobado. |
| Garantías (constitución III, IV, V, VI, VIII.5, IX.3 y NFR-001) | NFR-001, AC-008 y las invariantes de SPEC-008 no cambian. El cambio no activa política, no consume cuota ni abre conexiones. Nada se oculta: la aclaración conserva la historia, el informe de T004 sigue intacto y los documentos de `docs/` declaran el límite («no se ha ejecutado»). Sin debilitamiento de garantías. |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R1-01 a R1-03 | Corregidos en la ronda 2. El cambio de alcance no los reabre: el contrato conserva la validación ciega, el perfil temporal y el reinicio de la señal `qa` para la simulación. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | HIGH | `spec.md:58`, `spec.md:90`, `spec.md:104`, `tasks.md:59` | SPEC-008-FR-007, SPEC-008-AC-007 | El FR-007 reformulado añade una obligación MUST nueva: «comprobar las condiciones de la entrada local antes de cualquier ensayo real». Ningún criterio la observa. AC-007 solo cubre la matriz sintética, la recomendación y la ausencia de clasificación o perfil comparable. AC-006 trata la degradación de niveles, no `--local`. La aceptación de T004 tampoco menciona la entrada local. La aclaración afirma que AC-006 y AC-007 «no cambian porque ya se verifican con una matriz sintética», lo que no alcanza a la cláusula añadida. Un MUST sin criterio observable incumple los criterios 3 y 4 de la Definition of Ready. El comportamiento existe en el código y en las pruebas de T004, pero no está trazado en la especificación. | Añadir un criterio (por ejemplo AC-009, o ampliar AC-007) con una observación concreta: Given un entorno no temporal, un perfil ausente, enlazado o incompatible, un motor ocupado o todas las condiciones válidas, When se ejecuta `--local`, Then el código de salida es 1, no se emite recomendación y el mensaje declara que el recorrido real no está implementado. Asociarlo a FR-007, incluirlo en los criterios y la aceptación de T004, y repetir el recuento de `analysis.md`. |
| R3-02 | MEDIUM | `contracts/ensayo.md:11-15`, `research.md:11`, `spec.md:34` | SPEC-008-FR-007 | La sección «Validación ciega de los rechazos» del contrato sigue describiendo como entregable el flujo real: una persona revisora independiente, reproducción en copia limpia con Bubblewrap y lectura de las respuestas en entrada estándar. `spec.md:34` y `testing.md` sitúan esa lectura en SPEC-010 y el código no la tiene. La nota de la línea 3 del contrato solo remite a SPEC-010 el «recorrido con inferencia real», sin marcar qué parte de esta sección es el modelo de puntuación (que SPEC-008 entrega, con respuestas prefijadas y permutación reproducible) y cuál el procedimiento humano (que pasa a SPEC-010). El párrafo de decisión de `research.md` (sesión limpia por caso, planes completos desde copias, plazos) tampoco distingue qué puede comprobar T004. Un implementador o un revisor de T004 puede exigir de nuevo lo que se ha sacado del alcance. | Marcar en el contrato qué reglas verifica la simulación de SPEC-008 (anonimato, permutación privada, respuestas admitidas, invalidación, efecto en la recomendación) y que la presentación a la persona, la reproducción en Bubblewrap y la lectura por entrada estándar son responsabilidad de SPEC-010. Aplicar la misma distinción en `research.md`. |
| R3-03 | MEDIUM | `quickstart.md:11`, `specs/010-ensayo-real-revision/spec.md:29-86` | SPEC-010-FR-001, SPEC-010-FR-002, SPEC-010-FR-003 | El traspaso a SPEC-010 pierde exigencias del ensayo real que antes constaban en los artefactos de SPEC-008 y que el borrador no recoge: un solo carril, 45 minutos por revisión y cuatro horas por plan completo, registro de la configuración fija antes de empezar, reproducción de cada rechazo por la persona en Bubblewrap, oráculo fuera del repositorio gestionado y de los montajes, cobertura completa (casos A a F con ambos controles, tres rondas de referencia más una de casos nuevos, planes manual y SDD) y autorización expresa por ensayo. SPEC-010 solo conserva la rotación, las tres repeticiones, la clasificación ciega y el cierre por motor ocupado. Mientras sigue `DRAFT` es subsanable, pero hoy esas exigencias no figuran en ninguna parte con trazabilidad (principio IX). | Añadir a SPEC-010 una sección o aclaración de requisitos heredados que enumere esas exigencias y enlace el contrato, la investigación y SPEC-004 como fuente, o conservarlas en el quickstart de SPEC-008 marcadas como «previstas para SPEC-010». No es necesario escribir ahora los criterios definitivos. |
| R3-04 | LOW | `quickstart.md:5`, `spec.md:24`, `plan.md:5` | SPEC-008-FR-007 | Quedan referencias sin acotar. `quickstart.md:5` aún dice que el motor local «solo se necesita para el ensayo opcional» y pide una persona independiente para clasificar los rechazos, algo que `--local` ya no requiere. Los Objetivos de `spec.md` y el resumen técnico del plan hablan de «comparar esfuerzos de razonamiento con controles de calidad» sin indicar que en SPEC-008 la comparación es simulada y que la evidencia real queda para SPEC-010. | Reescribir la frase del quickstart: el motor local y la persona clasificadora se necesitan en SPEC-010, y aquí solo se validan condiciones. Precisar en Objetivos y en el resumen técnico que la comparación es sobre matrices simuladas. |
| R3-05 | LOW | `spec.md:104` | SPEC-008-FR-007 | El paso 3 de la gestión de cambios y `qa-policy.md` (Invalidación) piden documentar qué aprobaciones se ven afectadas y por qué. La aclaración no lo dice. De hecho queda invalidada la aprobación de la ronda 2 sobre el commit 5836f4018ae2 (por eso la vuelta a `IN_SPEC_REVIEW`). T001 a T003 siguen vigentes, porque el cambio no toca sus requisitos, archivos ni criterios. T004 sigue `IN_PROGRESS` con su revisión `CHANGES_REQUESTED`, cuyo hallazgo R2-02 resuelve este cambio. Hoy hay que deducirlo del diff. | Añadir una frase a la aclaración con esas tres conclusiones. |

### Limitaciones

No se usó inferencia real, no se abrieron conexiones y no se leyeron `.local/` ni archivos ignorados por Git. No se puede comprobar en los artefactos la decisión del responsable que cita la aclaración de `spec.md:104`: se toma como declarada y constan en ella su fecha y su motivo. No se revisó el código de T004 más allá de contrastar `--local` con el cambio de alcance. Los hallazgos R2-01, R2-03 y R2-04 de la revisión de T004 pertenecen a esa tarea y no se evalúan aquí. R3-01 bloquea la aceptación. R3-02 a R3-05 deberían corregirse en la misma vuelta, porque afectan a los mismos artefactos. La aprobación del borrador SPEC-010 no se pide: es un `DRAFT` pendiente de sus propias fases y se revisará cuando llegue a `IN_SPEC_REVIEW`.

- Veredicto: CHANGES_REQUESTED

## Ronda 4 · 2026-12-17

- Especificación: SPEC-008
- Alcance: corrección de la ronda 3 (R3-01 a R3-05) y reevaluación del cambio de alcance de FR-007 (el ejecutor del ensayo real pasa a SPEC-010): `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `research.md`, `contracts/ensayo.md`, `quickstart.md`, el borrador `specs/010-ensayo-real-revision/spec.md` y su fila en `specs/index.md`
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: los indicados en el alcance, más `checklists/requirements.md`, `checklists/riesgos.md`, `docs/development/testing.md`, `docs/development/validation.md`, las rondas 1 a 3 de este informe, `reviews/T004-review.md` (solo para contrastar el cambio de alcance), `tests/live_review.py`, `tests/test_review_cost.py`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md` y `specs/templates/review-template.md`
- Commit revisado: b782f106ab3f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es b782f106ab3f y el árbol está limpio al empezar y al terminar. Se revisó en el propio árbol, sin worktree. |
| `git diff 7cd08daa5664..b782f106ab3f` y `git diff --check` | Ocho archivos: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `contracts/ensayo.md`, `quickstart.md`, el borrador SPEC-010 y este informe. Sin errores de formato. No toca `core/`, `tests/` ni los archivos de T001 a T003. |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` en directorios temporales nuevos | 337 pruebas superadas, incluidas las de `test_docs.py` (31, repetidas por separado) y las de `test_review_cost.py` (40, repetidas por separado). |
| Recuentos del cruce de `analysis.md` (`grep -c` sobre `spec.md` y `tasks.md`) | 7 FR, 1 NFR, 9 AC y 4 tareas. Coinciden con la tabla de cobertura (8 requisitos, 9 criterios con tarea, 0 de 4 tareas sin requisitos o criterios). AC-009 está asociado a FR-007 y figura en los criterios y en la aceptación de T004. |
| AC-009 frente a `tests/live_review.py` (`temporary`, `local_environment`, `local_checks`, `engine_probe`, `main`) y `tests/test_review_cost.py` (`Entry`, `LocalConditions`) | Cumplido. Sin opción, con ambas y con una opción desconocida `main` devuelve 2 sin conexiones (`Entry`, con `socket.connect` bloqueado). Con entorno temporal, perfil de loopback válido, `motor.json` adaptativo y motor simulado (inyección de `probe`) devuelve 1 y declara «NO ESTÁ IMPLEMENTADO», con `socket.connect` bloqueado (`test_a_valid_local_environment_still_ends_without_a_recommendation`). Hogar real, datos o raíz fuera del temporal, `HOME` indefinido, perfil enlazado, perfil ausente o incompatible, motor ocupado, no disponible o con otro perfil y configuración no adaptativa o con `auto` lanzan `Interrupted`, que `main` convierte en 1 sin recomendación. |
| Ejecución propia de `PYTHONPATH=. python3 tests/live_review.py` con HOME, datos y raíz temporales | `--simulate`: código 0, tabla en español, «adoptar candidata» y aviso de que no es evidencia de rendimiento real. `--local` sin `motor.json`: 1 y «Ensayo cerrado sin recomendación». Sin opción: 2. `--simulate --local`: 2. |
| Lectura de `contracts/ensayo.md`, `research.md`, `quickstart.md` y `plan.md` tras la corrección | La nota añadida al apartado de validación ciega distingue lo que verifica la simulación (permutación reproducible, respuestas inyectadas, ocultación de la variante, interrupciones) de lo que pasa a SPEC-010 (persona clasificadora, reproducción en Bubblewrap, lectura por entrada estándar). `quickstart.md` y el resumen técnico del plan están acotados. Quedan residuos menores (R4-01, R4-02). |
| Gestión de cambios (`workflow.md`), estados e índice | Aclaración fechada con motivo, decisión del responsable, artefactos acotados, aprobaciones afectadas (la ronda 2 sobre 5836f4018ae2 queda invalidada, T001 a T003 siguen vigentes, T004 sigue en `IN_PROGRESS`) y ausencia de autorización adicional. SPEC-010 vinculada en `Relacionadas` de ambas. `spec.md` e índice en `IN_SPEC_REVIEW` y SPEC-010 en `DRAFT`. T001 a T003 no cambian de requisitos, criterios ni archivos, así que su aprobación sigue vigente (`qa-policy.md`, Invalidación). El análisis refleja los 9 criterios. |
| Constitución y garantías | NFR-001, AC-008 y las invariantes no cambian. `--local` no abre conexiones, no interviene en el servicio, no usa la nube y no consume cuota. Las exigencias de aislamiento del ensayo real (Bubblewrap, oráculo fuera de los montajes, un carril, plazos, configuración fija, cobertura completa) pasan a SPEC-010 con requisito y criterio propios. No se activa ninguna política (la recomendación sigue sin activar nada). La historia no se oculta: la aclaración conserva el cambio, las rondas 1 a 3 y la revisión de T004 están intactas y `testing.md` y `validation.md` declaran que el ensayo real no se ha ejecutado. |
| Borrador SPEC-010 frente a `templates/spec-template.md` y a `workflow.md` (Formatos) | Cabecera con identificador, estado `DRAFT`, tipo, fecha, dependencia de SPEC-008 y relacionadas. Requisitos con prioridad y criterios Given/When/Then con su requisito. Declara las fases 1 a 6 pendientes y la necesidad de autorización expresa del responsable. No se presenta como aprobado y su fila del índice está en `DRAFT` sin revisión. `test_docs.py` lo valida. |
| Privacidad | `grep` sin rutas personales, correos, tokens ni identificadores de sesión en `specs/008-revision-eficiente` ni `specs/010-ensayo-real-revision`. |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R3-01 | Corregido. AC-009 observa FR-007 con entornos válido e inválido, código 1, ausencia de recomendación y de conexiones, declaración de recorrido no implementado y código 2 sin opción o con ambas. Está en `tasks.md` (criterios y aceptación de T004) y en el recuento de `analysis.md`. Lo respaldan las pruebas indicadas arriba. |
| R3-02 | Corregido. La nota del contrato separa la simulación (SPEC-008) de la persona clasificadora, la reproducción en Bubblewrap y la lectura por entrada estándar (SPEC-010). `research.md` conserva la frase de la ronda 3 que remite el ejecutor a SPEC-010 y entrega a SPEC-008 la puntuación, la regla de decisión y la simulación. Suficiente. |
| R3-03 | Corregido en lo esencial. SPEC-010 recoge FR-004 con AC-005 (carril, plazos, configuración fija, oráculo fuera de los montajes y cobertura completa) y la aclaración remite al contrato y al quickstart. Quedan detalles propios de un borrador (R4-03). |
| R3-04 | Corregido en lo esencial. `quickstart.md`, los Objetivos de `spec.md` y el resumen del plan están acotados. Quedan frases sueltas (R4-01). |
| R3-05 | Corregido. La aclaración nombra la aprobación invalidada, la vigencia de T001 a T003 y el estado de T004. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R4-01 | LOW | `spec.md:114`, `checklists/riesgos.md:5` | SPEC-008-FR-007 | Quedan dos frases sin acotar tras el cambio. El criterio de éxito «La ventaja en calidad o velocidad requiere el ensayo comparativo» sugiere que SPEC-008 debe producirla, cuando ahora solo la simulación pertenece a esta especificación. CHK-003 de `riesgos.md` («reserva la inferencia real a un motor libre») describe un ensayo real que SPEC-008 ya no ejecuta. No afecta a la aceptación: los requisitos, los criterios y la aclaración fijan el alcance. | Reformular ambas frases indicando que la ventaja real se medirá en SPEC-010 y que SPEC-008 solo valida condiciones. Es una aclaración que no cambia requisitos ni criterios, por lo que no invalida esta aprobación. |
| R4-02 | LOW | `quickstart.md:12-14`, `tasks.md:60`, `spec.md:94` | SPEC-008-FR-007, SPEC-008-AC-009 | El «Resultado esperado» del quickstart cita solo AC-006 y AC-007, y la validación de T004 no enumera las comprobaciones de `--local` (entorno válido e inválido, código 2). El paso 2 del quickstart pide un motor local real, mientras que AC-009 se verifica de forma automática con un motor simulado. AC-009 enumera un subconjunto de las condiciones (no cita perfil ausente, `motor.json` no adaptativo ni modelo no anunciado) y «en ambos casos» es ambiguo. Las pruebas cubren todo, por lo que la deficiencia es de trazabilidad textual. | Añadir AC-009 al resultado esperado y a la validación de T004, indicar que la comprobación automática usa un motor simulado y que el paso 2 es manual, y sustituir «en ambos casos» por «en cada caso». |
| R4-03 | LOW | `specs/010-ensayo-real-revision/spec.md:49`, `:72-74` | SPEC-010-FR-002, SPEC-010-FR-004 | En el borrador, la reproducción de cada rechazo por la persona clasificadora en una copia limpia con Bubblewrap, que el contrato sitúa ahora en SPEC-010, no figura en ningún requisito ni en el alcance. FR-004 reúne cinco obligaciones (carril, plazos, configuración, oráculo y cobertura) bajo un único criterio. AC-005 aparece antes de AC-004, con líneas en blanco irregulares. | Al redactar las fases 1 a 6 de SPEC-010, incluir la reproducción en Bubblewrap en FR-002 o en un requisito propio, repartir FR-004 en requisitos o criterios observables y ordenar los identificadores. No bloquea: SPEC-010 sigue en `DRAFT` y no se aprueba aquí. |

### Limitaciones

No se usó inferencia real, no se abrieron conexiones externas y no se leyeron `.local/` ni archivos ignorados por Git. La decisión del responsable que cita la aclaración de `spec.md` se toma como declarada, con su fecha y motivo. No se evalúa el código de T004 más allá de contrastar `--local` con AC-009: los hallazgos de `reviews/T004-review.md` se resuelven en su propia ronda de tarea. Esta aprobación cubre solo los artefactos de SPEC-008 del commit revisado. El borrador de SPEC-010 se revisó únicamente en su formato y en que no se presente como aprobado: su aprobación se pedirá al llegar a `IN_SPEC_REVIEW`. Los tres hallazgos son LOW, no impiden aprobar y pueden corregirse con aclaraciones que no cambian requisitos ni criterios, o aceptarse como deuda. Según `definition-of-ready.md` (criterio 13) siguen siendo necesarias, antes de pasar a `READY`, las autorizaciones registradas, que constan en las aclaraciones de `spec.md`.

- Veredicto: APPROVED
