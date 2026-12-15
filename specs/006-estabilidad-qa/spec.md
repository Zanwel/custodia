# SPEC-006 · Estabilidad de las revisiones de QA

- Identificador: SPEC-006
- Estado: CHANGES_REQUESTED
- Tipo: Corrección
- Creada: 2026-12-15
- Dependencias: SPEC-003
- Relacionadas: SPEC-002, SPEC-004

[Plan](plan.md) · [Investigación](research.md) · [Modelo de datos](data-model.md) · [Tareas](tasks.md) · [Análisis](analysis.md) · [Requisitos](checklists/requirements.md)

## Contexto

Custodia revisa cada entrega con un revisor independiente que trabaja sobre una copia del repositorio (`Office.execute`, `core/office.py:1553`). SPEC-003 añadió la comprobación de integridad de esa copia: si el revisor cambia un archivo versionado, el dictamen se descarta y se abre otra revisión limpia (`changed_review_file`, `core/office.py:210`). La comprobación entró en `b15dae7` y se activó en el servicio con el reinicio del 2026-12-14 a las 23:43.

El responsable dejó trabajando a Custodia durante la noche del 14 al 15 de diciembre de 2026 sobre un proyecto gestionado en modo SDD. La [investigación](research.md) reconstruye esa noche a partir del historial del proyecto, los registros de sesión y el registro del servicio. Los datos de ese proyecto son privados y la investigación solo recoge medidas agregadas.

Documentos relacionados: [SPEC-003](../003-integridad-y-continuidad/spec/requirements.md) (RF-001 y DEC-001), [recuperación](../../docs/architecture/recovery.md), [ciclo de una tarea](../../docs/architecture/orchestration.md) y [Sandbox y seguridad](../../docs/architecture/sandbox-and-security.md).

## Problema

1. **Un dictamen válido se descarta por cambios que no afectan al producto.** Una única tarea consumió 21 sesiones de QA descartadas seguidas durante unas 10 horas (8,4 h de sesión activa, con una 22.ª interrumpida por la pausa). De las 21, 19 emitieron un recibo válido (10 `FAIL` y 9 `OK`) y Custodia las descartó todas. Cada evento nombraba solo el primer archivo que difería, siempre de seguimiento (un relevo, un registro de decisiones o una imagen de evidencia). Las instrucciones permanentes del proyecto ordenan actualizar esos archivos tras cada unidad y el encargo manda respetar las instrucciones locales, de modo que el revisor las cumplía. Una imagen de evidencia de una tarea anterior cambió porque la propia suite del proyecto la regenera al ejecutarse, como anotó el revisor en su recibo. En al menos dos sesiones el revisor también editó código del producto o una prueba versionada. Esas sesiones habrían seguido descartándose con esta especificación (FR-004). Las demás habrían entregado su dictamen. `changed_review_file` trata como cambio de integridad cualquier diferencia en cualquier archivo versionado (`core/office.py:210-248`), aunque SPEC-003 RF-001 solo exige descartar los cambios del producto o de sus pruebas.
2. **El encargo no previene el cambio.** La única advertencia es «Conserva los archivos versionados de la copia» (`core/office.py:373`), una frase al final del encargo que compite con las instrucciones del proyecto. Tras un descarte, el encargo siguiente repite el motivo con una sola ruta (`core/office.py:398`) y el revisor reincide.
3. **El bucle no se detiene.** El descarte cuenta como reintento técnico. Como la ruta cambia entre `HANDOFF`, `DECISIONS` y las imágenes, el contador de errores idénticos (`signature`, `core/office.py:448`) se reinicia. Las rondas de recuperación esperan 10 min, 30 min y 2 h (`core/office.py:64`), pensadas para un modelo atascado y no para una causa determinista. La tarea había consumido dos de las tres rondas de recuperación y el bloqueo habría exigido una tercera con 2 h de espera. El responsable detuvo el proyecto a las 12:23.
4. **Se pierde lo que el revisor encontró.** El evento solo dice que la copia cambió. No indica el dictamen descartado ni cuántos archivos cambiaron (la función devuelve solo el primero). Los 10 `FAIL` descartados nunca llegaron a corrección.
5. **Las copias duplican todo el historial de Git.** `shutil.copytree` copia el árbol completo, `.git` incluido, en `/tmp`, que es `tmpfs` (`core/office.py:1559` y `core/office.py:1435`). En el proyecto de la noche, el árbol de trabajo pesa 0,66 GiB (0,44 GiB versionados) y `.git` 4,4 GiB, porque cada checkpoint versiona unos 130 archivos binarios que la suite regenera: entre 217 y 282 MiB de objetos nuevos en cada uno de los ocho últimos. Una revisión con comprobación mantiene hasta tres copias a la vez. El servicio alcanzó 9,1 GiB de memoria y 3,2 GiB de intercambio. Al ritmo actual, las tres copias superarían el límite de `/tmp` (25 GiB) en unos 13 checkpoints.

## Motivación

Cada revisión descartada cuesta entre 4 y 56 minutos de un modelo local, que es el recurso escaso. Un bucle así consume una noche entera sin avanzar y oculta defectos que el revisor ya había documentado. Una copia que pesa diez veces más de lo necesario añade presión de memoria y, a medio plazo, un fallo por falta de espacio que Custodia clasificaría como error técnico transitorio.

## Objetivos

- O1. Un revisor que solo modifica documentos o imágenes de evidencia obtiene un dictamen válido, sin perder la protección de SPEC-003 frente a cambios en el producto o en sus pruebas.
- O2. El encargo de QA impide en origen el cambio de archivos de seguimiento y, tras un descarte, nombra lo que el revisor modificó.
- O3. Una revisión descartada de forma repetida bloquea la tarea con un motivo claro en horas, no en una noche.
- O4. El historial muestra qué dictamen se descartó y por qué.
- O5. El coste de una copia de revisión o de comprobación no crece con el historial de Git del proyecto.

## Alcance

- La comparación y la clasificación de la copia de QA, el tratamiento de su resultado y el encargo del revisor, en `core/office.py`.
- El contador de descartes consecutivos y su desbloqueo.
- La preparación de la copia ligera de `.git` para las copias de revisión y de comprobación.
- El aviso de crecimiento del repositorio gestionado tras un checkpoint.
- La documentación de `docs/` que describe estos comportamientos y su registro de validación.
- Pruebas con repositorios temporales y datos sintéticos.

## Fuera de alcance

- Los proyectos gestionados, sus instrucciones y sus archivos: Custodia no los edita (IV.3).
- Ampliar o cambiar montajes, red o permisos del sandbox, por ejemplo montar el original en solo lectura o exponer su almacén de objetos. Requeriría una especificación de Seguridad (III.7).
- Trasladar el cambio observado en la copia a corrección o tratarlo como defecto del original. Se conserva DEC-001 de SPEC-003.
- Alterar la comprobación independiente (`check_delivery`) o su repetición en QA.
- Los límites y esperas de la escalera de recuperación para el resto de causas (`LIMITS`, `ROUNDS`).
- Reducir el alcance del revisor cuando añade criterios que la tarea no pide. Se registra en el [roadmap](../roadmap.md).
- Reescribir, empaquetar o limpiar el historial del repositorio gestionado.
- Cambios en `web/`, la API o la CLI.

## Comportamiento existente relevante

- `Office.execute` copia el árbol a un directorio temporal, ejecuta al revisor en él y, al terminar, llama a `changed_review_file(work, target)`. Si devuelve una ruta, sustituye el resultado por `QA_DIRTY`, descarta la sesión y no ejecuta la comprobación (`core/office.py:1584-1593`).
- `Office.finish` trata `QA_DIRTY` como `SILENT` o `RETRY`: suma un reintento, abre una sesión nueva y, al llegar a los límites de `LIMITS`, entra en `escalate` (`core/office.py:1786-1812`).
- La comprobación independiente se ejecuta sobre otra copia del original, no sobre la del revisor (`core/office.py:1435`). Un cambio en la copia del revisor no llega a esa comprobación.
- `tests/test_session_integrity.py` (`test_discards_mutated_review_and_starts_fresh`) fija que un cambio en una prueba versionada descarta el dictamen, no ejecuta la comprobación y deja intacto el original.
- Las tareas bloqueadas no se eligen y las independientes continúan. **Desbloquear** y **Reanudar** reinician los contadores (`core/office.py:1141` y `core/office.py:1180`).

## Historias de usuario

- HU1. Como responsable del proyecto, quiero que un revisor que anota sus hallazgos en un documento no pierda su dictamen, para no gastar horas de inferencia repitiéndolo.
- HU2. Como responsable del proyecto, quiero que una revisión que se descarta una y otra vez bloquee la tarea con la causa, para encontrarla al volver y no al cabo de una noche.
- HU3. Como responsable del proyecto, quiero ver en el historial qué dictamen se descartó y qué archivos cambiaron, para decidir si intervengo.
- HU4. Como operador, quiero que una copia de revisión no duplique el historial de Git de un repositorio grande, para no agotar la memoria ni `/tmp`.

## Requisitos funcionales

- **SPEC-006-FR-001** (MUST) Tras cada sesión de QA, Custodia compara la copia con el original y obtiene todas las rutas versionadas que difieren, no solo la primera, y clasifica cada una como cambio de seguimiento o cambio de producto o pruebas.
- **SPEC-006-FR-002** (MUST) Es un cambio de seguimiento únicamente la diferencia de contenido de un archivo regular versionado, con el mismo tipo y el mismo permiso de ejecución en el original y en la copia, cuya extensión sea de documentación (`.md`, `.markdown`, `.txt`, `.rst`, `.adoc`) o de imagen (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`). Cualquier otra diferencia es un cambio de producto o pruebas: otra extensión, un cambio de tipo, de enlace o de permiso de ejecución, un archivo ausente o una ruta con un enlace simbólico en sus carpetas.
- **SPEC-006-FR-003** (MUST) Si todas las diferencias son de seguimiento, Custodia conserva el dictamen y lo procesa como si la copia estuviera limpia. Descarta la copia sin trasladar sus cambios al original ni al checkpoint y registra un evento con el número de archivos de seguimiento modificados.
- **SPEC-006-FR-004** (MUST) Si alguna diferencia es un cambio de producto o pruebas, Custodia descarta el dictamen, no ejecuta la comprobación, abre una sesión nueva sobre una copia limpia y no traslada el cambio a corrección ni lo trata como defecto del original.
- **SPEC-006-FR-005** (MUST) El evento de un dictamen descartado indica el dictamen emitido (`OK`, `FAIL` u otro), el número total de rutas que difieren y hasta cinco rutas, con las de producto o pruebas antes que las de seguimiento.
- **SPEC-006-FR-006** (MUST) El encargo de QA, ordinario y de auditoría final, ordena no modificar ningún archivo versionado de la copia, ni siquiera los relevos, decisiones, evidencias o notas que las instrucciones del proyecto pidan actualizar. Indica que el desarrollador o Custodia los mantienen y que los hallazgos van solo en el recibo.
- **SPEC-006-FR-007** (MUST) Tras un descarte por cambios de producto o pruebas, el encargo de la sesión siguiente contiene las rutas de la copia anterior (hasta cinco) y la orden de no modificarlas.
- **SPEC-006-FR-008** (MUST) Custodia cuenta los descartes consecutivos por cambios de producto o pruebas sobre la misma entrega, con independencia de las rutas y de las rondas de recuperación. Al tercero bloquea la tarea con un motivo que nombra la causa y las rutas, sin esperas de recuperación, y las tareas independientes continúan. Un dictamen utilizable, un HEAD nuevo, **Desbloquear** y **Reanudar** reinician el contador.
- **SPEC-006-FR-009** (MUST) Cuando el almacén de objetos del repositorio supera 1 GiB, las copias de revisión y de comprobación reciben un `.git` superficial de profundidad 2 con el índice, las exclusiones de Custodia y el HEAD, de modo que `git status`, `git diff HEAD`, `git diff HEAD~1` y `git log` funcionan. Si el repositorio usa submódulos, un `.git` que no es carpeta, `alternates` o un historial superficial, o si la preparación falla, usa la copia completa actual sin interrumpir la revisión.
- **SPEC-006-FR-010** (SHOULD) Cuando un checkpoint añade más de 128 MiB al almacén de objetos o el repositorio supera 2 GiB, Custodia registra un aviso en el historial, una vez por tarea y umbral, que indica el aumento y el tamaño total.

## Requisitos no funcionales

- **SPEC-006-NFR-001** (MUST) El cambio conserva los contratos de la CLI, la API del panel, la configuración y los archivos de estado. El campo nuevo de la tarea es opcional y un `projects.json` anterior se carga y funciona sin migración.
- **SPEC-006-NFR-002** (MUST) La clasificación no sigue enlaces simbólicos, no ejecuta filtros ni ganchos de Git de la copia y conserva el rechazo de rutas absolutas, rutas con `..` y carpetas con enlaces. No cambia los montajes, la red ni los permisos del sandbox.
- **SPEC-006-NFR-003** (MUST) El tamaño de `.git` en la copia ligera no crece con el número de commits anteriores al padre de HEAD y no supera 2,5 veces el tamaño de los archivos versionados de HEAD más 5 MiB.

## Invariantes

- Ninguna tarea pasa a aprobada sin el dictamen `OK` de una revisión independiente y sin que la comprobación de Custodia pase sobre una copia limpia del original.
- La copia del revisor se descarta siempre. Sus cambios no llegan al original, al índice ni a un checkpoint.
- Un cambio de producto o pruebas en la copia nunca produce una aprobación.
- Una copia ligera no cambia el resultado de la comprobación del proyecto frente a la copia completa, salvo que el comando consulte el historial anterior al padre de HEAD.

## Casos límite

- La copia contiene más de cinco archivos distintos: el evento indica el total y muestra cinco.
- El revisor reemplaza un documento por un enlace simbólico, lo borra o le cambia el permiso de ejecución: es un cambio de producto o pruebas.
- El revisor modifica un documento y una prueba: prevalece el cambio de producto o pruebas.
- La extensión se escribe en mayúsculas (`NOTAS.MD`): se clasifica igual que la minúscula.
- Un archivo sin extensión o con extensión de configuración (`.json`, `.yml`) es de producto o pruebas.
- Reinicio del servicio entre dos descartes: el contador se conserva.
- El repositorio supera el umbral pero usa submódulos: copia completa.

## Escenarios de error

- La preparación de la copia ligera falla (falta de espacio, objeto ausente, `git` devuelve error): se usa la copia completa y se registra el motivo en el historial técnico sin detener la revisión. Si la copia completa también falla, se aplica el tratamiento actual de error técnico.
- La comparación no puede leer un archivo: se conserva el comportamiento actual (`Halt` si el índice es inválido, error técnico en caso contrario).
- El revisor emite un dictamen sin recibo y además modifica un documento: prevalece el tratamiento de la falta de recibo, y el cambio de seguimiento se ignora.
- El contador llega a tres mientras el proyecto tiene otras tareas elegibles: la tarea queda bloqueada y el proyecto continúa con las demás.

## Criterios de aceptación

- **SPEC-006-AC-001** (SPEC-006-FR-001, SPEC-006-FR-002) Given un repositorio temporal con `NOTAS.md`, `captura.png` y `src/a.ts` versionados, When la copia modifica los tres, Then la comparación devuelve las tres rutas, `NOTAS.md` y `captura.png` como seguimiento y `src/a.ts` como producto o pruebas, y esta última figura primero.
- **SPEC-006-AC-002** (SPEC-006-FR-002) Given un documento versionado, When la copia lo borra, lo sustituye por un enlace simbólico, cambia su permiso de ejecución o lo cambia dentro de una carpeta enlazada, Then cada caso se clasifica como producto o pruebas.
- **SPEC-006-AC-003** (SPEC-006-FR-003) Given un dictamen `OK` y una copia donde solo cambiaron un documento y una imagen versionados, When termina la sesión y la comprobación pasa, Then la tarea queda aprobada, el HEAD y los archivos del original no cambian y el historial incluye un evento con el número de archivos de seguimiento modificados.
- **SPEC-006-AC-004** (SPEC-006-FR-003) Given un dictamen `FAIL` y una copia donde solo cambió un documento versionado, When termina la sesión, Then la tarea pasa a corrección con la descripción del revisor y la sesión no se marca como descartada.
- **SPEC-006-AC-005** (SPEC-006-FR-004) Given un dictamen `OK` y una copia donde cambió un archivo de pruebas versionado, When termina la sesión, Then no se ejecuta la comprobación, la tarea sigue en QA sin sesión, el original conserva su contenido y la sesión siguiente recibe una copia limpia.
- **SPEC-006-AC-006** (SPEC-006-FR-005, SPEC-006-FR-007) Given un descarte con siete rutas cambiadas, entre ellas dos de producto o pruebas, When se registra el evento y se compone el encargo siguiente, Then ambos indican el dictamen descartado, el total de siete y cinco rutas con las dos de producto o pruebas primero.
- **SPEC-006-AC-007** (SPEC-006-FR-006) Given una revisión ordinaria y una auditoría final, When se compone el encargo de QA, Then contiene la orden de no modificar archivos versionados, nombra los relevos, decisiones, evidencias y notas, e indica que prevalece sobre las instrucciones del proyecto.
- **SPEC-006-AC-008** (SPEC-006-FR-008) Given tres descartes consecutivos de la misma entrega con rutas distintas, When se registra el tercero, Then la tarea queda bloqueada con un motivo que nombra la causa y las rutas, no se programa ninguna ronda de recuperación y otra tarea elegible del proyecto se puede elegir.
- **SPEC-006-AC-009** (SPEC-006-FR-008) Given dos descartes consecutivos, When llega un dictamen utilizable, cambia el HEAD o se pulsa **Desbloquear** o **Reanudar**, Then el contador vuelve a cero. Given un reinicio del servicio entre dos descartes, When se carga el estado, Then el contador se conserva.
- **SPEC-006-AC-010** (SPEC-006-FR-009, SPEC-006-NFR-003) Given un repositorio temporal con historial de varios commits que supera un umbral reducido en la prueba, When se prepara la copia de revisión, Then su `.git` contiene como máximo dos commits, `git status --porcelain` está vacío, `git diff HEAD~1 --stat` funciona y el tamaño de `.git` es el mismo con 5 que con 25 commits anteriores.
- **SPEC-006-AC-011** (SPEC-006-FR-009) Given un repositorio con submódulos, o una preparación ligera que falla, When se prepara la copia, Then se usa la copia completa, el historial técnico indica el motivo y la revisión continúa.
- **SPEC-006-AC-012** (SPEC-006-FR-010) Given un checkpoint que añade más datos que el umbral reducido en la prueba, When se guarda, Then el historial recibe un aviso con el aumento y el total, y un segundo checkpoint de la misma tarea no repite el aviso.
- **SPEC-006-AC-013** (SPEC-006-NFR-001) Given un `projects.json` sin el campo nuevo de las tareas, When arranca Custodia y completa una revisión, Then el estado se carga, el campo se crea cuando hace falta y no se exige migración.
- **SPEC-006-AC-014** (SPEC-006-NFR-002) Given un índice con una ruta con `..` y un directorio de la copia sustituido por un enlace simbólico, When se compara, Then la ruta con `..` produce `Halt`, el enlace se clasifica como producto o pruebas y ninguna lectura sigue el enlace.

## Compatibilidad

- CLI, API del panel, configuración y `custodia-sdd/1`: sin cambios.
- Archivos de estado: la tarea gana el campo opcional `dirty` (contador de descartes consecutivos), descrito en el [modelo de datos](data-model.md). Un `projects.json` sin el campo sigue siendo válido. Una versión anterior de Custodia que lea un estado nuevo ignora el campo.
- Comportamiento: se relaja de forma acotada la integridad de SPEC-003. Los cambios de documentos y de imágenes dejan de descartar el dictamen. Los cambios de código, de pruebas, de configuración y de tipo o permiso lo siguen descartando, como pide SPEC-003 RF-001. La comprobación independiente sobre una copia limpia sigue siendo obligatoria para aprobar.

## Aclaraciones

- 2026-12-15. **No se necesita autorización del responsable.** El cambio no amplía permisos, montajes ni red (III.7), no modifica contratos (VII) y no publica nada (XI). Se advierte a la revisión de la especificación de que FR-002 relaja de forma acotada el criterio de SPEC-003 y de que la lista de extensiones es una decisión de diseño modificable.
- 2026-12-15. **Alcance de «seguimiento».** SPEC-003 RF-001 habla de «producto o pruebas» y la implementación descarta cualquier archivo versionado. Se resuelve como defecto del código frente al requisito, según las [discrepancias](../workflow.md#discrepancias). Se incluyen las imágenes porque la suite de un proyecto puede regenerar capturas versionadas al ejecutarse, y eso es lo que el encargo pide al revisor.
- 2026-12-15. **Un dictamen con cambios de seguimiento se conserva, sea `OK` o `FAIL`.** La comprobación independiente se ejecuta sobre una copia limpia del original, de modo que lo que el revisor escribió en documentos no puede hacer que se apruebe una entrega que no pasa.
- 2026-12-15. **Tres descartes consecutivos bloquean.** Cada intento cuesta hasta 56 minutos. Con tres, el coste máximo observado es de unas 3 horas. Un número menor bloquearía por una reincidencia aislada. La causa es determinista, así que la escalera de espera de 10 min, 30 min y 2 h no ayuda.
- 2026-12-15. **El umbral de 1 GiB conserva el comportamiento actual en repositorios normales.** La copia ligera afecta solo a repositorios donde la copia completa ya es costosa. Profundidad 2 permite al revisor comparar la entrega con el commit anterior.
- 2026-12-15. **Los dictámenes descartados no se pasan a la sesión siguiente.** Se conserva la independencia de la revisión nueva. El dictamen descartado queda en el historial para el responsable.
- 2026-12-15. **Montar el almacén original en solo lectura queda descartado** por III.7. Ver [plan](plan.md#alternativas-consideradas).

## Suposiciones

- Los proyectos gestionados que regeneran imágenes o documentos al ejecutar sus pruebas lo hacen en archivos versionados, y no es un cambio del producto. Se confirma con el caso observado y con la comprobación independiente.
- Un `.git` superficial de profundidad 2 basta para las comprobaciones habituales de un proyecto. Se confirma con la medición de la [investigación](research.md#evidencias) y la prueba de AC-010. Una comprobación que consulte el historial anterior al padre de HEAD es un riesgo aceptado y documentado.
- Los registros y el estado de la noche observada son representativos del uso con modelos locales. Se vigilará con la medición de descartes por entrega tras el cambio.

## Criterios de éxito

- Ninguna tarea consume más de tres sesiones de QA seguidas por cambios de la copia antes de bloquearse con su causa.
- Un revisor que solo actualiza documentos o imágenes obtiene su dictamen en la primera sesión.
- El tamaño de una copia de revisión de un repositorio con más de 1 GiB de historial es inferior al 40 % del repositorio completo.
- Cada dictamen descartado queda en el historial con su veredicto y sus rutas.
