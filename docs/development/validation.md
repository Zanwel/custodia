# Registro de validación

Cada sección registra la validación de un cambio concreto. Los recuentos corresponden al momento de cada registro: la suite tenía 117 pruebas en `065e121`, 142 en `e9d24eb`, 154 en `6041679` y 171 en `b15dae7`. Para ejecutar las pruebas, consulta [Pruebas](testing.md).

## Productividad por trabajo aprobado

El [recorrido de SPEC-007](../../specs/007-productividad/quickstart.md) pasó en Chromium 149.0.7827.55 a 360 y 1280 píxeles, en español e inglés. Se comprobaron los tiempos por fase, el coste por aprobación, la muestra de primera QA, el descarte y ambas coberturas de salida de AC-006. También se verificaron la carga inicial, la recuperación tras una respuesta 503 simulada y la estabilidad al refrescar. La página no desbordó el ancho y la consola solo registró el fallo inducido.

Los proyectos, los intervalos y las respuestas del recorrido son sintéticos. Se ejercitaron la API local y la vista de Seguimiento. El recorrido no mide el rendimiento de un motor de inferencia real.

## Actualización desde GitHub

Pasaron las 154 pruebas de `./custodia test`, incluida la de pantalla virtual. Las 12 pruebas de actualización usan repositorios temporales, Git real y respuestas simuladas del panel y de systemd. Comprueban que una descarga fallida no aplica una referencia antigua y que una sesión activa impide modificar la instalación.

Se comprobó por separado `custodia update --check` desde otra carpeta contra GitHub y se verificó la identidad del servicio de usuario en ejecución. La instalación local ya incluía la última versión de `main`. El avance directo se probó en clones temporales y el reinicio automático tras ese avance se simuló.

## Razonamiento adaptativo

Los [casos de aceptación](../../specs/001-razonamiento-adaptativo/spec/testing.md) se comprobaron con perfiles y respuestas simulados. Las pruebas de transporte usan sockets locales. El ensayo de relevo ejecuta OpenCode en Bubblewrap, escribe un archivo desde una herramienta y comprueba su contenido en Git tras el corte.

| Casos | Evidencia reproducible |
| --- | --- |
| C01 y C07 | `Policy.test_config_compatibility`, `test_discovery_rechecks_current_model_and_endpoint`, `test_stale_epoch_and_rejection` y `Transport.test_effort_on_wire_and_explicit_rejection` comprueban persistencia, perfiles incompletos, rechazo HTTP y delegación |
| C02 a C06 | `Policy` recorre SDD, vigilancia, fallos, interrupciones, documentación y nube. `Transport.test_delivery_and_review_levels_on_wire` verifica en el servidor las secuencias de Bajo y Alto de entrega, corrección y revisión |
| C08 a C10 | `Measurements` comprueba ambos umbrales, fragmentos divididos, llamadas de herramienta, fin de respuesta, muestras repetidas, datos inválidos y separación entre peticiones |
| C11 y C12 | `test_late_measurement_keeps_recovery`, `test_no_intervention_on_delivery_or_qa`, `test_interrupted_checkpoint_failure_blocks` y `test_refocus_after_tool` verifican sesión, orientación única, bloqueo de integridad, checkpoint y retorno a QA |
| C13 | `test_pause_between_reservation_and_disconnect` sincroniza la pausa con el corte y otra petición en espera. `test_reservation_pause_restart` reconstruye el estado durante el cierre y verifica que el relevo sigue consumido |
| C14 y C15 | `test_isolation_and_policy_switch`, `test_stale_epoch_and_rejection` y `test_edit_unblock_and_reread` comprueban simultaneidad, vuelta al modelo anterior, criterios y relectura SDD |
| C16 | `test_coverage_and_no_text` separa cero, ausencia, parciales y fuentes sin duplicar el consumo. `test_sdd_audit_and_cost_of_approved_units` verifica peso aprobado, generación y rechazos |
| C17 | El recorrido de Chromium pasó en español e inglés a 320, 390 y 1280 píxeles. Comprueba teclado, cambio de política durante un intento, pausa, reanudación, historial, telemetría y vuelta a nivel fijo |

Para repetir C17 con Node, el paquete `playwright` disponible para Node y Chromium instalado para Playwright, ejecuta desde la raíz las siguientes órdenes. El [servidor temporal](../../tests/panel_reasoning.py) simula la respuesta del trabajador y usa las acciones reales del panel.

```bash
node --check web/app.js
PYTHONPATH=. python3 tests/panel_reasoning.py
```

El repositorio no incluye Playwright. Si está instalado fuera de él, indica su carpeta `node_modules` con `NODE_PATH`, por ejemplo `NODE_PATH=/opt/playwright/node_modules PYTHONPATH=. python3 tests/panel_reasoning.py`. Sin el paquete, Node termina con `Cannot find module 'playwright'`.

**Rendimiento pendiente de medición.** NInfer estaba apagado. Queda por comprobar si el servidor real informa del razonamiento durante la generación y qué ahorro se obtiene frente a Bajo fijo y Predeterminado del motor. El [ensayo real de SPEC-018](#ensayo-real-del-adaptativo-spec-018) midió después la escala de tres niveles de 2.7.0 frente a Bajo fijo y Muy alto fijo; Predeterminado del motor sigue sin medir. El [protocolo de comparación](../../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento) usa copias independientes y mide tiempo, tokens, cobertura y calidad por peso aprobado. La suite simulada no mide ese ahorro.

## Correcciones de la auditoría (13-12-2026)

Antes de incorporar el modo adaptativo, la suite incluía 117 pruebas. En una instalación limpia sin Xvfb preparado se ejecutaron 116 y se omitió `test_display`. Con la pantalla virtual preparada pasaron las 117. También se comprobaron las órdenes de ejemplo de los README y el manifiesto de la [guía SDD](../reference/managed-sdd-contract.md).

En Chromium se recorrieron el panel en español e inglés, la pausa y reanudación, la edición de tareas, la cola, la telemetría y el cambio de agente a 320, 390 y 1280 píxeles de ancho. Las capturas de los README se generaron con proyectos y mediciones ficticios.

## Estabilidad de las revisiones de QA (SPEC-006)

Rama `006-estabilidad-qa`, con la base `506a9d2`. La suite pasó con 253 pruebas y código de salida 0 al verificar la especificación (tras T008), frente a las 202 de la línea base de la rama. Pasó con 249 al registrar la documentación (T007). Cada tarea tuvo su revisión independiente en [`specs/006-estabilidad-qa/reviews/`](../../specs/006-estabilidad-qa/reviews/). Los recuentos corresponden a ese momento.

| Tarea | Qué se comprobó | Pruebas |
| --- | --- | --- |
| T001 | Clasificación de las diferencias de la copia: seguimiento y producto, orden, tope de 200, enlaces, permisos y rutas inválidas | `test_session_integrity.py`, clase `ReviewChanges` |
| T002 | El dictamen se conserva si solo cambia el seguimiento y la comprobación corre sobre una copia limpia. Sin comando de comprobación se descarta. Textos del evento y de la nota, con rutas largas recortadas por la izquierda | `test_session_integrity.py`, clase `TrackingChanges` |
| T003 | Orden de no modificar archivos versionados en la revisión ordinaria y en la auditoría, y rutas sin dictamen en el encargo siguiente | `test_session_integrity.py` |
| T004 | Contador, bloqueo al tercer descarte sin rondas, reinicios, estado anterior sin el campo y tareas independientes en SDD | `test_qa_recovery.py`, clase `DirtyLimit` |
| T005 | Copia con `.git` superficial: dos commits, estado limpio, tamaño independiente del historial, rutas con caracteres especiales, índice por copia y recurso a la copia completa | `test_qa_copies.py`, clase `Copies` |
| T006 | Aviso de crecimiento una vez por tarea y umbral, con estado mal formado | `test_qa_copies.py`, clase `Growth` |
| T008 | Hallazgos de la auditoría final: el tercer descarte conserva el dictamen perdido en el historial, los umbrales de crecimiento se evalúan por separado y una medición fallida no pierde el checkpoint | `test_qa_recovery.py`, clase `DirtyLimit`, y `test_qa_copies.py`, clase `Growth` |

Las pruebas se contrastaron con mutaciones del código: quitar un control, cambiar un umbral o una constante hace fallar al menos una prueba. Dos mutaciones sobrevivieron al principio, el URI sin codificar de T005 y la repetición del aviso de T006. Se reforzaron las pruebas hasta que fallaron. La medida del `.git` se tomó con datos sintéticos: con 30 commits de 256 KiB aleatorios el `.git` pasó de 7724 KiB a 540 KiB en la copia ligera.

La investigación que originó la especificación parte de los registros de una noche con un proyecto real. Solo se conservan en [su análisis](../../specs/006-estabilidad-qa/analysis.md) medidas agregadas y anónimas.

### Observación en uso real (2026-12-15)

Tras cerrar la especificación se reinició el servicio con el código final y se dejó 4 h 52 min con el mismo proyecto gestionado de la noche que originó SPEC-006. Se midió a partir del historial del proyecto (últimos 200 eventos), el registro del servicio y `git count-objects`. Solo se conservan medidas agregadas.

| Medida | Noche anterior | Tras SPEC-006 |
| --- | --- | --- |
| Dictámenes descartados por cambios en la copia | 21 seguidos | 0 |
| Sesiones de QA con cambios de seguimiento | 19, todas descartadas | 3 (de 129 a 143 archivos), con el dictamen conservado |
| Hallazgos de QA que llegaron a corrección | 0 de 10 `FAIL` | 2 de 2, con la comprobación posterior en verde |
| Tareas aprobadas por QA independiente | 0 | 1, tras dos vueltas de corrección |
| Memoria máxima y intercambio del servicio | 9,1 GiB y 3,2 GiB | 7,3 GiB y 143 MiB |
| `/tmp` ocupado al terminar | cerca del límite proyectado | 15 MiB, con un almacén de 5,26 GiB |
| Avisos de crecimiento | no existían | 3, con el aumento (de 1 a 313 MiB) y el total |

Se observaron en vivo el dictamen conservado (FR-003), el evento con el recuento (FR-005), la copia ligera (FR-009) y el aviso de crecimiento (FR-010). El bloqueo al tercer descarte (FR-008) no se ejerció, porque ninguna sesión modificó código o pruebas. Solo lo cubren las pruebas. Las sesiones de QA duraron entre 19 y 40 min, frente a una mediana de 12 min antes de SPEC-003. No se midió la causa. El almacén del proyecto gestionado siguió creciendo unos 300 MiB por checkpoint con binarios que sus pruebas regeneran, un efecto que queda fuera del alcance.

### Limitaciones

- No se ejecutaron pruebas con inferencia real (`./custodia live`): son optativas y requieren el motor libre. No se comprobó que un modelo obedezca la orden reforzada del encargo. El contador de tres descartes acota el coste si no la obedece.
- Los umbrales de 1 GiB y de 128 MiB se redujeron con `patch` en las pruebas. No se probó un repositorio gestionado de más de 1 GiB.
- La observación en uso real cubre un solo proyecto y una sola sesión de 4 h 52 min, y se limita a los últimos 200 eventos del historial.
- Una sesión que además modifica código o pruebas se sigue descartando. Solo se acota a tres descartes.

## Comprobación de la documentación

Se revisaron los enlaces internos, las imágenes referenciadas y los identificadores de sección de los documentos Markdown. Los ejemplos de alta de los README en español e inglés se ejecutaron contra un panel temporal sin trabajadores. Ambos crearon el plan de dos tareas con igual peso y la implementación en pausa.

El validador aceptó el ejemplo JSON del contrato SDD acompañado de documentos de prueba y la especificación completa del razonamiento adaptativo. Estas comprobaciones cubren el alta y la estructura de los planes. La revisión documental no ejecutó la implementación de los ejemplos ni las pruebas opcionales con inferencia real.

## Adopción de SDD (SPEC-005)

Las 202 pruebas de `./custodia test` pasaron en 31,5 s sin omisiones y todas las comprobaciones del [quickstart](../../specs/005-sdd-foundation/quickstart.md) se ejecutaron en la rama `005-sdd-foundation` desde la base `1509bca`, con 45 commits en el registro en el momento del registro. Los recuentos corresponden a ese momento.

| Comprobación | Resultado |
| --- | --- |
| §1 Preparación | Árbol e índice limpios, sin cambios sin preparar en archivos versionados |
| §2 Cobertura | 64 requisitos, 64 criterios y 14 tareas, sin incidencias |
| §3 Enlaces | 110 archivos Markdown versionados, 0 enlaces rotos |
| §4 Conservación | 0 bloques sin trasladar de los cuatro documentos antiguos |
| §5 Privacidad | 28 coincidencias que revisar en el commit de auditoría: 6 archivos con el dato sintético `/home/x` (revisiones de T002, T005, T007 y T014, aclaraciones de SPEC-005 y este registro) y 22 en mensajes de commit (20× la dirección de coautoría autorizada `noreply@qwen.ai` y 2× `/home/x` en cuerpos antiguos). Ninguna es dato privado; el recuento crece en uno por cada commit posterior con coautoría |
| §6 No regresión | `core/`, `web/`, `custodia`, `pyproject.toml` y `.gitignore` intactos; `tests/` solo modifica `test_core.py` (1 línea) y añade `test_docs.py`; el manifiesto documentado es idéntico al de la base |
| §7 Suite | 202 pruebas OK en 31,5 s, sin omisiones (línea base 171 más las 31 de `tests/test_docs.py`) |
| §9 Estilo | Ruff sin incidence en `tests/test_docs.py` y `tests/test_core.py` |

### Prueba de reanudación con un agente nuevo

Subagente de OpenCode sin historial previo, modelo nemotron-3.5-super-vl-free, usando solo el contenido versionado del repositorio. Identificó la especificación activa en 4 lecturas (AGENTS.md, constitución, flujo de trabajo e índice) y usó 9 lecturas de archivo en total, dentro del límite de diez. Señaló como próxima acción T014, pendiente, con la dependencia T013 ya verificada.

| # | Respuesta, con su cita |
| --- | --- |
| 1 | Orden de lectura de diez pasos, de AGENTS.md al código y las pruebas afectados (AGENTS.md, «Lectura obligatoria y orden») |
| 2 | Numeración con el máximo de números históricos, mínimo tres cifras, y reserva con un `spec.md` en `DRAFT` y su fila en el índice (workflow.md, «Numeración») |
| 3 | `SPEC-NNN`, `FR`, `NFR`, `AC`, `TNNN` y `ADR-NNNN`, secuenciales y sin reutilizar (workflow.md, «Identificadores») |
| 4 | La fase 3 crea `plan.md` con research, data-model, contracts y quickstart, y nada se implementa hasta `READY` (workflow.md, «Fases») |
| 5 | `tasks.md` con cada tarea citando requisitos y criterios, con dependencias y un resultado revisable por separado (workflow.md, «Fases» fase 5 y «Formatos») |
| 6 | Cuando la especificación está en `READY` o `IN_PROGRESS` y cumple los 13 criterios de la Definition of Ready (definition-of-ready.md) |
| 7 | `./custodia test` antes de cerrar, comprobación en navegador si se modifica `web/`, validaciones de la tarea y quickstart (AGENTS.md, «Validación») |
| 8 | Encargo neutral con marcadores, revisor con contexto nuevo y preferiblemente modelo distinto, e informe con la plantilla de revisión (qa-policy.md, «Encargo de revisión») |
| 9 | Estado `VERIFIED` con casilla `[x]` y una revisión independiente `APPROVED`; `IN_QA → VERIFIED` exige que el commit revisado contenga el de la tarea (workflow.md, «Estados de una tarea») |
| 10 | `VERIFIED` al cumplir los 12 criterios de la Definition of Done y la auditoría final `APPROVED`; el push no forma parte del DoD (definition-of-done.md) |
| 11 | Conventional Commits en español, con commits de tarea, checkpoint y registro de QA, y coautoría solo con `Co-Authored-By` (workflow.md, «Commits e integración») |
| 12 | Cada push, el force push, la reescritura de historial, la escucha fuera de loopback y los casos reservados al responsable (constitución, X y XI) |
| 13 | Reanudación en siete pasos desde `git status` hasta la primera tarea no verificada, y relevo con checkpoint antes de detenerse (workflow.md, «Reanudación» y «Relevo entre agentes y proveedores») |

Ninguna respuesta incorrecta o incompleta: cada una cita archivo y sección, y coincide con el contenido del repositorio.

El 2026-12-17, [SPEC-011](../../specs/011-versionado/spec.md) añadió el criterio de versionado a la Definition of Done y elevó su total a 13. La tabla recoge el recuento vigente durante esta prueba.

### Limitaciones

- La prueba de reanudación usó un subagente del mismo entorno que la coordinación, con un modelo distinto del coordinador. La independencia es de sesión y contexto (qa-policy.md).
- Las pruebas con inferencia real (`./custodia live`) no se ejecutaron: son optativas y requieren el motor libre.
- Los diagramas Mermaid no se renderizaron localmente: se comprobaron estructuralmente.


## Precisión y coste de la revisión independiente (SPEC-008)

Rama `008-revision-eficiente`. Cada tarea tuvo su revisión independiente en [`specs/008-revision-eficiente/reviews/`](../../specs/008-revision-eficiente/reviews/). T001 y T003 necesitaron una segunda ronda. La suite pasó con 297 pruebas al verificar T003, también con un Python 3.11.17 instalado en el entorno, y con 342 pruebas correctas al cerrar la convergencia, sin inferencia real. T004 necesitó cinco rondas, todas centradas en el borde de `--local`, y la quinta quedó `APPROVED` con tres hallazgos bajos que se corrigieron después y cubre la auditoría final.

| Tarea | Qué se comprobó | Pruebas |
| --- | --- | --- |
| T001 | Pauta de rechazo en el encargo inicial y en las continuaciones, sugerencias opcionales, caso mixto y conservación de FIX, descarte, interrupción y parada por integridad | `test_qa_recovery.py`, clase `QAVerdict` |
| T002 | Un solo bloque idéntico de especificación antes del límite, bloques casi iguales, QA nueva sin notas de desarrollo, guía del límite y comprobación independiente | `test_session_integrity.py`, clase `ReviewContext` |
| T003 | Una copia de trabajo activa a la vez en modo ligero y completo, adjuntos del primer fallo, gate repetido, interrupción, enlace externo, carpetas sin permisos y fallo de limpieza | `test_qa_copies.py`, clase `Release` |
| T004 | Selección de esfuerzo Bajo/Alto/Alto/Alto, degradación, reserva real de QA, puntuación con oráculo, clasificación ciega, orden permutado, perfil ausente o incompatible y cobertura parcial | `test_review_cost.py` |

La simulación de [quickstart.md](../../specs/008-revision-eficiente/quickstart.md) termina con código 0 y recomienda la candidata, por construcción de los datos prefijados. No mide rendimiento real.

### Limitaciones

El ensayo con motor local lo ejecutó después [SPEC-010](../../specs/010-ensayo-real-revision/spec.md): véase [Ensayo real de QA](#ensayo-real-de-qa-spec-010). Las pruebas de copias de SPEC-008 simulan `sandbox.invoke` y `sandbox.check`, así que no ejercitaron Bubblewrap real, y el contenido de los recibos se probó con respuestas sintéticas.

## Capturas temporales y crecimiento de Git

[SPEC-009](../../specs/009-capturas/spec.md) se validó con repositorios sintéticos.

| Tarea | Evidencia |
| --- | --- |
| T001 | OpenCode con Xvfb y un modelo simulado recibe el PNG de la copia de revisión. La lectura directa externa sigue denegada. La prueba independiente comprobó el aviso ante una lectura fallida y la separación entre la revisión, el original y la comprobación |
| T002 | Git SHA-1 y SHA-256, rutas con saltos de línea, blobs compartidos, enlaces, límite de registros y bytes, plazo y cancelación. Los avisos de crecimiento y el diagnóstico de imágenes se mantienen separados |
| T003 | Tres ejecuciones en Bubblewrap y un turno sin cambios. Ambas variantes versionaron el recurso de producto. La variante temporal conservó una versión de la referencia. El control acumuló cuatro, incluida la inicial, pese a la exclusión |

La suite final ejecutó 261 pruebas. El recorrido con OpenCode usa respuestas simuladas y el historial usa imágenes sintéticas. Estos resultados no miden la adopción en proyectos gestionados.

## Evidencia de live y live-queue (SPEC-013)

El 2026-12-18 pasaron las 18 pruebas de [evidencia](../../tests/test_live_evidence.py), las 12 de disponibilidad y la suite completa. Se reprodujeron con dobles los dos falsos positivos: un revisor que siempre devuelve OK ya no da éxito en la cola, y un archivo con un método y tres funciones libres cuenta un caso en `live`. El recuento se ejecutó en Bubblewrap sobre proyectos sintéticos. Los cierres por plazo, turnos, bloqueo, dictamen ausente, aceptación y error técnico se distinguen con relojes simulados y conservan el informe anterior. No se consultó ningún motor ni se ejecutó inferencia real, y no se midió el plazo de 720 segundos ni los cinco turnos con un modelo real.

## Decisión del ensayo de QA (SPEC-014)

El 2026-12-18 pasaron las 59 pruebas del [banco de QA](../../tests/test_review_cost.py) y la suite completa. Cubren los tres defectos reproducidos con datos sintéticos: pistas en el recibo, cuatro falsos OK que no impedían recomendar a la candidata y un dato de tokens ausente que decidía por el orden. `python3 tests/live_review.py --simulate` mantiene la recomendación de candidata y la advertencia de simulación, con columnas y una línea de decisión nuevas. No se consultó ningún motor. La vista ciega reduce las pistas explícitas, no las de estilo ni la coincidencia de un plazo funcional con una duración real. Se aceptan como límites.

## Disponibilidad del motor antes de las pruebas (SPEC-012)

El 2026-12-18 pasaron las nueve pruebas de [disponibilidad](../../tests/test_live_engine.py) y las 45 del [banco de QA](../../tests/test_review_cost.py). La salida de `python3 tests/live_review.py --simulate` coincidió byte a byte con la de `44d0d85`.

Se probaron las tres entradas con un servidor de loopback y datos temporales. Con trabajo activo, cola o señal insuficiente no hubo solicitudes de generación y los informes anteriores se conservaron. Se comprobó el cambio a ocupado antes de la reserva, la liberación de los bloqueos al salir y la ausencia de recomendación en el banco. El agotamiento del tiempo de espera se simuló en el transporte.

No se consultó el motor del operador durante la implementación ni se ejecutó inferencia real. Las pruebas no miden el rendimiento de un modelo ni garantizan que un cliente externo no empiece después de la lectura.

La primera revisión de T001 detectó que dos longitudes HTTP contradictorias podían ocultar una petición en espera. La décima prueba reproduce la respuesta ambigua en las tres entradas y exige el cierre por ocupación desconocida antes de iniciar el trabajo.

La primera auditoría final encontró un corte de conexión que parecía un fragmento final de tamaño cero. Tras T002 pasaron las 12 pruebas de disponibilidad y las 45 del banco, con la misma salida simulada. Las tres entradas reconocieron la cola en la respuesta completa y rechazaron los cortes en el tamaño del segundo fragmento y en el delimitador final. El control libre completo superó la sonda del banco.

## Ensayo real de QA (SPEC-010)

**Resultado: ensayo cerrado sin veredicto y sin recomendación.** Nada cambia: la política de producción sigue siendo la que ya había, sin que el ensayo la respalde ni la contradiga, y no se atribuye ventaja a la política uniforme ni a la candidata.

El 2026-12-18, con la autorización del responsable, se ejecutó `tests/live_review.py --local --run` con el motor local configurado por defecto (`ninfer/qwen4-35b-a3b`, un solo carril, sin nube ni Internet, perfil, datos y raíz temporales, niveles Bajo y Alto declarados en un perfil mínimo de loopback y política adaptativa). La aplicación efectiva del nivel en el servidor no es verificable desde Custodia, de modo que la medida es la del nivel solicitado. El piloto proyectó menos de dos horas de motor y se completó la cobertura exigida: las 360 revisiones y los 24 planes (tres rondas de referencia con tres repeticiones y una ronda de casos nuevos, rotando variantes y alternando controles). Ninguna revisión se interrumpió ni modificó la entrega, y las comprobaciones de Custodia no interceptaron ningún falso OK.

La clasificación ciega resultó imposible: ninguno de los 186 recibos de rechazo se puede presentar sin revelar la variante con la vista de [SPEC-014](../../specs/014-decision-ensayo-qa/spec.md). El modelo escribe notas libres, con soluciones propuestas, identificadores y cantidades con unidades, y no se atiene a las etiquetas de evidencia. Según el contrato, un recibo que no se puede ocultar invalida la comparación, de modo que el banco se cierra sin veredicto y conserva lo medido. Después se añadieron al encargo instrucciones de formato, un recibo canónico que conserva solo la primera frase de cada campo etiquetado y casos A y B sin pistas léxicas. Un piloto de 36 revisiones de entregas defectuosas con esos cambios dio 14 recibos presentables de 36, todavía insuficiente. Esos cambios, el recibo canónico y el cierre limpio por recibos no presentables se comprobaron con pruebas y con ese piloto y con la reanudación del estado del primer intento, pero no en una ejecución completa nueva. La huella de lo que se mide (casos, planes, encargo y recibo canónico) forma parte de la configuración fija, de modo que el estado del primer intento ya no es reanudable con el código actual.

Agregados informativos, **sin clasificar y sin valor de recomendación** (primer intento, con el encargo y los casos previos a las instrucciones de formato):

| Variante | Rechazos de entregas defectuosas | Rechazos de entregas correctas | Aprobaciones de entregas correctas | Mediana (rango) s por revisión | Peso aprobado que supera el oráculo (de 80) | Tiempo de planes s |
| --- | --- | --- | --- | --- | --- | --- |
| vigente | 60/60 | 1 | 59/60 | 8,4 (3,3-38,3) | 80 | 586 |
| uniforme | 60/60 | 2 | 58/60 | 10,9 (3,6-34,4) | 80 | 651 |
| candidata | 60/60 | 3 | 57/60 | 10,3 (2,8-35,4) | 80 | 621 |

Con este motor las tres variantes rechazan todas las entregas defectuosas y completan todos los planes con el peso máximo, de modo que la comparación no distingue calidad y solo muestra una diferencia de tiempo pequeña. Los rechazos de entregas correctas no se pudieron clasificar (injustificados o reproducidos). Los tokens constan en todas las revisiones, pero no se comparan sin veredicto.

Límites: un solo motor y modelo, casos sintéticos muy pequeños que el modelo resuelve casi siempre, ninguna clasificación por una persona ni por la sesión provisional y una sola ejecución completa. Para obtener una recomendación haría falta un formato de recibo estructurado que la vista ciega pueda presentar, o una persona que clasifique, y casos más difíciles. SPEC-004 sigue sin evidencia que cite: el Alto uniforme no se activa.

El estado y los recibos del ensayo son privados y no se publican. Deuda declarada al cierre de SPEC-010: el doble de `execute` en las pruebas no cubre la copia de QA ni `check_delivery` con el `Office` real (cubiertos solo por el ensayo real), la vista ciega descarta toda comparación ante un solo recibo no presentable y las pruebas de `review_trial.py` tardan unos 30 segundos.

## Segunda ronda del ensayo de QA (SPEC-016)

El 2026-12-20 pasaron las 486 pruebas de la suite con datos temporales. La [revisión de la comparación](../../specs/016-segunda-ronda-ensayo-qa/reviews/T002-review.md) comprobó con datos sintéticos que 56, 56 y 60 rechazos presentables de 60 por variante pueden cambiar la recomendación con igual calidad y coste. La discrepancia entre la decisión ordinaria y la emparejada cerró el ensayo sin veredicto. La [revisión de reanudación](../../specs/016-segunda-ronda-ensayo-qa/reviews/T003-review.md) comprobó la interrupción durante la presentación y el rechazo de respuestas truncadas al cambiar de clasificador.

El 2026-12-21, con la autorización del responsable, se ejecutó `tests/live_review.py --local --run` desde el commit `7f8cfc8` (2.8.2), con el motor local configurado por defecto (`ninfer/qwen4-35b-a3b`), un solo carril, sin Internet ni nube, y hogar, datos y raíz temporales. El servicio del responsable estaba en pausa y el motor libre. El ensayo se cerró sin recomendación a los 13 minutos, en el piloto de presentabilidad, antes de la matriz:

| Variante | Rechazos de defectuosas | Presentables | Proporción | Tiempo (s) |
| --- | --- | --- | --- | --- |
| vigente | 12 | 6 | 50 % | 200 |
| uniforme | 12 | 7 | 58 % | 248 |
| candidata | 12 | 7 | 58 % | 192 |

El piloto temporal previo midió tres revisiones (11 a 21 s) y un plan manual (73 s) y no cerró el ensayo. Causa del cierre: ninguna variante llega a los dos tercios de rechazos presentables que exige SPEC-016-FR-004. La matriz de 360 revisiones y 24 planes no se ejecutó y no hubo nada que clasificar. Los recibos de la segunda ronda siguen sin poder presentarse a ciegas en la proporción necesaria, aunque mejoran frente a SPEC-010, donde no se presentó ninguno. Los resultados anteriores de SPEC-010 corresponden al protocolo original.

Límites: el piloto mide solo 12 rechazos de defectuosas por variante, en una única ejecución, y el cierre no estima la calidad de las variantes: solo indica que sus recibos no se pueden presentar a ciegas en la proporción exigida.

**Resultado de la segunda ronda: sin veredicto.** El cierre en el piloto es definitivo para esta ronda y no requiere clasificación humana. La política de QA de producción no cambia. Una ronda posterior necesitaría recibos que se puedan presentar a ciegas en al menos dos tercios de los rechazos, o un criterio de validez distinto, y requeriría su propia especificación y autorización.

## Adaptativo de tres niveles (SPEC-017)

El 2026-12-21 el recorrido de Chromium pasó en español e inglés a 320, 360, 390 y 1280 píxeles. Con un servidor temporal y sesiones sintéticas se comprobó la ayuda del perfil, la conservación del intento activo al configurar, la reanudación con Bajo, Alto o Muy alto según el peso, el motivo en sesión e historial y el retorno a un nivel fijo. El recorrido incluye carga y error controlado, sin errores inesperados de consola ni desbordamiento de la página.

La prueba de transporte comprueba el nivel solicitado. No se midieron la aplicación interna del nivel, el coste real ni la calidad con un servidor de inferencia.

Para T002, `Policy.test_cost_by_requested_level` cierra intentos de Bajo y Alto en desarrollo, corrección y QA, repite un cierre tardío y reinicia la oficina. Los agregados por nivel suman lo mismo que `stats.evaluation` y omiten el trabajo manual. `test_invalid_level_costs_are_ignored` comprueba que un mapa inválido se omite del estado y vuelve a empezar al cerrar el siguiente intento. El recorrido de Chromium muestra en ambos idiomas y en los cuatro anchos un proyecto con medición completa, parcial, sin peticiones con tiempo cero y sin tokens medidos, y la ausencia de datos ante un mapa corrupto. Los datos son sintéticos y no reflejan el coste de un motor real.

Para T003, el recorrido comprueba en ambos idiomas y en los cuatro anchos que la tarjeta de la guía del panel describe la escala de tres niveles y no la política de 2.6.0.

## Integración continua (SPEC-019)

El 2026-12-21 el flujo se validó en una [propuesta de prueba](https://github.com/Zanwel/custodia/pull/1) contra `main`. La primera ejecución pasó con Python 3.11 y falló con 3.14.10 en una prueba de `test_review_cost` que dependía de la pila del intérprete. Tras corregirla, la ejecución del commit `7cb3342` pasó en 4 min 15 s: 527 pruebas con Python 3.14.10 y con 3.11.18, una omitida (pantalla virtual), `test_evidence` ejecutada con el historial completo y el recorrido de Chromium en ambos idiomas y los cuatro anchos. Un commit con una prueba que fallaba a propósito y otro sin OpenCode en el `PATH` hicieron fallar los dos trabajos de la suite.

La versión final del flujo, con un grupo de concurrencia propio para cada ejecución de `main`, se ejecutó por primera vez al publicar `487ffe4` en `main` el 2026-12-21 y pasó en 4 min: 527 pruebas con Python 3.14.10 y con 3.11.18, una omitida, y el recorrido de Chromium en ambos idiomas y los cuatro anchos ([ejecución](https://github.com/Zanwel/custodia/actions/runs/50807974645)).

El flujo no mide el rendimiento ni sustituye a las pruebas con inferencia real.

## Releases en GitHub (SPEC-022)

El 2026-12-21, con autorización del responsable, se enviaron las etiquetas `v2.0.0` a `v2.8.1` y se crearon sus releases con `python3 tests/release_notes.py --ref origin/main publicar vX.Y.Z` desde el equipo del coordinador. Las 18 [releases](https://github.com/Zanwel/custodia/releases) tienen el título «Custodia X.Y.Z» y las notas de su sección del registro. La 2.8.1 quedó marcada como la más reciente. Repetir la publicación de `v2.8.1` editó su release sin crear otra, y sus notas coinciden con la salida de `notas 2.8.1`.

| Versión | Commit | Regla |
| --- | --- | --- |
| 2.8.1 | `487ffe4` | verificada |
| 2.8.0 | `72b8091` | verificada |
| 2.7.1 | `c0ab6b4` | verificada |
| 2.7.0 | `afbaed9` | verificada |
| 2.6.0 | `0ee852d` | verificada |
| 2.5.5 | `c5e165a` | verificada |
| 2.5.4 | `7ba1fc0` | verificada |
| 2.5.3 | `92768e1` | verificada |
| 2.5.2 | `b079e50` | verificada |
| 2.5.1 | `397baf2` | verificada |
| 2.5.0 | `8925a12` | verificada |
| 2.4.0 | `891aba1` | verificada |
| 2.3.0 | `7811567` | verificada |
| 2.2.2 | `d201d1d` | verificada |
| 2.2.1 | `506a9d2` | verificada |
| 2.2.0 | `b15dae7` | citada |
| 2.1.0 | `6041679` | citada |
| 2.0.0 | `065e121` | citada |

Las notas de 2.1.0 y 2.2.0 enlazan a `main` en los documentos que no existían en esos commits. La primera ejecución del flujo `.github/workflows/release.yml` en GitHub fue la de la etiqueta `v2.8.2`, enviada con autorización del responsable el mismo día ([ejecución 50840122167](https://github.com/Zanwel/custodia/actions/runs/50840122167)). Terminó en verde en 12 segundos: creó la release «Custodia 2.8.2» con las notas de su sección, idénticas a la salida de `notas 2.8.2`, y la marcó como la más reciente. Quedan 19 releases, sin duplicados.

## Piloto del conjunto difícil (SPEC-021)

El 2026-12-21, con la autorización del responsable, se ejecutó `tests/hard_pilot.py --local --run` desde el commit `f9669b4` (2.8.1), con el motor local configurado por defecto (`ninfer/qwen4-35b-a3b`), un solo carril, sin Internet ni nube, y hogar, datos y raíz temporales. El servicio del responsable estaba en pausa y el motor libre. Duró 15 minutos.

| Familia | Errores | Concluyentes |
| --- | --- | --- |
| G | 0 | 8 |
| H | 0 | 8 |
| I | 0 | 8 |
| J | 0 | 8 |
| K | 0 | 8 |

Resultado: **saturado**. 40 de 40 revisiones, ninguna inconclusa ni interceptada por Custodia, y ningún error: el revisor rechazó todas las entregas defectuosas y aprobó todas las correctas y alternativas. Con el criterio fijado antes de medir, el conjunto G a K no distingue a este revisor con la política de producción y no justifica una especificación que lo use en un ensayo de políticas. El sesgo del piloto es prudente: un rechazo de una defectuosa cuenta como acierto sin clasificar su fundamento.

## Ensayo real del adaptativo (SPEC-018)

El 2026-12-21, con la autorización del responsable, se ejecutó `tests/adaptive_trial.py --local --run` desde el commit `d268195`, con el motor local configurado por defecto (`ninfer/qwen4-35b-a3b`), un solo carril, sin Internet ni nube, y hogar, datos y raíz temporales. El servicio del responsable estaba en pausa y el motor libre. Los 27 planes terminaron en 52 minutos, muy por debajo de la estimación de más de un día. La salida, sin cambios salvo el formato:

| Escenario | Variante | Planes | Peso correcto mediano | Tiempo por unidad (s) | Rango | Tokens por unidad | Sin completar | Fallos de oráculo | Rechazos | Subidas | Degradadas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sencillo | bajo | 3 | 10.0 | 6.4 | 6.2–8.5 | 2046.4 | 0 | 1 | 0 | — | 0 |
| sencillo | muy-alto | 3 | 10.0 | 11.8 | 7.9–12.3 | 4354.2 | 0 | 0 | 0 | — | 0 |
| sencillo | adaptativo | 3 | 10.0 | 8.8 | 7.1–12.8 | 3015.0 | 0 | 0 | 0 | 0 | 0 |
| auditoria | bajo | 3 | 10.0 | 6.7 | 5.6–7.0 | 2106.2 | 0 | 0 | 0 | — | 0 |
| auditoria | muy-alto | 3 | 10.0 | 9.0 | 8.7–11.4 | 3121.3 | 0 | 0 | 0 | — | 0 |
| auditoria | adaptativo | 3 | 10.0 | 9.2 | 8.4–10.4 | 3170.1 | 0 | 0 | 0 | 0 | 0 |
| exigente | bajo | 3 | 6.0 | 20.5 | 19.1–32.4 | 7619.7 | 0 | 0 | 1 | — | 0 |
| exigente | muy-alto | 3 | 6.0 | 35.8 | 29.3–38.4 | 14506.5 | 0 | 0 | 0 | — | 0 |
| exigente | adaptativo | 3 | 6.0 | 25.2 | 22.0–38.3 | 9244.2 | 0 | 0 | 0 | 0 | 0 |

| Escenario | Variante | Peso aprobado mediano | Terminó | Plazo | Bloqueo | Turnos | Relevos | Tiempo activo total (s) | Sin completar: tiempo activo (s) | Tokens generados | Cobertura de tokens (planes, peticiones) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sencillo | bajo | 10.0 | 3 | 0 | 0 | 0 | 0 | 195 | 0 | 62531 | 3/3, 134/134 |
| sencillo | muy-alto | 10.0 | 3 | 0 | 0 | 0 | 0 | 320 | 0 | 114964 | 3/3, 144/144 |
| sencillo | adaptativo | 10.0 | 3 | 0 | 0 | 0 | 0 | 288 | 0 | 98576 | 3/3, 165/165 |
| auditoria | bajo | 10.0 | 3 | 0 | 0 | 0 | 0 | 193 | 0 | 61346 | 3/3, 161/161 |
| auditoria | muy-alto | 10.0 | 3 | 0 | 0 | 0 | 0 | 291 | 0 | 99841 | 3/3, 172/172 |
| auditoria | adaptativo | 10.0 | 3 | 0 | 0 | 0 | 0 | 281 | 0 | 95030 | 3/3, 182/182 |
| exigente | bajo | 6.0 | 3 | 0 | 0 | 0 | 0 | 432 | 0 | 158751 | 3/3, 220/220 |
| exigente | muy-alto | 6.0 | 3 | 0 | 0 | 0 | 0 | 621 | 0 | 245418 | 3/3, 213/213 |
| exigente | adaptativo | 6.0 | 3 | 0 | 0 | 0 | 0 | 513 | 0 | 190764 | 3/3, 228/228 |

Coste por nivel solicitado (turnos, segundos activos, tokens generados):


- bajo: low 65 turnos, 820 s, 282628 tokens
- muy-alto: xhigh 57 turnos, 1231 s, 460223 tokens
- adaptativo: low 18 turnos, 323 s, 116186 tokens; high 27 turnos, 548 s, 194109 tokens; xhigh 16 turnos, 210 s, 74075 tokens

Límite: en sencillo, el escenario no provocó subidas de nivel.
Límite: en auditoria, el escenario no provocó subidas de nivel.
Límite: en exigente, el escenario no provocó subidas de nivel.
Adaptativo frente a bajo: sin ventaja. 0 escenarios favorables; desfavorables: sencillo, auditoria, exigente.
- sencillo: 0 tríos ganados, 3 perdidos, 0 neutros; mediana 8.8 s frente a 6.4 s.
- auditoria: 0 tríos ganados, 3 perdidos, 0 neutros; mediana 9.2 s frente a 6.7 s.
- exigente: 1 tríos ganados, 2 perdidos, 0 neutros; mediana 25.2 s frente a 20.5 s.
Adaptativo frente a muy-alto: ventaja. escenarios favorables: sencillo, exigente.
- sencillo: 2 tríos ganados, 1 perdidos, 0 neutros; mediana 8.8 s frente a 11.8 s.
- auditoria: 2 tríos ganados, 1 perdidos, 0 neutros; mediana 9.2 s frente a 9.0 s.
- exigente: 3 tríos ganados, 0 perdidos, 0 neutros; mediana 25.2 s frente a 35.8 s.

Resultado según SPEC-018-FR-004:

- **Adaptativo frente a Muy alto fijo: ventaja.** Reduce el tiempo activo por unidad aprobada en sencillo (8,8 s frente a 11,8 s) y en exigente (25,2 s frente a 35,8 s, los tres tríos ganados), con el mismo peso correcto y sin fallos de oráculo. En auditoría empata en la práctica (9,2 s frente a 9,0 s). Genera un 16 % menos de tokens en total (384.370 frente a 460.223); por unidad, un 31 % menos en sencillo, un 36 % menos en exigente y un 2 % más en auditoría.
- **Adaptativo frente a Bajo fijo: sin ventaja.** Bajo es más rápido en los tres escenarios con el mismo peso correcto mediano, pero tuvo un fallo de oráculo en sencillo y un rechazo en exigente que las otras variantes no tuvieron.

Límites: tres repeticiones por combinación, un solo modelo y planes sintéticos pequeños. Ningún escenario provocó subidas de nivel tras un rechazo, así que el ensayo no mide el tramo Muy alto de la escala por subida. El resultado orienta la configuración y no cambia nada por sí solo.

## Gobierno del repositorio (SPEC-023)

El 2026-12-21, tras la publicación autorizada de `main` y de la etiqueta `v2.9.2`, `gh api repos/Zanwel/custodia --jq .license.spdx_id` devolvió `MIT`: GitHub detecta la licencia de `LICENSE`. `gh api repos/Zanwel/custodia/private-vulnerability-reporting` devuelve `{"enabled":true}`. El flujo de releases creó «Custodia 2.9.2» y la marcó como la más reciente, y la suite de ese envío pasó en verde.

## Comprobaciones largas (SPEC-025)

Validación del 2026-12-22 con OpenCode 2.6.6 y un modelo simulado, sin inferencia real ni cuota externa.

| Comprobación | Resultado |
| --- | --- |
| CPU durante un trabajo dormido en segundo plano, con el código anterior: dos ejecuciones de 18 min | 14 y 13 muestras de 102 por encima del umbral, todas por el propio `opencode`. El corte de 15 min no llegaba |
| El mismo trabajo con la medida nueva | Dos cortes a los 901 s por falta de actividad en un prototipo. La revisión de T007 obtuvo otro corte a los 901 s con el código definitivo |
| Trabajo de 280 procesos cortos durante 5 min | Con el código anterior, 1 muestra de 23 por encima del umbral. Con la medida nueva, activo en todas y terminado con un recibo `OK`, primero en un prototipo y después con el código definitivo, en la revisión de T007 |
| Trabajo breve en segundo plano con el código definitivo | OpenCode emite `background_wait`, abre otro paso al terminar y la sesión acaba con `OK` |
| Recorrido de desarrollo, QA y aprobación con `sandbox.check` real | El comando completo se ejecuta una vez con evidencia reutilizable y dos sin ella |
| Fallos posteriores al checkpoint: segundo checkpoint, excepción e interrupción | El HEAD registrado sigue al día y el turno siguiente llega a QA |

Límites de lo verificado:

- Los plazos de 40 y 60 minutos, 2 y 4 horas y 24 horas se comprobaron con reloj simulado, límites reducidos o evidencias modificadas.
- No se ha medido el ahorro en un proyecto real, ni si el encargo reduce las llamadas a herramientas inexistentes.
- No se ha medido el consumo de la pantalla virtual en reposo. El límite de 4 horas acota ese caso.

## Creación guiada (SPEC-028)

Validación del 2026-12-22 con agentes y modelo simulados, sin inferencia real ni cuota externa.

| Comprobación | Resultado |
| --- | --- |
| [Recorrido del asistente](../../tests/panel_creation.cjs) en Chromium, en español e inglés, a 320, 360, 390 y 1280 píxeles | Las ocho combinaciones pasan: proyecto nuevo, ampliación desde la ficha, cancelación, plan manual con historial, examen de cinco carpetas, rechazos dentro del diálogo, importación, vigilancia y plan manual. Sin errores de consola, sin desbordamiento horizontal y sin textos sin traducir en las pantallas recorridas |
| Texto dinámico | Un supuesto con una etiqueta `img` y un hito y una tarea con marcas HTML se muestran como texto |
| Ciclo de documentación | [Pruebas](../../tests/test_extend.py) con Git real: dos pasadas, cuota, reinicio, conservación de aprobaciones, requisitos sustituidos y cancelación tras un corte |

Límites de lo verificado:

- Ni Claude Code ni Codex han ejecutado el encargo nuevo. No se ha medido cuántos intentos necesitan para superar las reglas ni la cuota que consume el repaso.
- No se ha medido si un modelo local implementa mejor con esta documentación.
- La búsqueda de expresiones abiertas usa una lista cerrada. Un hueco redactado de otra forma depende del repaso.

## Panel, velocidades y detección de agentes (SPEC-029)

Validación del 2026-12-22 sin inferencia real ni cuota externa.

| Comprobación | Resultado |
| --- | --- |
| [Velocidades](../../tests/test_speed.py) | Un servidor simulado envía los eventos que produce el código público de llama.cpp: recuentos y tiempos acumulados, progreso de la entrada con `timings` sin tokens generados y contadores que solo suman la salida al terminar. Se cubren los cambios de ritmo, las peticiones diminutas, los cambios de motor y los servidores que rechazan los campos opcionales |
| Coste del análisis | Unos 8,5 µs por fragmento, frente a los 2 ms que separan dos tokens a 500 tok/s |
| [Búsqueda de agentes](../../tests/test_tools.py) | Con el `PATH` de una unidad de systemd antigua, Claude Code 2.1.355 y Codex 0.179.0 responden a `--version` dentro del aislamiento, con un perfil vacío y sin iniciar sesión |
| [Recorrido de las vistas](../../tests/panel_overview.py) | En Chromium, a 320, 360, 390 y 1280 px y en los dos idiomas: el control en cada estado, los avisos, los medidores, un plan de 225 tareas, el refresco con un texto a medio escribir, los filtros de Actividad y la barra de guardado. En los dos temas mide el contraste de los textos y del foco sobre los píxeles de ocho vistas y del asistente |

Límites de lo verificado:

- NInfer no se ha probado con `timings_per_token` y `return_progress` juntos. Si ignora el segundo, Prefill se conoce al terminar la lectura de la entrada en lugar de durante ella.
- Tampoco se ha ejecutado un servidor llama.cpp real: su comportamiento se ha leído en el código.

## Auditoría general (SPEC-031)

Validación del 2026-12-22 con datos sintéticos, sin inferencia real ni cuota externa.

| Comprobación | Resultado |
| --- | --- |
| [Recorrido de las vistas](../../tests/panel_overview.py) en Chromium, a 320, 360, 390 y 1280 px y en los dos idiomas | En un plan de 225 tareas, **Todas** muestra las 225, también recién abierta la ficha. El contador de la cola coincide con su vista. **Editar criterio** y **Desbloquear** solo aparecen donde el servidor los admite. La ficha de un proyecto inexistente está traducida |
| Recorridos del [asistente](../../tests/panel_creation.py) y del [razonamiento](../../tests/panel_reasoning.py) | Pasan las mismas ocho combinaciones |

Límites de lo verificado:

- La auditoría se hizo con proyectos sintéticos y agentes simulados. No se probaron un motor local, Claude Code ni Codex reales.

## Revisión antes de las comprobaciones largas (SPEC-032)

Validación del 2026-12-23 con agentes simulados y datos sintéticos, sin inferencia real ni cuota externa.

| Comprobación | Resultado |
| --- | --- |
| [Orden y clasificación](../../tests/test_review_first.py) | Turnos completos con Git real y duraciones inyectadas. Una comprobación de 51 minutos espera al dictamen, se ejecuta una vez sobre una copia limpia y vuelve a ir primero después de un fallo |
| Comprobación sin resultado, con Bubblewrap real | Los códigos 124, 127, 134 y 137 y los límites sin salida y total se distinguen de un fallo normal y de un aislamiento que no arranca. También con la pantalla virtual |
| Encargos y continuaciones | Cada fase recibe solo las indicaciones que le corresponden |

Límites de lo verificado:

- No se ha medido si un modelo local sigue las indicaciones nuevas ni cuánto tiempo ahorran. Hace falta una ejecución real de un proyecto con una suite larga.
- Ninguna prueba espera 10 minutos de verdad.

## Lectura de las capturas temporales (SPEC-033)

Validación del 2026-12-23 con el OpenCode instalado dentro de Bubblewrap y un modelo simulado, sin inferencia real.

| Comprobación | Resultado |
| --- | --- |
| [Recorrido de permisos](../../tests/test_transport.py) | `read`, `glob` y `grep` alcanzan la carpeta y sus subcarpetas, y la imagen llega al modelo. Se deniegan `write` y `edit` en ella, y `read` en otro archivo de `/tmp`, una carpeta de nombre parecido, una ruta con `..` y el directorio personal de la sesión |

No se ha comprobado cuántas capturas examina un modelo real ni si las interpreta bien.

## Entrega con la suite completa pendiente (SPEC-034)

Ensayo del 2026-12-23 con el modelo local `muse-glimmer-1.5-30b`, OpenCode dentro de Bubblewrap y sin Internet, sobre el [proyecto sintético](../../specs/034-entrega-con-suite-pendiente/quickstart.md) de la especificación. La tarea exige una suite de 50 minutos que ejecuta Custodia.

| Versión | Sesiones | Terminan con `OK` | Terminan con `YIELD` |
| --- | --- | --- | --- |
| 3.3.0 | 7 | 2 | 5 |
| Recibo de T001 | 10 | 10 | 0 |
| Cambio completo, con el aviso de T002 | 10 | 10 | 0 |

Las 20 sesiones con el recibo nuevo declararon pendiente la suite completa y ninguna la dio por superada. Las de la 3.3.0 son dos tandas, de cinco y dos sesiones. Los totales describen este modelo y este proyecto: otro modelo puede responder de otra forma.

## Fallos completos en una sola corrección (SPEC-035)

Ensayo del 2026-12-24 con el modelo local `muse-glimmer-1.5-30b`, OpenCode dentro de Bubblewrap y sin Internet, sobre los [dos proyectos sintéticos](../../specs/035-fallos-completos/quickstart.md) de la especificación. Una sesión es correcta si termina con `OK` antes del corte y después pasan todas las pruebas.

Series con el encargo y el guion definitivos, que son las que cuentan para AC-007, y serie de control con el mismo guion:

| Caso | Código de la 3.3.1 | Código de SPEC-035 |
| --- | --- | --- |
| Corrección de 8 defectos en una suite de 64 archivos de 10 segundos | 4 de 5 | 25 de 25 |
| Desarrollo que rompe una suite que el comando no incluye | 1 de 5 | 25 de 25 |

Del total con SPEC-035, diez sesiones de cada caso son de la implementación; diez, de la segunda y la tercera ronda de la revisión de T003, y cinco, de la auditoría final.

Series anteriores, que no cuentan porque cambiaron el texto o el guion. La suite tenía 40 archivos de 20 segundos y el corte era de 400:

| Versión | Corrección | Desarrollo |
| --- | --- | --- |
| Código de la 3.3.1 | 1 de 5 | 4 de 5 |
| Primer texto de T003, serie de la implementación | 5 de 5 | 4 de 5 |
| Primer texto de T003, serie de la revisión | 3 de 5 | 3 de 5 |
| Segundo texto de T003 | 5 de 5 | 5 de 5 |
| Segundo texto de T003, serie interrumpida al cambiarlo | 1 de 1 | — |

Antes de la especificación, otro guion solo para el desarrollo dio 2 de 5 con la 3.3.1 y 4 de 5 con un prototipo del texto.

- Con la 3.3.1, el agente que rompía la suite de navegador entregaba `OK` tras ver fallar los casos o dejaba su actualización pendiente. Con el texto definitivo actualizó las pruebas en todas las sesiones.
- Una sesión de la 3.3.1 y otra de la revisión terminaron con el código 143. En el registro conservado, el agente había lanzado la suite completa, OpenCode la pasó a segundo plano y la sesión se cortó poco después. Encaja con la causa probable que recogen las [aclaraciones](../../specs/035-fallos-completos/spec.md#aclaraciones), pero la orden que la cortó no quedó registrada.

Comprobaciones sin inferencia:

| Comprobación | Resultado |
| --- | --- |
| [Recorrido de las vistas](../../tests/panel_overview.py) en Chromium, a 320, 360, 390 y 1280 px y en los dos idiomas | Con 1000 eventos, Actividad muestra 200. Cada pulsación de **Mostrar más** añade otros 200, y el botón desaparece al llegar al último. El foco pasa al primer evento añadido. Un refresco conserva los mostrados, y cambiar de filtro, de proyecto o de vista vuelve a 200 |
| [Aviso de tamaño](../../tests/test_qa_copies.py) | Con el almacén simulado, la referencia de 12 GiB baja a 1 GiB tras compactar y el aviso vuelve a aparecer al superar 2 GiB. Una bajada menor de 1 GiB no lo repite |

Límites de lo verificado:

- Los resultados de la 3.3.1 cambian mucho entre series, de 1 a 4 de 5 en los dos casos. Con cinco sesiones no se puede medir cuánto mejora cada caso.
- Es un solo modelo. El ensayo no cubre una enumeración incompleta: esa indicación solo se comprobó en el texto.
- Los límites de 60 minutos y de 8 horas de una comprobación se probaron con valores reducidos.
