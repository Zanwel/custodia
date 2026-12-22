# Revisión · SPEC-025

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md` y `analysis.md`)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md`, `analysis.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 646d7206990e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `646d7206990e…`, árbol limpio |
| `./custodia test` | 582 pruebas, OK |
| `python3 -m unittest tests.test_docs`, con este informe aún sin crear | 56 pruebas, OK |
| Lectura de `core/sandbox.py:193-240`, `:338-380`, `:618-855` y `:924-939` | Confirmados los problemas 1 y 2: `mark` solo avanza con `reply.progress()`, `check` no pasa lector y `background_wait` no tiene efecto |
| Lectura de `core/office.py:768-905`, `:1025-1042`, `:1416-1460`, `:1596-1700` y `:1891-2378` | Confirmado que QA repite el comando tras el dictamen. La evidencia ligada al HEAD es coherente con `recover`, `reload`, `edit`, pausa y aprobación. La auditoría y el modo vigilancia quedan fuera por `ordinary_review` |
| Prototipo de `tree_id` en `check_delivery`, según el apartado 3 del plan, con un repositorio temporal y `GROWTH_LIMIT` de 20 KiB | El árbol coincide con el del checkpoint. El aumento medido de un archivo de 64 KiB baja de 77.824 a 4.096 bytes y el aviso de crecimiento desaparece (R1-01) |
| OpenCode 2.6.6 con modelo simulado e Internet activado: `sleep 540` en segundo plano, con la CPU que mide `Watchdog` cada 10 s | Llega `background_wait` con `jobs` y al acabar se abre otro paso. La CPU supera el umbral de 5 tics en los segundos 71, 131, 161, 302, 423, 483 y 524 (R1-02) |
| OpenCode 2.6.6 con modelo simulado: recibo `OK` válido con un trabajo activo en segundo plano | OpenCode no termina: emite `background_wait` y espera al trabajo. Después abre otro paso (R1-03) |
| Herramientas que anuncia OpenCode con Internet activado | 24, entre ellas las seis de `TOOLS_ORDER`, `webfetch`, `skill` y `context7_resolve-library-id` (R1-04) |
| `read` sobre una ruta de `/tmp` | Rechazado por `external_directory`, como supone FR-011 |
| Cobertura de requisitos, criterios y tareas, formato, incremento y Definition of Ready | 15 requisitos, 16 criterios y 7 tareas enlazados. `MINOR` es el mínimo de una Funcionalidad. Las autorizaciones constan en las aclaraciones. No se cumple el criterio 11 mientras sigan abiertos R1-01 y R1-02 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md`, «3. Evidencia»; `core/office.py:2130` | SPEC-025-FR-006, SPEC-006-FR-010 | `tree_id` escribe en el almacén real los objetos de la entrega durante `check_delivery`, antes de que `execute` mida `before = store_bytes(work)`. El aumento del checkpoint queda casi en cero, y el aviso de más de 128 MiB deja de emitirse en las entregas DEV y FIX con `OK` en modos `plan` y `spec`. Reproducido con un prototipo. El plan afirma que los objetos son los mismos que guardaría el checkpoint, pero no trata este efecto. Las pruebas actuales de `Growth` no lo detectan, porque miden el aviso con entregas `YIELD` | Diseñar la identificación sin alterar la medida: por ejemplo, medir antes de `tree_id` o usar un almacén de objetos temporal. Añadir a T003 una prueba del aviso con una entrega `OK` con comando y citar SPEC-006 en la conservación del comportamiento |
| R1-02 | HIGH | `spec.md`, FR-004 y AC-006; `plan.md`, «Contexto arquitectónico», «1. Vigilancia de la sesión» y «Riesgos» | SPEC-025-FR-004 | El plan da por suficiente el umbral actual porque midió de 1 a 4 tics tras unos 40 s. En nueve minutos con un trabajo dormido, el consumo de fondo superó 5 tics siete veces, con un máximo de unos 140 s entre picos. Cada pico renueva `cpu_mark`, así que el corte a los 15 minutos no llega y la sesión puede ocupar el turno hasta 4 horas. Hoy la cortan los 40 minutos sin acciones. AC-006 pasaría con CPU simulada sin que se cumpla el MUST con OpenCode real | Definir una señal de actividad que resista el consumo de fondo, por ejemplo la CPU acumulada en una ventana o la de los procesos del trabajo. Justificarla con una medida de más de 15 minutos y añadir una prueba con picos aislados como los observados |
| R1-03 | MEDIUM | `spec.md`, «Casos límite»; `plan.md`, «1. Vigilancia de la sesión» | SPEC-025-FR-002 | No se contempla que el modelo entregue un recibo válido y deje un trabajo en segundo plano, como un servidor de desarrollo. OpenCode sigue abierto a la espera de ese trabajo. Si consume CPU, el corte pasa de 40 minutos a 4 horas y el resultado sigue siendo un fallo técnico que pierde el recibo y se reintenta | Decidir y especificar el comportamiento con el recibo ya emitido: por ejemplo, no ampliar el límite en ese caso o cerrar la sesión y usar el recibo. Añadir su criterio y su prueba |
| R1-04 | MEDIUM | `plan.md`, «5. Encargo»; `core/sandbox.py:348` | SPEC-025-FR-012 | `TOOLS_ORDER` pide llamar a cada herramienta «sin prefijos ni sufijos», pero las de Context7 se anuncian con el prefijo `context7_`, y el mismo encargo pide usarlas. La orden puede provocar los nombres inexistentes que quiere evitar. Además solo enumera seis nombres, mientras FR-012 dice «los nombres exactos de las herramientas» | Limitar la frase a las seis herramientas citadas o pedir el nombre tal como se anuncia, con mención de `context7_*` y `webfetch` si hay Internet. Ajustar FR-012 y AC-013 al conjunto que se enumera |
| R1-05 | MEDIUM | `plan.md`, «Alternativas consideradas»; `core/office.py:2116-2134` | SPEC-025-FR-006 | Dos alternativas se descartan con premisas falsas. `execute` ya guarda un checkpoint cuando la comprobación falla, con la etiqueta `GATE`. Por tanto, comprobar después del checkpoint no introduce entregas fallidas en el historial, y tras un fallo el agente ya no ve sus cambios con `git diff`. Son opciones más simples que evitarían `tree_id` y R1-01 | Volver a evaluar ambas alternativas con el comportamiento real y justificar la elegida según el principio II |
| R1-06 | LOW | `spec.md`, «Definición de evidencia reutilizable» y «Suposiciones» | SPEC-025-FR-007 | El contenido coincide, pero no el estado de Git. En desarrollo la copia tiene los cambios sin confirmar sobre la base, y en QA están confirmados y el árbol está limpio. Un comando que dependa de `git status`, `git diff` o del último commit puede dar otro resultado, y la reutilización lo oculta | Registrar la limitación en las suposiciones y los riesgos, o eliminarla si se comprueba después del checkpoint |
| R1-07 | LOW | `spec.md`, «Compatibilidad»; `core/office.py:1120` | SPEC-025-NFR-002 | Se declara la API sin cambios, pero `snapshot` copia las tareas completas y `/api/state` incluirá `checked` | Declarar el campo adicional en la respuesta |
| R1-08 | LOW | `spec.md`, AC-007; `tasks.md`, T002 | SPEC-025-FR-005 | Ningún criterio cubre la conservación del corte de una comprobación a los 15 minutos sin salida ni CPU. T002 exige que «la prueba de los agentes de nube» conserve su límite, pero ninguna prueba actual ejerce ese límite: `tests/test_audit.py` sustituye `agents.run` | Añadir el caso a AC-007 e indicar en T002 que la prueba del límite de nube es nueva, con su archivo |

### Limitaciones

- La medida de R1-02 es una sola ejecución de nueve minutos en un equipo, con otras pruebas en paralelo durante los primeros minutos. Los picos continuaron cuando estas terminaron. No se esperaron los 15 minutos del corte real. No bloquea la conclusión, porque la separación entre picos es muy inferior al límite.
- Las medidas del proyecto gestionado y la autorización citada en las aclaraciones no se pueden contrastar con fuentes del repositorio. Se aceptan como declaración del coordinador.
- No se usó inferencia real ni cuota externa.
- Una búsqueda recursiva en `docs/` mostró por error algunas líneas de un informe privado que excluye `.gitignore`. No se abrió el archivo, no se usó su contenido y no se reproduce aquí. Las búsquedas posteriores en la documentación se limitaron a archivos versionados.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-025
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md` y `analysis.md`)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md`, `analysis.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 4d792437b886

### Comprobaciones ejecutadas

El prototipo citado aplica los apartados 1 a 4 del plan en un clon temporal. No forma parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `4d792437b886…`, árbol limpio |
| `./custodia test` | 582 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_docs`, antes de añadir esta ronda | 56 pruebas, OK |
| `./custodia test` con el prototipo | 582 pruebas. Solo falla `test_lock_during_independent_check_qa_and_checkpoint`, como anuncia el plan |
| Prototipo con repositorios temporales: ciclo DEV y QA con `REUSE_MIN` a cero, cambio durante la comprobación, entrega `OK` con imagen y `GROWTH_LIMIT` reducido, y corte durante la comprobación | Una sola ejecución del comando y evento con el registro original. El cambio deja la tarea sin evidencia. Aparecen los avisos de crecimiento y de imágenes. Tras el corte se adopta el checkpoint y la tarea sigue en DEV |
| Prototipo y código actual, con un fallo después del primer checkpoint: `index.lock` presente al guardar el segundo, y excepción no prevista en `sandbox.check` | Con el código actual, la tarea se reintenta y pasa a QA. Con el prototipo queda bloqueada, y ni reiniciar ni reanudar la recuperan (R2-01) |
| Vigilante del prototipo con reloj simulado | Espera activa de 200 min sin corte y de más de 4 h cortada a los 240 min. Herramienta y `jobs` vacío cortados a los 60, espera tras un recibo a los 40 y espera sin CPU a los 15 |
| OpenCode 2.6.6 con modelo simulado y el prototipo: trabajo dormido en segundo plano | Cortado por falta de actividad a los 15 min, pese a 4 picos de `opencode` por encima del umbral en 86 muestras. El resto sumó como máximo 1 tic por muestra |
| OpenCode 2.6.6 con modelo simulado y el prototipo: procesos cortos sucesivos, y recibo con un trabajo pendiente | Los hijos terminados cuentan (920 tics en 10 s). Con el recibo emitido no se abre la espera. `background_wait` llega después de `step_finish` |
| `sandbox.check` del prototipo con límites de segundos | Los tres casos de silencio, total y salida periódica de AC-007 dan el resultado y el motivo previstos |
| Herramientas que anuncia OpenCode y lectura de rutas fuera de `/work` | Las seis de `TOOLS_ORDER` existen. `read` y `grep` se rechazan por `external_directory` |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido. La medida `before` precede al primer checkpoint y el aviso se conserva con el prototipo |
| R1-02 | Corregido. La medida nueva excluye a `opencode` y se comprobó con el corte real de 15 minutos |
| R1-03 | Corregido en FR-001, AC-004, los casos límite y el plan. Queda la imprecisión de R2-02 |
| R1-04 | Corregido en FR-012, AC-013 y `TOOLS_ORDER` |
| R1-05 | Corregido. Se elige comprobar después del checkpoint. Ese orden introduce R2-01 |
| R1-06 | Corregido. Desarrollo y QA comprueban el mismo commit con el árbol limpio |
| R1-07 | Corregido en la compatibilidad, el plan y el modelo de datos |
| R1-08 | Corregido en AC-007 y T002 |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `plan.md:74-76` y `plan.md:182`; `core/office.py`, `execute`, `cycle`, `finish` y `recover` | SPEC-025-NFR-003, principios V.1 y V.2 | El plan solo trata el fallo del primer checkpoint. Si algo falla después, como el `git add` del segundo checkpoint con un `index.lock` de otro proceso o una excepción no prevista en la comprobación, `cycle` devuelve `RETRY` sin `head`. El HEAD ya avanzó, pero `p["head"]` no. El turno siguiente se detiene con «El HEAD cambió fuera de Custodia» y bloquea la tarea. `recover` no lo adopta al reiniciar, porque `active` ya es `None`, y en modo `plan` reanudar vuelve a bloquear. Hoy el mismo fallo se reintenta y la tarea avanza. Reproducido con los dos fallos. La ventana es ahora toda la comprobación, que puede durar horas | Especificar que, una vez guardado el primer checkpoint, cualquier fallo posterior del turno conserva su identificador en el resultado, de modo que `finish` actualice `p["head"]`. Describirlo en «Recuperación», ampliar NFR-003 y AC-016 con este caso y añadir a T003 una prueba del fallo del segundo checkpoint y otra de una excepción durante la comprobación |
| R2-02 | LOW | `spec.md:70-71` y `spec.md:110` | SPEC-025-FR-002, SPEC-025-FR-003 | FR-001 exceptúa las sesiones con un recibo emitido, pero FR-002 y FR-003 no. Leídos literalmente, amplían el límite a 4 horas y descuentan la espera también en ese caso, en contra del caso límite, de AC-004 y del plan | Añadir la misma excepción a FR-002 y FR-003 |
| R2-03 | LOW | `spec.md:47`; `plan.md`, «1. Vigilancia de la sesión»; `core/office.py:2446` | SPEC-025-FR-001 a SPEC-025-FR-004 | Los límites de las sesiones de documentación figuran fuera de alcance, pero las que usan OpenCode pasan por `sandbox.invoke` y reciben los límites nuevos | Aclarar que las sesiones de documentación con OpenCode comparten el vigilante y que solo quedan fuera su encargo y los límites de los agentes de nube |

### Limitaciones

- El prototipo es una lectura del plan hecha por el revisor. No sustituye la revisión de las tareas. El apartado 5 se evaluó solo por lectura.
- Las medidas del proyecto gestionado y la autorización citada en las aclaraciones no se pueden contrastar con fuentes del repositorio. Se aceptan como declaración del coordinador.
- No se midió una espera real de más de 40 minutos. Los límites largos se comprobaron con reloj simulado. No bloquea la conclusión.
- No se usó inferencia real ni cuota externa.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-025
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md` y `analysis.md`)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md`, `analysis.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 667df55d3606

### Comprobaciones ejecutadas

El prototipo citado aplica los apartados 1 a 5 del plan en un clon temporal. Se escribió para esta ronda y no forma parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `667df55d3606…`, árbol limpio |
| `./custodia test` | 582 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_docs`, antes de añadir esta ronda | 56 pruebas, OK |
| Suite completa con el prototipo | 582 pruebas. Solo falla `test_lock_during_independent_check_qa_and_checkpoint`, como anuncia el plan |
| Prototipo: fallo del segundo checkpoint, excepción no prevista en `sandbox.check`, `OSError` e interrupción durante la comprobación | En los cuatro casos el HEAD registrado coincide con el del repositorio, la tarea queda pendiente con `wip` y el turno siguiente la lleva a QA con evidencia |
| Prototipo y código actual: avisos de imágenes y de crecimiento tras esos fallos y tras un corte abrupto durante la comprobación | Se conservan con `OSError` y con la interrupción. Con el prototipo se pierden tras el fallo del segundo checkpoint, la excepción y el corte. El código actual los emite tras la excepción y el corte (R3-01) |
| Prototipo: ciclo DEV y QA, con la evidencia guardada y releída del disco | Con evidencia válida QA aprueba sin ejecutar el comando, el historial cita el registro y la duración, y `checked` desaparece. Commit, comando, pantalla, versión, duración, caducidad, fecha futura, auditoría, evidencia ausente y dos formas mal tipadas ejecutan la comprobación una vez |
| Prototipo: archivo añadido en el original durante la comprobación | La tarea pasa a QA sin evidencia |
| Prototipo: textos de `brief` y `nudge` | El aviso de reutilización aparece en ambos solo con evidencia reutilizable |
| Vigilante del prototipo con reloj simulado | Espera activa de 200 min sin corte y de 300 cortada a los 240. Tras cerrar la espera, 58 min sin corte y corte a los 60. `jobs` vacío a los 60, espera tras un recibo a los 40 y espera sin CPU a los 15. Una espera de 120 min no causa relevo con 30 min de trabajo y sí al superar dos horas de trabajo |
| `sandbox.check` del prototipo en Bubblewrap con límites de segundos | Salida periódica: termina con su código. CPU sin salida: corte por silencio. Salida sin fin: corte por el total |
| OpenCode 2.6.6 con modelo simulado y el prototipo: `sleep 75` y procesos cortos sucesivos en segundo plano | `background_wait` llega con `jobs` y al acabar se abre otro paso. Con el trabajo dormido, `opencode` consume y la medida suma como máximo 1 tic cada 10 s. Los procesos cortos suman más de 900 tics cada 10 s |
| Herramientas anunciadas y uso de `write` y `read` en `/tmp` | Las seis citadas existen. Ambas llamadas se rechazan por `external_directory` |
| Cobertura, formato, incremento y Definition of Ready | 15 requisitos, 16 criterios y 7 tareas enlazados. `MINOR` corresponde a una Funcionalidad. El plan no toca permisos, montajes ni red. Los criterios 1 a 11 y 13 se cumplen |

### Hallazgos

Estado de los hallazgos de la ronda 2:

| Id | Estado |
| --- | --- |
| R2-01 | Corregido. `finish` conserva el primer checkpoint. Lo recogen NFR-003, AC-016, el plan y T003, y se reprodujo la recuperación con el prototipo |
| R2-02 | Corregido. FR-002 y FR-003 incluyen la excepción del recibo |
| R2-03 | Corregido en «Fuera de alcance» |

Los hallazgos de la ronda 1 siguen corregidos.

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | MEDIUM | `plan.md`, «3. Evidencia» y «Recuperación»; `tasks.md`, T003 | SPEC-025-NFR-003 | `execute` calcula `growth` e `image_note` después del segundo checkpoint. Si este falla, `sandbox.check` lanza una excepción no prevista o hay un corte abrupto durante la comprobación, el primer checkpoint se adopta sin esos avisos, y el turno siguiente ya no mide esos cambios. Hoy, en los dos últimos casos, el turno siguiente los emite. No bloquea: AC-016 solo exige los avisos en la entrega que se guarda con normalidad, son informativos, y el plan de SPEC-009 ya acepta que falte el evento si hay un corte antes del cierre. La ventana, sin embargo, pasa a durar toda la comprobación | En T003, dejar las medidas en el registro del turno tras el primer checkpoint para que `finish` las use cuando falten en `out`, con su prueba. Registrar la pérdida tras un corte abrupto como limitación en «Recuperación» |
| R3-02 | LOW | `spec.md`, FR-001 y FR-002; `plan.md`, «1. Vigilancia de la sesión» | SPEC-025-FR-001, SPEC-025-FR-002 | «Salvo que la sesión ya haya emitido un recibo» puede leerse como una condición permanente. En el plan la marca se retira con el evento siguiente: si el trabajo termina y el modelo abre otro paso, una herramienta vuelve a descontar tiempo. Con reloj simulado, ese caso se corta a los 60 minutos y no a los 40. El comportamiento del plan es razonable, porque el recibo anterior deja de ser el final | Aclarar que la excepción vale mientras el recibo sea lo último que emitió la sesión |
| R3-03 | LOW | `plan.md`, «Componentes afectados»; `tasks.md`, T003 | SPEC-025-FR-006 | T003 modifica `tests/test_qa_copies.py` y `docs/reference/glossary.md`, que no figuran en la tabla de componentes del plan | Añadirlos a la tabla |

### Limitaciones

- El prototipo es una lectura del plan hecha por el revisor. No sustituye la revisión de las tareas.
- No se repitió la espera real de 15 minutos de la ronda 2 ni se midió una de más de 40. Esos límites se comprobaron con reloj simulado. No bloquea la conclusión.
- La pantalla virtual no está disponible en el clon temporal, así que no se midió el consumo en reposo de Xvfb durante una espera. No bloquea: el límite de 4 horas acota ese caso.
- Las medidas del proyecto gestionado y la autorización citada en las aclaraciones no se pueden contrastar con fuentes del repositorio. Se aceptan como declaración del coordinador.
- No se usó inferencia real ni cuota externa.

- Veredicto: APPROVED
