# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: T001 — Precisar el encargo de QA
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto al implementador
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md` y, bajo `specs/008-revision-eficiente/`, `spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md` y `checklists/riesgos.md`. Contraste con `docs/architecture/orchestration.md` y `docs/architecture/recovery.md`.
- Commit revisado: 59141cff312c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -16 --oneline` y `git diff --check 891aba1..HEAD` | Árbol limpio al inicio, commit solicitado y diff sin errores de formato. SPEC-007 figura verificada. |
| `./custodia test` con raíz y datos temporales | 281 pruebas superadas. Se comprobaron los textos de encargo y continuación, la preferencia estética aislada, el defecto del criterio aislado y el caso mixto con ese defecto. |
| Comparación independiente de `brief`, `nudge` y `receipt_prompt` con el código de `891aba1` | 18 encargos ordinarios de plan manual y SDD incluyen la pauta con el recibo previo íntegro. Coinciden con el estado anterior los otros 144 encargos y continuaciones y las 54 variantes probadas de reparación. En el encargo ordinario se conservan el criterio, el comando, el HEAD y las indicaciones visuales. |
| Ensayo independiente de `Office.execute` y `Office.finish` sobre repositorios sintéticos | La pauta aparece en una QA nueva, en la continuación tras un recibo ausente y en otra QA tras FIX. Un FAIL con una sugerencia pasó a FIX. Una modificación de producto en la copia descartó el dictamen sin ejecutar la comprobación. La pausa previa al cierre conservó la interrupción. Un HEAD externo posterior a la comprobación bloqueó la tarea. Los cuatro casos terminaron sin aprobar peso. |
| Lectura del encargo ordinario ante un defecto preexistente y una preferencia estética | La primera frase restringe los motivos de FAIL a tres categorías. La última ordena un rechazo si también aparece un defecto reproducible, sin vincularlo con las categorías anteriores. La discrepancia aparece tanto en `brief` como en `nudge`. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:722`, `core/office.py:727` | SPEC-008-FR-001, SPEC-008-FR-002, SPEC-008-AC-001, SPEC-008-AC-002 | La pauta limita FAIL a un criterio incumplido, una regresión demostrada o un defecto de seguridad verificable. En el caso mixto también ordena FAIL por cualquier defecto reproducible. Una revisión de exportación que satisface su criterio puede encontrar a la vez una preferencia de color y un fallo preexistente de otra función, ajeno a la entrega y sin efecto de seguridad. Ese escenario activa la segunda orden aunque no cumpla los motivos de la primera. El defecto reproducible del caso mixto probado en la suite sí incumple el criterio, de modo que la contradicción queda sin cubrir. | Vincular la orden de FAIL del caso mixto con los tres motivos admitidos en la pauta común. Comprobar que la distinción se conserva en el encargo inicial y en la continuación. |

### Limitaciones

Se usaron proyectos y respuestas sintéticos. Se verificaron el texto entregado y las transiciones del supervisor. El ensayo con inferencia real corresponde a la evaluación opcional de T004.

- Veredicto: CHANGES_REQUESTED
