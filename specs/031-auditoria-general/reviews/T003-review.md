# Revisión · SPEC-031-T003

## Ronda 1 · 2026-12-22

- Especificación: SPEC-031
- Alcance: T003 (validaciones), commit 8a7701f
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md` y `tasks.md` de `specs/031-auditoria-general/`, `core/spec.py`, `core/common.py`, `tests/test_general_audit.py`, `docs/reference/api.md`, `docs/reference/configuration.md` y `docs/reference/managed-sdd-contract.md`
- Commit revisado: 839f60b9ebd7

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 733 pruebas, `OK` |
| `tests/test_general_audit.py` con `core/spec.py` y `core/common.py` anteriores | Fallan los dos títulos no válidos y los dos modelos con varias barras |
| AC-006 en la suite | Un hito sin título y otro con un título numérico dan «M1 necesita title.» al validar y en el alta. Se admiten los títulos vacío y de 300 caracteres |
| FR-006 con una sonda propia del escalado | Si el supervisor deja un hito sin título, la consulta termina bloqueada con el motivo y no queda en ejecución. **Releer especificación** responde con el mismo error |
| AC-009 en la suite y con entradas propias | Se admiten los tres identificadores del criterio y se rechazan los siete no válidos. También se rechazan un salto de línea interior, `@` en el proveedor, caracteres fuera de ASCII y los de shell |
| Uso del modelo en `core/` y `web/app.js` | Todos los consumidores separan por la primera barra. `sandbox.profile` con `lmstudio/qwen/qwen3@q4_k_m` produce el proveedor `lmstudio` y el modelo `qwen/qwen3@q4_k_m`. No se usa en rutas |
| Compatibilidad de `custodia-sdd/1` (principio VII.3) | `import_spec` ya fallaba sin ese título, así que ningún manifiesto importable deja de serlo |
| Documentación | La expresión de `api.md` coincide con el código. El contrato y la configuración describen el cambio |
| AC-010: diff de la rama desde 2382c2d | No cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py` |

### Hallazgos

Ninguno.

### Limitaciones

- No se probaron vLLM, LM Studio ni OpenCode reales con un modelo de varias barras. Se comprobó la configuración que genera Custodia. No bloquea la aceptación.

- Veredicto: APPROVED
