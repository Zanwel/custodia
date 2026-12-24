# Revisión · SPEC-035 · T003

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T003, con FR-001, FR-003, FR-008, FR-009, FR-012, NFR-001, AC-006, AC-007 y AC-010 en la parte que corresponde a la tarea. Incluye las correcciones de los hallazgos R1-01 a R1-05 de la revisión de T002. Commit de la tarea: 830edfaeb948
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/035-fallos-completos/` (`spec.md`, `plan.md`, `tasks.md`, `quickstart.md`, `reviews/T001-review.md` y `reviews/T002-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/office.py`, `core/sandbox.py`, `core/stream.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md` y `docs/development/validation.md`
- Commit revisado: 9620ce560528

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `9620ce560528` y árbol limpio. Desde 830edfaeb948 solo cambian campos administrativos de `tasks.md`. Las pruebas se ejecutaron en un worktree temporal del commit |
| Suite completa, repartida por módulos en seis procesos | 811 pruebas, 0 fallos, 2 omitidas |
| AC-007. Ensayo de `quickstart.md` con el guion sin cambios y el modelo `muse-glimmer-1.5-30b`: 5 sesiones de corrección y 5 de desarrollo | **Corrección, 3 de 5. Desarrollo, 3 de 5.** El criterio pide 4 de 5 en cada caso (R1-01) |
| AC-006, FR-008 y FR-009. 28.080 textos: encargo y 12 tipos de continuación en todas las combinaciones de fase, modo, auditoría, origen del comando, duración, evidencia reutilizable, red y visión | Desarrollo y corrección con comando incluyen una vez cada parte de FR-008. La revisión ordinaria con comando incluye una vez cada parte de FR-009. Los demás no incluyen ninguna y son idénticos a los de c4e4306 |
| Resumen que recibe la corrección del ensayo, con el código anterior a T001 y con el actual | Antes, las últimas líneas del registro, sin ningún nombre. Ahora, el recuento y las ocho pruebas, como dice el registro de validación |
| R1-05 de T002. `sandbox.check` con Bubblewrap real, límites reducidos y 11 casos, con la marca de inicio y sin ella | Corregido. Los dos límites dan un corte por tiempo aunque falte la marca. La inactividad sin marca, un aislamiento que no arranca y uno colgado siguen siendo un fallo técnico |
| R1-01 de T002 | Corregido. `plan.md` y `recovery.md` recogen la excepción, y el comportamiento coincide |
| R1-02 de T002. Registros de Playwright con 999 a 1500 fallos, con inestables y sin ellas | Corregido con más de 1000 fallos y sin inestables. Queda un caso distinto (R1-03) |
| R1-03 y R1-04 de T002 | Corregidos. La prueba falla si `last_line` conserva los colores, y el diagrama recoge el resultado claro |
| 18 variantes defectuosas del código de la tarea | Las pruebas detectan 14 (R1-02) |
| AC-010 y NFR-001. Diff de la tarea | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración |
| FR-012. Documentación | `orchestration.md` y `recovery.md` describen los textos y los límites vigentes |
| `python3 tests/vigencia.py` | Los candidatos son los que cita 9620ce560528. Los cambios de 830edfaeb948 en lo que produjeron T001 y T002 aplican apuntes de sus revisiones y se examinaron en esta ronda |
| `ruff check core tests` | 14 avisos, los mismos que registró la revisión de T001 |
| Privacidad del diff y de los mensajes de los commits | Sin rutas personales, tokens ni identificadores de sesión |

Sesiones incorrectas del ensayo:

| Caso | Resultado | Qué ocurrió |
| --- | --- | --- |
| Corrección, tercera | `RETRY` | OpenCode terminó con código 143 a los 2 min 24 s. No se conservó su registro y no se conoce la causa |
| Corrección, quinta | `STOP` | Lanzó el comando completo, de unos 800 s, para reproducir el fallo. OpenCode lo pasó a segundo plano a los 120 s. El agente leyó las ocho pruebas y sus reglas, anotó que debía corregirlas al terminar la suite y esperó hasta el corte de 400 s sin corregir ninguna |
| Desarrollo, segunda | `SILENT` | Actualizó la suite de navegador y las pruebas pasaban, pero añadió etiquetas de cierre sobrantes tras el recibo |
| Desarrollo, tercera | `OK` con la suite rota | Ejecutó los casos `ticket` y `carrito`, los vio fallar y no los actualizó. Lo justificó con que el criterio prevalece sobre las decisiones anteriores y lo dejó para una revisión posterior |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:942`, `docs/development/validation.md:455` | SPEC-035-AC-007 | El ensayo no alcanza el mínimo en una ejecución independiente: 3 de 5 en corrección y 3 de 5 en desarrollo, frente a 5 de 5 y 4 de 5 en el registro. Dos de los cuatro fallos tienen relación con el encargo. En desarrollo, el texto manda ejecutar las pruebas que puede romper el cambio, pero no dice qué hacer si fallan. Es el mismo fallo que el registro de validación describe en su sesión incorrecta. En corrección, el texto solo evita el comando completo «si dura 10 minutos o más», dato que el agente desconoce, y pide esperar a las suites en segundo plano. Nada indica que las pruebas enumeradas basten para reproducir el fallo | Decir en el encargo que las pruebas que rompe el cambio deben quedar corregidas o actualizadas, y que una corrección con enumeración reproduce esas pruebas en lugar del comando completo. Averiguar la causa del código 143. Repetir las 10 sesiones y registrar todas las series, también esta. Si se concluye que cinco sesiones no bastan para medirlo, cambiar el criterio con la gestión de cambios |
| R1-02 | MEDIUM | `tests/test_review_first.py:373`, `tests/test_review_first.py:375` | SPEC-035-FR-008, SPEC-035-FR-009 | Las pruebas no protegen tres partes obligatorias de los textos. Siguen pasando si se borra «si las pide el criterio o puede romperlas tu cambio, ejecútalas tú», si se borra solo la condición del cambio y si se borra «salvo que ese comando incluya la completa». Tampoco falla ninguna si `check` trata como comando ejecutado un fallo del aislamiento sin marca (`core/sandbox.py:1065`). El comportamiento actual es correcto en los cuatro casos, comprobado aparte | Añadir esas frases a `ONLY` y `SCOPE`, y un caso de inactividad sin marca que siga siendo un fallo técnico |
| R1-03 | LOW | `core/office.py:2367` | SPEC-035-FR-004 | El historial deduce «al menos» del número de pruebas, no de si se dejó alguna sin leer. Con 1500 fallos leídos y 10 inestables descartadas, el resumen dice «al menos 990» y el historial, «990». Con 1000 justas ocurre lo contrario | Usar en los dos textos el mismo dato de `check_report` |

R1-01 impide la aprobación: AC-007 es un criterio de esta tarea y no se cumple en la ejecución de esta ronda. Las dos ejecuciones suman 8 de 10 en corrección y 7 de 10 en desarrollo, así que el resultado depende de la serie. El resto del alcance cumple sus requisitos.

### Limitaciones

- No se repitió la serie de control con el código anterior. El 1 de 5 y el 4 de 5 del registro no están contrastados. AC-007 no fija un mínimo para esa serie.
- Una segunda serie de corrección, pensada para averiguar la causa del código 143, no se ejecutó porque los permisos del entorno la denegaron. No cambia el veredicto.
- Durante el ensayo había otra prueba larga en el equipo, y parte de las comprobaciones de esta ronda coincidió con las sesiones de corrección: la suite y las variantes defectuosas con la primera, que fue correcta, y dos comprobaciones breves en Bubblewrap con la tercera, que terminó con código 143. Los tres fallos con causa conocida no dependen de la carga.
- El caso en que el comando vacía todo su HOME no se ejecutó. Se comprobó borrando solo la marca.
- Los límites de 15 minutos, 60 minutos y 8 horas se comprobaron con valores reducidos. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T003, con los mismos requisitos que la ronda 1, FR-008, AC-006 y AC-007 con su texto vigente, y los hallazgos R1-01 a R1-03. Commits de la tarea: 830edfaeb948 y df0bd79cb30a
- Fecha: 2026-12-24
- Revisor: el mismo subagente de Claude Code que hizo la ronda 1, sin participación en las correcciones
- Modelo: Claude Opus 5.6
- Documentos evaluados: los de la ronda 1, `reviews/spec-review.md`, `analysis.md`, `specs/roadmap.md`, `tests/test_check_report.py` y el diff entre los dos commits revisados
- Commit revisado: 4f99ccda8b29

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde df0bd79cb30a | HEAD en `4f99ccda8b29` y árbol limpio. Desde df0bd79cb30a solo cambian campos administrativos de `tasks.md`. La ronda 1 se conserva íntegra. Las pruebas se ejecutaron en un worktree temporal del commit |
| Suite completa, repartida por módulos en seis procesos | 813 pruebas, 0 fallos, 2 omitidas |
| AC-007. Una serie de cada caso con el guion de `quickstart.md` sin cambios y el modelo `muse-glimmer-1.5-30b`, sin otras pruebas de esta revisión a la vez | **Corrección, 5 de 5. Desarrollo, 5 de 5.** Con las 10 de 10 del registro en cada caso, suman 15 de 15 y 15 de 15. El criterio pide el 80 % |
| AC-006, FR-008 y FR-009. 39.312 textos: encargo y 12 tipos de continuación en todas las combinaciones de fase, modo, auditoría, origen del comando, duración y evidencia reutilizable, con siete notas: sin enumeración, completa, con proyectos resumidos y tres formas de incompleta | Cada parte aparece una vez donde corresponde y en ningún otro sitio. Los textos sin indicaciones son idénticos a los de c4e4306 |
| FR-003 y FR-008. Turnos completos con 1440 fallos de Playwright en 8 archivos, 30 líneas y 6 proyectos, y después `YIELD`, `STOP`, `SILENT`, `RETRY` y `FAIL` | Tras el fallo, el encargo advierte que faltan pruebas. Tras cualquiera de los cinco resultados dice que las citadas bastan, aunque solo cita 6 de los 8 archivos (R2-01) |
| 21 variantes defectuosas de los cambios | Las pruebas detectan 17. Una de las otras cuatro es el límite que acepta el punto 16 de `plan.md`. Las demás corresponden a R2-02 |
| AC-010 y NFR-001. Diff de la tarea | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración |
| FR-012. `orchestration.md`, registro de validación y roadmap | Describen los textos vigentes. El registro incluye las series que cuentan, las anteriores, la de control y sus límites |
| `python3 tests/vigencia.py` | Los candidatos son los que cita 4f99ccda8b29. Los cambios de df0bd79cb30a en lo que produjeron T001 y T002 se examinaron en esta ronda y no alteran lo que aprobaron sus revisiones |
| `ruff check core tests` | Los mismos 14 avisos previos |
| Privacidad de los diffs y de los mensajes de los commits | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido. El encargo dice qué hacer con una prueba rota y cómo usar la enumeración, y AC-007 se cumple también en esta ronda. La causa del código 143 figura como probable y su corrección está en el roadmap |
| R1-02 | Corregido. Las cuatro variantes que sobrevivían ahora se detectan |
| R1-03 | Corregido. El historial toma el recuento del resumen. Su prueba no lo distingue del código anterior (R2-02) |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `core/stream.py:179` | SPEC-035-FR-008, SPEC-035-AC-006 | Con más de 1000 pruebas fallidas, la enumeración puede caber entera y no citar las que no se leyeron. `missing_tests` solo lo sabe por el «Fallaron al menos» del resumen, pero un relevo, una pausa o un `FAIL` sustituyen el resumen y conservan solo la enumeración. Desde entonces, el encargo y las continuaciones dicen «bastan las pruebas de la línea» en lugar de advertir que faltan. FR-008 y AC-006 piden la advertencia en todas las continuaciones, y la especificación recoge el caso de más de 1000 fallos. Es poco frecuente: necesita una suite de Playwright con varios proyectos o muchos casos por línea. Su efecto es una corrección de más, nunca una aprobación indebida | Llevar el dato en la propia línea de la enumeración, que es lo que se conserva, por ejemplo con un final que indique que hay más pruebas sin leer. Añadir una prueba con un relevo. El encargo con la enumeración completa no cambia, así que las series del ensayo siguen siendo del texto definitivo |
| R2-02 | LOW | `tests/test_review_first.py:382`, `tests/test_review_first.py:275` | SPEC-035-FR-008, SPEC-035-FR-004 | Las pruebas siguen pasando si se borra del texto cómo buscar las pruebas que faltan, que exige FR-008, o la remisión a verificar después la corrección, que pide el plan. La prueba de R1-03 también pasa con el código anterior, porque usa 1001 fallos sin inestables | Completar `PARTIAL` y `LISTED` con el texto entero. Añadir al caso del historial algunas inestables, de modo que queden menos de 1000 |

R2-01 impide la aprobación porque incumple un requisito MUST, aunque su alcance sea pequeño. El resto de la tarea cumple sus requisitos y criterios, incluido AC-007.

### Limitaciones

- No se repitió la serie de control con el código anterior ni se contrastaron las 10 sesiones por caso de la implementación. La serie de esta ronda es coherente con ellas.
- El ensayo no cubre una enumeración incompleta. Esa indicación se comprobó en el texto, no con un modelo.
- Los 1440 fallos de R2-01 son un registro sintético con el formato de Playwright, sin ejecutar esa suite.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T003, con los mismos requisitos y criterios que la ronda 2, y los hallazgos R2-01 y R2-02. Commits de la tarea: 830edfaeb948, df0bd79cb30a y 838fa6b
- Fecha: 2026-12-24
- Revisor: el mismo subagente de Claude Code que hizo las rondas 1 y 2, sin participación en las correcciones
- Modelo: Claude Opus 5.6
- Documentos evaluados: los de la ronda 2 y el diff entre los dos commits revisados
- Commit revisado: 64e542daa389

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde 838fa6b | HEAD en `64e542daa389` y árbol limpio. Desde 838fa6b solo cambian campos administrativos de `tasks.md`. Las rondas 1 y 2 se conservan íntegras. Las pruebas se ejecutaron en un worktree temporal del commit |
| Suite completa, repartida por módulos en seis procesos | 813 pruebas, 0 fallos, 2 omitidas |
| R2-01, FR-003 y FR-008. Turnos completos con 1440 fallos de Playwright en desarrollo, en una QA con resultado claro y en una QA con dos comprobaciones, tanto si la primera como la segunda supera las 1000. Después, `YIELD`, `STOP`, `SILENT`, `RETRY`, `FAIL`, `ROTATE` y un reinicio | El encargo y las continuaciones advierten siempre que faltan pruebas. Con 900 fallos, todos leídos, dicen siempre que las citadas bastan. Otro fallo sin pruebas reconocibles retira la enumeración |
| FR-001. 4000 enumeraciones aleatorias, con el código de la ronda 2 y con el actual | Idénticas si se leyeron todas las pruebas. Si no, terminan en «y más pruebas sin leer», no superan 1200 caracteres, se reconocen como incompletas y sobreviven a un relevo |
| AC-006, FR-008 y FR-009. 44.928 textos, con las combinaciones de la ronda 2 y una nota más, la de más de 1000 fallos tras un relevo | Cada parte aparece una vez donde corresponde y en ningún otro sitio. Con menos de 1000 fallos, los textos son idénticos a los de la ronda 2 |
| AC-007. Encargos del ensayo con el código de la ronda 2 y con el actual, y una serie de cada caso con el guion de `quickstart.md` | Los dos encargos no han cambiado ni un carácter, así que las series anteriores siguen contando. La serie se ejecutó porque `quickstart.md` fija una por revisión: **corrección, 5 de 5, y desarrollo, 5 de 5**. Con las 15 de 15 del registro, suman 20 de 20 en cada caso |
| 11 variantes defectuosas de los cambios | Las pruebas detectan 10. La otra solo afecta al mensaje de `CheckFailed`, que el supervisor no usa: lee el resumen y las pruebas por separado |
| AC-010 y NFR-001. Diff de la tarea | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración |
| FR-012. `orchestration.md`, `plan.md` y registro de validación | Describen el final nuevo de la enumeración. El registro incluye la serie de la ronda 2 |
| `python3 tests/vigencia.py` | Los candidatos son los que cita 64e542daa389. 838fa6b no cambia el resultado de lo que aprobaron las revisiones de T001 y T002 con menos de 1000 fallos, y por encima añade el final que pidió la ronda 2 |
| `ruff check core tests` | Los mismos 14 avisos previos |
| Privacidad de los diffs y de los mensajes de los commits | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

Estado de los hallazgos de la ronda 2:

| Id | Estado |
| --- | --- |
| R2-01 | Corregido. El aviso va en la enumeración, que es lo que conservan los relevos |
| R2-02 | Corregido. Las tres variantes que sobrevivían ahora se detectan |

Sin hallazgos nuevos. Al registrar el resultado hay que sumar la serie de esta ronda al registro de validación, porque AC-007 pide incluir todas las series del texto definitivo.

### Limitaciones

- No se repitió la serie de control con el código anterior ni se contrastaron las 10 sesiones por caso de la implementación. Las dos series de la revisión son coherentes con ellas. No bloquea la aceptación.
- El ensayo no cubre una enumeración incompleta. Esa indicación se comprobó en el texto, no con un modelo. No bloquea la aceptación, porque AC-007 no lo pide.
- Al empezar la primera sesión de corrección se ejecutó a la vez una comprobación breve de los textos. La sesión fue correcta.
- Los 1440 fallos son un registro sintético con el formato de Playwright.

- Veredicto: APPROVED
