# SPEC-004 · Esfuerzo de razonamiento de la revisión ordinaria en modo Adaptativo

- Identificador: SPEC-004
- Estado: CHANGES_REQUESTED
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-008, SPEC-010
- Relacionadas: SPEC-001, SPEC-002, SPEC-003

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
- Cada reserva de turno, incluidas las continuaciones y las sesiones nuevas, vuelve a llamar a `decide` con la configuración y la tarea de ese momento (`core/office.py`, bloque de reserva). `Office` conserva la decisión en el intento en curso y la copia de la configuración. El historial guarda fase, nivel solicitado y motivo.
- La tarea lleva `weight` (1 a 8), `visual` y `qa`. `qa` cuenta las vueltas de la ronda actual a corrección y sube tanto con un `FAIL` como con un `QA_GATE` (`core/office.py`, cierre del turno). No equivale a los rechazos adaptativos que escalan la corrección.
- La pasarela aplica el nivel a las peticiones del intento. Solo el carril local llama a `decide`: en los carriles de nube y de supervisores externos no hay decisión de razonamiento.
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
- **SPEC-004-FR-002** (MUST) La variante adoptada es la que recomienda SPEC-010 entre la uniforme y la candidata, y se registra en una aclaración con fecha antes de modificar `core/reasoning.py`. Si SPEC-010 concluye conservar la política anterior, no se modifica ningún archivo de política.
- **SPEC-004-FR-003** (MUST) Las capacidades del perfil y la selección del usuario prevalecen sobre la variante: la política convencional aplica el ajuste guardado, un rechazo explícito del parámetro delega con motivo `rejected`, la documentación local no cambia, un perfil sin Bajo confirmado delega con motivo `unknown`, un perfil con Bajo sin Alto pide `low` con motivo `review`, y un perfil que anuncia `xhigh` no lo recibe de forma automática.
- **SPEC-004-FR-004** (MUST) Los carriles de nube y de supervisores externos no reciben decisión de razonamiento y su comportamiento no cambia.
- **SPEC-004-FR-005** (MUST) Las demás decisiones de `reasoning.decide` no cambian: la auditoría final pide Alto con motivo `audit` (o `low` con motivo `limited` sin Alto), desarrollo y corrección empiezan en Bajo y suben a Alto tras dos fallos de entrega o dos rechazos de QA, y la orientación posterior al relevo adaptativo conserva su prioridad en Bajo.
- **SPEC-004-FR-006** (MUST) La elección del nivel de QA no altera los contadores de calidad ni la recuperación: cada `FAIL` directo suma un rechazo adaptativo, un dictamen favorable seguido de dos comprobaciones fallidas (`QA_GATE`) cuenta una sola vez para la recuperación y no suma rechazo adaptativo, y los umbrales de razonamiento de QA siguen siendo solo observacionales.
- **SPEC-004-FR-007** (MUST) El intento reservado conserva su nivel hasta terminar, también si se pausa o reinicia. Toda reserva posterior, incluidas las continuaciones y las sesiones nuevas, aplica la política vigente en ese momento, y reservas con la misma configuración y tarea dan el mismo nivel.
- **SPEC-004-FR-008** (MUST) El banco de SPEC-008 conserva su referencia: `vigente` sigue siendo la política anterior, congelada en una función propia del banco, y `uniforme` y `candidata` se construyen sobre ella.
- **SPEC-004-FR-009** (MUST) El panel y la documentación explican en español e inglés cuándo la revisión ordinaria pide Alto. **Ver sesión** muestra el nivel y el motivo guardados de cada intento, y las revisiones antiguas conservan los suyos.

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
- Una tarea cuya `qa` sube por un `QA_GATE` cuenta para la variante candidata como una vuelta a corrección, igual que un `FAIL`.

## Escenarios de error

- Un servidor que rechaza `reasoning_effort` en una revisión Alta aplica la recuperación técnica habitual y delega los intentos posteriores de ese perfil con motivo `rejected`.
- Un cierre por longitud sin texto ni herramientas conserva la recuperación de QA. La orientación y la sesión nueva son reservas nuevas y aplican la política vigente.
- SPEC-010 concluye conservar la política anterior: no se modifica `core/reasoning.py` y el coordinador propone al responsable cancelar esta especificación.

## Criterios de aceptación

- **SPEC-004-AC-001** (SPEC-004-FR-001) Given un perfil con Bajo y Alto en Adaptativo y una tarea en fase QA que no es auditoría, When se llama a `reasoning.decide` con la variante adoptada, Then devuelve exactamente la fila de la tabla de [Variantes](#variantes): con la uniforme `high` y `uniform`, y con la candidata `high` y `risk` para peso 5, para peso 1 con `visual` y para peso 1 con `qa` 2, y `low` y `review` para peso 4 sin `visual` y con `qa` 1.
- **SPEC-004-AC-002** (SPEC-004-FR-002) Given la revisión final aprobada de SPEC-010 con una recomendación, When se implementa T001, Then una aclaración con fecha cita la variante y ese registro y el comportamiento de `decide` coincide con su fila de la tabla. Con la conclusión de conservar la política anterior, `git diff` de `core/reasoning.py` queda vacío.
- **SPEC-004-AC-003** (SPEC-004-FR-003) Given configuraciones convencional con ajuste guardado, adaptativa con rechazo del parámetro, adaptativa sin Bajo, adaptativa con Bajo sin Alto, adaptativa con Bajo, Alto y `xhigh` anunciados, y documentación local, When se reserva una revisión ordinaria, Then el nivel y el motivo son respectivamente el ajuste guardado, `auto` con `rejected`, `auto` con `unknown`, `low` con `review`, el de la variante sin que aparezca `xhigh`, y el ajuste de documentación sin cambios.
- **SPEC-004-AC-004** (SPEC-004-FR-004) Given un proyecto en el carril de nube y otro con supervisor externo, When se reserva una revisión, Then la reserva no llama a `reasoning.decide` y la decisión guardada del intento es nula, como antes del cambio.
- **SPEC-004-AC-005** (SPEC-004-FR-005) Given una matriz de configuraciones y tareas que excluye la revisión ordinaria adaptativa con Alto, When se compara `reasoning.decide` con la política anterior congelada, Then los resultados son idénticos, y en particular la auditoría pide `high` con `audit`, desarrollo y corrección piden `low`, dos fallos o dos rechazos piden `high`, y la orientación pide `low` con `refocus`.
- **SPEC-004-AC-006** (SPEC-004-FR-006) Given la secuencia DEV en Bajo con comprobación superada, QA con `FAIL`, FIX en Bajo con entrega verificada, QA con `FAIL`, FIX en Alto interrumpido antes de evaluar, FIX en Alto con entrega verificada y QA con dictamen favorable, When se aplica `reasoning.quality` tras cada resultado, Then los rechazos adaptativos pendientes son 0, 1, 1, 2, 2, 0 y 0, y con un `GATE` de QA no suben ni la cuenta de rechazos ni la de fallos, mientras `qa` sube una vez. Con contadores de razonamiento de 16.383, 16.384 y 16.385 en una revisión Alta no se interrumpe ni se reserva el relevo.
- **SPEC-004-AC-007** (SPEC-004-FR-007) Given una revisión reservada con una política y la política cambiada y guardada durante el intento, When el intento termina tras una pausa y un reinicio, Then conserva el nivel con que se reservó, y la siguiente reserva autorizada, sea una continuación o una sesión nueva, aplica la política guardada y da el mismo nivel que otra reserva con los mismos datos.
- **SPEC-004-AC-008** (SPEC-004-FR-008) Given el banco de SPEC-008 con la política de producción cambiada, When se ejecuta `python3 tests/live_review.py --simulate` y las pruebas de `tests/test_review_cost.py`, Then el informe es el mismo que antes del cambio, la función congelada devuelve `low` y `review` para toda revisión ordinaria adaptativa con Alto, y la prueba que fijaba la decisión de producción ahora comprueba que coincide con la variante adoptada.
- **SPEC-004-AC-009** (SPEC-004-FR-009) Given el panel en español e inglés a 320, 390 y 1280 píxeles con una revisión en curso, una antigua en Bajo y un perfil limitado, When se abren la ayuda de Adaptativo y **Ver sesión**, Then el texto describe la regla de la variante adoptada, muestra el nivel y el motivo guardados con la traducción del motivo, la pausa y el cierre del diálogo se manejan con teclado y ningún texto desborda su contenedor.
- **SPEC-004-AC-010** (SPEC-004-NFR-001) Given la suite completa con repositorios y datos temporales, When se ejecuta `./custodia test`, Then pasa sin inferencia real, el número de turnos por intento no cambia y ni el diff ni los registros de las pruebas contienen la ruta del hogar temporal ni el texto centinela de razonamiento que inyectan las pruebas.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración guardada, los archivos de estado ni `custodia-sdd/1`. Las configuraciones antiguas sin política siguen siendo convencionales. El historial conserva los niveles ya guardados. Aparece como mucho un motivo nuevo (`uniform` o `risk`) que el panel traduce. El banco de SPEC-008 conserva el significado de `vigente`.

## Aclaraciones

2026-12-17. La propuesta legada se reescribe en el formato vigente. Decisiones de esta redacción:

- La comparación de niveles y su ensayo real salen de esta especificación y quedan en SPEC-008 y SPEC-010. SPEC-004 consume su resultado.
- **Autorización del responsable.** El responsable autorizó el 2026-12-17 que la variante la fije la recomendación de SPEC-010 entre las dos variantes definidas arriba, y que si no hay recomendación no cambie nada. Elegir entre ellas con esa regla no es una decisión de producto nueva, así que registrar la variante en una aclaración no devuelve la especificación a revisión. Cambiar sus condiciones o añadir otra variante sí aplica la [gestión de cambios](../workflow.md#gestión-de-cambios).
- **Recomendación.** Es el veredicto `adoptar candidata` o `adoptar uniforme` que publica el banco real según la [regla de decisión de SPEC-008](../008-revision-eficiente/contracts/ensayo.md), registrado en la revisión final aprobada de SPEC-010. Los resultados contradictorios o sin cobertura completa dan `conservar la vigente`.
- **Transiciones.** Mientras SPEC-010 no esté `VERIFIED`, esta especificación puede llegar a `READY`, pero no a `IN_PROGRESS`, según las [transiciones del flujo de trabajo](../workflow.md#estados-de-una-especificación).
- **Cancelación.** La cancelación de una especificación la decide el responsable. Si SPEC-010 concluye conservar la política anterior, el coordinador la propone y registra la decisión con fecha.
- **Contraste con el código.** `qa` cuenta vueltas a corrección por `FAIL` o `QA_GATE`, como registra la investigación de SPEC-008. La variante candidata usa esa señal tal cual.

## Suposiciones

- SPEC-010 publicará el veredicto del banco y los agregados que lo sustentan en su revisión final. Se confirmará al revisar SPEC-010, que incluye ese requisito.
- El perfil de OpenCode del motor del ensayo declara Bajo y Alto. Se confirmará con las comprobaciones de `--local` de SPEC-008.

## Criterios de éxito

La política de producción coincide con la variante recomendada por el ensayo real y se explica en el panel, sin cambios en las garantías del supervisor, o la política anterior se conserva con la conclusión documentada y la cancelación decidida por el responsable.
