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

## Ronda 2 · 2026-12-17

- Especificación: SPEC-008
- Alcance: T001 — Precisar el encargo de QA
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto independiente del autor, mismo revisor de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: los de la ronda 1 en la versión del commit revisado y la primera ronda de este informe.
- Commit revisado: babaf3412c58

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check 59141cff312c..HEAD` | Árbol limpio al inicio, commit solicitado y diff sin errores de formato. Los requisitos, plan y normativa conservan las versiones de la ronda anterior. |
| `./custodia test` con raíz y datos temporales | 281 pruebas superadas. Se comprueba la pauta de rechazo en planes manuales y SDD, la conservación de las instrucciones de comprobación, los casos mixtos y los resultados de integridad, interrupción y descarte. |
| `python3 -m unittest discover -s tests -p test_qa_recovery.py -v` | 23 pruebas superadas. Pasan el HEAD externo, la comprobación repetida e interrumpida, el descarte de cambios y la conservación del recibo. |
| Comparación independiente de `brief`, `nudge` y `receipt_prompt` con `891aba1` | Los 18 encargos ordinarios de la muestra vinculan el caso mixto con los tres motivos admitidos, piden evidencia de cumplimiento antes de OK y conservan el recibo. Se preservan íntegramente los 144 textos fuera de alcance y las 54 variantes probadas de reparación. |
| Ensayo independiente de `Office.execute` y `Office.finish` sobre planes manuales y SDD sintéticos | La pauta aparece al iniciar QA, continuar tras un recibo ausente y volver tras FIX. Un incumplimiento del criterio acompañado de una sugerencia pasó a FIX. Una revisión favorable con una preferencia y un fallo preexistente ajeno al criterio pasó la comprobación independiente y se aprobó. |
| Inspección del diff de la corrección | El cambio de producción modifica el texto de la pauta común. La reserva, la fase QA en copia y el cierre por recibo, pausa, cambios de producto o HEAD externo siguen las rutas probadas en la primera ronda. La documentación coincide con la pauta. |

### Hallazgos

- R1-01 corregido. La instrucción del caso mixto exige que el defecto corresponda a uno de los tres motivos de rechazo. La pauta permite dejar los hallazgos ajenos como observaciones opcionales, con evidencia de cumplimiento antes de emitir OK.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos nuevos | — |

### Limitaciones

Se usaron proyectos y respuestas sintéticos. Se verificaron la instrucción y las transiciones del supervisor. El efecto sobre el comportamiento de un modelo real corresponde al ensayo opcional de T004.

- Veredicto: APPROVED
