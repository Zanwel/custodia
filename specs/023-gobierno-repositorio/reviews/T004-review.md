# Revisión · SPEC-023

## Ronda 1 · 2026-12-21

- Especificación: SPEC-023
- Alcance: T004 (exclusión de `CLAUDE.local.md` y cierre de las decisiones del roadmap)
- Fecha: 2026-12-21
- Revisor: revisor QA independiente con contexto nuevo
- Modelo: no declarado
- Documentos evaluados: `.gitignore`, `docs/development/claude-code.md`, `docs/development/codex.md`, `docs/development/opencode.md`, `specs/README.md`, `specs/roadmap.md`, `specs/023-gobierno-repositorio/{spec,tasks}.md`
- Commit revisado: a569df760ce1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es a569df760ce1; árbol limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| `git check-ignore -v` con `CLAUDE.local.md` en la raíz y en `a/b/` (archivos temporales, retirados) | Ambos ignorados por `.gitignore:16` |
| `.gitignore` conserva `.agents/`, `.claude/`, `.codex/`, `.opencode/` | Sí |
| `grep -rniE "decisi(ón\|ones) pendiente"` sobre las rutas de SPEC-023-AC-005 | Sin resultados (código 1) |
| Sección del roadmap | Sin filas; remite a SPEC-023 y registra los perfiles sin versionar |
| Aclaraciones de SPEC-023 | Registran que los perfiles no se versionan |
| Guías de Claude Code, Codex y OpenCode | Actualizadas; enlaces a `#aclaraciones` válidos (`tests/test_docs.py` pasa) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `borradores/SECURITY.md:11`, `borradores/CONTRIBUTING.md:5` | SPEC-023-FR-006 | Dos borradores históricos versionados de SPEC-005 siguen enlazando la decisión pendiente del roadmap (el ancla sigue existiendo). Están fuera de la búsqueda de AC-005 y no son documentación vigente. | Opcional: dejarlo, pues son artefactos históricos de un solo uso, o anotar que están superados. No bloquea. |

### Limitaciones

No se comprobó la detección de la licencia en GitHub ni la API de vulnerabilidades (fuera del alcance de T004). No hay revisión visual del renderizado Markdown.

- Veredicto: APPROVED
