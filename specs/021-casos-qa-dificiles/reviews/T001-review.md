# Revisión · SPEC-021

## Ronda 1 · 2026-12-21

- Especificación: SPEC-021
- Alcance: T001
- Fecha: 2026-12-21
- Revisor: agente de revisión independiente de Claude Code
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/spec.md`, `plan.md`, `tasks.md`, `tests/review_hard_cases.py`, `tests/test_review_hard_cases.py`
- Commit revisado: d8622d487333

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en d8622d487333, árbol limpio |
| `python3 -m unittest discover -s tests -p test_review_hard_cases.py` | 8 pruebas, OK |
| `./custodia test` | 499 pruebas, OK (1 omitida) |
| Lectura de las diez instancias | Cada defecto es único y coincide con el plan. El oráculo es un solo guion y se ejecuta sobre una copia en Bubblewrap |
| Atributos | `ATTRIBUTES` fija peso, `visual`, `qa`, `audit` y `mode` por familia, comunes a las dos entregas, con las claves de `project_data` de A a F |
| Invariante del oráculo | `build` no escribe el oráculo, y la prueba comprueba ausencia del archivo, del texto y de sus aserciones en las 20 copias |
| Saneado | La prueba pasa títulos, criterios, nombres y código por `LEAK`, `LEAKS` y `HINTS`, y un recibo sintético por `sanitize` |
| Cambios en el producto | El diff solo toca `tests/` y artefactos de SPEC-021 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_review_hard_cases.py` (`test_reviewer_copy_never_holds_the_oracle`) | SPEC-021-AC-005 | La comprobación de aserciones usa solo las líneas que empiezan por `assert`. Los oráculos de I tienen aserciones con sangría dentro de `with` y se cubren, pero una línea de oráculo sin `assert` no se vigilaría. El texto completo del oráculo sí se comprueba, por lo que no es un defecto actual | Opcional: comparar también cada línea no trivial del oráculo |

### Limitaciones

No se ejecutó ningún motor real, que queda fuera del alcance. No se midió si los defectos engañan a un revisor real: es el cometido del piloto de T002. No bloquea la aceptación.

- Veredicto: APPROVED
