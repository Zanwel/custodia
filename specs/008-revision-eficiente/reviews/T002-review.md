# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: T002 — Reducir duplicados de contexto
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo respecto al implementador
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md` y, bajo `specs/008-revision-eficiente/`, `spec.md`, `plan.md`, `tasks.md` y `reviews/T001-review.md`. Contraste con `docs/architecture/orchestration.md`.
- Commit revisado: 758fa5b45b1c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 758fa5b45b1c y el árbol de trabajo está limpio. |
| `git diff --check 00909fb..758fa5b45b1c` y revisión de `git diff e9d5d4d..b36fa34` | Sin errores de formato. El cambio de producción se limita a `core/office.py` (constante `QA_METHOD`, nota de continuidad de `brief`, `nudge` y llamada a `spec.context`), `core/spec.py` (parámetro `dedupe`), la prueba nueva y un párrafo de `docs/architecture/orchestration.md`. No hay cambios fuera del alcance. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 287 pruebas superadas, incluidas `tests/test_docs.py` y las 6 nuevas de `ReviewContext`. |
| Lectura de `spec.context` y `sections` | `dedupe=True` aplica `dict.fromkeys` sobre los bloques antes del recorte a 9000 caracteres. Conserva la primera aparición y su orden y mantiene el aviso de recorte. Solo `Office.execute` lo activa, y únicamente con `ordinary_review` (QA de plan o SDD no auditoría) y sin sesión previa. DEV, FIX y auditoría llaman sin `dedupe`. Como el bloque incluye su encabezado, solo es idéntico el repetido por la misma referencia (o la propia tarea citada en sus referencias). Es la lectura coherente con el plan, que exige conservar el encabezado. |
| Sonda de `brief` con el código del commit (planes manual, SDD, auditoría y vigilancia) | La QA ordinaria con `reason` distinto de `QA_DIRTY` muestra «Revisión de la entrega actual» o «Nueva revisión tras N vuelta(s) a corrección en esta ronda» y no contiene la nota de desarrollo. Con `QA_DIRTY` conserva la indicación del supervisor. La auditoría y el modo vigilancia conservan la nota previa. El criterio de 9500 caracteres, el comando, el HEAD, las reglas visuales y el recibo permanecen íntegros. |
| Lectura de `nudge`, `Office.execute` y `Office.finish` | Las continuaciones SILENT y QA_LIMIT de la QA ordinaria añaden `QA_METHOD` sin perder `QA_LIMIT_GUIDANCE` ni la orden de ejecutar la comprobación antes de OK. Una sesión nueva tras límite usa `note=""` y añade la evidencia acotada y la guía. La comprobación independiente (`check_delivery`, `verify_qa_base`), las transiciones FAIL a FIX, QA_DIRTY, STOP y HALT no se han tocado. |
| Cobertura de AC-008 con el código nuevo | Las pruebas de `tests/test_qa_recovery.py` ejercitan la ruta de `brief` modificada y pasan: FAIL con sugerencia a FIX, descarte por modificación de producto, pausa previa al cierre y HEAD externo que bloquea. La prueba nueva `test_execute_dedupes_only_ordinary_reviews_and_hides_development_notes` ejecuta además el ciclo DEV a QA aprobado. |
| AC-003 | `test_dedupe_keeps_the_first_identical_block_and_lets_the_distinct_one_in` demuestra que sin `dedupe` el segundo bloque oculta el distinto (aviso de recorte) y con `dedupe` hay una sola copia, entra el distinto y no hay recorte. `test_new_review_after_fix_requires_current_evidence_without_development_notes` comprueba el criterio de 9500 caracteres, el comando, el HEAD, Playwright y el recibo. |
| AC-004 | Las pruebas de nueva sesión y de continuación verifican la ausencia de la nota de desarrollo, la exigencia de evidencia actual, la guía de QA_LIMIT y la orden de ejecutar la comprobación. La auditoría conserva su texto. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:821` | SPEC-008-FR-004 | Cuando se conserva la indicación del supervisor tras QA_DIRTY, la nota acaba en «No los modifiques..» porque `dirty_hint` ya termina en punto y la plantilla añade otro. Solo afecta a la redacción. | Retirar el punto final de la nota antes de componer la línea o evitar duplicarlo. Opcional. |
| R1-02 | LOW | `tests/test_session_integrity.py:519`, `tests/test_session_integrity.py:529` | SPEC-008-AC-003 | El caso «casi iguales» usa cuerpos iguales con encabezados distintos, que nunca son idénticos por construcción. La última aserción compara dos llamadas idénticas y no aporta información. La cobertura real sigue siendo suficiente, pero esa aserción es vacía. | Sustituir la aserción vacía por una que compruebe el contenido o el orden del resultado, o eliminarla. Opcional. |

### Limitaciones

Se usaron proyectos, repositorios y respuestas sintéticos. No se ejecutó inferencia real, de modo que la reducción de tiempo o de rechazos con un modelo real queda para el ensayo de T004. El cierre de AC-008 depende de las pruebas previas de recuperación, que ejercitan la ruta modificada, y de la lectura del código: T002 no cambia esas transiciones. No se ejecutó la validación manual de tareas ni se leyeron archivos ignorados por Git. Ninguna limitación bloquea la aceptación.

- Veredicto: APPROVED
