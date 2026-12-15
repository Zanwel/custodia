# Revisión · SPEC-006 · T003

## Ronda 1 · 2026-12-15

- Especificación: SPEC-006
- Alcance: tarea T003 (commit 8374886cfec3, sus pruebas y los criterios SPEC-006-AC-006 y SPEC-006-AC-007, con SPEC-006-FR-005, SPEC-006-FR-006 y SPEC-006-FR-007). T001 y T002 ya están verificadas y no forman parte del alcance
- Fecha: 2026-12-15
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `core/office.py`, `tests/test_session_integrity.py`, `specs/006-estabilidad-qa/spec.md`, `plan.md` y `tasks.md`, en la versión del commit revisado
- Commit revisado: 1711dc819f2b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 1711dc819f2b y el árbol está limpio: se revisa directamente |
| `git show 8374886cfec3` y `git diff 8374886cfec3 HEAD --stat` | El commit toca `core/office.py` (constante `QA_ORDER` y dos líneas de `brief`), `tests/test_session_integrity.py` y el estado de T003. Después solo cambia `tasks.md` (estado, commit y QA). Sin cambios fuera de alcance |
| `./custodia test` | 222 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_session_integrity.py"` | 26 pruebas, OK |
| Composición real de `brief` con datos sintéticos (QA ordinaria y auditoría final, `core/office.py:374-478`) | El párrafo `QA_ORDER` aparece justo antes de «Respeta las instrucciones locales compatibles», en ambas variantes. Ordena no modificar archivos versionados de la copia, nombra relevos, decisiones, evidencias, informes y notas, atribuye la obligación al desarrollador y a Custodia, declara que «aquí prevalece esta orden» y que los hallazgos van solo en el recibo. Coincide con el texto del plan. `memo` de QA queda vacío y la frase anterior ya no existe en el código ni en `docs/` |
| Fases DEV y FIX | `QA_ORDER` solo se inserta con `phase == "QA"`. La prueba `test_qa_brief_forbids_tracking_edits_before_the_local_instructions` comprueba que DEV y FIX no lo reciben |
| Traslado de rutas (FR-007, AC-006) | `dirty_hint` (`core/office.py:299`) se guarda en `t["note"]` (`:1652`) y llega a «Continuidad o defecto anterior». `test_discard_reports_verdict_total_and_trimmed_paths_but_the_next_brief_omits_the_verdict` ejecuta el ciclo completo con siete rutas: el encargo siguiente contiene las cinco rutas (producto primero, recortadas) y «(y 2 más)», no contiene `a2.md` ni «7 archivos», incluye «No los modifiques» y la línea de continuidad no contiene el dictamen `FAIL`. El evento indica `FAIL`, el total de siete y cabe en 420 caracteres (FR-005, ya verificado en T002) |
| Cobertura de AC-007 | La prueba recorre `audit=False` y `audit=True` y comprueba la orden, los cinco sustantivos, el orden respecto de «Respeta las instrucciones locales», la ausencia de la frase antigua y su ausencia en DEV y FIX |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:300`, `specs/006-estabilidad-qa/plan.md:75` | SPEC-006-FR-007 | El plan cita la frase «No las modifiques» y el código emite «No los modifiques» (concuerda con «archivos»). El requisito solo exige la orden de no modificarlas, así que se cumple. Inconsistencia textual sin efecto en la aceptación | Opcional: alinear la cita del plan con el texto real al cerrar la documentación (T007) |

### Limitaciones

- La cuenta de descartes consecutivos (T004), el resto de la documentación (T007) y la nota de seguimiento sin dictamen (T002) quedan fuera del alcance.
- No se ejecutó inferencia real: no es necesaria. No se comprobó que un modelo concreto obedezca la orden, solo que el encargo la contiene y prevalece en su redacción.
- No se mutó el código para confirmar que las pruebas fallan sin el párrafo, pues el revisor no puede modificar archivos. Se verificó por lectura que las aserciones dependen de la frase clave y del orden.
- R1-01 no bloquea la aceptación.

- Veredicto: APPROVED
