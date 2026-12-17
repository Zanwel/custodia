# SPEC-004 · Esfuerzo de razonamiento de la revisión ordinaria en modo Adaptativo

- Identificador: SPEC-004
- Estado: CHANGES_REQUESTED
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-008, SPEC-010
- Relacionadas: SPEC-001, SPEC-002, SPEC-003

## Contexto

La propuesta original de esta carpeta, anterior al flujo SDD, se conserva como registro en [spec/overview.md](spec/overview.md) y sus documentos hermanos. Esta especificación la sustituye como fuente de verdad en el formato vigente. Reparte su contenido así:

- La política de producción, la explicación en el panel y la separación entre dictamen y recuperación pasan a esta especificación.
- La comparación reproducible de niveles ya no se redacta aquí. [SPEC-008](../008-revision-eficiente/spec.md) entregó el banco simulado, con las políticas vigente, uniforme y candidata, y [SPEC-010](../010-ensayo-real-revision/spec.md) reúne el ensayo real, que es la única fuente de evidencia sobre un motor.

En modo Adaptativo, con un perfil que declara Bajo y Alto, [`reasoning.decide`](../../core/reasoning.py) solicita hoy Bajo en toda revisión ordinaria de QA y Alto en la auditoría final. Los intentos de desarrollo y corrección empiezan en Bajo y suben a Alto tras dos fallos de entrega o dos rechazos de QA. La [documentación del razonamiento](../../docs/architecture/reasoning.md) describe esa política.

## Problema

Una revisión ordinaria en Bajo puede aprobar una entrega defectuosa que supera las pruebas disponibles. En un plan manual, esa aprobación puede ser definitiva, y en SDD solo la auditoría final ofrece otra oportunidad, quizá cuando otras tareas ya dependen del defecto. Los dos rechazos que hoy elevan el esfuerzo de corrección nunca llegan si el revisor deja pasar el error.

Existen dos formas de pedir más esfuerzo: Alto en toda revisión ordinaria, o solo en las tareas de riesgo (peso 5 o más, carácter visual o dos vueltas a corrección). No hay evidencia real de cuál compensa su tiempo, ni de que alguna lo haga. Un cambio de política sin esa evidencia sería una decisión por intuición.

## Motivación

Aplicar a producción el resultado del ensayo de SPEC-010 sin rediseñar la política ni perder las garantías de recuperación, y dejar explicado en el panel por qué un intento pide Alto.

## Objetivos

- O1. En modo Adaptativo, la revisión ordinaria de QA solicita el nivel de la variante que recomiende SPEC-010, y esa decisión es visible en cada intento.
- O2. Las capacidades del perfil, la selección manual, la recuperación y los contadores de calidad siguen como hoy.
- O3. Si SPEC-010 no recomienda ninguna variante, la política de producción no cambia y esta especificación se cancela con esa conclusión.

## Alcance

- La decisión de esfuerzo de la revisión ordinaria de QA, en `core/reasoning.py`.
- Las pruebas de política, transporte y recuperación que hoy esperan Bajo en esa fase.
- La explicación en el panel, en español e inglés, y la documentación técnica y de usuario.
- La congelación de la política anterior como referencia comparable del banco de SPEC-008.

## Fuera de alcance

- Preparar, ejecutar o puntuar el ensayo con motor real: es SPEC-010.
- Cambiar el esfuerzo de desarrollo, de corrección, de la auditoría final o de la documentación local.
- Enviar `xhigh` de forma automática. Solo sigue siendo posible por selección manual.
- Escalar a Muy alto tras dos rechazos, o añadir una segunda opinión automática. Ambas ideas confunden la dificultad de corregir con la de revisar y aumentan los turnos.
- Cambiar el turno único de inferencia por pasarela, el modelo, la ventana, el límite de salida o los permisos.

## Comportamiento existente relevante

- `reasoning.decide(conf, task, rejected)` resuelve el nivel al reservar el intento. La rama de QA devuelve `high` con motivo `audit` si la tarea es una auditoría, y `low` con motivo `review` en caso contrario. Sin Alto en el perfil, la auditoría degrada a `low` con motivo `limited`.
- Sin Bajo confirmado el motor decide (`unknown`). Un rechazo explícito del parámetro delega los intentos posteriores del perfil (`rejected`). La documentación local y la política convencional tienen su propia regla.
- `reasoning.quality` aplica una vez la política tras evaluar el intento. En QA, un `FAIL` suma un rechazo adaptativo, hasta dos. Un `GATE` o un `OK` no lo cuentan.
- `core/office.py` toma una copia de la configuración al reservar el turno y la pasarela aplica ese nivel a las peticiones del intento. El historial guarda fase, nivel solicitado y motivo.
- La recuperación de QA (`QA_GATE`, cierre por longitud sin acciones, umbral observacional de 16.384 tokens de razonamiento en Alto) es independiente de la elección de nivel.
- [`tests/live_review.py`](../../tests/live_review.py) toma `reasoning.decide` como política vigente al comparar variantes.

## Historias de usuario

- HU1. Como responsable, quiero que la revisión ordinaria pida más esfuerzo cuando la evidencia lo justifica, para que un defecto no llegue a aprobarse.
- HU2. Como persona que opera el panel, quiero ver el nivel solicitado y su motivo en cada revisión, para entender el tiempo que consume.
- HU3. Como mantenedor, quiero que un perfil sin Alto, sin Bajo o que rechaza el parámetro siga funcionando sin cambios.

## Requisitos funcionales

- **SPEC-004-FR-001** (MUST) En modo Adaptativo con Bajo y Alto declarados, la revisión ordinaria de QA solicita el nivel que fija la variante adoptada para esa tarea, con el motivo guardado de esa variante, y lo conserva durante todo el intento, incluidas las continuaciones y la sesión nueva. La auditoría final conserva Alto con motivo `audit`.
- **SPEC-004-FR-002** (MUST) La variante adoptada es la que recomienda SPEC-010 entre la uniforme (Alto en toda revisión ordinaria) y la candidata (Alto con peso 5 o más, carácter visual o dos vueltas a corrección). La elección se registra en una aclaración con fecha antes de implementar. Sin recomendación, la política de producción no cambia.
- **SPEC-004-FR-003** (MUST) Las capacidades del perfil y la selección del usuario prevalecen: Bajo sin Alto pide `low` con motivo `limited`, sin Bajo confirmado o con solo Alto delega con motivo `unknown`, un rechazo explícito del parámetro delega con motivo `rejected`, y la política convencional y la documentación local no cambian. `xhigh` solo se envía por selección manual.
- **SPEC-004-FR-004** (MUST) La elección del nivel de QA no altera los contadores de calidad ni la recuperación: cada `FAIL` directo cuenta una vez para la escalada de corrección con el revisor en Alto o en Bajo, `QA_GATE` cuenta una sola vez para la recuperación y no como rechazo directo, y los umbrales de razonamiento y los cierres por longitud conservan su tratamiento.
- **SPEC-004-FR-005** (MUST) El panel y la documentación explican en español e inglés cuándo la revisión ordinaria pide Alto. **Ver sesión** muestra el nivel y el motivo guardados para cada intento, y las revisiones antiguas conservan los suyos.

## Requisitos no funcionales

- **SPEC-004-NFR-001** (MUST) Se conservan las garantías del supervisor: panel en loopback con validación de origen, objeto y destino, texto dinámico escapado, Bubblewrap, bloqueo del repositorio, turno único por pasarela, aislamiento de QA y verificación independiente. La decisión de esfuerzo no crea turnos ni concede aprobaciones, y no se publican secretos, rutas privadas ni texto de razonamiento.

## Invariantes

- Un intento conserva el nivel con el que se reservó hasta terminar. Guardar otra política afecta a la siguiente reserva autorizada.
- El nivel solicitado nunca es `xhigh` salvo selección manual.
- La decisión es una función de la configuración y de la tarea. No lee el historial del modelo ni el contenido de las sesiones.
- No se implementa ningún cambio de política sin la recomendación de SPEC-010 registrada en una aclaración con fecha.

## Casos límite

- Perfil con Bajo y Alto y una tarea de peso 4 sin carácter visual y sin vueltas a corrección: con la variante candidata se solicita Bajo, con la uniforme Alto.
- Perfil que pierde Alto tras detectar modelos de nuevo: la siguiente reserva degrada a `low` con motivo `limited`, sin alterar los intentos en curso.
- Una revisión en curso al guardar otra política conserva su nivel. La siguiente reserva usa el nuevo.
- Un registro antiguo de QA en Bajo sigue mostrándose con su nivel guardado.

## Escenarios de error

- Un servidor que rechaza `reasoning_effort` en una revisión Alta aplica la recuperación técnica habitual y delega los intentos posteriores de ese perfil.
- Un cierre por longitud sin texto ni herramientas conserva la orientación y la sesión nueva en el nivel de la reserva.
- SPEC-010 cierra sin recomendación o con resultados contradictorios: esta especificación se cancela y la política no cambia.

## Criterios de aceptación

- **SPEC-004-AC-001** (SPEC-004-FR-001) Given un perfil con Bajo y Alto y un plan manual o SDD en Adaptativo, When se reserva una revisión ordinaria inicial, tras una corrección o al retomarla, Then el nivel solicitado y el motivo guardados coinciden con la variante adoptada para esa tarea, la auditoría final conserva Alto con motivo `audit` y nunca se envía `xhigh`.
- **SPEC-004-AC-002** (SPEC-004-FR-001) Given una revisión en curso, When se pausa, se reinicia, se cambia la política guardada o llega una continuación o una sesión nueva, Then ese intento conserva su nivel y la siguiente reserva autorizada aplica la política nueva.
- **SPEC-004-AC-003** (SPEC-004-FR-002) Given la recomendación de SPEC-010, When se implementa la política, Then la variante en `core/reasoning.py` coincide con la de la aclaración fechada, y con SPEC-010 sin recomendación el archivo de política queda sin modificar.
- **SPEC-004-AC-004** (SPEC-004-FR-003) Given perfiles con Bajo sin Alto, con solo Alto, con rechazo explícito del parámetro, convencionales y de documentación local, When se reserva una revisión, Then el nivel, el motivo y la ausencia de sobrescritura coinciden con la tabla vigente, y `xhigh` solo aparece con selección manual.
- **SPEC-004-AC-005** (SPEC-004-FR-004) Given una secuencia de revisiones con dos rechazos directos, un dictamen favorable seguido de dos comprobaciones fallidas, y contadores de razonamiento de 16.383, 16.384 y 16.385 tokens, When se evalúa cada resultado, Then los contadores de rechazo y recuperación son los previstos, no hay relevo por el umbral y los cierres por longitud conservan el nivel de la reserva.
- **SPEC-004-AC-006** (SPEC-004-FR-005) Given el panel en español e inglés a 320, 390 y 1280 píxeles con una revisión en curso, una antigua en Bajo y un perfil limitado, When se abren la ayuda de Adaptativo y **Ver sesión**, Then el texto describe la regla vigente, muestra el nivel y el motivo guardados, la pausa y el cierre del diálogo se manejan con teclado y no hay desbordamiento.
- **SPEC-004-AC-007** (SPEC-004-NFR-001) Given la suite completa con repositorios y datos temporales, When se ejecuta `./custodia test`, Then pasa sin inferencia real, el número de turnos por intento no cambia y los registros no contienen rutas privadas ni texto de razonamiento.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración guardada, los archivos de estado ni `custodia-sdd/1`. Las configuraciones antiguas sin política siguen siendo convencionales. El historial conserva los niveles ya guardados. Se añade, como mucho, un motivo nuevo en los textos del panel para la variante adoptada.

## Aclaraciones

2026-12-17. La propuesta legada se reescribe en el formato vigente. Decisiones de esta redacción:

- La comparación de niveles y su ensayo real salen de esta especificación y quedan en SPEC-008 y SPEC-010. SPEC-004 consume su resultado.
- La variante de producción no se fija todavía: la fijará la recomendación de SPEC-010. Mientras SPEC-010 no esté `VERIFIED`, esta especificación puede llegar a `READY`, pero no a `IN_PROGRESS`, según las [transiciones del flujo de trabajo](../workflow.md#estados-de-una-especificación).
- No se necesita autorización del responsable para esta redacción. Ejecutar el ensayo con motor real, del que depende, requiere la autorización expresa descrita en SPEC-010.

## Suposiciones

- SPEC-010 producirá una recomendación entre las variantes uniforme y candidata, o concluirá que se conserva la vigente. Se confirmará con su revisión final.
- Las tareas conservan los campos `weight`, `visual` y `qa` que usa el banco. Se confirmará en la tarea T001 contra `core/office.py`.
- El perfil de OpenCode del motor del ensayo declara Bajo y Alto. Se confirmará con las comprobaciones de `--local` de SPEC-008.

## Criterios de éxito

La política de producción coincide con la variante recomendada por el ensayo real y se explica en el panel, sin cambios en las garantías del supervisor, o la especificación se cancela con la conclusión de conservar la política vigente.
