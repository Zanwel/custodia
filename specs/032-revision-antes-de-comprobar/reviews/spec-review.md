# Revisión · SPEC-032

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `data-model.md` y `checklists/requirements.md`
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/index.md`, los artefactos del alcance, `specs/006-estabilidad-qa/spec.md`, `specs/008-revision-eficiente/spec.md`, `specs/009-capturas/spec.md`, `specs/025-comprobaciones-largas/` (`spec.md`, `plan.md`), `docs/architecture/orchestration.md` y `docs/architecture/recovery.md`
- Commit revisado: 056b09c4dff8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `056b09c4dff8`, árbol limpio |
| Suite completa, por módulos en procesos paralelos | 27 módulos, 736 pruebas, 0 fallos. Incluye `tests/test_docs.py` |
| Lectura de `core/office.py` (`brief`, `nudge`, `receipt`, `reusable_check`, `save_turn`, `check_delivery`, `execute`, `finish`, `escalate`, `project_action`, `import_spec`, `snapshot`), `core/sandbox.py` (`Reply`, `Watchdog`, `run`, `invoke`, `check`), `core/reasoning.py` (`quality`) y `core/spec.py` (`fingerprints`) | El camino de QA sin evidencia existe. `/api/state` devuelve el proyecto y las tareas completas. Una relectura SDD con otro criterio o comando crea la tarea sin los campos anteriores |
| Prototipo de los puntos 1 a 4 del plan en un worktree temporal, ya retirado | La suite sigue pasando: 736 pruebas, 0 fallos |
| Prototipo: la comprobación supera un límite (`Fault`) tras cada dictamen favorable, con el motor disponible | 16 revisiones y 16 comprobaciones, siempre en `QA`, y la tarea acaba en `blocked`. Nunca pasa a `FIX`. En el código actual, la misma falta tras el desarrollo deja la tarea en `DEV` y continúa la sesión del desarrollador con el motivo |
| Prototipo: la primera comprobación de QA falla, la repetición se interrumpe y la revisión siguiente rechaza | La corrección pasa a QA con 0 comprobaciones previas |
| Prototipo: ciclo de fallo doble en QA, corrección comprobada, rechazo, corrección aplazada y dictamen favorable | Vuelve a ejecutar dos comprobaciones fallidas en QA dentro de la misma tarea |
| `Reply.result` con un `FAIL` de 1800 y de 2100 caracteres | El primero llega entero. El segundo se rechaza con «Resume la evidencia en 900 caracteres.» |
| Encargos y continuaciones actuales de `DEV`, `FIX` y `QA` | La continuación `SILENT` pide «Ejecuta la comprobación en esta continuación antes de emitir OK» en las tres fases |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/032-revision-antes-de-comprobar/spec.md:91`, `specs/032-revision-antes-de-comprobar/spec.md:96`, `specs/032-revision-antes-de-comprobar/plan.md:40` | SPEC-032-FR-002, SPEC-032-FR-003 | No se contempla una comprobación que supera un límite (15 min sin actividad, 60 min sin salida o 4 h en total). `sandbox.check` lanza entonces `Fault`, no `CheckFailed`, y el resultado es `RETRY`. Si una entrega introduce un cuelgue, hoy lo recibe el desarrollador, porque la tarea sigue en `DEV`. Con FR-002 aparece tras el dictamen: la tarea sigue en `QA`, un revisor que no puede corregir repite la revisión y la espera hasta agotar las rondas, y la tarea se bloquea sin pasar por corrección (16 revisiones y 16 comprobaciones en el prototipo). Contradice la suposición de `spec.md:125`, «un fallo posterior devuelve la tarea a corrección», y anula el objetivo O1 | Definir qué ocurre cuando la comprobación aplazada supera un límite, por ejemplo tratarlo como comprobación fallida: paso a `FIX` con el motivo y comprobación previa desde entonces. Distinguirlo de un fallo de preparación. Añadirlo a los escenarios de error, a un criterio de aceptación y al plan |
| R1-02 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:40` | SPEC-032-FR-003 | El plan marca `check_first` solo con los resultados finales `GATE` y `QA_GATE`. Si la primera comprobación de QA falla y la repetición se interrumpe, el resultado es `STOP`. La última comprobación terminada falló, pero no queda anotado, y si la revisión siguiente rechaza, la corrección se aplaza. Incumple FR-003 y la definición de `data-model.md:8` | Anotar el fallo a partir de cada comprobación terminada, por ejemplo junto a `qa_gate`, que ya se persiste, y no del resultado del turno. Cubrir el caso en SPEC-032-AC-004 |
| R1-03 | MEDIUM | `specs/032-revision-antes-de-comprobar/spec.md:68`, `specs/032-revision-antes-de-comprobar/spec.md:106` | SPEC-032-FR-006 | El requisito y su criterio se contradicen. FR-006 pide citar la duración «si se recuerda» y AC-006 exige citarla «solo si se recuerda una de 10 minutos o más». Con una duración recordada de 3 minutos no se pueden cumplir los dos | Igualar ambos textos |
| R1-04 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:43` | SPEC-032-FR-006 | `check_order` «está vacío [...] en la auditoría», pero la corrección de una auditoría es una sesión `FIX` con `audit` activo y FR-006 no la excluye. Aplicado a `t["audit"]`, como hace `review_first`, el encargo de esa corrección incumple un MUST. Ningún criterio lo detecta: AC-007 solo cita la auditoría | Precisar que la exclusión es de la revisión de auditoría, o excluir la corrección en FR-006 con su motivo. Añadir el caso a AC-006 |
| R1-05 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:42` | SPEC-032-FR-006, SPEC-032-FR-007 | Los textos vigentes ordenan lo contrario y el plan no los trata. `NUDGE["SILENT"]` y su variante de QA piden «Ejecuta la comprobación en esta continuación antes de emitir OK», y `QA_LIMIT_GUIDANCE` pide ejecutar «el comando de comprobación indicado». La continuación pediría a la vez ejecutar la suite y no ejecutarla. `reuse_order` lo resolvió en SPEC-025 con «Donde se te pida ejecutar la comprobación, usa pruebas focalizadas» | Incluir en `check_order` una frase equivalente para las dos variantes, o adaptar esos textos, y exigirlo en AC-006 y AC-007 |
| R1-06 | MEDIUM | `specs/032-revision-antes-de-comprobar/spec.md:70`, `specs/032-revision-antes-de-comprobar/plan.md:44` | SPEC-032-FR-008 | Pedir las suites largas «en primer plano» no tiene en cuenta que OpenCode pasa por sí mismo a segundo plano las órdenes largas (`docs/architecture/recovery.md:16`, SPEC-025), así que el agente no siempre puede cumplirlo. Además, una herramienta en primer plano se corta a los 60 minutos y una espera en segundo plano admite 4 horas. Ni el plan ni los riesgos lo analizan | Formular el requisito por su efecto: no hacer otro trabajo hasta que termine la suite, también si OpenCode la pasa a segundo plano. Anotar en el plan la relación con los dos límites |
| R1-07 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:49` | SPEC-032-FR-011 | El diseño admite lecturas que incumplen el requisito. (a) `growth_warned` conserva `total` hasta la aprobación, así que otro GiB dentro de la misma tarea no generaría aviso. (b) «Al avisar guarda el total» no distingue el motivo: un aviso por aumento con 1,9 GiB fijaría `growth_total` y retrasaría el primer aviso por superar 2 GiB hasta unos 2,9 GiB. (c) No dice si `kinds` son los umbrales superados o solo los nuevos. Con los nuevos, un aumento de más de 128 MiB ya avisado en la tarea quedaría fuera del texto | Decidir el umbral total solo con `growth_total`, sin `growth_warned`. Actualizarlo solo si el almacén supera 2 GiB. Definir `kinds` como los umbrales superados. Añadir a AC-009 el caso de la misma tarea y el de un aviso por aumento anterior a los 2 GiB |
| R1-08 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:111` | SPEC-032-FR-002, SPEC-032-FR-003 | La evaluación del peor caso es incorrecta. Una comprobación que falla tras el dictamen no cuesta solo «una revisión más»: también repite la comprobación completa, que en desarrollo se ejecuta una vez, y pasa a una sesión nueva en lugar de continuar la del desarrollador. Tampoco ocurre «solo la primera vez»: tras una comprobación superada y un rechazo, la entrega siguiente se vuelve a aplazar. La tabla de riesgos no lo recoge | Corregir el apartado de rendimiento y añadir el riesgo con su mitigación o su aceptación razonada |
| R1-09 | LOW | `specs/032-revision-antes-de-comprobar/plan.md:48` | SPEC-032-FR-009 | `core/sandbox.py` responde a un recibo de más de 2048 caracteres con «Resume la evidencia en 900 caracteres.», y esa nota llega a la continuación de QA junto al límite nuevo de 1800. AC-011 impide cambiar ese archivo. Además, el límite de 900 está en `receipt`, que hoy no distingue fase ni resultado | Indicar en el plan cómo se expresa el límite de 1800 para el `FAIL` de una QA ordinaria y que prevalece sobre ese aviso, o declarar la limitación |
| R1-10 | LOW | `specs/032-revision-antes-de-comprobar/spec.md:108` | SPEC-032-FR-009 | La lista de defectos solo llega a la primera sesión de corrección. `finish` sustituye `note` en cada turno, así que tras un relevo de contexto el encargo de `FIX` lleva el motivo del relevo y no el rechazo. Es un comportamiento anterior, pero limita O3 ahora que el recibo reúne todos los defectos | Declararlo fuera de alcance o registrarlo como propuesta |
| R1-11 | LOW | `specs/032-revision-antes-de-comprobar/plan.md:39` | SPEC-032-FR-002 | El razonamiento adaptativo usa el resultado de la comprobación de desarrollo (`reasoning.quality`). Con el aplazamiento, un `OK` sin comprobar pone a cero los fallos acumulados, y `QA_GATE` no cuenta como fallo ni como rechazo. El plan no analiza este efecto | Describir el efecto y aceptarlo, o ajustar la señal |
| R1-12 | LOW | `specs/032-revision-antes-de-comprobar/plan.md:76`, `specs/032-revision-antes-de-comprobar/tasks.md:15` | — | El plan incluye `docs/development/validation.md`, pero ninguna tarea lo cita. Tampoco se prevé añadir `tests/test_review_first.py` a la tabla de `docs/development/testing.md`, que relaciona cada área con sus pruebas | Asignar ambos documentos a una tarea |

Sin hallazgos en el resto de lo evaluado: identificadores y cobertura, tipo e incremento, dependencias, autorización registrada, compatibilidad del estado, garantía de aprobación del principio VI.4 y ausencia de datos identificables del proyecto analizado.

### Limitaciones

- El prototipo es del revisor, cubre solo el orden y no sustituye las pruebas de las tareas. Las duraciones y los fallos se inyectaron.
- Las medidas de la sección Problema proceden de registros privados y no se han comprobado. No bloquea la aceptación, porque el diseño no depende de su valor exacto.
- No se usaron el motor local, OpenCode con un modelo real, los agentes de nube ni proyectos reales. El paso automático a segundo plano se toma de la documentación y de SPEC-025.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-032
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `data-model.md` y `checklists/requirements.md`, con el estado de los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code, el mismo de la ronda 1
- Modelo: Claude Opus 5.6
- Documentos evaluados: los artefactos del alcance, su diferencia con `056b09c4dff8` y `specs/roadmap.md`
- Commit revisado: a0abef037cee

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `a0abef037cee`, árbol limpio. El commit no cambia código, pruebas ni `docs/` |
| Suite completa, por módulos en procesos paralelos, con un prototipo de los puntos 1 a 5 del plan en un worktree temporal, ya retirado | 27 módulos, 736 pruebas, 0 fallos. Incluye `tests/test_docs.py` |
| Prototipo: la comprobación supera un límite dos veces tras el dictamen, con el umbral reducido | 2 comprobaciones, paso a `FIX` con los dos motivos y `check_first` activo. La corrección se comprueba antes de la revisión |
| Prototipo: primera comprobación de QA fallida, repetición interrumpida, reinicio y rechazo | La corrección se comprueba antes de volver a QA |
| Prototipo con `sandbox.check` real: una entrega hace que el comando termine enseguida con código 127 | Comprobada en desarrollo, la tarea sigue en `DEV` y el desarrollador recibe el motivo. Aplazada, 16 revisiones y 16 comprobaciones, siempre en `QA`, y la tarea acaba en `blocked` |
| Simulación del punto 8 con un aviso de tamaño total a 2,1 GiB y un aumento de 200 MiB en cada tarea siguiente, hasta 4,3 GiB | Ningún otro aviso de tamaño total. Si `growth_total` se actualiza solo cuando `total` es un motivo nuevo, hay otro a 3,3 GiB |
| Lectura de `sandbox.check` y `Reply.result` | Un código de salida de 124 o más produce «Comprobación inconclusa», que es un `Fault`. La corrección de formato solo existe para `OK` y `DONE` |

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 | Corregido en parte. FR-013 resuelve las comprobaciones de 10 minutos o más. El mismo bloqueo persiste con las más cortas: R2-01 |
| R1-02 | Corregido. `note_check` guarda el dato al terminar cada intento. Comprobado con el prototipo, también tras un reinicio |
| R1-03 | Corregido en FR-006 |
| R1-04 | Corregido en FR-006, AC-006 y el punto 7 |
| R1-05 | Corregido. Los dos avisos aclaran qué hacer donde se pida ejecutar la comprobación, y AC-006 y AC-007 lo exigen |
| R1-06 | Corregido. FR-008 se formula por su efecto |
| R1-07 | Corregido en parte. Los casos (a) y (c) están resueltos. La actualización de `growth_total` sigue sin cumplir FR-011: R2-02 |
| R1-08 | Corregido en Rendimiento y Riesgos |
| R1-09 | Corregido. El límite de 1800 prevalece y la limitación está declarada |
| R1-10 | Corregido. Fuera de alcance y propuesto en el roadmap |
| R1-11 | Corregido. El efecto está descrito y aceptado en el punto 10 |
| R1-12 | Corregido en `tasks.md` |

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `specs/032-revision-antes-de-comprobar/spec.md:77`, `specs/032-revision-antes-de-comprobar/spec.md:117`, `specs/032-revision-antes-de-comprobar/spec.md:133`, `specs/032-revision-antes-de-comprobar/plan.md:45` | SPEC-032-FR-002, SPEC-032-FR-013 | FR-013 y AC-012 dejan como fallo técnico, con la tarea en QA, una comprobación que termina sin resultado antes de 10 minutos. No todas son fallos de preparación: `sandbox.check` da por inconcluso cualquier código de salida de 124 o más. Una entrega puede causarlo en segundos: 127 si deja de existir un comando o una dependencia, 134 o 139 si el producto aborta, 124 si vence un `timeout` del propio comando. Con el orden actual lo recibe el desarrollador. Aplazada, se repite el bloqueo de R1-01: 16 revisiones y 16 comprobaciones sin pasar por corrección. La suposición de `spec.md:133` no lo tiene en cuenta | No distinguir por la duración, sino por si el comando llegó a ejecutarse. O bien garantizar que una comprobación aplazada sin resultado, dure lo que dure, acabe devolviendo la entrega a corrección, por ejemplo al repetirse. Ajustar FR-003, FR-013, AC-004, AC-012, la suposición y los puntos 2 y 5 del plan. Cubrir un código 127 con `sandbox.check` real |
| R2-02 | MEDIUM | `specs/032-revision-antes-de-comprobar/plan.md:59` | SPEC-032-FR-011 | `growth_total` se actualiza si `total` está en `kinds`, es decir, en cualquier aviso con más de 2 GiB. Un aviso que solo se debe al aumento desplaza así la referencia, en contra de FR-011, y si se repiten el aviso de tamaño total no vuelve a salir. AC-009 no cubre el caso. La acción correctiva de R1-07 era imprecisa en este punto | Actualizar `growth_total` solo si `total` es un motivo nuevo. Añadir a AC-009 un aviso por aumento por encima de 2 GiB que no retrase el siguiente aviso de tamaño total |
| R2-03 | LOW | `specs/032-revision-antes-de-comprobar/spec.md:77`, `specs/032-revision-antes-de-comprobar/plan.md:41` | SPEC-032-FR-013 | FR-013 cuenta como fallida toda comprobación que termina sin resultado tras 10 minutos o más. El plan solo trata `Fault` y excluye `OSError`, por ejemplo un disco lleno a mitad de la comprobación. Tampoco menciona `subprocess.SubprocessError`, que `check_delivery` captura junto a `Fault` | Igualar el requisito y el plan, indicando qué errores del equipo quedan fuera |
| R2-04 | LOW | `specs/032-revision-antes-de-comprobar/spec.md:113`, `specs/032-revision-antes-de-comprobar/plan.md:53` | SPEC-032-FR-009 | AC-008 cita «la corrección del formato de un `FAIL`», pero esa sesión no existe: `Reply.result` solo la ofrece para `OK` y `DONE`. Un `FAIL` mal formado recibe la continuación ordinaria. El parámetro `detailed` de `receipt_prompt` no tendría efecto útil | Retirar ese caso de AC-008 y el parámetro de `receipt_prompt` |

### Limitaciones

- El prototipo es del revisor y no sustituye las pruebas de las tareas. No cubre los puntos 6, 7, 9 y 10. El punto 8 se simuló aparte.
- Las duraciones se inyectaron o se redujo el umbral. Solo el caso del código 127 usó la comprobación real en Bubblewrap.
- No se usaron el motor local, los agentes de nube ni proyectos reales. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-23

- Especificación: SPEC-032
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `data-model.md` y `checklists/requirements.md`, con el estado de los hallazgos de las rondas 1 y 2
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code, el mismo de las rondas 1 y 2
- Modelo: Claude Opus 5.6
- Documentos evaluados: los artefactos del alcance y su diferencia con `a0abef037cee`
- Commit revisado: 307a9faa421b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `307a9faa421b`, árbol limpio. El commit solo cambia archivos de esta especificación |
| Suite completa, por módulos en procesos paralelos, con un prototipo de los puntos 1 a 5 del plan en un worktree temporal, ya retirado | 27 módulos, 736 pruebas, 0 fallos. Incluye `tests/test_docs.py` |
| Prototipo de `sandbox.check` con Bubblewrap real | Los códigos 124, 127, 134 y 137 y los límites total y sin salida dan `CheckUnfinished`. El código 3 sigue dando `CheckFailed` y el 0 pasa. Si Bubblewrap no arranca, el error es un `Fault` ordinario. Escribir un 0 en `check.status` y salir con 1 da `CheckFailed` |
| Recorrido con la comprobación real y una entrega que provoca un código 127, el caso de R2-01 | Aplazada, 2 comprobaciones tras el dictamen y paso a `FIX` con el motivo. La corrección aún rota se comprueba antes de la revisión y continúa la sesión del desarrollador. Corregida, pasa a QA y se aprueba |
| Recorrido en el que el comando no llega a ejecutarse en QA | Fallo técnico, la tarea sigue en QA sin `check_first` y se aprueba en el turno siguiente |
| Lectura del punto 8 frente a FR-011 | `growth_total` se actualiza solo con un motivo `total` nuevo, la variante que en la ronda 2 dio un aviso a 2,1 GiB y otro a 3,3 GiB |

### Hallazgos

| Hallazgo anterior | Estado |
| --- | --- |
| R1-01 y R2-01 | Corregidos. FR-013 depende de si el comando llegó a ejecutarse. Comprobado con Bubblewrap real |
| R1-07 y R2-02 | Corregidos en el punto 8 y en AC-009 |
| R2-03 | Corregido. El requisito enumera los casos y el plan los sigue. Un `OSError` queda como fallo técnico |
| R2-04 | Corregido en AC-008 y en el punto 7 |
| Los demás de la ronda 1 | Siguen corregidos |

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `specs/032-revision-antes-de-comprobar/plan.md:49` | SPEC-032-FR-013 | «Con la marca» es ambiguo. El guion sustituye `started` por el código al terminar, así que con un código 127 el archivo ya no contiene `started`. Leído al pie de la letra, ese caso no daría `CheckUnfinished`. AC-012 lo detectaría | Al implementar T001, entender como marca la existencia de `check.status` con cualquier contenido. No exige otra ronda |

### Limitaciones

- El prototipo es del revisor y no sustituye las pruebas de las tareas. No cubre los puntos 6, 7, 9 y 10, que se evaluaron por lectura.
- La pantalla virtual no estaba disponible en el directorio de datos temporal, así que no se comprobó la marca con ella. Corresponde a T001. No bloquea la aceptación.
- No se usaron el motor local, los agentes de nube ni proyectos reales.

- Veredicto: APPROVED
