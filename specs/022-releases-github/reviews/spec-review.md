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
