# Revisión · SPEC-025-T005

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: tarea T005, commit 09f265f
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `core/office.py`, `core/sandbox.py`, `tests/test_long_checks.py`, `docs/architecture/orchestration.md`
- Commit revisado: 2b27423440f0

### Comprobaciones ejecutadas

Las sondas y las mutaciones se ejecutaron en un clon temporal del commit revisado. No forman parte del repositorio.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `2b27423440f0…`, árbol limpio |
| `./custodia test` | 625 pruebas, OK |
| `PYTHONPATH=tests python3 -m unittest test_long_checks`, en el clon | 27 pruebas, OK |
| Lectura del diff frente al apartado 5 del plan | `reuse_order` tiene el texto aprobado y usa `reusable_check`, la misma función que decide la reutilización. `brief` y `nudge` lo incluyen |
| Sonda: encargo en los modos `plan` y `spec`, y continuación con cada motivo de `NUDGE` y con uno desconocido | El aviso aparece una vez en todos. AC-012 |
| Sonda: evidencia ausente, mal formada o con otro commit, comando, pantalla o versión, corta, caducada o futura | Ni el encargo ni la continuación la mencionan. AC-012 |
| Sonda: modo vigilancia, desarrollo y corrección, con la evidencia presente. La auditoría la cubre la prueba de la tarea | Sin aviso |
| Lectura de la continuación `QA_LIMIT` y `SILENT`, que piden ejecutar la comprobación | El aviso va después y sustituye esa petición por pruebas focalizadas. No quedan órdenes contradictorias |
| `core/sandbox.py`: recibo `OK` sin comandos | Se sigue rechazando, como afirma la documentación |
| 4 mutaciones: retirar el aviso de `brief`, retirarlo de `nudge`, mostrarlo con cualquier evidencia y cambiar la unidad de la duración | Las pruebas detectan las cuatro |
| Seguridad y alcance | El aviso solo interpola un entero validado. El commit no toca permisos ni otros encargos |

### Hallazgos

Sin hallazgos.

### Limitaciones

- Sin inferencia real no se puede medir si el revisor deja de repetir el comando completo. No bloquea: FR-010 pide el aviso, no su efecto.
- No se usó inferencia real ni cuota externa. El agente de las pruebas es simulado.

- Veredicto: APPROVED
