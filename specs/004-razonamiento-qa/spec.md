# SPEC-004 · Esfuerzo de razonamiento de la revisión ordinaria en modo Adaptativo

- Identificador: SPEC-004
- Estado: CANCELLED
- Cancelación: 2026-12-18, el ensayo real de SPEC-010 se cerró sin veredicto y el responsable decidió no repetirlo ni gastar más motor; se conserva la política vigente
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-008, SPEC-010
- Relacionadas: SPEC-001, SPEC-002, SPEC-003
- Incremento: MINOR
- Versión: pendiente

## Contexto

La propuesta original de esta carpeta, anterior al flujo SDD, se conserva como registro en [spec/overview.md](spec/overview.md) y sus documentos hermanos. Esta especificación la sustituye como fuente de verdad en el formato vigente. Reparte su contenido así:

- La política de producción, la explicación en el panel, las capacidades del perfil y la separación entre dictamen y recuperación pasan a esta especificación.
- La comparación reproducible de niveles ya no se redacta aquí. [SPEC-008](../008-revision-eficiente/spec.md) entregó el banco simulado con sus políticas vigente, uniforme y candidata, y su [regla de decisión](../008-revision-eficiente/contracts/ensayo.md). [SPEC-010](../010-ensayo-real-revision/spec.md) reúne el ensayo real, que es la única fuente de evidencia sobre un motor.

**Política anterior** es la que aplica `reasoning.decide` en la base `8925a12`: en modo Adaptativo con Bajo y Alto, la revisión ordinaria de QA pide Bajo con motivo `review` y la auditoría final pide Alto con motivo `audit`. Los intentos de desarrollo y corrección empiezan en Bajo y suben a Alto tras dos fallos de entrega o dos rechazos de QA. La [documentación del razonamiento](../../docs/architecture/reasoning.md) describe esa política.

## Problema

Una revisión ordinaria en Bajo puede aprobar una entrega defectuosa que supera las pruebas disponibles. En un plan manual, esa aprobación puede ser definitiva, y en SDD solo la auditoría final ofrece otra oportunidad, quizá cuando otras tareas ya dependen del defecto. Los dos rechazos que hoy elevan el esfuerzo de corrección nunca llegan si el revisor deja pasar el error.

Existen dos formas de pedir más esfuerzo, definidas en [Variantes](#variantes). No hay evidencia real de cuál compensa su tiempo, ni de que alguna lo haga. Cambiar la política sin esa evidencia sería una decisión por intuición.

## Motivación

Aplicar a producción el resultado del ensayo de SPEC-010 sin rediseñar la política ni perder las garantías de recuperación, y dejar explicado en el panel por qué un intento pide Alto.

## Objetivos

- O1. En modo Adaptativo, la revisión ordinaria de QA solicita el nivel de la variante que recomiende SPEC-010, y ese nivel y su motivo son visibles en cada intento.
- O2. Las capacidades del perfil, la selección manual, la recuperación, los contadores de calidad y las demás fases siguen como hoy.
- O3. Si SPEC-010 concluye conservar la política anterior, no se cambia ningún archivo de política y se propone al responsable cancelar esta especificación.

## Alcance

- La decisión de esfuerzo de la revisión ordinaria de QA, en `core/reasoning.py`.
- Las pruebas de política, transporte y recuperación que hoy esperan Bajo en esa fase.
- La congelación de la política anterior como referencia del banco de SPEC-008.
- La explicación en el panel, en español e inglés, y la documentación técnica y de usuario.

## Fuera de alcance

- Preparar, ejecutar o puntuar el ensayo con motor real: es SPEC-010.
- Comparar `xhigh` o un nivel intermedio con Alto. SPEC-010 no los cubre, así que no hay evidencia ni especificación para ellos: queda como propuesta del [roadmap](../roadmap.md).
- Cambiar el esfuerzo de desarrollo, de corrección, de la auditoría final o de la documentación local.
- Enviar `xhigh` de forma automática. Solo sigue siendo posible por selección manual.
- Escalar a Muy alto tras dos rechazos, o añadir una segunda opinión automática. Ambas ideas confunden la dificultad de corregir con la de revisar y aumentan los turnos.
- Cambiar el turno único de inferencia por pasarela, el modelo, la ventana, el límite de salida o los permisos.

## Comportamiento existente relevante

- `reasoning.decide(conf, task, rejected)` resuelve el nivel al reservar el intento, con estas precedencias: política convencional, rechazo del parámetro (`rejected`), documentación local (tarea nula), ausencia de Bajo (`unknown`) y después la fase. En QA devuelve `high` con motivo `audit` si hay Alto, o `low` con motivo `limited` si no, para la auditoría, y `low` con motivo `review` para la revisión ordinaria, haya Alto o no.
- `reasoning.quality` aplica una vez la política tras evaluar el intento. En QA, un `FAIL` suma un rechazo adaptativo, hasta dos. Un dictamen favorable seguido de comprobaciones fallidas (`GATE`) no lo suma.
- Cada reserva de turno, incluidas las continuaciones y las sesiones nuevas, vuelve a llamar a `decide` con la configuración y la tarea de ese momento (`core/office.py`, bloque de reserva). `Office` conserva la decisión en el intento en curso y la copia de la configuración. Un reinicio del supervisor descarta el intento en curso: la tarea vuelve a pendiente y el resultado tardío no se evalúa. El historial guarda fase, nivel solicitado y motivo.
- La tarea lleva `weight` (1 a 8), `visual` y `qa`. `qa` cuenta las vueltas de la ronda actual a corrección y sube tanto con un `FAIL` como con un `QA_GATE` (`core/office.py`, cierre del turno). No equivale a los rechazos adaptativos que escalan la corrección.
- La pasarela aplica el nivel a las peticiones del intento. Solo el carril local llama a `decide`: las reservas del carril de nube (documentación y escalado) guardan decisión nula, solo el carril local reserva revisiones, y los supervisores externos no pasan por la reserva de turnos.
- En QA, el umbral de razonamiento es solo observacional (16.384 tokens en Alto, 8.192 en Bajo). Solo desarrollo y corrección pueden interrumpir y reservar el relevo adaptativo (`refocus`), que tiene prioridad sobre la subida por fallos.
- [`tests/live_review.py`](../../tests/live_review.py) toma `reasoning.decide` como política `vigente` y la envuelve para construir `uniforme` y `candidata`. [`tests/test_review_cost.py`](../../tests/test_review_cost.py) fija que la decisión de producción no cambia.

## Variantes

Las dos variantes son las del banco de SPEC-008. Solo se aplican a la revisión ordinaria de QA de un perfil con Bajo y Alto. Con Bajo sin Alto, ambas dejan el resultado actual: `low` con motivo `review`.

| Variante | Condición de la tarea | Nivel | Motivo |
| --- | --- | --- | --- |
| Uniforme | Toda revisión ordinaria | `high` | `uniform` |
| Candidata | Peso 5 o más, carácter visual o `qa` de 2 o más | `high` | `risk` |
| Candidata | Cualquier otra tarea | `low` | `review` |

## Historias de usuario

- HU1. Como responsable, quiero que la revisión ordinaria pida más esfuerzo cuando la evidencia lo justifica, para que un defecto no llegue a aprobarse.
- HU2. Como persona que opera el panel, quiero ver el nivel solicitado y su motivo en cada revisión, para entender el tiempo que consume.
- HU3. Como mantenedor, quiero que un perfil sin Alto, sin Bajo o que rechaza el parámetro, y los carriles de nube, sigan funcionando sin cambios.

## Requisitos funcionales

- **SPEC-004-FR-001** (MUST) En modo Adaptativo con Bajo y Alto declarados, `reasoning.decide` devuelve para la revisión ordinaria de QA el nivel y el motivo que fija la variante adoptada en la tabla de [Variantes](#variantes).
- **SPEC-004-FR-002** (MUST) La variante adoptada es la que recomienda SPEC-010 entre la uniforme y la candidata, y se registra en una aclaración con fecha antes de modificar `core/reasoning.py`. Sin recomendación, no se modifica ningún archivo de política.
- **SPEC-004-FR-003** (MUST) La política convencional aplica el ajuste guardado, la documentación local conserva su regla y un rechazo explícito del parámetro delega con motivo `rejected`, sin que la variante cambie ninguno de esos resultados.
- **SPEC-004-FR-004** (MUST) Un perfil sin Bajo confirmado delega con motivo `unknown`, y un perfil con Bajo y sin Alto pide `low` con motivo `review` en la revisión ordinaria.
- **SPEC-004-FR-005** (MUST) Un perfil que anuncia `xhigh` no lo recibe de forma automática: el nivel solo es `xhigh` por selección manual.
- **SPEC-004-FR-006** (MUST) Las reservas del carril de nube (documentación y escalado) no reciben decisión de razonamiento, solo el carril local reserva revisiones, y los supervisores externos no pasan por la reserva de turnos.
- **SPEC-004-FR-007** (MUST) La auditoría final conserva Alto con motivo `audit`, o `low` con motivo `limited` si el perfil no declara Alto.
- **SPEC-004-FR-008** (MUST) Desarrollo y corrección conservan su política: empiezan en Bajo, suben a Alto tras dos fallos de entrega o dos rechazos de QA de la tarea, y la orientación posterior al relevo adaptativo conserva su prioridad en Bajo.
- **SPEC-004-FR-009** (MUST) Cada `FAIL` directo de QA suma un rechazo adaptativo con independencia del nivel de la revisión, y un dictamen favorable seguido de dos comprobaciones fallidas (`QA_GATE`) cuenta una sola vez para la recuperación y no suma rechazo adaptativo.
- **SPEC-004-FR-010** (MUST) Los umbrales de razonamiento de QA siguen siendo solo observacionales: no interrumpen la revisión ni reservan el relevo.
- **SPEC-004-FR-011** (MUST) El intento reservado conserva su nivel hasta terminar, aunque se guarde otra política. Una pausa lo termina, y un reinicio lo descarta: la tarea vuelve a pendiente y su resultado no se evalúa.
- **SPEC-004-FR-012** (MUST) Toda reserva posterior, incluidas las que siguen a una pausa, las continuaciones y las sesiones nuevas, aplica la política vigente en ese momento, y reservas con la misma configuración y tarea dan el mismo nivel y el mismo motivo.
- **SPEC-004-FR-013** (MUST) El banco de SPEC-008 conserva su referencia: `vigente` es una copia literal de la política anterior, independiente de `reasoning.decide`, y `uniforme` y `candidata` se construyen sobre ella.
- **SPEC-004-FR-014** (MUST) La ayuda de Adaptativo y la documentación explican en español e inglés cuándo la revisión ordinaria pide Alto, según la variante adoptada.
- **SPEC-004-FR-015** (MUST) **Ver sesión** muestra el nivel y el motivo guardados de cada intento, con la traducción del motivo de la variante adoptada, y las revisiones antiguas conservan los suyos.

## Requisitos no funcionales

- **SPEC-004-NFR-001** (MUST) Se conservan las garantías del supervisor: panel en loopback con validación de origen, objeto y destino, texto dinámico escapado, Bubblewrap, bloqueo del repositorio, turno único por pasarela, aislamiento de QA y verificación independiente. La decisión de esfuerzo no crea turnos ni concede aprobaciones, y no se publican secretos, rutas privadas ni texto de razonamiento.

## Invariantes

- El nivel solicitado nunca es `xhigh` salvo selección manual.
- La decisión es una función de la configuración y de la tarea. No lee el historial del modelo ni el contenido de las sesiones.
- No se implementa ningún cambio de política sin la recomendación de SPEC-010 registrada en una aclaración con fecha.

## Casos límite

- Perfil con Bajo y Alto y una tarea de peso 4, sin carácter visual y con `qa` de 1: con la variante candidata se solicita Bajo con motivo `review`, con la uniforme Alto con motivo `uniform`.
- Perfil que pierde Alto tras detectar modelos de nuevo: la siguiente reserva pide `low` con motivo `review` en revisión ordinaria y `limited` en auditoría, sin alterar los intentos en curso.
- Una revisión en curso al guardar otra política conserva su nivel. La siguiente reserva usa el nuevo.
- Un registro antiguo de QA en Bajo sigue mostrándose con su nivel guardado.
- Un reinicio durante una revisión descarta el intento y su resultado tardío: no se evalúa ni cambia contadores.
- Una tarea cuya `qa` sube por un `QA_GATE` cuenta para la variante candidata como una vuelta a corrección, igual que un `FAIL`.

## Escenarios de error

- Un servidor que rechaza `reasoning_effort` en una revisión Alta aplica la recuperación técnica habitual y delega los intentos posteriores de ese perfil con motivo `rejected`.
- Un cierre por longitud sin texto ni herramientas conserva la recuperación de QA. La orientación y la sesión nueva son reservas nuevas y aplican la política vigente.
- SPEC-010 cierra sin recomendación, ya sea con el veredicto `conservar la vigente`, por cobertura incompleta o por clasificación ciega imposible (cierre sin veredicto): no se modifica `core/reasoning.py`. Con el veredicto `conservar la vigente` o con cobertura incompleta, el coordinador propone al responsable cancelar esta especificación. Si la causa es la clasificación ciega imposible, no hay evidencia a favor ni en contra de la política, de modo que la especificación se mantiene en `READY` a la espera de un nuevo ensayo y el responsable decide si la cancela.

## Criterios de aceptación

- **SPEC-004-AC-001** (SPEC-004-FR-001) Given un perfil con Bajo y Alto en Adaptativo y una tarea en fase QA que no es auditoría, When se llama a `reasoning.decide` con la variante adoptada, Then devuelve exactamente la fila de la tabla de [Variantes](#variantes): con la uniforme `high` y `uniform`, y con la candidata `high` y `risk` para peso 5, para peso 1 con `visual` y para peso 1 con `qa` 2 (alcanzado con dos `QA_GATE`), y `low` y `review` para peso 4 sin `visual` y con `qa` 1.
- **SPEC-004-AC-002** (SPEC-004-FR-002) Given SPEC-010 `VERIFIED` con una recomendación, When se implementa T001, Then una aclaración con fecha cita la variante y el registro de validación de SPEC-010, y la tabla de AC-001 es la de esa variante. Given SPEC-010 sin recomendación, When termina la comprobación, Then `git diff 8925a12 -- core/reasoning.py` queda vacío.
- **SPEC-004-AC-003** (SPEC-004-FR-003) Given configuraciones convencional con ajuste guardado, adaptativa con rechazo del parámetro y adaptativa con documentación local, When se reserva una revisión ordinaria o la documentación local, Then el nivel y el motivo son respectivamente el ajuste guardado con `manual` o `default`, `auto` con `rejected`, y el ajuste de documentación con `docs`, iguales con y sin variante.
- **SPEC-004-AC-004** (SPEC-004-FR-004) Given un perfil sin Bajo y otro con Bajo sin Alto, When se reserva una revisión ordinaria, Then el primero devuelve `auto` con `unknown` y el segundo `low` con `review`.
- **SPEC-004-AC-005** (SPEC-004-FR-005) Given un perfil que declara Bajo, Alto y `xhigh`, otro con Bajo y `xhigh` sin Alto y una tarea de cada fase, When se reserva cada intento en Adaptativo, Then ningún nivel devuelto es `xhigh` y el perfil sin Alto devuelve `low` con `review` en la revisión ordinaria, y con selección manual de `xhigh` en la política convencional se devuelve `xhigh`.
- **SPEC-004-AC-006** (SPEC-004-FR-006) Given un proyecto con una reserva de documentación y otra de escalado en el carril de nube, When se reservan, Then no llaman a `reasoning.decide`, la decisión guardada del intento es nula como antes del cambio, y una tarea en fase QA solo se reserva en el carril local, donde se llama a `decide`.
- **SPEC-004-AC-007** (SPEC-004-FR-007, SPEC-004-FR-008) Given una matriz de configuraciones y tareas fuera de la revisión ordinaria adaptativa con Alto, When se llama a `reasoning.decide`, Then los resultados son los de esta tabla escrita en la prueba y, además, iguales a los de la política anterior congelada del banco: auditoría con Alto `high` y `audit`, sin Alto `low` y `limited`, desarrollo y corrección `low` con `routine`, dos fallos `high` con `failures`, dos rechazos `high` con `rejections`, y la orientación `low` con `refocus`.
- **SPEC-004-AC-008** (SPEC-004-FR-009) Given la secuencia DEV en Bajo con comprobación superada, QA con `FAIL`, FIX en Bajo con entrega verificada, QA con `FAIL`, FIX en Alto interrumpido antes de evaluar, FIX en Alto con entrega verificada y QA con dictamen favorable, When se aplica `reasoning.quality` tras cada resultado, Then los rechazos adaptativos pendientes son 0, 1, 1, 2, 2, 0 y 0, y una pausa y reinicio durante el segundo FIX conservan la subida pendiente.
- **SPEC-004-AC-009** (SPEC-004-FR-009) Given una revisión con dictamen favorable y dos comprobaciones fallidas, When termina, Then `qa` sube una vez, los rechazos adaptativos no suben y la tarea pasa a corrección. Given la misma revisión con la repetición superada, When termina, Then se aprueba una sola vez.
- **SPEC-004-AC-010** (SPEC-004-FR-010) Given una revisión Alta con contadores de razonamiento de 16.383, 16.384 y 16.385 tokens, When se observa la petición, Then no se interrumpe ni se reserva el relevo, y el evento «Umbral observado sin interrupción» aparece una vez desde 16.384 y no aparece a 16.383.
- **SPEC-004-AC-011** (SPEC-004-FR-011) Given una revisión reservada con una política y otra guardada durante el intento, When el intento sigue, Then conserva el nivel de su reserva. Given el mismo intento y una pausa, When se reanuda, Then la reanudación es una reserva nueva con la política guardada. Given el mismo intento y un reinicio, When arranca el supervisor, Then la tarea vuelve a pendiente y el resultado tardío no se evalúa ni cambia los contadores.
- **SPEC-004-AC-012** (SPEC-004-FR-012) Given una revisión que termina por cierre por longitud y dos proyectos con tareas distintas, When se reserva la orientación, la continuación y la sesión nueva, Then cada reserva aplica la política guardada en ese momento, la misma configuración y tarea dan el mismo nivel y motivo en dos reservas, y el estado de un proyecto no altera el del otro.
- **SPEC-004-AC-013** (SPEC-004-FR-013) Given el banco de SPEC-008 con la política de producción cambiada, When se ejecuta `python3 tests/live_review.py --simulate` y las pruebas de `tests/test_review_cost.py`, Then el informe es byte a byte el mismo que antes del cambio, `vigente` devuelve `low` y `review` para toda revisión ordinaria adaptativa con Alto sin llamar a `reasoning.decide`, y la prueba que fijaba la decisión de producción comprueba ahora que coincide con la variante adoptada.
- **SPEC-004-AC-014** (SPEC-004-FR-014) Given la ayuda de Adaptativo en español e inglés, When se abre a 320, 390 y 1280 píxeles, Then contiene el texto de ayuda y el de la guía de uso de la tabla de [Textos del panel](plan.md#textos-del-panel) para la variante adoptada, se maneja con teclado y ningún texto desborda su contenedor.
- **SPEC-004-AC-015** (SPEC-004-FR-015) Given una revisión en curso con la variante adoptada, una revisión antigua en Bajo y un perfil limitado, When se abre **Ver sesión** en ambos idiomas, Then se muestran el nivel y el motivo guardados con la traducción de la clave del motivo de la variante, la antigua conserva `low` con «Revisión ordinaria», y la pausa y el cierre del diálogo funcionan con teclado.
- **SPEC-004-AC-016** (SPEC-004-NFR-001) Given la suite completa con repositorios y datos temporales, When se ejecuta `./custodia test`, Then pasa sin inferencia real, el número de turnos por intento no cambia y ni el diff ni los registros de las pruebas contienen la ruta del hogar temporal ni el texto centinela de razonamiento que inyectan las pruebas.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración guardada, los archivos de estado ni `custodia-sdd/1`. Las configuraciones antiguas sin política siguen siendo convencionales. El historial conserva los niveles ya guardados. Aparece como mucho un motivo nuevo (`uniform` o `risk`) que el panel traduce. El banco de SPEC-008 conserva el significado de `vigente`.

## Aclaraciones

2026-12-18. Cancelada por decisión expresa del responsable. Motivo: el ensayo real de SPEC-010 se cerró sin veredicto y el responsable decidió no repetirlo ni gastar más motor; se conserva la política vigente. No se modificó `core/reasoning.py`. Ninguna de sus tareas llegó a empezar. Si más adelante se quiere reabrir la medición, hace falta una especificación nueva (véase el [roadmap](../roadmap.md)).

2026-12-18. El ensayo de SPEC-010 se cerró sin veredicto porque la clasificación ciega resultó imposible. Se amplía la línea de cierre sin recomendación de los escenarios de error y la cancelación: con ese cierre no hay evidencia a favor ni en contra de la política, así que esta especificación se mantiene en `READY` a la espera de una segunda ronda del ensayo, no se cancela sola y la decisión es del responsable. El objetivo O3 y la sección Cancelación siguen aplicándose al veredicto `conservar la vigente` y a la cobertura incompleta.

2026-12-17. La propuesta legada se reescribe en el formato vigente. Decisiones de esta redacción:

- La comparación de niveles y su ensayo real salen de esta especificación y quedan en SPEC-008 y SPEC-010. SPEC-004 consume su resultado.
- **Autorización del responsable.** El responsable autorizó el 2026-12-17 que la variante la fije la recomendación de SPEC-010 entre las dos variantes definidas arriba, y que si no hay recomendación no cambie nada. Elegir entre ellas con esa regla no es una decisión de producto nueva, así que registrar la variante en una aclaración no devuelve la especificación a revisión. Cambiar sus condiciones o añadir otra variante sí aplica la [gestión de cambios](../workflow.md#gestión-de-cambios).
- **Recomendación.** Es el veredicto `adoptar candidata` o `adoptar uniforme` que publica el banco real según la [regla de decisión de SPEC-008](../008-revision-eficiente/contracts/ensayo.md), registrado según SPEC-010-FR-005 en el registro de validación y aprobado en la revisión final de SPEC-010. Cualquier otro cierre del ensayo, sea el veredicto `conservar la vigente` por resultados contradictorios o sin ventaja, o un cierre sin recomendación por cobertura incompleta, equivale a que no hay recomendación.
- **Transiciones.** Mientras SPEC-010 no esté `VERIFIED`, esta especificación puede llegar a `READY`, pero no a `IN_PROGRESS`, según las [transiciones del flujo de trabajo](../workflow.md#estados-de-una-especificación).
- **Cancelación.** La cancelación de una especificación la decide el responsable. Si SPEC-010 concluye conservar la política anterior, el coordinador la propone y registra la decisión con fecha.
- **Contraste con el código.** `qa` cuenta vueltas a corrección por `FAIL` o `QA_GATE`, como registra la investigación de SPEC-008. La variante candidata usa esa señal tal cual.

## Suposiciones

- SPEC-010 publicará el veredicto del banco y los agregados que lo sustentan en `docs/development/validation.md` y su revisión final los aprobará. Se confirmará al revisar SPEC-010, que incluye ese requisito.
- El perfil de OpenCode del motor del ensayo declara Bajo y Alto. Se confirmará con las comprobaciones de `--local` de SPEC-008.

## Criterios de éxito

La política de producción coincide con la variante recomendada por el ensayo real y se explica en el panel, sin cambios en las garantías del supervisor, o la política anterior se conserva con la conclusión documentada y la cancelación decidida por el responsable.
