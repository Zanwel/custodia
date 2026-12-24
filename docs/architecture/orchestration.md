# Ciclo de una tarea

En un plan manual o SDD, una entrega habitual pasa por los siguientes pasos.

1. Custodia da prioridad a una tarea lista con trabajo iniciado. Al abrir una sesión prepara el rol, el objetivo, los criterios, las secciones SDD relevantes y las notas disponibles.
2. OpenCode trabaja en el proyecto dentro de Bubblewrap y termina con un recibo `OK`, `FAIL` o `YIELD`. El recibo favorable requiere comandos ejecutados. Si su formato falla, Custodia puede pedir solo el recibo corregido y conservar la evidencia de esa sesión para el mismo checkpoint, fase y criterio.
3. Si hay cambios, Custodia revisa los nombres de los archivos del índice y guarda un checkpoint, por ejemplo `Custodia · T001 · DEV · OK`. La etiqueta lleva el resultado del recibo, no el de la comprobación, que figura en el historial. También puede guardar trabajo parcial tras una interrupción o un fallo. El checkpoint por sí solo no acredita la aprobación.
4. Custodia ejecuta el comando de la tarea o, en su defecto, el del proyecto, salvo que sea largo y convenga [revisar antes](#revisión-antes-de-una-comprobación-larga). Lo hace en una copia temporal del checkpoint, sin red ni puente. La copia incluye las dependencias locales y puede incluir archivos ignorados por Git. Se excluye `.custodia`. Si la entrega de desarrollo o corrección supera el comando y nada cambió mientras tanto, la tarea conserva la evidencia en el campo opcional `checked`: commit, comando, pantalla virtual, versión, momento, duración y nombre del registro. Si alguien cambió archivos versionables durante la comprobación, Custodia los guarda en otro checkpoint y no conserva evidencia.
5. Una sesión independiente de QA revisa la entrega en otra copia, con su propio HOME y sin las notas de desarrollo. Al cierre, Custodia compara los archivos versionados con el original. Si la copia presenta cambios de producto o pruebas, descarta el dictamen y abre otra sesión de QA. Si la entrega tiene comando de comprobación y los cambios son solo de documentos o imágenes, Custodia descarta esos cambios pero conserva el dictamen. Las [reglas completas](recovery.md#cambios-en-la-copia-de-revisión) están en la recuperación. El revisor puede usar sondas temporales. Después de un resultado favorable sobre la copia intacta, Custodia ejecuta la comprobación, salvo que pueda [reutilizar la anterior](#reutilización-de-una-comprobación-larga), y comprueba el estado de Git y el HEAD del original.
6. Si la comprobación posterior al dictamen favorable falla o termina [sin resultado](recovery.md#comprobación-sin-resultado), Custodia la repite una vez en otra copia del original, salvo que el [resultado sea claro](#coste-de-un-fallo-tardío). Si pasa, aprueba la entrega y registra las dos ejecuciones. Si ambas fallan, suma un rechazo para las rondas de recuperación y envía a corrección (`FIX`) los dos [resúmenes](#resumen-de-una-comprobación-fallida) y las pruebas que fallaron en cualquiera de ellas. Una corrección verificada vuelve a QA. La aprobación suma el peso de la tarea al progreso.

El encargo de una QA ordinaria exige que cada rechazo cite un incumplimiento del criterio, una regresión demostrada o un defecto de seguridad verificable, con los pasos y el resultado esperado y observado. También exige revisar todo el criterio antes de rechazar, citar todos los defectos encontrados en un recibo de hasta 1800 caracteres y comprobar con evidencia directa cada prohibición. Las preferencias y los hallazgos fuera de esos tres supuestos pueden incluirse como observaciones opcionales en la nota. La pauta se aplica al encargo inicial y a las continuaciones de QA.

En una QA ordinaria nueva el encargo no hereda la nota libre de desarrollo ni de corrección. Indica si la ronda ya volvió a corrección y pide comprobar primero el criterio con una prueba focalizada, después las regresiones y las pruebas obligatorias, con evidencia de la entrega actual. Solo conserva la indicación del supervisor tras una revisión descartada por modificar el producto y la evidencia acotada de un corte por límite de salida. Las continuaciones piden repetir una sonda voluntaria solo si cambian las condiciones o falta evidencia. Con SDD, las secciones citadas se deduplican antes de aplicar el [límite de caracteres](../reference/managed-sdd-contract.md#estructura): cada bloque idéntico aparece una vez, con su encabezado y en su primer orden, y el aviso de recorte se mantiene. El criterio, el comando, el HEAD, las reglas visuales y el recibo no se recortan. La auditoría final conserva su encargo.

Cada copia desechable se libera en cuanto se agota. La copia de revisión desaparece cuando termina la sesión, se verifica la base y se clasifican los cambios, antes de la primera comprobación. Cada copia de comprobación se elimina tras ejecutar el comando y guardar los adjuntos del fallo, antes de preparar la siguiente. Así, en QA solo hay una copia de trabajo activa a la vez, más el `.git` ligero compartido cuando se usa. Solo se borran hijos directos de nombre fijo de la carpeta temporal de la ejecución, sin seguir enlaces ni usar rutas del modelo. Si la liberación anticipada falla, se registra un aviso fijo y la limpieza habitual al terminar la ejecución se encarga del resto, sin alterar el dictamen.

El porcentaje divide el peso de las tareas terminadas entre el peso total. Incluye las tareas [adoptadas como terminadas](../guides/spec-driven-development.md#importar-una-especificación-existente) y, en SDD, cuenta la auditoría en el peso total. Si las dos tareas pesan 2 y 1 y QA aprueba la primera, la barra marca 66,67 %. Los tokens pueden seguir aumentando mientras se trabaja en la siguiente entrega. Una vez que QA ha aprobado dos tareas, Custodia estima el tiempo restante con el tiempo de desarrollo y revisión por unidad de peso aprobada durante la ejecución.

En SDD, la ficha muestra además el avance de cada hito con el peso de sus tareas. `AUDIT` no pertenece a ninguno. Si una ampliación sustituye requisitos, `import_spec` los quita de los que exige la auditoría e indica cuál vale ahora.

En **modo vigilancia**, el agente puede actualizar los documentos de seguimiento. Cada `OK` guarda una unidad de trabajo y `DONE` abre la auditoría de QA. La comprobación automática independiente se ejecuta solo si has indicado un comando. Con un archivo de casillas `- [ ]` y `- [x]`, el porcentaje y el recuento reflejan las marcas de ese documento. Sin casillas el porcentaje queda pendiente hasta completar el proyecto.

## Secuencia de una entrega

El diagrama sigue una tarea de implementación hasta su aprobación, tal como la ejecutan `Office.loop` y `Office.cycle` en `core/office.py`. Cada participante es un método o módulo real. Las ramas de error y las rondas de recuperación están en [Vigilancia y recuperación](recovery.md#flujo-de-recuperación).

```mermaid
sequenceDiagram
    autonumber
    participant L as Carril local<br/>Office.loop y cycle
    participant O as Office<br/>claim, execute, finish
    participant S as sandbox.invoke<br/>OpenCode en Bubblewrap
    participant C as check_delivery<br/>sandbox.check
    participant G as Git del proyecto

    L->>O: claim(lane)
    Note over O: Reserva el repositorio con lock y fija el esfuerzo con reasoning.decide
    O-->>L: kind build, instantánea del proyecto
    L->>O: execute(p)
    O->>G: HEAD igual a p.head y exclude(work)
    O->>S: invoke(brief, spec.context, sesión previa)
    Note over S: Pasarela con turno único, vigilante de sesión y recibo OK, FAIL o YIELD
    S-->>O: result, sesión, tokens, comandos
    O->>G: checkpoint(Custodia · T · fase · recibo)
    alt review_first devuelve una duración
    Note over O: La comprobación queda pendiente hasta el dictamen
    else Comprobación corta, desconocida o que falló la última vez
    O->>C: check_delivery(command)
    C->>C: copy_repository sin .custodia y sandbox.check sin red
    C-->>O: Pruebas superadas, GATE o RETRY
    end
    O->>G: segundo checkpoint si algo cambió mientras tanto
    O-->>L: out con result y head
    L->>O: finish(snapshot, out)
    Note over O: Fase DEV o FIX pasa a QA. Un fallo se trata como recuperación
    L->>O: claim y execute en fase QA
    O->>O: copy_repository a una copia de revisión y verify_qa_base
    O->>S: invoke en la copia, HOME propio y sin notas
    S-->>O: dictamen OK, FAIL o DONE
    O->>O: changed_review_files clasifica las diferencias de la copia
    O->>C: check_delivery, con segunda copia si falla sin un resultado claro
    C-->>O: una o dos ejecuciones registradas
    L->>O: finish(snapshot, out)
    Note over O: QA aprueba, suma el peso y settle cierra el proyecto si no quedan tareas
```

| Paso | Función | Qué hace |
| --- | --- | --- |
| 1 | `Office.claim` | Reserva el repositorio, elige la tarea con `Office.pick` y registra el turno en `busy` |
| 2 | `Office.execute` | Comprueba el HEAD, prepara el encargo y abre la sesión. En QA trabaja sobre una copia |
| 3 | `sandbox.invoke` | Lanza `opencode run` dentro de Bubblewrap y devuelve el recibo o un fallo técnico |
| 4 | `Office.save_turn` y `checkpoint` | En desarrollo y corrección, guardan el commit local con la etiqueta de la tarea, la fase y el resultado, y miden el almacén y las imágenes. Si falla un paso posterior, `finish` conserva ese commit y sus avisos |
| 5 | `Office.check_delivery` | Ejecuta el comando en una copia sin red. En QA repite una vez tras un fallo que no sea claro |
| 6 | `Office.finish` | Aplica el resultado: avanza de fase, aprueba, reintenta o escala |
| 7 | `Office.settle` | Marca el proyecto como terminado, bloqueado, en pausa o en cola |

En QA, `changed_review_files` compara la copia con el original y decide si el dictamen se conserva o se descarta. Las reglas, el contador y el bloqueo están en [Cambios en la copia de revisión](recovery.md#cambios-en-la-copia-de-revisión). `copy_repository` crea las copias de revisión y de comprobación, con un `.git` superficial si el repositorio es muy grande: está descrito en [Copias de revisión y comprobación](sandbox-and-security.md#copias-de-revisión-y-comprobación).

Las sesiones de documentación y de escalado siguen el mismo patrón con `Office.document` y `Office.assist` en lugar de `Office.execute`, y se ejecutan en el carril de nube cuando el agente es Claude Code o Codex. `Office.cycle` elige la función de cada turno con el tipo `build`, `docs` o `assist`.

## Revisión antes de una comprobación larga

Un defecto que QA ve en minutos no debe esperar a una suite de una hora. Si la comprobación es larga, la entrega de desarrollo o corrección pasa a QA después del checkpoint y el comando se ejecuta tras el dictamen favorable. El historial lo indica con «Entrega guardada» y la duración prevista. Ninguna tarea se aprueba sin las dos condiciones.

`review_first` lo decide así:

- La tarea es ordinaria, de un plan manual o SDD. La corrección de una auditoría y el modo vigilancia se comprueban siempre antes.
- La última comprobación del mismo comando duró al menos 10 minutos (`REUSE_MIN`). Dos comandos que solo se diferencian en el identificador de su tarea cuentan como el mismo.
- La última comprobación de la tarea no falló ni terminó sin resultado. Si lo hizo, las entregas siguientes se comprueban antes de la revisión hasta que una pase.

`Office.note_check` guarda la duración y el fallo al terminar cada comprobación, así que una interrupción o un reinicio no los pierden. Una comprobación superada actualiza la duración. Una fallida solo la actualiza si duró 10 minutos o más. La primera entrega de un comando desconocido se comprueba antes y su evidencia se reutiliza.

### Reparto de las pruebas

Los encargos y las continuaciones explican quién ejecuta cada cosa, para que la suite completa no se repita ni compita con el modelo.

| Sesión | Indicación |
| --- | --- |
| Desarrollo y corrección, con comando | Custodia ejecuta el comando completo y nada más. Si dura 10 minutos o más, el agente usa pruebas focalizadas y declara pendientes en su evidencia las que incluye el comando. Las demás las ejecuta él si las pide el criterio o puede romperlas su cambio. No entrega con una prueba rota por su cambio: corrige el código o actualiza la prueba si el criterio cambia lo que espera. Si se recuerda la duración, el texto la cita. También cita los [límites](recovery.md#vigilante-de-sesión) de la comprobación y pide que una prueba larga escriba su avance al menos cada 5 minutos |
| QA con la comprobación pendiente | Custodia ejecutará el comando tras un dictamen favorable. El revisor usa pruebas focalizadas y no rechaza la entrega por esa parte |
| QA con evidencia reutilizable | El aviso de [reutilización](#reutilización-de-una-comprobación-larga), en lugar del anterior |
| Desarrollo y corrección, con comando y una [enumeración](#resumen-de-una-comprobación-fallida) en la nota | Si está completa, basta para reproducir el fallo. Si no cita todas las pruebas, el agente empieza por las citadas y busca las demás con el comando, si dura menos de 10 minutos, o por partes |
| QA ordinaria, con comando | La comprobación solo cubre lo que incluye el comando. El revisor obtiene la evidencia de lo demás, y una ejecución acortada no demuestra una duración exigida |
| Todas las sesiones locales de implementación y QA | No trabajar mientras se ejecutan pruebas de navegador o suites largas, y repetir aislado un fallo por tiempo agotado antes de tratarlo como defecto |
| Desarrollo, corrección y QA ordinaria | El criterio prevalece sobre las decisiones anteriores anotadas en el proyecto |

Cuando la sesión recibe uno de los dos primeros avisos, el recibo aclara además que la ejecución pendiente de Custodia no impide entregar. Si el comando dura 10 minutos o más y solo falta esa ejecución, corresponde `OK`. Ese `OK` pone en marcha la comprobación, directamente o tras el [dictamen de QA](#revisión-antes-de-una-comprobación-larga). `YIELD` queda para el trabajo sin terminar y para lo que dependa de algo externo.

El alcance del comando importa en las tareas cuya comprobación es más corta que la de su etapa. Si el comando solo ejecuta las pruebas unitarias, un cambio que rompe la suite de navegador se aprobaría y no se descubriría hasta la comprobación de la etapa.

Son indicaciones: un modelo puede ignorarlas. En ese caso se pierde tiempo, pero la aprobación sigue exigiendo la comprobación de Custodia.

### Coste de un fallo tardío

Una comprobación que falla tras el dictamen cuesta una revisión, la repetición y una sesión nueva de corrección. La repetición descarta las pruebas inestables. Se omite cuando el resultado es claro, porque solo retrasaría la corrección:

- El comando [superó un límite de tiempo](recovery.md#comprobación-sin-resultado).
- La comprobación duró 10 minutos o más (`REUSE_MIN`) y fallaron 5 pruebas o más (`CLEAR_FAILURES`), sin contar las inestables que reconoce el [resumen](#resumen-de-una-comprobación-fallida).

El historial lo indica con «No se repite la comprobación» y el motivo. La tarea pasa a corrección, y su entrega se comprueba antes de volver a QA.

## Resumen de una comprobación fallida

`stream.check_report` lee el registro completo y reconoce las pruebas que fallaron en Playwright, Vitest y `unittest`. El resumen indica cuántas son y describe la primera. Si hay más de una, `stream.failure_list` añade una línea con todas, agrupadas por archivo: con la línea y el proyecto en Playwright, y con el nombre en los demás. Así, una sola corrección puede atacar todos los fallos de una suite larga.

- Playwright presenta con el mismo encabezado las pruebas fallidas y las inestables, que pasaron al reintentar. Las inestables y las interrumpidas se descartan con la lista final del registro. Si el registro no llega a ella, cuentan todas.
- La línea ocupa como máximo 1200 caracteres, sin contar su frase inicial. Si no caben todas las pruebas, indica cuántas faltan de cada archivo y cuántos archivos faltan. Una lista larga de proyectos se resume con el primero y cuántos más hay. Se leen como máximo 1000 pruebas fallidas y 1000 inestables. Si hay más fallidas, la línea termina en «y más pruebas sin leer».
- En `unittest` también cuentan las pruebas marcadas con `expectedFailure` que pasan, porque hacen fallar la suite.
- Con otras herramientas, el resumen son las últimas líneas del registro.

La línea forma parte de la nota de la tarea. La recibe la sesión que corrige y la conservan los relevos, las interrupciones y los reinicios hasta que la tarea se entrega o falla otra comprobación. En una continuación va aparte de la nota y no se recorta.

## Reutilización de una comprobación larga

Tras un dictamen favorable, `reusable_check` evita repetir el comando si la evidencia `checked` cumple todas estas condiciones:

- La tarea está en una revisión ordinaria. La auditoría final y el modo vigilancia siempre ejecutan su comprobación.
- El commit, el comando, el uso de pantalla virtual y la versión de Custodia son los mismos.
- La comprobación original duró al menos 10 minutos (`REUSE_MIN`) y terminó hace 24 horas como máximo (`REUSE_AGE`).

El historial lo indica con «Comprobación reutilizada», el nombre del registro original y su duración. Si falta una condición, el comando se ejecuta como siempre. Las comprobaciones cortas se repiten porque la segunda ejecución ayuda a detectar pruebas inestables.

El encargo y las continuaciones de esa revisión avisan de que el comando completo ya pasó y piden pruebas focalizadas en lugar de repetirlo. El revisor sigue obligado a ejecutar comandos: un `OK` sin ellos se rechaza.

La evidencia no identifica los archivos que Git ignora, como las dependencias instaladas. La caducidad y la auditoría final acotan ese riesgo.

## Aviso de crecimiento del repositorio

`Office.save_turn` mide el almacén de objetos de Git (`git count-objects -v`) antes del primer `checkpoint` de cada turno de desarrollo o corrección y después del último. No mide el checkpoint de relevo por cambio de enfoque ni los de punto de partida, documentación y supervisor. `Office.finish` registra un evento `git` cuando el aumento de un punto de control supera 128 MiB o cuando el almacén supera 2 GiB. El texto indica el total, y también el aumento si supera su umbral, y explica que suelen causarlo los binarios, como capturas, que las pruebas del proyecto regeneran y versionan.

El aviso es informativo: no bloquea ni cambia la tarea. El del aumento se emite una vez por tarea: lo anota el campo opcional `growth_warned`, que se retira al aprobarla. El del tamaño total se emite una vez por proyecto y se repite solo si el almacén crece más de otro GiB desde el último, cuyo tamaño guarda el campo opcional `growth_total` del proyecto. Si una medición posterior es menor, por ejemplo tras compactar el almacén, ese campo baja hasta ella y el siguiente aviso se cuenta desde ahí. Un repositorio grande activa también la [copia ligera de `.git`](sandbox-and-security.md#copias-de-revisión-y-comprobación) de las revisiones.


## Imágenes versionadas por checkpoint

El historial de un turno ordinario de desarrollo o corrección resume las rutas de imágenes nuevas y actualizadas en su commit. Cuenta una sola vez el tamaño lógico de cada blob de destino, aunque esté en varias rutas o ya existiera en Git. Una imagen eliminada queda fuera del recuento. El aviso de crecimiento del almacén mide bytes físicos y aplica sus propios umbrales.

Si Git falla o la consulta supera sus límites, aparece «Medición de imágenes versionadas incompleta». Una pausa o el cierre de Custodia también cancelan la medición, pero no dejan aviso. El checkpoint conserva su resultado.

### Separar diagnósticos y referencias visuales

Adapta los generadores de diagnóstico para que escriban en el [directorio temporal del agente](../reference/agent-environment.md#qué-ve-el-agente), donde un modelo con visión puede [examinarlas](sandbox-and-security.md#lectura-de-las-capturas). Fuera de Custodia, crea un directorio con `tempfile.TemporaryDirectory()` y mantenlo abierto hasta terminar de leer la evidencia. Usa un nombre exclusivo por prueba concurrente. Mantén en sus rutas previstas los recursos del producto y las referencias que las pruebas comparan. Actualiza estas referencias deliberadamente cuando cambie el resultado esperado.

En el [ejemplo reproducible](../../specs/009-capturas/quickstart.md), ambos repositorios arrancan con `referencia.png` seguida e incorporan `recurso.png` como parte del producto. Con el detalle activado, el recorrido ejecuta estas consultas de solo lectura en ambas variantes e imprime la salida antes de cerrar los temporales.

```bash
git ls-files -- referencia.png recurso.png diagnostico.png
git diff-tree --name-status --no-commit-id -r HEAD
git log --oneline -- referencia.png
git count-objects -vH
```

`ls-files` distingue archivos seguidos de capturas efímeras. `diff-tree` muestra el cambio del último commit. El control reescribe `referencia.png` y la marca como modificada aunque la ruta esté excluida. En la variante temporal, el último commit añade el recurso y el historial de la referencia conserva una sola versión. `count-objects` mide el espacio del almacén, que incluye los objetos históricos. Mover la salida del generador reduce incorporaciones futuras. Una regla de exclusión solo afecta a archivos sin seguimiento y deja los objetos existentes en Git.
