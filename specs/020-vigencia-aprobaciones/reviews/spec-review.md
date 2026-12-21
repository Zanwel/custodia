# Revisión · SPEC-020

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: spec.md, plan.md, tasks.md, analysis.md y checklists/requirements.md (fases 1 a 6)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: specs/020-vigencia-aprobaciones/spec.md, plan.md, tasks.md, analysis.md, checklists/requirements.md; contraste con specs/qa-policy.md, specs/workflow.md, specs/roadmap.md y tests/test_docs.py
- Commit revisado: e2208bc9f176

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es e2208bc9f176 y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida) |
| Lectura de `tests/test_docs.py` | `parse_tasks`, `review_rounds`, `reviewed_commit`, `field` y `ROW` existen, como indica el plan |
| Contraste del plan con la política de QA (Invalidación) | La lista de cambios no invalidantes se amplía en dos puntos (R1-01) |
| Contraste del campo `Archivos` con las tareas existentes | Hay entradas de directorio (`borradores/`) y «ambos README» sin comillas; no hay comodines |
| `git log --merges` | Sin commits de fusión en la historia |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `spec.md:57`, `plan.md:48-52`, `analysis.md:17` | SPEC-020-FR-003 | FR-003 y el plan descartan las líneas `- Bloqueo:` de `tasks.md` y las líneas `Estado`, `Versión` y `Bloqueo` de `spec.md`. La política de QA solo enumera estado, casilla, `Commit`, `QA`, fila del índice, versionado, editoriales e informe. El análisis afirma que el plan aplica la política «sin ampliarla». FR-003 no menciona `spec.md`, pero el plan sí. | Justificar en las aclaraciones de `spec.md` la ampliación respecto a la política (un bloqueo es administrativo) o ajustarla. Alinear FR-003, el plan y el análisis sobre las mismas líneas descartadas. |
| R1-02 | MEDIUM | `plan.md:44-52` | SPEC-020-FR-001, SPEC-020-FR-002 | El alcance de una revisión de especificación son todos los artefactos, incluido `tasks.md`, pero el filtro administrativo se define solo para «la sección de la tarea». No se indica cómo se aplica al archivo completo. Si se compara entero, cada transición de tarea (estado, casilla, `Commit`, `QA`) marcará como candidata la aprobación de la especificación. Además, el plan añade el alcance de auditoría final («cualquier archivo»), que FR-001 no recoge. Con ese alcance, cualquier commit posterior a una auditoría final de una especificación aún activa, aunque sea ajeno, sería candidato, lo que contradice la regla de la política sobre archivos ajenos. | Definir el filtro por sección para todas las del archivo de tareas y reflejarlo en FR-001 o FR-003. Acotar el alcance de la auditoría final a la carpeta de la especificación y a los archivos de sus tareas, o justificar su tratamiento y añadirlo a FR-001 y a un criterio. |
| R1-03 | MEDIUM | `spec.md:73-82`, `plan.md:62`, `tasks.md:17-20` | SPEC-020-FR-004 | El código 2 (errores), el informe de un commit no antecesor de `HEAD` y el informe mal formado figuran en casos límite y escenarios de error. Ningún FR los exige ni ningún AC los verifica: FR-004 solo habla de «código distinto cuando haya [candidatos]». La aceptación de T001 no cubre errores. El código 2 solo existe en el plan. Los casos límite son comportamiento, no solo narrativa. | Añadir un requisito MUST sobre la distinción entre candidatos y errores (códigos 1 y 2) y criterios para commit ajeno a la historia, informe sin commit revisado y cambio mixto en `tasks.md`. Reflejarlos en la aceptación de T001. |
| R1-04 | LOW | `spec.md:94` | SPEC-020-FR-003 | La suposición «se confirmará en el plan con el historial de SPEC-016 y SPEC-017» sigue abierta: el plan no recoge esa confirmación ni qué prefijos de línea se hallaron. | Registrar en el plan o en las aclaraciones la comprobación hecha sobre el historial, o retirar la suposición. |
| R1-05 | LOW | `spec.md:55`, `plan.md:38` | SPEC-020-FR-001 | FR-001 habla de «la última ronda APPROVED» y el plan de «la última ronda, que cuenta solo si es APPROVED». Son semánticas distintas cuando una ronda posterior es CHANGES_REQUESTED: el plan deja esa revisión sin informar y FR-001 podría tomar una anterior. | Fijar la semántica en FR-001 e indicar si una revisión cuya última ronda no es aprobada se omite o se informa. |
| R1-06 | LOW | `plan.md:44-52` | SPEC-020-FR-002, SPEC-020-FR-003 | El diseño no cubre varios casos: archivos borrados o renombrados (`git show` previo o posterior inexistente), commits de fusión, entradas de directorio en `Archivos` (como `borradores/`) y un `Archivos` sin comillas que resulte en alcance vacío y devuelva `vigente` en falso. El descarte de versionado tampoco distingue la primera asignación, que forma parte de la auditoría final, de un recálculo. | Indicar que un archivo ausente antes o después se informa como candidato, que un alcance vacío es un error y cómo se expanden los directorios. Documentar el límite de versionado en la guía. |
| R1-07 | LOW | `plan.md:100`, `tasks.md:17-19` | SPEC-020-AC-004, SPEC-020-NFR-001 | La prueba de duración sobre el repositorio real forma parte de `./custodia test` y puede ser inestable en máquinas lentas, pues la suite dura unos 95 s. Además, una prueba sobre el repositorio vivo depende de su estado. | Afirmar en esa prueba solo la duración con margen y la inmutabilidad del árbol y el índice, sin depender del código de salida. |

### Limitaciones

Es una revisión de especificación: no existe implementación que ejecutar. El NFR de cinco segundos no se pudo medir y solo se evaluó su viabilidad por el diseño (una llamada a `rev-list` por revisión y dos `git show` por archivo afectado). No hay hallazgos CRITICAL ni HIGH. Los MEDIUM exigen corrección antes de aprobar porque dejan ambigua la clasificación y los errores.

- Veredicto: CHANGES_REQUESTED
