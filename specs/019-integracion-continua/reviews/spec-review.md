# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: fases 1 a 6 (spec.md, plan.md, tasks.md, research.md, analysis.md, checklists/requirements.md)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/019-integracion-continua/ (spec.md, plan.md, tasks.md, research.md, analysis.md, checklists/requirements.md), en la versión del commit revisado
- Commit revisado: 1e4a5d7da8ab

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 1e4a5d7da8ab y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK, 1 omitida (pantalla virtual), 96 s |
| Lectura de `tests/test_docs.py` (clase `Repository`) | `test_evidence` se omite en clones superficiales; `Repository` depende del índice de Git |
| Lectura de `tests/panel_reasoning.py` y `.cjs` | El recorrido admite anchos 320, 360, 390 y 1280 e idiomas `es` y `en`. No lo descubre `unittest discover`; necesita `node` y Playwright |
| Búsqueda de `.github/` | No existe: el flujo aún no está implementado, como corresponde a esta fase |
| Lectura de `specs/roadmap.md` | La propuesta de integración continua figura en la línea 24, coherente con T003 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `spec.md` AC-001; `tasks.md` T001; `spec.md` Aclaraciones (disparadores) | SPEC-019-AC-001, SPEC-019-FR-001 | AC-001 y T001 se verifican con «un envío a una rama de prueba», pero los disparadores aprobados son `push` a `main`, `pull_request` contra `main` y `workflow_dispatch`, y se excluyen expresamente las ramas de trabajo. Un push a una rama de prueba no ejecuta el flujo. `workflow_dispatch` tampoco sirve para el primer envío, porque el flujo aún no está en la rama por defecto. Solo el plan menciona una propuesta de cambio, y no figura en AC-001 ni en T001. El criterio no se puede verificar tal como está escrito | Reescribir AC-001, T001 y la estrategia de pruebas: Given una propuesta de cambio de la rama de prueba contra `main` (o un envío a `main`). Indicar cómo se obtienen las pruebas negativas de AC-002 con ese mismo disparador |
| R1-02 | MEDIUM | `plan.md` Diseño punto 1; `spec.md` O1 y criterio de éxito | SPEC-019-FR-001 | `concurrency` por rama con cancelación de las ejecuciones anteriores también se aplicaría a `main`. Dos envíos seguidos a `main` cancelarían la ejecución del primero y su commit quedaría sin resultado, contra el objetivo de ver el resultado de cada envío. `custodia update` distribuye lo que haya en `main` | Cancelar solo en `pull_request` (por ejemplo, grupo por referencia y `cancel-in-progress` condicionado al evento) y no cancelar en `main` |
| R1-03 | MEDIUM | `plan.md` Diseño punto 3; `spec.md` Casos límite y FR-006 | SPEC-019-FR-002, SPEC-019-FR-006 | El plan no fija la profundidad del checkout. `actions/checkout` hace un clon superficial por defecto y `tests/test_docs.py::Repository::test_evidence` se omite sin avisar en ese caso. Es una omisión silenciosa de comprobaciones, justo lo que FR-002 y el invariante quieren evitar, y la validación de commits y revisiones de SPEC no se ejecutaría en el ejecutor. Los artefactos no lo reconocen ni lo documentan como límite | Fijar `fetch-depth: 0` en el plan y en T001, y exigir que el registro muestre que `test_evidence` se ejecuta. Si se decide lo contrario, registrarlo como omisión en la documentación de T003 y en las aclaraciones |
| R1-04 | MEDIUM | `spec.md` FR-001; `plan.md` Diseño punto 3; AC-001 | SPEC-019-FR-001 | «Una versión actual» y «la versión estable más reciente» no están definidas. Una versión flotante hace el flujo no reproducible y puede romperlo sin cambios en el repositorio. AC-001 habla de «las dos versiones» sin decir cuáles. Tampoco se fija el lugar donde se declaran, a diferencia de OpenCode | Elegir un valor concreto (por ejemplo, la 3.13 vigente), declararlo junto a la versión mínima en la matriz y decir cómo se actualiza |
| R1-05 | MEDIUM | `plan.md` Diseño punto 1 y Seguridad; `spec.md` FR-004 | SPEC-019-FR-004 | FR-004 exige acciones fijadas por SHA y solo lectura, pero no concreta que el trabajo `browser` instala un paquete de npm y descargas de Chromium sin comprobación de integridad (solo «versión fijada»), ni qué ocurre con `actions/setup-python` y otras acciones de terceros para la matriz. AC-003 solo comprueba SHA de acciones y ausencia de secretos | Indicar el mecanismo de integridad para Playwright (por ejemplo, `package-lock` o suma) o aceptar y registrar la desviación. Añadir a AC-003 la ausencia de `pull_request_target` que ya cita el plan |
| R1-06 | LOW | `spec.md` Suposiciones; `plan.md` Rendimiento | SPEC-019-NFR-002 | Quedan dos suposiciones sin confirmar, el coste de los minutos y el valor de `sysctl`, y no se indica la versión de OpenCode a fijar ni su equivalencia con la usada en local. El plan estima menos de diez minutos por trabajo sin dato de la preparación (instalación de apt, Chromium) | Registrar la versión de OpenCode elegida y la local en la investigación. Pasar la confirmación del coste al cierre de T001 como evidencia explícita |
| R1-07 | LOW | `checklists/requirements.md`; `analysis.md` | SPEC-019-FR-005 | Los artefactos de análisis no recogen los hallazgos anteriores (disparadores, clon superficial, concurrencia) como riesgos. AN-01 y AN-02 no los cubren | Añadir los riesgos tras corregirlos |

### Limitaciones

No se puede ejecutar el flujo en GitHub, porque no existe y un push requiere autorización expresa (regla XI). Las afirmaciones sobre AppArmor y las versiones de OpenCode proceden de fuentes externas citadas en la investigación y no se contrastaron aquí, para no consumir red ni cuotas. No bloquean la aceptación de las correcciones propuestas, aunque quedan para la validación real de T001. La existencia de Node en `ubuntu-24.04` es una suposición del plan que no se pudo comprobar localmente.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-019
- Alcance: fases 1 a 6 (spec.md, plan.md, tasks.md, research.md, analysis.md, checklists/requirements.md) y tratamiento de los hallazgos de la ronda 1
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/019-integracion-continua/ (spec.md, plan.md, tasks.md, research.md, analysis.md, checklists/requirements.md), en la versión del commit revisado
- Commit revisado: 4d6c14b69e7f

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | AC-001, T001 y la estrategia de pruebas usan una propuesta de cambio contra `main`. Los commits negativos de AC-002 se añaden a esa propuesta, que los dispara con `pull_request` |
| R1-02 | Corregido | `concurrency` con `cancel-in-progress` solo para `pull_request`. FR-001 exige que las ejecuciones de `main` no se cancelen |
| R1-03 | Corregido | `fetch-depth: 0` en el plan, FR-001 y AC-001 (sin omitir las pruebas del historial) y T001 (sin omitir `test_evidence`). `test_evidence` se omite solo en clones superficiales (`tests/test_docs.py:1008`) y las comprobaciones de `check_evidence` (existencia y ascendencia respecto de HEAD) son válidas sobre la fusión de una propuesta |
| R1-04 | Corregido | Matriz concreta 3.11 y 3.14, con la regla de actualización en el plan. 3.14 coincide con el Python local usado en la suite |
| R1-05 | Corregido | Playwright con `npm ci` y archivo de bloqueo con integridad. Chromium queda como desviación registrada en el plan, con motivo y consecuencias. AC-003 añade `pull_request_target` y la integridad de OpenCode y Playwright |
| R1-06 | Corregido | Versión de OpenCode fijada en 2.6.3, igual a la local (comprobado con `opencode --version`). Coste confirmado y duración local medida (93 s en esta ronda) |
| R1-07 | Corregido | `analysis.md` recoge las correcciones y los riesgos, y el plan añade las filas de riesgo correspondientes |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 4d6c14b69e7f y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK, 1 omitida (pantalla virtual), 93 s |
| Diff de 1e4a5d7da8ab a HEAD | Solo `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y el informe. Sin cambios de código |
| Consistencia de requisitos, criterios y tareas | 6 FR y 2 NFR, todos con criterio y tarea. 5 AC, todos con tarea. Sin ciclos. Coincide con `analysis.md` |
| Estado en `spec.md` e `specs/index.md` | `IN_SPEC_REVIEW` en ambos |
| Lectura de `tests/panel_reasoning.py` y `.cjs` | El recorrido requiere `playwright` por `require` (resuelto con `NODE_PATH`), Chromium y `PYTHONPATH` para importar `test_core`. Coincide con la orden del plan |
| Comprobación de la constitución en `plan.md` | Los 11 principios tienen fila y el cumplimiento es coherente con el diseño |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `plan.md` Rendimiento y Diseño punto 4; `spec.md` NFR-002 | SPEC-019-NFR-002 | El trabajo `browser` depende de `suite`, así que los tiempos se suman, mientras que el plan estima «menos de diez minutos» por trabajo y NFR-002 exige menos de 15 en total. Con la suite en 93 s la estimación es plausible, pero el plan no declara que la duración total es la suma y se medirá en la primera ejecución | Indicar en el plan que NFR-002 se mide como suma de trabajos, o quitar la dependencia si el tiempo resulta justo |
| R2-02 | LOW | `plan.md` Componentes afectados; `tasks.md` T003 | SPEC-019-FR-006 | T003 modifica `specs/roadmap.md` (retira la propuesta) y esa ruta no figura en la tabla de componentes afectados del plan | Añadir `specs/roadmap.md` a la tabla |
| R2-03 | LOW | `spec.md` FR-001; `docs/development/setup.md:10` | SPEC-019-FR-001 | FR-001 define 3.14 como «la versión estable del entorno de desarrollo», pero `setup.md` solo declara «3.11 o posterior». La fuente del valor es el Python local, que no está documentado | Documentar la versión en T003 o reformular como «la versión estable usada en el desarrollo (3.14 el 2026-12-21)» |

### Limitaciones

No se puede ejecutar el flujo en GitHub: no existe y un push requiere autorización expresa (regla XI). No se contrastaron aquí las afirmaciones externas sobre AppArmor, el nombre del archivo de OpenCode 2.6.3, la presencia de Node en `ubuntu-24.04` ni que Chromium arranque sin el ajuste de `sysctl` en el trabajo `browser`, que el plan aplica solo a `suite`. Todo ello queda como riesgo para la validación real de T001 y T002, con alternativa documentada, y no bloquea la aprobación de la especificación.

- Veredicto: APPROVED
