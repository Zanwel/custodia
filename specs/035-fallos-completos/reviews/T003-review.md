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
