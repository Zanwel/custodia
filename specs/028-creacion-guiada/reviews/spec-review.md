# Revisión · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: spec.md, plan.md, data-model.md, tasks.md, analysis.md y checklists/
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, data-model, tasks, analysis, checklists/requirements)
- Commit revisado: 60bf9a54e15d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | Commit correcto y árbol limpio antes de escribir este informe |
| Los 22 módulos `tests/test_*.py` con `python3 -m unittest`, en procesos simultáneos con datos temporales | 626 pruebas correctas, 1 omitida. Once módulos necesitan `PYTHONPATH=.:tests`; sin él fallan al importar `test_core` |
| Lectura de `core/spec.py`, `core/office.py`, `core/agents.py`, `core/sandbox.py`, `core/common.py` y `tests/test_core.py` | Base de los hallazgos. `.git` se monta en solo lectura, así que el agente no puede ocultar cambios con un commit |
| `spec.budget` propuesto para 8.192, 32.768 y 262.144 tokens | 9.000, 13.107 y 32.000: coincide con AC-015 |
| Trazabilidad y artefactos SDD (`test_docs`) | Correcto |
| SPEC-027 (dependencia) y `specs/index.md` | Coherentes con la cabecera |

### Hallazgos

Las ubicaciones sin ruta son de `specs/028-creacion-guiada/`.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md:76`; `core/spec.py:351` | SPEC-028-FR-005, FR-010, FR-011 | Una funcionalidad que cambia un requisito cumplido crea otro que «declara a cuál sustituye», pero el anterior no se puede quitar ni rebajar: su prioridad y su sección entran en la huella de las tareas aprobadas. `spec.tasks` sigue listando en `AUDIT` todos los requisitos `must`, también el sustituido, y `spec.tasks` no cambia. La auditoría exige dos comportamientos contradictorios y el modelo local tiene que decidir cuál vale, o no puede aprobarla nunca | Definir cómo se retira un requisito sustituido de la auditoría y del encargo de `AUDIT` sin alterar huellas aprobadas ni el contrato (o declarar el cambio de contrato), con un criterio que lo compruebe |
| R1-02 | HIGH | `plan.md:113`; `spec.md:133` | SPEC-028-FR-005, FR-003 | Al ampliar un proyecto de plan manual o de vigilancia, el diseño «vacía las tareas antes de `import_spec`»: se pierden las tareas completadas y su aprobación, sin que ninguna comprobación lo rechace (sin manifiesto no hay `base`). Lo mismo ocurre en un proyecto SDD cuyo manifiesto quedó no válido: «toda la documentación es nueva». FR-005 es MUST y no admite esas excepciones; AC-004 y AC-005 no dicen qué pasa con las tareas completadas de un plan manual | Conservar las tareas completadas en la importación (identificadores libres a partir de ellas y listadas en el encargo), o limitar FR-005 de forma explícita y justificada. Para un proyecto SDD gestionado con manifiesto no válido, rechazar `extend` o tomar el plan previo de `p.tasks`. Añadir criterios para cada caso |
| R1-03 | HIGH | `plan.md:66` | SPEC-028-FR-005 | `baseline` calcula las huellas con el repositorio actual, pero `import_spec` compara con las huellas guardadas en `p.tasks`. Si `spec/` cambió desde la última importación (el implementador puede editarlo y `save_turn` lo incluye en el commit; también el usuario con un commit de partida, sin «releer»), `problems` no ve diferencias y la importación devuelve a pendiente tareas aprobadas | En proyectos gestionados, comparar con las huellas guardadas en las tareas completadas y rechazar `extend`, o resolver la divergencia, antes de documentar. Añadir un criterio con `spec/` modificado tras aprobar T001 |
| R1-04 | HIGH | `plan.md:114`, `plan.md:208` | SPEC-028-FR-006, FR-004 | `discard` solo guarda en `stash` si el árbol está sucio y no trata el caso en que la documentación ya tiene commit: corte entre el commit y la importación (que el propio plan contempla), fallo de `import_spec`, o «Detener» cuando el repaso ya había terminado. Entonces el proyecto vuelve a `build` con la documentación nueva en `HEAD`, sin borrador en `stash`; tras el corte, además, `p.head` es el anterior y `Office.execute` detiene la tarea con «El HEAD cambió fuera de Custodia» | Definir `discard` cuando `HEAD` difiere del commit de inicio de la ampliación (guardar ese commit y recuperar su contenido sin reescribir historial) y probar los tres casos |
| R1-05 | MEDIUM | `spec.md:132`; `data-model.md:14` | Principio VI.4, SPEC-028-NFR-002 | El agente que documenta puede marcar `"done": true` en tareas del plan previo adoptado y quedan aprobadas sin comprobación ni revisión. Hoy, con agente, `finish_docs` importa con `adopt=False`, así que el plan no conserva el comportamiento «como en la importación actual» | Admitir solo los `"done": true` que ya constaban antes de la sesión (`base.done`), o justificar la relajación y obtener la autorización correspondiente |
| R1-06 | MEDIUM | `plan.md:97-106` | SPEC-028-FR-014, AC-014 | La máquina de dos pasadas es ambigua. Tras un repaso con `LIMIT` o `RETRY` sin problemas documentales, las reglas actuales guardan la nota de la sesión como «error», y la tabla envía entonces una lista de errores en lugar de `review_prompt`; con `review = pending`, un `OK` posterior importa sin que el repaso se haya completado. Un cambio de agente durante el repaso envía el encargo completo y su resultado también contaría como repaso. Con OpenCode, un repaso sin órdenes ejecutadas acaba en `SILENT` | Separar errores de la documentación de fallos de sesión, fijar qué mensaje recibe cada combinación (incluido el cambio de agente) y añadir esos casos a AC-014 |
| R1-07 | MEDIUM | `plan.md:89` | SPEC-028-FR-013 | Se admite cualquier archivo nuevo bajo `assets/` o declarado en `assets`: basta declarar un archivo de código nuevo como recurso, o crearlo en `assets/`, para que la fase deje código del producto en el commit. La redacción tampoco aclara si un archivo declarado pero existente puede modificarse | Exigir extensiones de recurso y que el archivo sea nuevo, también para los declarados, y probarlo en AC-013 |
| R1-08 | MEDIUM | `data-model.md:29`; `spec.md:165` | SPEC-028-FR-018, AC-018 | `inspect` solo devuelve `survey` con Git y al menos un commit, pero AC-018 exige resumir también la carpeta sin Git. Con cambios sin confirmar, `git ls-files` omite además los archivos nuevos | Definir el resumen sin Git (y sin commit) o corregir AC-018 |
| R1-09 | MEDIUM | `plan.md:76`; `core/agents.py:129`, `core/sandbox.py:925` | SPEC-028-FR-010, FR-012 | El encargo viaja como un solo argumento de la orden, con un máximo de 131.072 bytes en Linux. El plan no acota la lista de tareas del plan previo (hasta 400, con títulos de 200 caracteres), que sumada a petición, indicaciones, instrucciones, mapa y errores puede superarlo: la sesión no arranca y agota los intentos | Acotar el encargo en bytes (o entregarlo por entrada estándar o archivo) y probar el caso máximo |
| R1-10 | LOW | `plan.md:72-80` | SPEC-028-FR-009 | En una ampliación, `AGENTS.md` y los Markdown de `spec/` pueden existir ya y ser del usuario; el encargo descrito no pide conservar su contenido | Indicar en el encargo que se amplíen sin borrar instrucciones previas |
| R1-11 | LOW | `plan.md:62` | SPEC-028-FR-002 | El límite de 20.000 rutas en orden de `ls-files` puede dejar fuera todo el código de un repositorio con muchos recursos y clasificarlo como proyecto nuevo | Decidir `kind` sobre todas las rutas (la clasificación por extensión es barata) y acotar solo el mapa |
| R1-12 | LOW | `spec.md:110` | SPEC-028-FR-011, FR-012 | En una segunda ampliación, la sección `## Supuestos` anterior satisface la comprobación aunque no se registren los nuevos | Exigir que la sección cambie cuando hay plan previo |
| R1-13 | LOW | `spec.md:94` | SPEC-028-FR-016 | AC-016 no comprueba que las tareas se agrupen por hito | Añadirlo al criterio |

Los cuatro HIGH impiden aprobar. `analysis.md` y CHK-004 y CHK-010 de la lista de comprobación deben revisarse con ellos.

### Limitaciones

No se ejecutó `./custodia test` como orden única, sino todos sus módulos en paralelo. El diseño no está implementado: los hallazgos se basan en los artefactos y en el código actual. No se midió la eficacia del encargo con agentes reales ni se consumieron cuotas. No bloquea.

El archivo original de esta ronda se perdió antes de tener commit, por un reinicio del equipo que vació el directorio temporal. El revisor lo ha vuelto a escribir a partir del texto que conservaba de la redacción original, sobre el mismo commit, sin repetir la revisión ni la suite.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-028
- Alcance: spec.md, plan.md, data-model.md, tasks.md, analysis.md y checklists/
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo (el mismo de la ronda 1)
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, data-model, tasks, analysis, checklists/requirements)
- Commit revisado: e34f6d5175e8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | Commit correcto y árbol limpio antes de añadir esta ronda |
| `git diff --stat 60bf9a54 e34f6d51` | Solo cambian artefactos y el informe de SPEC-028. Código, pruebas y panel sin cambios, así que no se repite la suite |
| `python3 -m unittest tests.test_docs` | 56 pruebas correctas |
| `git read-tree -m -u HEAD <commit inicial>` seguido de un commit, en un repositorio temporal | Devuelve los archivos al contenido inicial sin reescribir el historial |
| `IGNORE` de `core/office.py` | Incluye `.custodia/`, donde `deliver` deja el encargo largo |

### Estado de los hallazgos de la ronda 1

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | `Sustituye a:` retira el requisito de `AUDIT` al importar y releer, sin tocar huellas ni contrato (FR-021, AC-027) |
| R1-02 | Corregido | Historial y reserva de identificadores para planes manuales; `extend` rechaza un manifiesto SDD no válido (FR-005, FR-020, AC-005, AC-026) |
| R1-03 | Corregido | `extend` exige que las huellas del repositorio coincidan con las guardadas |
| R1-04 | Corregido | `discard` deshace con un commit nuevo la documentación ya confirmada. Queda un caso de corte: R2-02 |
| R1-05 | Pendiente en parte | La intención queda fijada, pero la regla y su comprobación son ambiguas: R2-01 |
| R1-06 | Corregido | Errores documentales separados de fallos de sesión, con tablas de mensaje y efecto (AC-014) |
| R1-07 | Corregido | Solo archivos nuevos con extensión de recurso (FR-013, AC-013) |
| R1-08 | Corregido | `inspect` resume también sin Git y los archivos sin confirmar (AC-018) |
| R1-09 | Corregido | `deliver` y FR-022, AC-028 |
| R1-10 | Corregido | Caso límite y apartado del encargo |
| R1-11 | Corregido | La clasificación usa todas las rutas |
| R1-12 | Corregido | La sección debe ser distinta de la anterior |
| R1-13 | Corregido | AC-016 comprueba la agrupación |

### Hallazgos

Las ubicaciones son de `specs/028-creacion-guiada/`.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `spec.md:106`, `spec.md:116`, `spec.md:172`; `plan.md:130`; `data-model.md:16` | SPEC-028-FR-012, principio VI.4 | La fila «Trabajo dado por hecho» dice «ninguna tarea», pero la tabla se declara aplicable solo a lo que no es del plan previo, FR-012 habla de tareas nuevas y AC-012 exige que el plan previo no produzca esos problemas. Las tareas previas pendientes son justo las que el agente podría marcar, y las huellas no incluyen `done`. El plan importa con `adopt` confiando en `problems`, mientras el modelo de datos dice que solo se adoptan las de `base.done`. Ningún criterio prueba que se rechace una marca nueva. Además, «de una carpeta adoptada» haría fallar la ampliación posterior de un proyecto adoptado, cuyo manifiesto conserva sus marcas | Enunciar la regla aparte de la tabla: se rechaza toda marca que no estuviera en el manifiesto antes de la sesión, también en tareas previas, y las que ya estaban se conservan sin error. Fijar que la importación solo adopta `base.done` y añadir el criterio |
| R2-02 | MEDIUM | `plan.md:135`, `plan.md:235` | SPEC-028-FR-006, principio V.2 | Si Custodia se corta después del commit «ampliación cancelada» y antes de guardar el estado, al repetir `discard` ese commit no tiene asunto de documentación y la acción se rechaza. El proyecto queda en fase de documentación, con `head` atrasado y sin poder cancelar, aunque el plan afirma que la acción puede repetirse | Admitir el commit de cancelación propio entre los intermedios (o reconocer que el árbol ya coincide con `previous.head` y completar solo el estado) y probar ese corte |
| R2-03 | LOW | `data-model.md:37`; `spec.md:161` | SPEC-028-FR-003 | El modelo de datos rechaza `extend` con un escalado pendiente, condición que FR-003 y AC-003 no recogen: un proyecto en pausa puede tenerlo | Recogerlo en el requisito y su criterio, o retirar la restricción |

Sin hallazgos CRITICAL ni HIGH. R2-01 afecta a una garantía de verificación independiente y conviene cerrarlo antes de `READY`, porque corregirlo después obligaría a otra ronda.

### Limitaciones

El diseño no está implementado: los hallazgos se basan en los artefactos y en el código actual, igual que en la ronda 1. No se midió la eficacia del encargo con agentes reales ni se consumieron cuotas. No bloquea.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-028
- Alcance: spec.md, plan.md, data-model.md, tasks.md, analysis.md y checklists/
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo (el mismo de las rondas 1 y 2)
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, data-model, tasks, analysis, checklists/requirements)
- Commit revisado: 46e34b576f2a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | Commit correcto y árbol limpio antes de añadir esta ronda |
| `git diff e34f6d51 46e34b57` | Solo cambian spec, plan, data-model, analysis y el informe. Código y pruebas sin cambios desde la ronda 1, así que no se repite la suite |
| `python3 -m unittest tests.test_docs` | 56 pruebas correctas |
| Recorrido de `discard` en `plan.md` con un corte antes y después del commit de cancelación | Al repetirlo se completa en los dos casos, y el borrador sigue en `git stash` o en el historial |

### Estado de los hallazgos de la ronda 2

| Id | Estado | Comprobación |
| --- | --- | --- |
| R2-01 | Corregido | La regla se aplica a todo el manifiesto, `base.marked` fija las marcas previas, plan y modelo de datos coinciden en qué se adopta y AC-012 lo prueba en los tres tipos de proyecto. Con ello queda corregido R1-05 |
| R2-02 | Corregido | `discard` admite su commit de cancelación, compara árboles y AC-006 prueba la repetición. Con ello queda cerrado R1-04 |
| R2-03 | Corregido | FR-003 y AC-003 recogen el escalado pendiente |

Los demás hallazgos de la ronda 1 siguen corregidos.

### Hallazgos

Las ubicaciones son de `specs/028-creacion-guiada/`.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `spec.md:106`, AC-012 en `spec.md` | SPEC-028-FR-012, FR-021 | La tabla comprueba en todo el manifiesto «Trabajo dado por hecho» y «Sustitución incorrecta», pero AC-012 solo exceptúa la primera al decir que el plan previo no produce problemas. Una tarea previa pendiente que cite un requisito sustituido debe rechazarse según la tabla y FR-021 | Aceptable como deuda: la tabla y FR-021 son inequívocos y la prueba de T001 debe seguirlos. Añadir la segunda excepción a AC-012 cuando se revise |
| R3-02 | LOW | `plan.md`, apartados 2 a 4 | SPEC-028-FR-010, FR-020 | Si un plan manual tiene además en el repositorio un manifiesto válido, el encargo pide a la vez conservar los identificadores del manifiesto (`base`) y no reutilizar los del plan manual (`plan`). Ambos suelen empezar en T001 y la contradicción agotaría los intentos | Aceptable como deuda por ser un caso estrecho: fijar en T001 que `plan` no reserva los identificadores que ya son del manifiesto, o ignorar el manifiesto al ampliar un plan manual |

Sin hallazgos CRITICAL, HIGH ni MEDIUM. Los dos LOW se aceptan como deuda técnica: no afectan a la aceptación y pueden resolverse al implementar T001 y T002.

### Limitaciones

El diseño no está implementado: la revisión se basa en los artefactos y en el código actual. No se midió la eficacia del encargo con agentes reales ni se consumieron cuotas. No bloquea.

- Veredicto: APPROVED
