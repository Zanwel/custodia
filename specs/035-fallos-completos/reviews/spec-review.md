# Revisión · SPEC-035

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md` y `checklists/requirements.md`
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance, `AGENTS.md`, `specs/index.md`, la constitución, el flujo de trabajo, la política de QA y la Definition of Ready. Como contraste, los requisitos de SPEC-025, SPEC-032 y SPEC-034, `core/stream.py`, `core/sandbox.py`, `core/office.py`, `core/authoring.py`, `web/app.js`, las pruebas afectadas y `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/guides/troubleshooting.md` y `docs/development/testing.md`
- Commit revisado: e692f0a54c8f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio |
| `./custodia test` | 781 pruebas, 0 fallos |
| Lectura de `check_diagnostic`, `run`, `check`, `Watchdog`, `check_delivery`, `finish`, `escalate`, `check_order`, `reuse_order`, `brief`, `nudge`, `memory` y `record` | El comportamiento existente está bien descrito. Los puntos 7 a 12, 15 y 16 del plan encajan en el código sin campos nuevos |
| Playwright 1.66.1 real con `retries: 1` y dos proyectos, dentro de `sandbox.check` | 2 pruebas fallidas y 8 inestables que pasaron al reintentar. El registro tiene 10 encabezados `N) [proyecto] › …` con el mismo formato. Solo el resumen final separa `2 failed` de `8 flaky` (R1-01) |
| Plantilla de configuración de `create-playwright` 1.17.139 | Trae `retries: process.env.CI ? 2 : 0`, y `sandbox.isolated` define `CI=1` (R1-01) |
| Vitest 4.1.12 real con proyectos con nombre, dentro de `sandbox.check` | Tras quitar los colores, el encabezado es `FAIL   unidad  vt/a.test.js > grupo > uno`, sin barras (R1-02) |
| El mismo Vitest fuera del aislamiento, con el entorno limpio | Con `CI=1` no hay barras. Sin `CI`, o con `CI=1` y la variable de una sesión de agente, aparece `\|unidad\|` (R1-02) |
| `unittest` real con subpruebas, un módulo que no se importa y un fallo en `setUpClass` | Coincide con la tabla del plan, salvo `ERROR: setUpClass (test_u.B)` (R1-10) |
| Prototipo literal de las tres expresiones del plan sobre esos registros | Playwright: 10 pruebas en lugar de 2. Vitest con proyectos: ninguna. `unittest`: correcto |
| Turnos simulados: `QA_GATE` con enumeración y después `ROTATE` y `YIELD` en corrección | El primer encargo de corrección contiene la enumeración. Los siguientes, no (R1-03) |
| Copia temporal con el límite de 8 horas y 1000 eventos, y los módulos `test_core`, `test_productivity`, `test_authoring` y `test_audit` | Fallan una prueba de `test_core.py` y otra de `test_productivity.py`. `test_authoring.py` pasa aunque el encargo siga citando 4 horas (R1-04, R1-08) |
| `sandbox.run` con salida periódica y esperas sin CPU más largas que `idle` | Se corta con «Sin actividad», aunque escriba dentro del límite de salida (R1-05) |
| Guion de `quickstart.md` en seco, con el agente simulado y las comprobaciones reales en Bubblewrap | Funciona en los dos modos. Cuenta 1 con una entrega correcta y 0 con una que deja los fallos |
| Trazabilidad e identificadores | 14 requisitos, 10 criterios y 3 tareas enlazados, sin ciclos. Incremento `PATCH` correcto |
| Autorizaciones | La aclaración del 2026-12-24 cubre el alcance. No hay cambios de seguridad, permisos ni red |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/035-fallos-completos/plan.md:45` | SPEC-035-FR-001, SPEC-035-FR-004 | Playwright imprime las pruebas inestables, que fallaron y pasaron al reintentar, con el mismo encabezado que las fallidas. El diseño las cuenta y las enumera como fallidas: en el ensayo daría 10 en lugar de 2. El recuento de FR-001 sería falso, la corrección recibiría «Corrige todas» sobre pruebas que pasaron y el umbral de FR-004 se alcanzaría con un fallo y cuatro inestables, justo lo que la aclaración sobre el umbral quiere separar. Es un caso habitual: la plantilla oficial activa dos reintentos con `CI`, y Custodia define `CI=1` | Definir en `spec.md` que una prueba que pasó al reintentar no cuenta ni se enumera, y en el plan cómo se distingue, por ejemplo con las listas `failed` y `flaky` del resumen final y qué se hace si el registro se corta antes. Decidir también el caso de las interrumpidas. Añadirlo a los casos límite, a AC-001 y a AC-003 |
| R1-02 | HIGH | `specs/035-fallos-completos/plan.md:46` | SPEC-035-FR-001, SPEC-035-AC-001 | El formato de Vitest con proyecto no es el que se obtiene donde Custodia ejecuta las comprobaciones. Con `CI=1`, Vitest escribe en color y pone el nombre del proyecto sin barras. Con la expresión del plan no se reconoce ninguna prueba y el resumen vuelve a ser el de los recuentos, que es el defecto que se quiere corregir. Las barras solo aparecen sin color, por ejemplo al ejecutarlo desde una sesión de agente. CHK-007 da el formato por comprobado | Tomar los registros de referencia de una ejecución con `sandbox.check` y admitir las dos formas. Incluir en AC-001 un registro con las secuencias de color originales y proyectos con nombre, y corregir CHK-007 |
| R1-03 | MEDIUM | `specs/035-fallos-completos/spec.md:68` | SPEC-035-FR-003, SPEC-035-AC-002 | FR-003 promete la enumeración a la sesión que corrige, «tanto si es nueva como si continúa otra». `finish` sustituye la nota en cada turno, así que solo la recibe la primera. Tras un relevo por contexto, por dos horas o por `YIELD`, probable con 35 pruebas rotas, la sesión siguiente recibe el motivo del relevo y ninguna prueba. El plan no lo trata | Decidir si la enumeración debe sobrevivir a los relevos hasta la siguiente comprobación y diseñarlo sin campos nuevos, o acotar FR-003 y AC-002 a la primera sesión y declararlo como límite |
| R1-04 | MEDIUM | `specs/035-fallos-completos/plan.md:33` | SPEC-035-FR-007, SPEC-035-AC-005 | `core/authoring.py:426` dice al agente que documenta el proyecto, y que elige el comando de cada tarea, que la comprobación dura «un máximo de 4 horas». Ni el plan ni las tareas incluyen ese archivo, y `tests/test_authoring.py:135` fija el texto antiguo, así que la suite no avisaría | Añadir `core/authoring.py` y `tests/test_authoring.py` al plan y a T002, y obtener la cifra de `CHECK_CAP` |
| R1-05 | MEDIUM | `specs/035-fallos-completos/spec.md:73` | SPEC-035-FR-008 | El texto cita 60 minutos sin salida y 8 horas, pero omite el corte a los 15 minutos sin salida ni CPU. Una prueba de resistencia que espera y escribe su avance cada 20 o 30 minutos cumple lo que pide el encargo y se corta. Además, ese corte sigue siendo un fallo técnico con el motivo «ni el modelo ni las herramientas avanzan». No se alcanza O4: el agente no sabe qué debe cumplir | Citar también ese límite en FR-008, AC-006 y el texto del plan, o pedir que la prueba escriba su avance cada pocos minutos, con un valor inferior a 15 |
| R1-06 | MEDIUM | `specs/035-fallos-completos/spec.md:76` | SPEC-035-FR-011 | Conservar 1000 eventos no basta para HU3. La vista Actividad muestra como máximo 200, sumando todos los proyectos (`web/app.js:1397`), y la ficha, 12. Sin filtro, el responsable seguiría viendo las mismas 9 horas. No hay otra forma de consultarlos en el panel ni en la CLI | Ampliar el alcance a la vista, con la comprobación en navegador de VIII.3, o acotar HU3 y el problema a lo que se consigue: filtros con más historia y datos en el estado. Si se amplía, valorar el tamaño de `/api/state`, que el panel pide cada 3,5 segundos |
| R1-07 | MEDIUM | `specs/035-fallos-completos/plan.md:52` | SPEC-035-FR-001 | FR-001 solo permite omitir pruebas al llegar a 1200 caracteres y pide indicar los archivos que faltan. El plan añade un tope de 300 por archivo. Con cinco pruebas de Vitest de 80 caracteres en un único archivo solo se enumeran tres, con 900 caracteres libres. El corte del nombre a 80 caracteres por la derecha elimina el título, que es lo que identifica la prueba dentro de su grupo | Aplicar el tope por archivo solo si la enumeración completa no cabe en 1200, conservar el final del nombre y recoger en FR-001 las pruebas omitidas de un archivo |
| R1-08 | LOW | `specs/035-fallos-completos/tasks.md:29` | SPEC-035-FR-007, SPEC-035-FR-011 | `tests/test_core.py` comprueba el límite de 4 horas y `tests/test_productivity.py`, los 200 eventos. Las dos pruebas fallarán con el cambio y no figuran en Archivos de T002 ni de T003, campo que usa la comprobación de vigencia | Añadirlas a las tareas y a los componentes del plan |
| R1-09 | LOW | `specs/035-fallos-completos/plan.md:154` | SPEC-035-FR-007 | La mitigación «pasa a corrección y no se repite» no vale para la auditoría final ni para QA en vigilancia, que conservan el reintento técnico. Allí un comando sin fin repetiría la revisión y 8 horas de comprobación hasta cuatro veces por ronda, el doble de tiempo que hoy | Reflejarlo en el riesgo, con su aceptación o su mitigación |
| R1-10 | LOW | `specs/035-fallos-completos/plan.md:47` | SPEC-035-FR-001 | Un fallo en `setUpClass` se escribe `ERROR: setUpClass (módulo.Clase)`, sin el nombre de la prueba. Separar por el último punto daría `módulo` como archivo y `Clase` como prueba | Definir ese caso en la tabla y añadirlo a las pruebas |
| R1-11 | LOW | `specs/035-fallos-completos/plan.md:66` | SPEC-035-FR-008, SPEC-035-FR-009 | Los textos conservan que la ejecución de Custodia «cubre las partes del criterio que piden la suite completa: decláralas pendientes», que es la frase que originó el problema, y la matizan después. En desarrollo se añade que lo demás «no lo ejecutará nadie después», pero FR-009 pide al revisor que obtenga esa evidencia | Condicionar la frase original a las pruebas que incluye el comando y ajustar la segunda |
| R1-12 | LOW | `specs/035-fallos-completos/quickstart.md:164` | SPEC-035-AC-007 | El ensayo no distingue el efecto del cambio. Los ocho defectos de la corrección se ven con una sola búsqueda en `reglas/`, sin usar la enumeración, y no hay una serie de control con el código anterior | Ejecutar también el guion con el código anterior y registrar los dos resultados, o declararlo en los límites del ensayo |

### Limitaciones

- No se ejecutó el ensayo con el modelo real, que corresponde a T003. No bloquea esta revisión.
- Los datos del análisis de 19 horas (35, 32, 15 y 5 pruebas, duraciones y tareas aprobadas) proceden de registros privados y no se comprobaron.
- El caso de R1-09 se dedujo de la lectura de `Office.finish` y `LIMITS`.
- Los registros de Playwright se obtuvieron con pruebas sin navegador. El formato de los encabezados no depende de él.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-24

- Especificación: SPEC-035
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md`, `checklists/requirements.md` y los hallazgos de la ronda 1
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 1
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance. Como contraste, `core/stream.py`, `core/sandbox.py`, `core/office.py`, `core/common.py`, `web/app.js`, `tests/panel_overview.py`, `tests/panel_overview.cjs` y las pruebas afectadas
- Commit revisado: f4ed4cfd46f6

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio |
| `./custodia test` | 781 pruebas, 0 fallos |
| Diff completo desde la ronda 1 | Cada corrección de `analysis.md` está en el documento que cita |
| Playwright 1.66 real en `sandbox.check`, con `retries: 1`, dos proyectos y pruebas con `test.step` y sin él | El encabezado del fallo añade el paso (`… › inestable con paso › abre la cámara`) y la lista final no (`… › inestable con paso`) (R2-01) |
| Lo mismo con `maxFailures: 1` | La misma diferencia |
| Prototipo literal de los puntos 1 a 3 del plan sobre esos registros | Con 4 pruebas fallidas y 4 inestables, quedan 6. Las dos inestables con paso no se retiran. Las que no usan pasos, sí |
| Vitest 4.1 real en `sandbox.check`, con proyectos y sin ellos | El encabezado sin barras se reconoce, también con un proyecto de dos palabras. Hay una lectura ambigua sin proyecto (R2-04) |
| `unittest` real con subpruebas y `setUpClass` | Los archivos, las pruebas y el recuento son los que define el plan |
| `nudge` con el límite de 2600 y una nota con enumeración, en una copia temporal | La enumeración llega completa en `GATE`, `RETRY`, `SILENT` y `FAIL` de 900 caracteres. No llega en `STOP` ni en `NOCHANGE` (R2-02), y se corta en un `FAIL` de 2048 (R2-03) |
| Lectura de `finish`, `recover`, `escalate`, `follow` y `settings` | El punto 8 cubre los demás relevos. Los cortes por tiempo pueden dar `GATE` en todas las fases y modos sin otros cambios |
| Guion de `quickstart.md` en seco, con el agente simulado y las comprobaciones reales en Bubblewrap | Funciona en los dos modos: 1 con una entrega correcta y 0 con una que deja los fallos |
| Trazabilidad e identificadores | 15 requisitos, 11 criterios y 4 tareas enlazados, sin ciclos |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido en los requisitos. El diseño no cubre las pruebas con pasos: continúa en R2-01 |
| R1-02 | Corregido. Queda la precisión de R2-04 |
| R1-03 | Corregido, salvo las continuaciones de R2-02 |
| R1-04 | Corregido |
| R1-05 | Corregido |
| R1-06 | Corregido |
| R1-07 | Corregido. Queda la mejora de R2-07 |
| R1-08 | Corregido |
| R1-09 | Corregido: un corte por tiempo pasa a corrección en todas las fases y modos |
| R1-10 | Corregido |
| R1-11 | Corregido |
| R1-12 | Corregido. Queda la precisión de R2-05 |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `specs/035-fallos-completos/plan.md:52` | SPEC-035-FR-013, SPEC-035-FR-001, SPEC-035-FR-004 | El plan retira las pruebas inestables porque las líneas de la lista final «repiten el encabezado sin el número». No es así si la prueba usa `test.step`: el encabezado del fallo termina con la ruta del paso y la lista final no la lleva. El título no coincide, la prueba no se retira y vuelve a contar, a enumerarse y a sumar para el umbral de 5. `test.step` es de uso común, así que FR-013 se incumpliría en suites normales | Comparar el archivo, la línea, el proyecto y el título aceptando que el del encabezado siga con ` › paso`, o conservar solo las pruebas de la lista `N failed` cuando exista. Añadir a AC-011 pruebas inestables, interrumpidas y fallidas con pasos |
| R2-02 | MEDIUM | `specs/035-fallos-completos/plan.md:61` | SPEC-035-FR-003, SPEC-035-AC-002 | AC-002 exige la enumeración en la continuación «también tras un relevo, una pausa o un fallo técnico». Las plantillas `STOP` y `NOCHANGE` de `NUDGE` no incluyen la nota, y el plan solo cambia el límite de caracteres. Al reanudar la misma sesión, el mensaje no la contiene. El efecto es menor porque la sesión conserva el encargo anterior, salvo que lo haya compactado, pero el criterio no se cumple | Añadir al plan cómo llega a esas dos continuaciones, por ejemplo con una línea propia en `nudge`, o exceptuarlas en FR-003 y AC-002 con su motivo |
| R2-03 | LOW | `specs/035-fallos-completos/plan.md:61` | SPEC-035-FR-003 | Un `FAIL` de desarrollo admite hasta 2048 caracteres, aunque se pidan 900. Con la enumeración detrás supera los 2600 y el corte cae sobre ella | Recortar la nota del relevo y no la enumeración |
| R2-04 | LOW | `specs/035-fallos-completos/plan.md:48` | SPEC-035-FR-001 | El plan no dice qué lectura prevalece si el encabezado de Vitest admite las dos. En `FAIL vt/a.test.js > tres > usa b.ts > fin`, sin proyecto, una expresión que pruebe antes el proyecto toma `b.ts` como archivo. Un grupo con el nombre de un archivo es habitual | Indicar que se prueba primero sin proyecto y añadir el caso a las pruebas |
| R2-05 | LOW | `specs/035-fallos-completos/quickstart.md:13` | SPEC-035-AC-007 | La configuración guardada del motor se lee de `.local/` junto al código. En el worktree de la serie de control no existe, así que se usaría la predeterminada y las dos series podrían no ser comparables | Indicar que las cuatro órdenes usen la misma configuración, por ejemplo con `CUSTODIA_DATA` |
| R2-06 | LOW | `specs/035-fallos-completos/plan.md:152` | SPEC-035-FR-003 | Si Custodia se reinicia mientras comprueba una corrección, `Office.recover` sustituye la nota por «Checkpoint recuperado» y la enumeración se pierde sin que haya terminado otra comprobación. La sección Recuperación no lo menciona | Conservarla también en `recover`, o declararlo como límite |
| R2-07 | LOW | `specs/035-fallos-completos/plan.md:55` | SPEC-035-FR-001 | Si la enumeración no cabe, cada archivo se limita a 300 caracteres aunque sea el único. Con 40 pruebas de Vitest de 40 caracteres en un archivo se citarían unas 7 y quedarían 900 caracteres libres | Repartir el espacio sobrante entre los archivos presentes, o aceptarlo como límite |

### Limitaciones

- No se ejecutó el ensayo con el modelo real, que corresponde a T003. No bloquea esta revisión.
- Los datos del análisis de 19 horas proceden de registros privados y no se comprobaron.
- R2-05 y R2-06 se dedujeron de la lectura de `core/common.py` y `core/office.py`.
- La vista de Actividad se revisó en el código. Su comprobación en navegador corresponde a T004.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-24

- Especificación: SPEC-035
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md`, `checklists/requirements.md` y los hallazgos de la ronda 2
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de las rondas 1 y 2
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance y la Definition of Ready. Como contraste, `core/stream.py`, `core/sandbox.py`, `core/office.py`, `core/authoring.py` y las pruebas afectadas
- Commit revisado: 022fa737e598

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio |
| `./custodia test` | 781 pruebas, 0 fallos |
| Diff completo desde la ronda 2 | Cada corrección de `analysis.md` está en el documento que cita |
| Prototipo de los puntos 1 a 15, 19 y 20 del plan en una copia temporal, con la suite completa | Solo fallan `test_authoring.py`, `test_core.py` y `test_productivity.py`, que fijan los valores antiguos y figuran en T002 y T004, y una prueba que necesita el historial de Git, ausente en la copia |
| Playwright 1.66 real en `sandbox.check` con reintentos, pasos anidados, etiquetas, un título de más de 100 columnas y otro con ` › `, con proyectos y sin ellos | Con 2 fallidas y 8 inestables cuenta y enumera 2. Sin proyectos, con 1 y 4, describe solo la fallida |
| Playwright con `maxFailures` y una prueba interrumpida dentro de un paso | La interrumpida no cuenta |
| Playwright con todas las pruebas inestables y `--fail-on-flaky-tests` | El resumen es el de las últimas líneas |
| Vitest 4.1 real en `sandbox.check`, con grupos con nombre de archivo, un archivo que no carga, y con proyectos y sin ellos | Archivos, nombres, proyectos y recuentos correctos |
| `unittest` real con subpruebas y `setUpClass` | Correcto |
| Turnos simulados con 35 fallos en 8 archivos | La enumeración llega completa tras `ROTATE`, `YIELD`, `STOP`, `SILENT`, `FAIL`, `RETRY` y `NOCHANGE`, con una nota de 2048 caracteres y tras `recover`. Desaparece con la entrega y con otro fallo |
| Turnos simulados de QA con dictamen favorable | 35 fallos en 46 minutos: una ejecución y `FIX`. 4 fallos, 5 minutos o código 127: dos. Corte por tiempo: una y `FIX`, también en la auditoría final. Código 127 en la auditoría: reintento técnico. El historial dice el motivo |
| Longitud de la enumeración con 1, 2, 3, 8 y 200 archivos | Entre 536 y 1190 caracteres sin la frase inicial. El reparto aprovecha el espacio (R3-01) |
| Guion de `quickstart.md` en seco, en el modo de corrección, con el código actual y con el prototipo | Funciona en los dos. El encargo solo lleva la enumeración con el prototipo, así que la serie de control distingue los dos casos |
| Trazabilidad y Definition of Ready | 15 requisitos, 11 criterios y 4 tareas enlazados, sin ciclos. Se cumplen los criterios 1 a 11 y 13 |

### Hallazgos

Estado de los hallazgos de la ronda 2:

| Id | Estado |
| --- | --- |
| R2-01 | Corregido. Comprobado con pasos simples, anidados e interrumpidos |
| R2-02 | Corregido |
| R2-03 | Corregido |
| R2-04 | Corregido |
| R2-05 | Corregido |
| R2-06 | Corregido |
| R2-07 | Corregido |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `specs/035-fallos-completos/plan.md:55` | SPEC-035-FR-001 | El reparto de 1200 entre el número de archivos no descuenta los separadores, ni dice si la frase inicial, de unos 60 caracteres, cuenta dentro del límite. Si dos o tres archivos llenan su parte, la suma supera 1200 y el último se omitiría entero, aunque el reparto busca lo contrario. El resultado seguiría cumpliendo FR-001, porque indica lo que falta | Al implementar T001, descontar del reparto los separadores y la frase si cuenta, y probar dos archivos con muchos nombres |

R3-01 no afecta a la aceptación y puede resolverse en T001 sin cambiar la especificación.

### Limitaciones

- No se ejecutó el ensayo con el modelo real, que corresponde a T003, ni la vista de Actividad en navegador, que corresponde a T004. No bloquean esta revisión.
- El prototipo no incluye los textos de los puntos 16 a 18 ni el botón del punto 21, que se revisaron por lectura. El modo vigilancia de AC-003 se comprobó en el código, no con un turno.
- Los datos del análisis de 19 horas proceden de registros privados y no se comprobaron.

- Veredicto: APPROVED

## Ronda 4 · 2026-12-24

- Especificación: SPEC-035
- Alcance: los cambios de `spec.md`, `plan.md`, `tasks.md` y `analysis.md` desde el commit de la ronda 3 (022fa737e598), y su coherencia con el resto de la especificación
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance, `quickstart.md`, `checklists/requirements.md`, `reviews/T002-review.md`, `reviews/T003-review.md`, `AGENTS.md`, `specs/index.md`, la constitución, el flujo de trabajo, la política de QA y la Definition of Ready. Como contraste, `core/office.py`, `core/stream.py`, `core/sandbox.py`, `tests/test_review_first.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md` y `docs/development/validation.md`
- Commit revisado: cbf348909d58

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio. La suite y los prototipos se ejecutaron en un worktree temporal del commit, ya retirado |
| Suite completa, repartida por módulos en seis procesos | 811 pruebas, 0 fallos, 2 omitidas |
| Diff de los cuatro artefactos desde 022fa737e598 | Las precisiones de los puntos 1, 3, 6 y 11 del plan coinciden con el código. FR-008, AC-006, AC-007 y el punto 16 son el cambio por revisar |
| Gestión de cambios | Aclaración con fecha y motivo, análisis repetido y estados coherentes en `spec.md`, `tasks.md` y el índice. El cambio cabe en el alcance y no necesita otra autorización |
| Efecto sobre las tareas verificadas | Solo `check_order` compone el texto, y `stream.split_failures` ya permite saber si la nota lleva una enumeración. T001 y T002 no se ven afectadas |
| Prototipo literal del punto 16, con el encargo y las continuaciones de todas las combinaciones de fase, modo, auditoría, comando, duración y enumeración | 2160 textos. Cada frase aparece solo donde pide AC-006, sin campos nuevos |
| El mismo prototipo con enumeraciones incompletas | Con 200 archivos, la nota termina en «y 179 archivos más» y el encargo dice que las enumeradas bastan (R4-01) |
| `failure_list` con pruebas elegidas al azar entre las de esta suite, 500 veces por tamaño | Con 15 pruebas cabe siempre. Con 20 queda incompleta en el 94 % de los casos y con 30, en todos (R4-01) |
| Las 8 pruebas enumeradas del ensayo, ejecutadas sin modelo | 160 s cada vez (R4-04) |
| Trazabilidad | 15 requisitos, 11 criterios y 4 tareas enlazados, sin ciclos |

### Hallazgos

La ronda 3 solo dejó R3-01, corregido: el punto 6 del plan descuenta los separadores y excluye la frase inicial.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R4-01 | HIGH | `specs/035-fallos-completos/spec.md:74`, `specs/035-fallos-completos/plan.md:78` | SPEC-035-FR-008, SPEC-035-FR-001, SPEC-035-AC-006 | FR-008 exige decir que las pruebas enumeradas bastan siempre que haya una enumeración, también si está incompleta. FR-001 admite ese caso y AC-001 lo cubre con 200 archivos. El agente leería «y 179 archivos más» y, a la vez, «ejecuta solo esas, no el comando completo», que es la única forma de saber qué archivos faltan. Es una regresión respecto al texto actual, que solo desaconseja el comando completo si dura 10 minutos o más. Contradice O1 y alarga las correcciones que la especificación quiere evitar. No es un caso raro: con nombres largos basta con unas 20 pruebas | Limitar la indicación en FR-008, AC-006 y el punto 16 a la enumeración completa, y decir qué hacer si faltan pruebas. Por ejemplo, empezar por las enumeradas y buscar el resto con el comando si es corto o por archivos si es largo |
| R4-02 | MEDIUM | `specs/035-fallos-completos/plan.md:78` | SPEC-035-FR-008 | La frase del plan va más allá de FR-008 y choca con el resto del texto. «Ejecuta solo esas, no el comando completo» no distingue entre reproducir y verificar. La frase siguiente solo desaconseja el comando completo si dura 10 minutos o más, la continuación `SILENT` pide ejecutar la comprobación antes de emitir OK y la frase nueva pide no entregar con una prueba rota «esté o no en el comando». Con un comando corto, ejecutarlo tras corregir es la forma barata de saberlo. Además, «enumeradas en él» no señala la línea que las contiene | Limitar la frase a la reproducción, remitir la verificación posterior a la regla de los 10 minutos y nombrar la línea, por ejemplo «las pruebas enumeradas arriba» |
| R4-03 | MEDIUM | `specs/035-fallos-completos/spec.md:125` | SPEC-035-AC-007 | AC-007 pide registrar todas las series, pero no dice cuál decide si no coinciden, que es lo que motivó este cambio: una serie cumplió el mínimo y la siguiente no. Tampoco dice si cuentan las series con un texto anterior. Dos personas pueden concluir lo contrario con el mismo registro. El mínimo depende además del azar: si cada sesión acierta el 90 % de las veces, una serie completa lo cumple el 84 % y dos seguidas, el 71 % | Definir qué series cuentan y cómo se decide con varias, por ejemplo con el total de las ejecutadas con el texto final, incluida la del revisor, y un mínimo sobre ese total |
| R4-04 | MEDIUM | `specs/035-fallos-completos/quickstart.md:11` | SPEC-035-AC-007 | El ensayo no se ha ajustado al texto nuevo. Reproducir las 8 pruebas enumeradas tarda 160 s y volver a ejecutarlas tras corregir, otros 160. A un agente que siga la indicación le quedan 80 de los 400 segundos para leer y corregir ocho módulos con un modelo local. AC-007 podría fallar por obedecer el encargo | Ampliar el corte o acortar la espera de cada prueba, de modo que quepan las dos ejecuciones y siga sin caber la suite completa. Si cambia el guion, repetir la serie de control |
| R4-05 | LOW | `specs/035-fallos-completos/plan.md:166` | SPEC-035-FR-008 | Los riesgos y la estrategia de pruebas no recogen las dos indicaciones. Permitir que se actualice una prueba puede llevar a debilitarla para que pase, y las combinaciones de encargos no incluyen notas con enumeración y sin ella. FR-008 solo pide no entregar con una prueba rota, mientras que AC-006 exige decir qué hacer con ella | Añadir el riesgo con su mitigación y las combinaciones, y decir en FR-008 que se corrige el código o, si el criterio cambia lo esperado, la prueba |
| R4-06 | LOW | `specs/035-fallos-completos/analysis.md:66`, `specs/035-fallos-completos/tasks.md:43` | SPEC-035-AC-007 | El análisis da por resuelto R1-01 de T003 sin mencionar dos de los cuatro fallos del ensayo, el código 143 y las etiquetas sobrantes tras el recibo, ni la petición de averiguar la causa del primero. `quickstart.md` conserva solo los totales y borra los registros, así que tampoco podría averiguarse si se repite. T003 incluye R1-03, que pide usar el dato de `check_report`, pero su campo Archivos no tiene `core/stream.py` ni `tests/test_check_report.py` | Registrar qué se hace con esos dos fallos, indicar en el ensayo que se conserve temporalmente el registro de las sesiones incorrectas y añadir los archivos a T003 si se van a modificar |

R4-01 impide la aprobación. Corregirlo cambia un requisito y un criterio, así que no puede dejarse para la implementación. R4-02 y R4-03 conviene resolverlos en el mismo cambio, porque afectan al mismo texto y al criterio que decide T003.

### Limitaciones

- No se ejecutó el ensayo con el modelo real, que corresponde a T003. R4-04 se apoya en el tiempo medido de las pruebas, no en sesiones: una sesión que no reproduzca el fallo antes de corregir puede terminar a tiempo.
- Los porcentajes de R4-03 suponen sesiones independientes con la misma probabilidad de acierto.
- El efecto de los textos nuevos sobre el modelo no se puede comprobar en esta revisión.

- Veredicto: CHANGES_REQUESTED

## Ronda 5 · 2026-12-24

- Especificación: SPEC-035
- Alcance: los cambios de `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `quickstart.md` desde el commit de la ronda 4 (cbf348909d58), y su coherencia con el resto de la especificación
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 4
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance, `checklists/requirements.md`, `reviews/T003-review.md`, `specs/index.md`, `specs/roadmap.md` y la Definition of Ready. Como contraste, `core/office.py`, `core/stream.py` y `core/sandbox.py`
- Commit revisado: 0e29f5dbe097

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio. La suite y los prototipos se ejecutaron en un worktree temporal del commit, ya retirado |
| Suite completa, repartida por módulos en seis procesos | 811 pruebas, 0 fallos, 2 omitidas |
| Diff desde la ronda 4 | Solo cambian artefactos de la especificación. Cada corrección de `analysis.md` está en el documento que cita, salvo la propuesta del roadmap (R5-03) |
| Prototipo literal del punto 16, con todas las combinaciones de fase, modo, auditoría, comando y duración, y notas sin enumeración, completas e incompletas | 3240 textos. Cada frase aparece solo donde pide AC-006, sin campos nuevos. Con un comando largo, las frases sobre buscar las demás pruebas y sobre no ejecutarlo entero no se contradicen |
| Detección de una enumeración incompleta a partir de la nota, con 3000 listas de pruebas de esta suite | 2137 incompletas y ninguna mal clasificada. Quedan los casos de R5-02 |
| Guion de `quickstart.md` con el agente simulado y las comprobaciones reales en Bubblewrap, en los dos modos | Cuenta 1 con una entrega correcta y 0 con una que deja los fallos, y en ese caso conserva el registro. La nota enumera las 8 pruebas |
| Las 8 pruebas enumeradas, antes y después de corregirlas | 80 s cada vez. Las dos ejecuciones ocupan 160 de los 300 segundos. La suite completa necesita 640 |
| Causa del código 143, con un proceso en Bubblewrap que lleva el texto en sus argumentos y lanza `pkill -f` | Termina con 143. Sin el texto en los argumentos, con 0. `sandbox.invoke` pasa el encargo como argumento de OpenCode |
| Cálculo de AC-007 con sesiones independientes | Con un 90 % de aciertos, 10 sesiones por caso cumplen el mínimo el 86 % de las veces |
| Trazabilidad y Definition of Ready | 15 requisitos, 11 criterios y 4 tareas enlazados, sin ciclos. Se cumplen los criterios 1 a 11 y 13 |

### Hallazgos

Estado de los hallazgos de la ronda 4:

| Id | Estado |
| --- | --- |
| R4-01 | Corregido. FR-008, AC-006 y el punto 16 distinguen la enumeración completa de la incompleta |
| R4-02 | Corregido. La frase se limita a reproducir el fallo, nombra la línea y remite la verificación al resto del texto |
| R4-03 | Corregido. AC-007 suma todas las series del texto definitivo y dice cuáles no cuentan. Queda la precisión de R5-01 |
| R4-04 | Corregido. Las dos ejecuciones caben y la suite completa, no |
| R4-05 | Corregido |
| R4-06 | Corregido. Quedan las precisiones de R5-03 |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R5-01 | LOW | `specs/035-fallos-completos/spec.md:125` | SPEC-035-AC-007 | «10 sesiones o más por caso» no fija cuándo se deja de sumar. Quien no alcance el 80 % puede añadir series hasta lograrlo. Con un 80 % de aciertos por sesión, 10 fijas cumplen el mínimo el 46 % de las veces, y ampliar de 5 en 5 hasta 40 lo eleva al 68 % | Decidir el número de sesiones antes de empezar y registrarlo. Las de las revisiones se suman aparte de esa decisión |
| R5-02 | LOW | `specs/035-fallos-completos/plan.md:83` | SPEC-035-FR-008 | Buscar «y N más» en la línea falla en dos casos raros. Un título como «suma 2 y 3 más» parece un recuento si no se exige que esté al final de su entrada. Con más de 1000 fallos en pocas líneas de Playwright, la enumeración cabe entera y parece completa, aunque el resumen dice «al menos 1000» y hay pruebas sin leer | Al implementar T003, reconocer el recuento solo al final de una entrada o de la línea, y tratar como incompleta la enumeración cuando el registro tenía más pruebas de las leídas |
| R5-03 | LOW | `specs/035-fallos-completos/spec.md:145` | — | La aclaración da por cierta la causa del código 143. El mecanismo es real, pero la revisión de T003 no conservó el registro de esa sesión, así que solo es la causa probable. También dice que la corrección «queda en el roadmap», donde aún no figura. T003 incluye el archivo, pero su campo Implementación no menciona la propuesta | Presentarla como causa probable y añadir la propuesta al roadmap en T003 |
| R5-04 | LOW | `specs/035-fallos-completos/quickstart.md:124` | SPEC-035-AC-007 | El corte de 300 segundos se aplica también al desarrollo, que antes tenía 400 y cuyas pruebas no han cambiado. El análisis solo justifica el cambio para la corrección. Una sesión de desarrollo válida pero lenta contaría ahora como fallo | Conservar 400 segundos en desarrollo, o comprobar en la serie de control que 300 bastan |

Ninguno impide la aprobación. Los cuatro pueden resolverse en T003 sin cambiar requisitos ni criterios. R5-04 debe decidirse antes de ejecutar las series que cuentan, porque cambiar el guion después obliga a repetirlas.

### Limitaciones

- No se ejecutó el ensayo con el modelo real, que corresponde a T003. No se comprobó si los textos nuevos cambian su comportamiento ni cuánto dura una sesión real de cada caso.
- El ensayo solo cubre la enumeración completa. La indicación para la incompleta se comprueba en el texto, no con un modelo.
- Los cálculos de AC-007 suponen sesiones independientes con la misma probabilidad de acierto.

- Veredicto: APPROVED
