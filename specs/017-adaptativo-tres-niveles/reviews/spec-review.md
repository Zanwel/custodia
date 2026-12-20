# Revisión · SPEC-017

## Ronda 1 · 2026-12-21

- Especificación: SPEC-017
- Alcance: fases 1 a 6
- Fecha: 2026-12-21
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/definition-of-ready.md`, `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `data-model.md` y `quickstart.md` de SPEC-017, `docs/architecture/reasoning.md`, `docs/architecture/telemetry.md` y `docs/reference/api.md`
- Commit revisado: 9ecb0a7d8a2f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, `git diff --stat HEAD~2 HEAD` | Commit correcto, árbol limpio al comenzar y cambios limitados a la especificación y el índice. |
| Criterios de preparación y trazabilidad | Las dependencias están verificadas. AC-001, AC-002, AC-003 y AC-005 llevan a T001. AC-004 lleva a T002. Los ocho requisitos tienen cobertura. Incremento MINOR compatible con la ampliación prevista. |
| Lectura de `core/reasoning.py`, `core/office.py`, transporte, panel y pruebas del ensayo | La reserva y el cierre permiten aplicar los umbrales y atribuir el coste. El relevo actual reemplaza el estado de la tarea, por lo que T001 debe conservar los contadores pendientes al intervenir según el plan. El banco sustituye la decisión temporalmente y permite aislar la referencia histórica. |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 21 pruebas correctas. |
| `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` | Sintaxis correcta y recorrido correcto en español e inglés a 320, 360, 390 y 1280 píxeles. |
| `./custodia test` con raíz y datos temporales | 486 pruebas correctas. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `plan.md:45`, `data-model.md:7` | SPEC-017-FR-005, SPEC-017-FR-006 | La API de lectura cambia y falta el artefacto de interfaz exigido en `specs/workflow.md:86`. El modelo describe los contadores, pero solo enumera en prosa los motivos nuevos, sin identificar los valores públicos de `reason` ni sus ubicaciones en estado, eventos y sesión. La fase 3 queda incompleta. | Añadir en `contracts/` el contrato de lectura, enlazar el modelo para los agregados y precisar los valores y ubicaciones de las decisiones que consumirá el panel. Enlazarlo desde el plan y repetir el análisis. |

### Limitaciones

Las pruebas acreditan el comportamiento de partida. La política y las mediciones nuevas se verificarán en T001 y T002. No se usó inferencia real. Ninguna de estas limitaciones bloquea la revisión de diseño.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-017
- Alcance: fases 1 a 6
- Fecha: 2026-12-21
- Revisor: subagente de Codex con contexto nuevo respecto al autor
- Modelo: GPT-6
- Documentos evaluados: los de la ronda 1 en el nuevo commit, más `specs/017-adaptativo-tres-niveles/contracts/lectura.md` y la ronda anterior de `reviews/spec-review.md`
- Commit revisado: d992d53479a3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, diferencias desde `9ecb0a7` | SHA correcto y árbol limpio antes de redactar. Los cambios se limitan al contrato, el plan, T001, el análisis y la revisión previa. |
| Contrato frente a `core/httpd.py`, `core/office.py`, `core/reasoning.py` y el panel | Las rutas y ubicaciones coinciden con la reserva y las lecturas. El contrato identifica los motivos añadidos y enlaza el modelo opcional. La documentación local conserva el ajuste convencional según FR-004. |
| Preparación y trazabilidad | El plan enlaza el contrato. T001 contempla la referencia de la API. Se mantienen los ocho requisitos y sus cinco criterios, la secuencia de tareas, las autorizaciones y los riesgos evaluados. |
| `python3 -m unittest discover -s tests -p test_reasoning.py` | 21 pruebas correctas. |
| `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` | Sintaxis y recorrido correctos en ambos idiomas a 320, 360, 390 y 1280 píxeles. |
| `./custodia test` con datos y raíz temporales | 486 pruebas correctas. |

### Hallazgos

R1-01 corregido. Sin hallazgos nuevos.

### Limitaciones

La validación acredita el estado previo a T001 y T002. La implementación tendrá sus propias revisiones. No se usó inferencia real. Estas limitaciones no bloquean la aprobación de las fases 1 a 6.

- Veredicto: APPROVED
