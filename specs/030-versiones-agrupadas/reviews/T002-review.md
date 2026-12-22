# Revisión · SPEC-030

## Ronda 1 · 2026-12-22

- Especificación: SPEC-030
- Alcance: T002
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/030-versiones-agrupadas/` (`spec.md`, `plan.md`, `tasks.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, los `AGENTS.md` de `specs/001` a `specs/004`, `specs/001-razonamiento-adaptativo/spec/overview.md`, `specs/017-adaptativo-tres-niveles/spec.md`, `specs/index.md`, `specs/roadmap.md` y el diff de `2c37c10`
- Commit revisado: 068fcbf6cff1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `./custodia test` | 721 pruebas, OK. Incluye los enlaces de los dos archivos |
| `git diff -M --summary 2c37c10^ 2c37c10` | `rename borradores/{AGENTS.md => AGENTS.borrador.md} (100%)` (AC-007) |
| Comparación del objeto de Git antes y después | El mismo identificador: el contenido no cambia (FR-008) |
| `git ls-files borradores` | No lista `borradores/AGENTS.md` (AC-007) |
| `git ls-files` filtrado por `AGENTS` y `CLAUDE` | Quedan el `AGENTS.md` de la raíz y los de `specs/001` a `specs/004`. `CLAUDE.md` contiene solo `@AGENTS.md` |
| `git grep` de `borradores/AGENTS.md` | Solo lo citan como texto SPEC-024 y SPEC-030. Ningún enlace ni código depende del nombre anterior |
| Lectura de `specs/001-razonamiento-adaptativo/AGENTS.md` | Presenta SPEC-001 como implementada y `LEGACY`, remite a SPEC-017 y al roadmap y conserva los enlaces a `AGENTS.md` y a la constitución (AC-008) |
| Contraste con el índice, SPEC-017 y el roadmap | SPEC-001 figura como `LEGACY` e implementada. SPEC-017 está `VERIFIED` y define la política de tres niveles. El roadmap tiene la fila «Medición del razonamiento adaptativo» |
| `git show --stat 2c37c10` y `git diff --check` | Solo los archivos de la tarea y `tasks.md`. Sin cambios en `core/`, `web/` ni `custodia` (AC-009) |

### Hallazgos

Ninguno.

### Limitaciones

- No se probó qué archivos carga cada herramienta. `spec.md` lo recoge como suposición y el cambio de nombre es reversible. No bloquea.

- Veredicto: APPROVED
