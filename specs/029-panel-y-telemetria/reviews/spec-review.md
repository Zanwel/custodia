# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: todos los artefactos de la especificación (`spec.md`, `plan.md`, `research.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y su fila del índice)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` y `specs/index.md`, en el commit revisado
- Commit revisado: f58b8cb98055

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Es el commit del encargo y el árbol estaba limpio antes de escribir este informe |
| Los 24 módulos `tests/test_*.py`, en procesos simultáneos con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 690 pruebas correctas, una omitida. Incluye `tests/test_docs.py` |
| `node --check web/app.js` | Correcto |
| Lectura de `core/telemetry.py`, `core/sandbox.py`, `core/office.py`, `core/agents.py`, `core/common.py`, `custodia` y `web/app.js` | Confirma las causas descritas en Problema para la detección, el control, el primer token y la media. Contradice el plan en los puntos de los hallazgos |
| Orden de `sandbox.isolated` con un hogar sintético cuyo `PATH` contiene `.local/bin`, con `claude` y `node` como archivos | El código actual añade `--ro-bind <hogar>/.local /node` (R1-01) |
| Fuentes públicas de llama.cpp, rama `master`: `server-context.cpp`, `server-task.cpp`, `server-common.h`, `server-common.cpp` y `README.md` | Confirman el volcado de tokens generados al liberar la petición y los campos de `prompt_progress`. Muestran que los eventos de progreso llevan además `timings` (R1-02) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/029-panel-y-telemetria/plan.md:48`, `spec.md:161`, `core/sandbox.py:541` | SPEC-029-NFR-003, III.7 | La búsqueda ampliada cambia lo que se monta, aunque el código de montaje no cambie. `isolated` monta como `/node` la carpeta situada dos niveles por encima del `node` que resuelva `which`. Si el servicio no tenía Node en su `PATH` y `~/.local/bin` entra porque contiene `claude`, un `node` que sea un archivo en esa carpeta hace que se monte todo `~/.local` en solo lectura en el aislamiento de OpenCode, que tiene Internet, y en el de las comprobaciones. Ocurre igual con `~/.bun` o `~/.npm-global` si su `bin/node` resuelve dentro de ellos. La aclaración de que no cambian los montajes es falsa en ese caso y AC-021, que solo compara el código, no lo detecta. La lógica de montaje es anterior, pero esta especificación la alcanza desde un servicio que hoy no llega a ella | Exigir en el requisito y en el plan que la ampliación no monte un árbol que antes no se montaba: por ejemplo, excluir esos `node` o montar solo una instalación de Node reconocida, nunca el hogar ni `~/.local`, `~/.bun` o `~/.npm-global` enteros. Añadir un criterio que compare los montajes de la orden resultante con un hogar sintético y revisar la aclaración de autorizaciones |
| R1-02 | HIGH | `specs/029-panel-y-telemetria/plan.md:56` | SPEC-029-FR-007, SPEC-029-FR-012, AC-007 | El plan cierra la fase `prefill` al recibir `timings` con `prompt_ms` y `prompt_n`. En llama.cpp, con `timings_per_token`, los propios eventos de progreso de la entrada llevan `timings` (`send_partial_response` los rellena en cualquier respuesta parcial y `server_task_result_cmpl_partial` los serializa junto a `prompt_progress`), con `predicted_n` 0. Con este diseño, Prefill se cierra en el primer evento de progreso, deja de ser la fase en curso y la lectura viva no funciona en el motor principal | Definir que Prefill se cierra solo con el primer fragmento útil o con `predicted_n` mayor que 0, que los `timings` de un evento con `prompt_progress` no cambian de fase y que un punto de Decode con 0 tokens se ignora. El servidor simulado de AC-007 debe enviar `timings` en los eventos de progreso |
| R1-03 | HIGH | `specs/029-panel-y-telemetria/plan.md:62` | SPEC-029-FR-009, SPEC-029-FR-013, AC-009 | Los mínimos de 256 y 16 tokens no se aplican a las lecturas de `/metrics`. Una petición descartada por pequeña no renueva la última lectura de la pasarela; pasados 2,5 s de la anterior, `_now` toma el contador, que sí se movió. Con un token nuevo en 31 ms, el medidor del motor vuelve a marcar 32 tok/s de Prefill, así que la lectura cambia contra FR-009 y AC-009 en llama.cpp, que publica `/metrics` | Aplicar los mínimos a las lecturas y al pico que proceden del contador, o definir que el contador no sustituye a la última medida cuando el movimiento se debe a peticiones de la pasarela. Cubrirlo en AC-009 con `/metrics` |
| R1-04 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:35` y `:110`, `custodia:43` | SPEC-029-FR-001, SPEC-029-FR-002 | `environment()` antepone los directorios de los ejecutables a `/usr/local/bin:/usr/bin:/bin`. Al añadir Claude Code y Codex, `custodia install` deja normalmente `~/.local/bin` por delante de las rutas del sistema, y en el siguiente arranque forma parte del `PATH` original y gana. Un `git`, `bwrap` o `python3` de esa carpeta sustituiría al del sistema. Contradice Seguridad: «Los añadidos van al final» | Especificar que `install` guarda los directorios nuevos detrás de las rutas del sistema, sin alterar el orden de los que ya guardaba, y comprobar ese orden en AC-002 |
| R1-05 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:60` y `:83` | SPEC-029-NFR-004, VII.1 | La velocidad de cada sesión tiene hoy `streaming`, que usa el panel (`speedLabel`) y fija una prueba de `tests/test_core.py`. `Speed.read` devuelve solo `prefill`, `decode`, `fresh`, `age` y `phase`, y ni el plan ni Compatibilidad dicen que `streaming` se conserve | Declarar que `live[].speed.streaming` se mantiene, con su significado, o declarar la incompatibilidad |
| R1-06 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:58` | SPEC-029-FR-007, SPEC-029-FR-009 | La ventana de 2 s necesita 16 tokens para Decode, es decir, 8 tok/s, y 256 para Prefill. Por debajo, siempre se usa el acumulado de la petición, que es la media que el Problema quiere eliminar. FR-009 no distingue entre ventana y petición. Tampoco se define la ventana cuando los eventos de progreso llegan separados más de 2 s y solo contiene un punto | Decidir en el requisito si los mínimos se refieren a la petición o a la ventana. Si la petición ya los cumple, medir la ventana con los tokens que tenga, y ampliar la ventana hasta el punto anterior cuando solo tenga uno. Añadir un caso lento a AC-007 |
| R1-07 | MEDIUM | `web/app.js:399`, `specs/029-panel-y-telemetria/plan.md:71` | SPEC-029-FR-005, SPEC-029-FR-016 | `refresh()` no repinta mientras un `input`, `textarea` o `select` de la página tenga el foco. El selector nuevo de Resumen conserva el foco tras elegir y el buscador de la ficha mientras se usa, de modo que estado, avisos y botones quedan congelados. AC-016 pasaría sin que hubiera refresco. El plan no menciona esa salida anticipada | Incluir en el plan su sustitución por la conservación del foco, del cursor y del valor, y exigir en AC-005 y AC-016 que el resto de la vista se actualice |
| R1-08 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:72` | SPEC-029-FR-015, AC-015 | El plan mantiene los grupos por hito. Con hitos, la primera fila será la primera del primer hito con trabajo, no necesariamente la tarea en curso, y no se define cómo se reparte el límite de 40 entre grupos | Definir el orden y el límite en planes con hitos (por ejemplo, el hito en curso primero) y decir en AC-015 si el plan de prueba los tiene, cubriendo ambos casos |
| R1-09 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:48` y `:110` | SPEC-029-FR-001 | El requisito excluye los directorios que otros usuarios pueden modificar. El plan solo mira `st_mode & 0o002`, que admite los escribibles por el grupo y los que pertenecen a otro usuario | Exigir propietario propio o `root` y sin escritura de grupo ni de otros, o acotar el requisito y justificarlo. Añadir esos casos a AC-001 |
| R1-10 | MEDIUM | `specs/029-panel-y-telemetria/spec.md:101` y `:146`, `checklists/requirements.md` (CHK-008) | SPEC-029-NFR-001, NFR-002, FR-008, FR-012, FR-013, FR-015 | Hay obligaciones sin criterio observable: foco de 3:1, nombre accesible y estado que no dependa del color; escape con `esc()` de los datos dinámicos nuevos; recuento de los filtros; resalte de la fase en curso; huecos de la gráfica sin actividad; y volver a pedir los campos tras cambiar de servidor o modelo. El análisis cuenta cobertura por identificador, no por cada obligación | Añadir o ampliar criterios para cada una, por ejemplo un nombre de proyecto con marcado en AC-005 y AC-006 |
| R1-11 | MEDIUM | `specs/029-panel-y-telemetria/spec.md:75` y `:160`, `core/office.py:180` | SPEC-029-FR-004 | «Tareas aprobadas» no implica autorización: al adoptar un plan o importar una especificación con tareas hechas, un proyecto nunca puesto en cola mostraría **Reanudar**. La aclaración dice que esa etiqueta solo aparece si el usuario ya autorizó el proyecto, y CHK-003 lo da por cumplido. La acción y la garantía de pausa inicial no cambian | Basar la etiqueta en las sesiones de implementación o en una marca de autorización, o corregir la aclaración. Añadir el proyecto adoptado a AC-004 |
| R1-12 | LOW | `specs/029-panel-y-telemetria/spec.md:69` | SPEC-029-FR-001 | El `claude` de `~/.claude/local` es, en la instalación local antigua, un guion que apunta a rutas del hogar real. `agent_mounts` solo monta ese archivo, así que podría figurar como disponible y fallar en la sesión. No comprobado aquí | Comprobarlo y, si es así, retirar la ubicación o declararla como lanzador fuera de alcance |
| R1-13 | LOW | `specs/029-panel-y-telemetria/spec.md:77`, `:87` y `:88` | SPEC-029-FR-006, FR-013, FR-014 | «Recientes», «viva» y «deja margen» solo tienen cifra en el plan (2,5 s, 3 s y 90 %), contra lo que afirma CHK-002 para «viva». «Trabajo en cola» no dice si la documentación en la nube, que no usa el motor, genera el aviso de motor sin conexión | Llevar las cifras al requisito y acotar el aviso al trabajo que necesita el motor |
| R1-14 | LOW | `web/app.js:1466`, `specs/029-panel-y-telemetria/plan.md:48` | SPEC-029-FR-003 | El diálogo **Documentar** también elige agente y seguirá diciendo «No instalado» cuando solo falte la sesión | Incluirlo en FR-003 y en el plan |

Trazabilidad por identificadores, dependencias, numeración, incremento `MINOR`, fila del índice y comprobación de la constitución: sin más observaciones. R1-01 es HIGH y no CRITICAL porque depende de una disposición concreta del equipo y el montaje ya existe; debe resolverse antes de `READY`.

### Limitaciones

- NInfer no está en marcha y no se ha comprobado su respuesta a los campos nuevos ni sus eventos. No bloquea: queda como suposición declarada.
- El comportamiento de llama.cpp se ha leído en su código público, sin ejecutar ningún servidor.
- No se ha hecho el recorrido en navegador ni se han revisado las capturas de la auditoría del panel: es una revisión de especificación y esas capturas no están versionadas. A-01 a A-12 se han contrastado solo en parte, leyendo el código.
- No se ha ejecutado `./custodia test` como una sola orden, sino todos sus módulos en paralelo.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-029
- Alcance: todos los artefactos de la especificación, tras las correcciones de la ronda 1
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 1
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` y `specs/index.md`, en el commit revisado
- Commit revisado: 79a930d9f783

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Es el commit indicado y el árbol estaba limpio antes de escribir esta ronda |
| `git diff f58b8cb HEAD` sobre los artefactos y lectura de `spec.md` y `plan.md` corregidos | Base del estado de cada hallazgo. La ronda 1 no se ha alterado |
| Los 24 módulos `tests/test_*.py`, en procesos simultáneos con datos y raíz temporales | 690 pruebas correctas, una omitida. Incluye `tests/test_docs.py` |
| `node --check web/app.js` | Correcto |
| `python3 tests/vigencia.py` | SPEC-029 sin aprobación vigente, como corresponde antes de esta ronda |
| Búsqueda de `shutil.which` y de las órdenes `opencode`, `node`, `claude` y `codex` en `core/` y `custodia` | El plan cubre los lectores que afectan al montaje y a la disponibilidad. `legacy.py` y `environment()` quedan sin cambios, como declara |

### Estado de los hallazgos anteriores

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | El `PATH` del proceso no cambia. Fuera de él, Node solo sale de una versión de `~/.nvm` con el destino dentro de ella, y los agentes se montan como archivo o paquete. NFR-003 y AC-021 lo recogen |
| R1-02 | Corregido | FR-007, el plan y AC-007 ignoran los `timings` del progreso y cierran Prefill con el primer fragmento útil o token generado |
| R1-03 | Corregido | FR-009 y FR-013 aplican los mínimos a `/metrics` y apartan el tramo de las peticiones propias. AC-009 lo comprueba con y sin `/metrics` |
| R1-04 | Corregido | Se retiran los cambios del `PATH` y de `environment()` |
| R1-05 | Corregido | El plan y Compatibilidad conservan `live[].speed.streaming` con su significado |
| R1-06 | Corregido | La ventana retrocede hasta 8 tokens y dos puntos, los mínimos son de la petición y AC-007 añade el caso lento |
| R1-07 | Corregido | `refresh()` solo se aplaza en Configuración, el selector va en la cabecera y AC-005 y AC-016 exigen la vista actualizada |
| R1-08 | Corregido | FR-015 fija el grupo de en curso y bloqueadas, el orden y el límite. AC-015 cubre planes con hitos y sin ellos |
| R1-09 | Corregido | FR-001 y el plan exigen propietario propio o `root` y limitan la escritura de grupo |
| R1-10 | Corregido | AC-005, AC-006, AC-008, AC-012, AC-013, AC-015 y AC-020 cubren las obligaciones citadas |
| R1-11 | Corregido | FR-004 usa la puesta en cola del plan actual, con el campo `begun`, y AC-004 incluye el proyecto adoptado y el ampliado |
| R1-12 | Corregido | Se retiran `~/.claude/local` y `~/.bun/bin` y se declaran fuera de alcance |
| R1-13 | Corregido | Las cifras están en FR-006, FR-007, FR-013 y FR-014 |
| R1-14 | Corregido | FR-003 y AC-003 incluyen **Documentar** |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `specs/029-panel-y-telemetria/spec.md` (FR-007, FR-012, FR-013), `plan.md` (§2, `Meter`) | SPEC-029-FR-012, FR-013, AC-013 | La definición de lectura viva exige una fase en curso y puntos, que una lectura de `/metrics` no tiene. No queda dicho si la de otra aplicación es viva, qué `fresh` y `age` lleva ni si entra en la gráfica: el plan añade «las lecturas vivas», que antes define como las de los flujos, mientras FR-013 pide las de cualquier fuente | En T002, tratar como viva la lectura del contador que supera los mínimos, con su antigüedad, e incluirla en la gráfica, que es la lectura que cumple AC-013 y FR-013. Registrarlo en `plan.md` y probarlo |
| R2-02 | LOW | `specs/029-panel-y-telemetria/plan.md` (§1) | SPEC-029-FR-001 | No se dice si `trusted` se aplica también a lo que devuelve `shutil.which`. FR-001 lo redacta para cualquier ejecutable y el apartado Seguridad también | Fijarlo en T001 y probarlo. Si se excluye el `PATH`, acotar FR-001 |
| R2-03 | LOW | `specs/029-panel-y-telemetria/spec.md` (Compatibilidad, AC-004) | SPEC-029-FR-004, NFR-004 | La regla para proyectos sin `begun` no tiene criterio, y «su último plan venga de una ampliación» no dice cómo se reconoce: `doc.kind` vale `feature` también en un proyecto nuevo sobre código existente. El error posible solo afecta a la etiqueta, hacia **Poner en cola** | Concretar la detección en T003 y probar un estado guardado por la versión anterior |
| R2-04 | LOW | `specs/029-panel-y-telemetria/spec.md` (AC-021) | SPEC-029-NFR-003 | La orden de referencia, con un `PATH` que ya contenía `~/.local/bin` con `node`, monta hoy `~/.local`. El criterio solo se puede cumplir si «ningún montaje abarca» se refiere a la orden obtenida por la búsqueda ampliada | En T001, comprobar esa orden y que no tiene montajes que la de la búsqueda anterior no tuviera, salvo el ejecutable encontrado y la versión de `~/.nvm` |

No quedan hallazgos CRITICAL ni HIGH. R2-01 a R2-04 no requieren cambiar requisitos ni criterios: se resuelven al implementar, con la interpretación indicada, y se comprueban en la revisión de cada tarea. Esa es la justificación para no pedir otra ronda. No se necesita ninguna autorización reservada al responsable según lo declarado en las aclaraciones.

### Limitaciones

- NInfer no está en marcha: su respuesta a los campos nuevos sigue como suposición declarada. No bloquea.
- No se ha repetido la lectura del código de llama.cpp de la ronda 1 ni se ha ejecutado ningún servidor.
- No hay recorrido en navegador: es una revisión de especificación.
- No se ha ejecutado `./custodia test` como una sola orden, sino todos sus módulos en paralelo.

- Veredicto: APPROVED
