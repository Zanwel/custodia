# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `checklists/requirements.md`)
- Fecha: 2026-12-21
- Revisor: Claude Code, agente revisor de QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/022-releases-github/` completa, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `CHANGELOG.md`, `core/common.py`, `.github/workflows/suite.yml`, `docs/development/release-process.md`
- Commit revisado: 5da99b9e283f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 5da99b9e283f y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK. No se ejecutó la suite completa: el alcance es documental |
| `git log -S 'VERSION = "X.Y.Z"' main -- core/common.py` para las 18 versiones | 2.0.0 y 2.5.0 a 2.8.1 tienen commit. 2.1.0 a 2.4.0 (incluidas 2.2.1 y 2.2.2) no tienen ninguno, como afirma la investigación |
| Regla `citado` sobre el registro real (script temporal) | Cada sección retroactiva tiene un único commit citado que desciende de los demás: 2.1.0 `6041679`, 2.2.0 `b15dae7`, 2.2.1 `4ad0447`, 2.2.2 `92f9de0`, 2.3.0 `89be320`, 2.4.0 `0a087b2` |
| Comparación del commit que introduce 2.8.1 (`8d24c5a`) con `main` | Entre ambos hay una corrección solicitada por la auditoría final (`5c846ea`, cambia `.github/workflows/suite.yml`) |
| Trazabilidad de requisitos, criterios y tareas (lectura) | Cada FR y NFR tiene criterio y tarea. Sin referencias a identificadores inexistentes |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `spec.md` FR-002, AC-002; `plan.md` Diseño 2 y 4 | SPEC-022-FR-002 | La regla `VERSION` elige el commit que introduce la versión. Según [Asignación y registro](../../workflow.md#asignación-y-registro), ese commit es el que pasa por primera vez a `IN_FINAL_REVIEW`: precede siempre a la auditoría final y a sus correcciones. Ocurre en la versión real más reciente: el commit propuesto para 2.8.1 (`8d24c5a`, "solicita la auditoría final") no contiene `5c846ea`, corrección del flujo exigida por esa auditoría, ni la aprobación ni la verificación de SPEC-019. Lo mismo vale para 2.5.1 a 2.8.0 y para toda versión futura. La etiqueta, y con ella la release, apuntaría a un estado no auditado, y `comprobar` fallaría o aceptaría la etiqueta equivocada. Es incoherente con las retroactivas, donde se elige el commit más tardío de la entrega | Cambiar la regla a un criterio que identifique el estado integrado y auditado de la versión, por ejemplo el último commit de `main` cuyo `core/common.py` contiene esa `VERSION` antes de que la sustituya otra, o el commit de convergencia en `main`. Fijarlo en FR-002, AC-002 y el plan, y añadir al caso límite de AC-002 la versión vigente: su commit propuesto debe ser el extremo de `main` mientras no haya otra versión. Reescribir las pruebas previstas con auditoría posterior a la asignación |
| R1-02 | MEDIUM | `tasks.md` T002 (Aceptación), T004; `analysis.md` AN-01; `spec.md` AC-003 | SPEC-022-FR-003 | T002 incluye en su aceptación la ejecución real y la segunda ejecución sin duplicar, pero T004 depende de T002 y es quien las realiza con autorización. T002 no puede cumplir su aceptación antes de T004 ni T004 empezar sin T002 verificada. AN-01 dice que T002 se acepta por lectura, lo que contradice el texto de la tarea. AC-003 figura en T002 y en T004 | Dividir la aceptación: T002 por lectura del archivo, análisis del YAML y una prueba local con `gh` simulado si se quiere. T004 recoge la ejecución real y la ausencia de duplicados. Dejar AC-003 con una única propietaria o repartir sus cláusulas |
| R1-03 | MEDIUM | `plan.md` Diseño 1 y 3; `spec.md` FR-001, NFR-002, AC-005 | SPEC-022-FR-001 | No se define de qué revisión del registro salen las notas. El plan lee el de `main` en el disparo manual, y el de la etiqueta (checkout de la etiqueta) en el envío de etiqueta. El mismo `vX.Y.Z` puede producir notas distintas según el camino, y volver a ejecutar sobre una release existente las sobrescribe con otra versión del texto. Choca con NFR-002 y con la promesa de "su sección" en AC-005 | Fijar una sola fuente: la sección en el commit etiquetado, que ya es el que `comprobar` valida, o la de `main` para todas. Si es la de `main`, decirlo en FR-001 y que `notas` no dependa del checkout |
| R1-04 | LOW | `spec.md` FR-004; `plan.md` Diseño 3, Seguridad | SPEC-022-FR-004 | La entrada manual `tag` se valida solo como "formato de la etiqueta" sin exigir que llegue a los pasos por variable de entorno y no interpolada en el script. Con `contents: write`, la interpolación sería inyección de órdenes. Tampoco se exige que el disparo manual solo valga desde `main`, de modo que quien tenga escritura podría ejecutar desde otra rama una versión modificada del flujo con ese permiso | Añadir a FR-004 que las entradas pasan por `env`, se validan con una expresión anclada antes de usarse y el flujo rechaza `workflow_dispatch` si `github.ref` no es `refs/heads/main` |
| R1-05 | LOW | `plan.md` Diseño 3 y 5; `spec.md` Aclaraciones | SPEC-022-FR-003 | (a) `--latest` solo se menciona para `create`: `gh release edit` no lo recalcula, de modo que una edición posterior puede dejar mal marcada la release. (b) El disparo manual también publica una release con la CLI de GitHub; XI.3 y XI.4 exigen autorización. La aclaración dice que la autorización cubre etiqueta y release, pero la petición de T004 solo "nombra" la tabla, y no menciona expresamente las ejecuciones manuales | (a) Indicar que `edit` aplica también `--latest` o `--latest=false` con el mismo cálculo. (b) Hacer que la petición de autorización de FR-005 y T004 nombre las ejecuciones manuales del flujo para cada etiqueta |

### Limitaciones

No se ejecutó `./custodia test` completa ni se probó el flujo en GitHub: SPEC-022 no tiene todavía código ni etiquetas. La revisión de `gh release create/edit` se basa en la investigación del artefacto, que cita el manual oficial, y no se contrastó contra Internet. El comportamiento de GitHub al empujar muchas etiquetas a la vez (no dispara flujos) no afecta al plan, porque las existentes se publican por disparo manual. No bloquea nada de lo anterior.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-022
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `checklists/requirements.md`), ronda 2
- Fecha: 2026-12-21
- Revisor: Claude Code, agente revisor de QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/022-releases-github/` completa, `specs/workflow.md`, `specs/qa-policy.md`, `CHANGELOG.md`, `core/common.py`
- Commit revisado: 2b2bd1619ecf

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | La regla `verificada` usa el commit que deja `spec.md` en `VERIFIED` con `VERSION` no mayor que la de la sección, posterior a la auditoría y a sus correcciones. Verificado sobre la historia real (ver comprobaciones) |
| R1-02 | Corregido | T002 se acepta por lectura y ejecución local con `gh` simulado. La ejecución real y la repetición sin duplicar pasan a T004 y AC-005. Queda un resto menor en R2-03 |
| R1-03 | Corregido | FR-001 y NFR-002 fijan el registro de `main` como única fuente, con el flujo haciendo checkout de `main` |
| R1-04 | Corregido | FR-004 y el plan exigen `env`, validación anclada y rechazo fuera de `main` |
| R1-05 | Corregido | Cada creación o edición lleva `--latest=false` y al final se marca la mayor. La autorización nombra las ejecuciones manuales (FR-005, aclaraciones, T004) |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 2b2bd1619ecf y el árbol está limpio |
| `./custodia test` | 527 pruebas, OK (1 omitida) |
| Regla `verificada` aplicada con un script temporal a las 18 versiones de `main` | Las versiones 2.2.1 a 2.8.1 obtienen un único commit de verificación: 2.5.1 a 2.8.1 con su `VERSION` y 2.2.1 a 2.5.0 con `VERSION` 2.0.0. 2.1.0 y 2.2.0 no tienen commit de verificación y caen en `citada`; 2.0.0 usa `citada`. Coincide con AC-002 y T001. Orden de versiones consistente con la descendencia en `main` |
| Regla `citada` | 2.0.0 `065e121`, 2.1.0 `6041679` (desciende de `05f96f1` y `e9d24eb`), 2.2.0 `b15dae7` |
| Existencia en el commit propuesto de cada destino de enlace relativo del registro | Todos existen salvo `specs/001-razonamiento-adaptativo/spec/overview.md` en 2.1.0 y `specs/002-recuperacion-qa/spec/overview.md` y `specs/003-integridad-y-continuidad/spec/overview.md` en 2.2.0 |
| Trazabilidad de requisitos, criterios y tareas (lectura) | Cada FR, NFR y AC tiene tarea. Sin referencias a identificadores inexistentes |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `spec.md:55` (FR-001), `spec.md:89` (AC-001); `plan.md:41` (Diseño 1) | SPEC-022-FR-001 | Los enlaces relativos se reescriben a `blob/vX.Y.Z/RUTA`, pero las secciones retroactivas 2.1.0 y 2.2.0 enlazan a `spec/overview.md` de SPEC-001, SPEC-002 y SPEC-003, que SPEC-011 añadió después. En los commits propuestos (`6041679`, `b15dae7`) esos archivos no existen: las releases publicadas de esas dos versiones tendrían tres enlaces que dan 404, y AC-001 y AC-005 no lo detectan | Fijar el comportamiento: enlazar a la etiqueta solo si el destino existe en el commit de la versión y, si no, a `main`. O comprobar en T001 y `notas` que cada enlace resuelve y registrar la excepción en las aclaraciones. Añadirlo a AC-001 con un caso sintético y a AC-005 |
| R2-02 | LOW | `spec.md:56` (FR-002), casos límite | SPEC-022-FR-002 | Una especificación reabierta y verificada de nuevo mientras `VERSION` sigue siendo la de su sección (la asignación se reutiliza) obtiene un commit `verificada` posterior. Si su etiqueta ya estaba publicada, `comprobar` fallaría después en cada ejecución. El caso límite solo cubre la reapertura tras una versión posterior | Decidir y escribir qué ocurre: la etiqueta publicada es inmutable y `comprobar` acepta cualquier commit anterior verificado, o se exige borrar y recrear la etiqueta con autorización. Añadir una prueba sintética |
| R2-03 | LOW | `tasks.md:55` (T004), `tasks.md:27` (T002); `spec.md:91` (AC-003) | SPEC-022-FR-003 | T004 sigue citando AC-003 entre sus criterios, aunque su aceptación ya no lo verifica. T002 valida con «análisis del YAML» y «ejecución local de los pasos», pero la biblioteca estándar no analiza YAML y T002 no lista ningún archivo de pruebas: la evidencia sería puntual y no repetible | Dejar AC-003 solo en T002 (o repartir sus cláusulas). Precisar cómo se analiza el YAML y dónde vive la prueba (por ejemplo una prueba en `tests/` que lea `release.yml` y ejecute sus órdenes con `gh` simulado), y añadirla a los archivos de T002 |

### Limitaciones

No se ejecutó el flujo ni `gh`: SPEC-022 no tiene código, etiquetas ni releases. Las órdenes de `gh` se evalúan por la investigación del artefacto, sin contrastar contra Internet. No bloquea la valoración. No hay hallazgos HIGH ni CRITICAL: R2-01 es un defecto de contenido de las releases retroactivas que se corrige en la especificación antes de implementar.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-21

- Especificación: SPEC-022
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `checklists/requirements.md`), ronda 3
- Fecha: 2026-12-21
- Revisor: Claude Code, agente revisor de QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/022-releases-github/` completa y el diff del commit 957dae23c375
- Commit revisado: 957dae23c375

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 a R1-05 | Corregido | Confirmados en la ronda 2 y sin cambios en esta |
| R2-01 | Corregido | FR-001, AC-001 y Diseño 1 fijan el enlace a la etiqueta si la ruta existe en el commit propuesto y a `main` si no. Queda un resto menor en R3-01 |
| R2-02 | Corregido | FR-002, AC-002 y Diseño 2 y 3: la etiqueta publicada es inmutable, `versiones` la señala con código 1 y la edición de una release existente no comprueba el commit |
| R2-03 | Corregido | La publicación pasa a la orden `publicar`; T002 lista `tests/test_release_workflow.py`, AC-003 queda solo en T002 y la validación es `./custodia test` |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 957dae23c375 y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK. No se ejecutó la suite completa: el alcance es documental y la ronda 2 la dio en verde |
| Diff del commit 957dae2 sobre los artefactos | Plan, spec, tareas y análisis coherentes entre sí: cuatro órdenes, T002 con sus tres archivos, AC-003 solo en T002 |
| Búsqueda de referencias obsoletas (`tres órdenes`, `comprobar` en el flujo) | Sin restos: el flujo usa `publicar` y `comprobar` queda como orden de procedimiento |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `plan.md` Estrategia de pruebas; `tasks.md` T001 (Aceptación) | SPEC-022-FR-001, SPEC-022-FR-002 | Los dos comportamientos añadidos en la ronda 2 no figuran en la lista de casos de prueba de la herramienta: el enlace a `main` cuando la ruta no existe en el commit (solo está en AC-001) y el aviso `etiqueta en otro commit` con código 1 de `versiones` (solo en AC-002). T001 solo exige cubrir «los casos de la estrategia» | Añadir ambos casos a la estrategia de pruebas del plan, con la ruta ausente en 2.1.0 y 2.2.0 como caso real, para que T001 los exija |

### Limitaciones

No se ejecutó el flujo ni `gh`: SPEC-022 no tiene código, etiquetas ni releases. Las órdenes de `gh` se evalúan por la investigación del artefacto. No bloquea la valoración. R3-01 es una precisión de la estrategia de pruebas, no un defecto de diseño: no hay hallazgos CRITICAL, HIGH ni MEDIUM.

- Veredicto: APPROVED

## Ronda 4 · 2026-12-21

- Especificación: SPEC-022
- Alcance: cambio del commit 437170f2e52f sobre T004 y su reflejo en `spec.md` (aclaraciones), `plan.md`, `tasks.md` y `specs/index.md`
- Fecha: 2026-12-21
- Revisor: Claude Code, agente revisor de QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/022-releases-github/` y el diff del commit 437170f2e52f
- Commit revisado: 437170f2e52f

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 a R2-03 | Corregido | Sin cambios desde la ronda 3 |
| R3-01 | Corregido o no afectado | Esta ronda no lo reabre: la estrategia de pruebas de T001/T002 no cambia en el commit |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 437170f2e52f y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK |
| Diff del commit sobre plan, spec, tasks e índice | Cambio coherente: estado `IN_SPEC_REVIEW` en `spec.md` y en el índice, aclaración fechada en `spec.md`, T004 y Procedimiento 6 con la misma orden, T001 a T003 sin cambios de requisito. Ningún FR ni AC se modifica |
| Sintaxis de la orden de T004 contra `tests/release_notes.py` | `--ref` es una opción global anterior al subcomando: `--ref origin/main publicar vX.Y.Z` es válida, igual que en `release.yml` |
| Razonamiento del cambio | Correcto: el flujo no está en `main` hasta integrar, y `publicar` aplica las mismas comprobaciones (etiqueta en el commit propuesto, edición idempotente, marca de la mayor). AC-005 se sigue cumpliendo con esta vía. La primera ejecución real del flujo queda registrada para la etiqueta de SPEC-022 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R4-01 | LOW | `plan.md:44-45` (Diseño 3 y 4) | SPEC-022-FR-003 | La sintaxis documentada, `publicar TAG --ref REF`, no es ejecutable: `--ref` solo se admite antes del subcomando. T004 y `release.yml` ya usan la forma correcta, de modo que el plan queda inconsistente con ambos | Escribir `python3 tests/release_notes.py --ref REF publicar TAG` en el plan |
| R4-02 | LOW | `spec.md:59` (FR-005), `spec.md:80` y `spec.md:103`; `docs/development/release-process.md:60,63` | SPEC-022-FR-003, SPEC-022-FR-005 | El texto normativo sigue describiendo la autorización y las etiquetas antiguas como «ejecuciones manuales del flujo». Con el cambio, las versiones existentes se publican con la orden local, no con el flujo. La aclaración fechada lo precisa, pero los requisitos y el caso límite no lo reflejan. No bloquea: la guía sigue siendo válida para etiquetas futuras y el flujo manual existe | Añadir en la autorización de T004 las publicaciones con `publicar`, y matizar el caso límite de `spec.md:80` |

### Limitaciones

No se ejecutó la suite completa: el alcance es documental y no cambia código. No se ejecutó `gh` ni el flujo. No hay hallazgos CRITICAL, HIGH ni MEDIUM.

- Veredicto: APPROVED

## Ronda 5 · 2026-12-21

- Especificación: SPEC-022
- Alcance: cambio del commit a6fbe3056047 en `spec.md` (FR-002 y aclaraciones), `plan.md`, `tasks.md` (nueva T005) y `specs/index.md`, tras la auditoría final ronda 1
- Fecha: 2026-12-21
- Revisor: Claude Code, agente revisor de QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/022-releases-github/`, `specs/022-releases-github/reviews/final-review.md`, `tests/release_notes.py` y el diff del commit a6fbe3056047
- Commit revisado: a6fbe3056047

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 a R4-02 | Sin cambios | Esta ronda no los reabre; R4-01 ya estaba corregido y el cambio no toca esas líneas |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es a6fbe3056047 y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK |
| FR-002 y Diseño 2 frente a `propose` en `tests/release_notes.py` | Coinciden: `citada` solo si alguna especificación no tiene `spec.md` en `REF`; si todas lo tienen y alguna no tiene commit de verificación con VERSION no mayor, error. Resuelve R1-01 de la auditoría sin cambiar el código |
| Coherencia con `research.md`, AC-002 y T001 | `research.md:20` coincide; AC-002 y T001 (`citada` solo en 2.0.0, 2.1.0 y 2.2.0) siguen siendo válidos |
| Diseño 4 y 3 del plan | `--ref origin/main publicar "$TAG"` ya es ejecutable (R1-02 de la auditoría); regla de dígitos ASCII y texto íntegro añadidas a los Diseños 1 y 3 |
| T005 | Requisitos, criterios, dependencias y archivos coherentes; alcance acotado a R1-03 y R1-04; validación y aceptación comprobables. Estado PENDING con casilla vacía, correcto |
| Estados | `spec.md` e índice en `IN_SPEC_REVIEW`; el índice enlaza la revisión final. Aclaración fechada con la decisión y su justificación, conforme a la gestión de cambios |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R5-01 | LOW | `spec.md:56` (FR-002); `tests/release_notes.py:~113` | SPEC-022-FR-002 | La herramienta aplica también `citada` cuando la sección no tiene línea `- Especificaciones:` (`specs` vacío). La nueva redacción solo la prevé si «alguna especificación de la sección no tiene `spec.md`», y no cubre ese caso | Añadir «o la sección no cita especificaciones» a FR-002 y al Diseño 2; no bloquea |
| R5-02 | LOW | `analysis.md:31` (AN-02) | SPEC-022-FR-002 | Describe la regla antigua («sin él, el commit citado»), ya reformulada | Ajustar la frase o anotar que la aclaración de 2026-12-21 la precisa; no bloquea |

### Limitaciones

No se ejecutó la suite completa: el alcance es documental. No se ejecutó `gh` ni el flujo. No hay hallazgos CRITICAL, HIGH ni MEDIUM.

- Veredicto: APPROVED
