# SPEC-008 · Precisión y coste de la revisión independiente

- Identificador: SPEC-008
- Estado: VERIFIED
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-007
- Relacionadas: SPEC-004, SPEC-006, SPEC-010
- Incremento: MINOR
- Versión: 2.5.0

## Contexto

La [investigación de SPEC-006](../006-estabilidad-qa/research.md) registra rechazos por exigir mejoras ajenas al criterio. La [observación posterior](../../docs/development/validation.md#observación-en-uso-real-2026-12-15) deja abierta la causa de la duración de QA.

## Problema

El encargo ordinario pide FAIL si algo falla sin delimitar qué defectos justifican el rechazo. Repetir contexto y pruebas consume tiempo y una aprobación incorrecta puede pasar inadvertida.

## Motivación

Reducir correcciones sin fundamento y tiempo de revisión manteniendo la detección de defectos.

## Objetivos

Delimitar defectos y sugerencias, eliminar duplicados del contexto, liberar copias agotadas y comparar en simulación esfuerzos de razonamiento con controles de calidad. La comparación con inferencia real pasa a SPEC-010.

## Alcance

QA de tarea manual y SDD. Optimización de la vida de las copias temporales también en auditoría. Candidato adaptativo en el banco de pruebas local, con su simulación y la comprobación de las condiciones de la entrada local.

## Fuera de alcance

Activar niveles nuevos por defecto, aprobar automáticamente, abreviar la auditoría final, compartir sesiones DEV con QA, cambiar recibos o reutilizar pruebas de otra entrega.

Ejecutar el ensayo real con motor local: repositorios de referencia con oráculo, ejecutor en Bubblewrap y lectura de la clasificación ciega. Lo cubre [SPEC-010](../010-ensayo-real-revision/spec.md).

## Comportamiento existente relevante

`brief`, `nudge` y `Office.execute` ya distinguen sesiones nuevas y continuaciones. `spec.context` selecciona referencias. `reasoning.decide` solicita Bajo en QA ordinaria adaptativa y Alto en auditoría si el perfil lo admite.

## Historias de usuario

Como responsable quiero que un rechazo indique qué se incumple y cómo reproducirlo, y que una mejora opcional no desencadene una vuelta a FIX.

## Requisitos funcionales

- **SPEC-008-FR-001** (MUST) Indicar al revisor ordinario cuándo corresponde un rechazo basado en evidencia.

- **SPEC-008-FR-002** (MUST) Separar sugerencias opcionales de los motivos de rechazo en las instrucciones.

- **SPEC-008-FR-003** (MUST) Eliminar bloques SDD idénticos antes de recortar el contexto de revisión.

- **SPEC-008-FR-004** (MUST) Orientar revisiones sucesivas a comprobar primero el criterio y después las regresiones evitando repetir acciones sin causa.

- **SPEC-008-FR-005** (MUST) Liberar cada árbol temporal de QA y de comprobación en cuanto deje de ser necesario.

- **SPEC-008-FR-006** (MUST) Implementar en el ensayo una política adaptativa por riesgo con degradación compatible.

- **SPEC-008-FR-007** (MUST) Comparar en el banco simulado la política actual, Alto uniforme y la candidata con una referencia oculta, y comprobar las condiciones de la entrada local antes de cualquier ensayo real.

## Requisitos no funcionales

- **SPEC-008-NFR-001** (MUST) Mantener intactas las garantías de integridad, aislamiento y recuperación de QA.

## Invariantes

La revisión siempre examina la entrega actual. Solo un dictamen válido, la comprobación aplicable y las garantías de integridad permiten aprobar.

## Casos límite

Si una regresión reproducible coincide con una sugerencia, prima el defecto. La ausencia de evidencia de cumplimiento nunca justifica un OK.

## Escenarios de error

Si el modelo devuelve FAIL pese a las instrucciones se mantiene FAIL. Los problemas técnicos siguen la recuperación actual y no se reinterpretan como éxito.

## Criterios de aceptación

- **SPEC-008-AC-001** (SPEC-008-FR-001) Given un encargo inicial y otro tras FIX, When se genera la instrucción, Then ambos exigen para FAIL el criterio incumplido, regresión demostrada o defecto de seguridad verificable, con pasos, resultado esperado y observado.

- **SPEC-008-AC-002** (SPEC-008-FR-002) Given una preferencia estética no requerida y un caso mixto, When se examinan las pautas iniciales y de continuación, Then la preferencia sola se informa como opcional sin pedir FIX y el defecto del caso mixto exige FAIL.

- **SPEC-008-AC-003** (SPEC-008-FR-003) Given una referencia repetida cuyo segundo bloque ocultaría otro distinto dentro del límite, When se forma una QA nueva, Then aparece una sola copia del bloque, entra el distinto y permanecen criterio completo, comando, HEAD, reglas visuales y recibo.

- **SPEC-008-AC-004** (SPEC-008-FR-004) Given una sesión nueva tras FIX y una continuación por límite, When se componen los mensajes, Then se exige evidencia actual sin heredar notas de desarrollo, se conserva la guía del límite y se mantiene la comprobación independiente.

- **SPEC-008-AC-005** (SPEC-008-FR-005) Given una QA favorable con primer intento fallido y segundo correcto, When se crea cada gate, Then ya no existe el árbol anterior, los adjuntos del primer error siguen disponibles si se guardaron y se verifican dos copias limpias.

- **SPEC-008-AC-006** (SPEC-008-FR-006) Given perfil Bajo/Alto y tareas ordinaria, peso 5, visual y con dos vueltas a FIX, When se reserva QA candidata, Then solicita respectivamente Bajo, Alto, Alto y Alto, con Bajo si falta Alto y auto si falta Bajo o se rechazó el parámetro.

- **SPEC-008-AC-007** (SPEC-008-FR-007) Given una matriz sintética con un falso OK adicional y menor tiempo de la candidata, When se calcula la recomendación, Then se rechaza la recomendación de la candidata y se publican por separado calidad, tiempo, cobertura y coste por peso correcto. Given dos FAIL sobre el mismo defecto del caso B, uno reproducido y otro estético sin fundamento, When se introducen las dos clasificaciones a ciegas, Then solo el primero suma detección y el segundo impide recomendar la variante si empeora el control. Sin clasificación o perfil comparable no hay recomendación.

- **SPEC-008-AC-008** (SPEC-008-NFR-001) Given un FAIL con sugerencia, una modificación de código, una interrupción y un cambio externo de HEAD en casos separados, When termina cada sesión, Then se conservan respectivamente FIX, descarte, interrupción y parada por integridad sin aprobaciones.

- **SPEC-008-AC-009** (SPEC-008-FR-007) Given un entorno con HOME, datos y raíz temporales, un perfil temporal válido y un motor simulado, y otro con el hogar real, un perfil enlazado, un perfil incompatible o un motor ocupado, When se ejecuta el banco con `--local`, Then en ambos casos termina con código 1, sin recomendación ni conexiones externas, y en el válido declara que el recorrido real no está implementado. Sin opción o con ambas termina con código 2.

## Compatibilidad

Sin cambios de CLI, configuración, panel, API, estado ni custodia-sdd/1. Los modos manual y adaptativo instalados conservan su política de niveles.

## Aclaraciones

2026-12-17. La selección por dificultad usa las vueltas de la ronda vigente. La evaluación del fundamento de los rechazos requiere validación ciega independiente en el ensayo real.

2026-12-17. SPEC-004 sigue como propuesta de Alto uniforme. Aquí se contrasta además un candidato por riesgo con las métricas de SPEC-007 antes de recomendar su adopción. Cambiar la política operativa requerirá revisión propia. No se precisa autorización adicional según X.2. Se conservan permisos y turno único y se excluyen operaciones destructivas y publicaciones.

2026-12-17. Cambio de alcance decidido por el responsable tras la segunda ronda de QA de T004. El ejecutor del ensayo real con motor local sale de SPEC-008 y pasa a SPEC-010. Motivo: exige repositorios de referencia, un oráculo, ejecución aislada y una persona clasificadora que no pueden verificarse sin un motor libre, y el MUST original no precisaba esa frontera. Se acotan FR-007, el contrato `ensayo.md`, `quickstart.md`, `research.md`, el plan y T004. AC-006 y AC-007 no cambian, porque ya se verifican con una matriz sintética. Se añade AC-009 para observar la comprobación de las condiciones de `--local`. Aprobaciones afectadas: la ronda 2 de la revisión de la especificación (`5836f4018ae2`) queda invalidada hasta una nueva ronda. T001 a T003 siguen verificadas porque no tocan el ensayo, y T004 sigue en `IN_PROGRESS`. `--local` solo valida condiciones, se cierra con código 1 y no emite recomendación. Mientras no exista SPEC-010 no hay recomendación operativa. No se necesita autorización adicional: no se consume cuota ni se cambia la política.

## Suposiciones

Peso, carácter visual y vueltas a FIX son aproximaciones a dificultad. El ensayo estratifica por caso para poder descartarlas.

## Criterios de éxito

Menos caracteres en entradas redundantes y una sola copia de trabajo desechable activa en el caso normal. La ventaja en calidad o velocidad requiere el ensayo comparativo real de SPEC-010. Aquí se verifica la comparación simulada.
