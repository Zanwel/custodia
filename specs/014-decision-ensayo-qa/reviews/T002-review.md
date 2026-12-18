# Revisión · SPEC-014

## Ronda 1 · 2026-12-18

- Especificación: SPEC-014
- Alcance: T002 (decidir entre alternativas elegibles con una regla reproducible): SPEC-014-FR-002 a FR-005, SPEC-014-NFR-001 y SPEC-014-AC-002 a AC-006
- Fecha: 2026-12-18
- Revisor: Claude Code, agente revisor con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/014-decision-ensayo-qa/spec.md`, `plan.md`, `tasks.md`, `reviews/T001-review.md`, diff del commit de la tarea (`tests/live_review.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `docs/development/validation.md`, `specs/014-decision-ensayo-qa/spec.md`)
- Commit revisado: 1a3695ae1305

HEAD (2cd98fa3a74c) solo difiere del commit revisado en `tasks.md` (estado y commit de T002); se comprobó con `git diff 1a3695ae1305 HEAD`. El árbol de trabajo estaba limpio.

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `./custodia test` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 394 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_review_cost.py` | 59 pruebas, OK |
| `python3 tests/live_review.py --simulate` (entorno temporal) | Código 0. Recomienda «adoptar candidata», conserva la advertencia de simulación, añade la columna «Tokens de planes», la cobertura de tokens de planes (8/8 por variante) y la línea «decisión: candidata supera a la vigente por tiempo» |
| Problema 1 con `simulated_matrix` y `dataclasses.replace` (repetición cero del caso A defectuoso en OK para vigente y candidata) | Gana uniforme por calidad; la decisión lista, por ronda, un falso OK de candidata frente a cero de uniforme. Estable con 15 permutaciones aleatorias de ejecuciones y planes |
| Problema 2 (planes de 500 s, 5000 tokens, un dato omitido en uniforme o en candidata, también en ronda dos) | Se conserva la vigente en ambos casos, cobertura de planes 7/8 de la afectada y 8/8 de la otra; sin dependencia del orden |
| Problema 3 de empate completo | Se conserva la vigente con el motivo «empate completo»; estable con permutaciones |
| Tokens distintos con los ocho datos; cero frente a 5000; todos cero | Gana el menor por peso (0 es un dato conocido); todos cero es empate completo y conserva la vigente |
| Tokens inválidos en ejecuciones y planes (-1, 1.5, `True`, NaN, inf, `"5"`) | Todos interrumpen con `Interrupted`; ninguno se acepta |
| Tres rondas más confirmación con ventajas cruzadas solo en la ronda de casos nuevos | Conserva la vigente e identifica las dos medidas en conflicto (casos B y C de la ronda 4) |
| Peso cero en todos los planes o en las alternativas | Se conserva la vigente sin excepción |
| Matriz sin ronda nueva (cobertura válida) | Conserva la vigente; el informe declara «límite de la simulación» con `simulated=True` y «el ensayo real exige una ronda nueva completa» con `simulated=False` |
| Mismos tiempos de plan (flotantes dispares) asignados en 200 órdenes distintos a uniforme y candidata | Siempre empate exacto y la vigente se conserva (aritmética con `Fraction`) |
| `git status --short` tras las ejecuciones | Limpio |

Los textos de `docs/development/testing.md` y `validation.md` describen fielmente el comportamiento observado (reglas de calidad, tiempo, tokens, cobertura, línea de decisión y límite de la simulación). El cambio de `spec.md` solo aclara el enunciado de los falsos OK.

### Hallazgos

Sin hallazgos.

### Limitaciones

- La revisión se basa en matrices sintéticas propias; no se ejecutó inferencia ni el ensayo real, fuera de alcance de T002.
- La parte de clasificación ciega (FR-001) se revisó en T001 y no se reevaluó.

- Veredicto: APPROVED
