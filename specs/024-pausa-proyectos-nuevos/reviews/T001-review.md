# Revisión · SPEC-024

## Ronda 1 · 2026-12-21

- Especificación: SPEC-024
- Alcance: T001, implementada en el commit 8a8af6941d68
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `AGENTS.md`, `CLAUDE.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/024-pausa-proyectos-nuevos/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md`
- Commit revisado: aeac61884938

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `aeac6188493836344d3dc101e29f794e53564cf2`, árbol limpio |
| `git show 8a8af69` y `git diff --numstat 8a8af69~1 8a8af69` | Cambian solo `AGENTS.md`, `specs/024-pausa-proyectos-nuevos/plan.md` y `tasks.md`, una línea cada uno. En `AGENTS.md` se elimina la línea de «Ámbito» y se añade una en «Garantías del supervisor», antes de la que remite a III y IV. Las demás reglas conservan su texto |
| `git show aeac618` | Solo `tasks.md`: T001 pasa a `IN_QA` y anota `- Commit: 8a8af6941d68`. Transiciones `IN_PROGRESS → IMPLEMENTED → IN_QA` conformes con `specs/workflow.md:279-280` |
| `grep -n "pausa" AGENTS.md` | Una sola línea, la 46, dentro de «Garantías del supervisor» (sección `AGENTS.md:41-47`). «Ámbito» (`AGENTS.md:5-9`) ya no contiene la regla |
| Comparación de `AGENTS.md:46` con el bloque del diseño de `plan.md:37-39` | Idénticas carácter a carácter |
| Contraste de `AGENTS.md:46` con X.3 (`specs/constitution.md:93`) | En imperativo («Conserva…»), como las demás garantías. Dice que Custodia no empieza la implementación hasta que el usuario la autoriza, que la documentación de esos proyectos tiene su propia cola y autorización y puede ejecutarse durante la pausa, y enlaza `specs/constitution.md#x-autonomía-controlada`. Mismo significado que X.3 |
| `CUSTODIA_DATA="$(mktemp -d)" ./custodia test` | 582 pruebas, OK. Incluye `tests/test_docs.py`, que valida el enlace y el ancla nuevos |
| Enlaces entrantes a `AGENTS.md#garantías-del-supervisor` | `docs/architecture/sandbox-and-security.md:111` y `docs/integrations/coding-agents.md:11` siguen resolviendo; el encabezado no cambia |
| `CLAUDE.md` y `borradores/` | `CLAUDE.md` solo contiene `@AGENTS.md`; ninguno cambia en los commits de la tarea |
| Mensajes de los commits 8a8af69 y aeac618 | Conventional Commits en español, coautoría solo con `Co-Authored-By`, sin identificadores de sesión |
| `python3 tests/vigencia.py` | `SPEC-024 spec-review: candidatos: 8a8af69 specs/024-pausa-proyectos-nuevos/plan.md`. Ver R1-01 |
| Cambio de `plan.md:5` en 8a8af69 | Solo reescribe el resumen técnico para alinearlo con el diseño aprobado y con FR-001 (atiende R3-01 de la revisión de especificación). El diseño de `plan.md:35-39`, los requisitos, los criterios y las tareas no cambian. A juicio del revisor no es sustancial |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/024-pausa-proyectos-nuevos/plan.md:5` | SPEC-024-NFR-001 | El commit de T001 modifica `plan.md`, cubierto por la revisión de especificación aprobada en b23fae8, y `tests/vigencia.py` lo señala como candidato a invalidarla. El cambio solo alinea el resumen con el diseño aprobado y no es sustancial, pero ningún artefacto deja constancia de esa valoración, que la [política de QA](../../qa-policy.md#invalidación) pide documentar | Al registrar esta revisión, anotar en el commit o en `spec.md` que el cambio de `plan.md:5` atiende R3-01, no es sustancial y no invalida la revisión de especificación |

### Limitaciones

- No se leyó la auditoría citada en `spec.md:18`, excluida por `.gitignore`. No bloquea.
- La valoración de que el cambio de `plan.md:5` no es sustancial es del revisor; la decisión de registro corresponde al coordinador. No bloquea la aceptación de T001.
- Sigue fuera de alcance la observación de la revisión de especificación sobre `docs/integrations/coding-agents.md:11`.

- Veredicto: APPROVED
