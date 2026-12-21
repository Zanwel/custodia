# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: T004, hacer portable la prueba de estructuras inesperadas (SPEC-019-FR-007, NFR-001, AC-006)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/test_review_cost.py`, `tests/live_review.py`, `specs/019-integracion-continua/spec.md` y `tasks.md`
- Commit revisado: 0b74377b830c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | 0b74377b830c; solo informes de otros revisores sin seguimiento |
| Diff de 4a1c48c | Solo `tests/test_review_cost.py` (+14) y artefactos SDD; el producto no cambia |
| `./custodia test` (Python 3.14.4) | 527 pruebas OK, 1 omitida |
| `test_review_cost` con Python 3.11.17 | 62 pruebas OK |
| Prueba con `ulimit -s unlimited` (3.14.4 y 3.11.17) | OK: cubre el cierre «no es un objeto» |
| Mutación: quitar `RecursionError` de la captura de `tests/live_review.py:757` | La prueba falla (error); revertido |
| `git diff 4a1c48c 7cb3342` fuera de `specs/` | Vacío: el árbol ejecutado en GitHub coincide con el revisado |
| `gh run view` de la ejecución 50802079158 (solo lectura) | Éxito en Suite 3.14, Suite 3.11 y navegador, sobre 7cb3342 |
| Lectura del doble de `json.loads` | Solo actúa con el texto marcado exacto; el resto de lecturas delega en el original |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_review_cost.py:809` | SPEC-019-AC-006 | La aserción del anidamiento real acepta ambos mensajes con una alternativa, de modo que la prueba no distingue cuál se produjo. Es lo que pide AC-006 y no afecta a la aceptación. | Ninguna obligatoria. |

### Limitaciones

La ejecución en el ejecutor de GitHub se comprobó por consulta de solo lectura de la ejecución registrada y la identidad del árbol, no repitiéndola. No bloquea la aceptación.

- Veredicto: APPROVED
