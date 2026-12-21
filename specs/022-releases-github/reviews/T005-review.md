# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: T005 (commit de implementación 13e4f9334fd0)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/release_notes.py`, `tests/test_release_notes.py`, `tests/test_release_workflow.py`, `specs/022-releases-github/tasks.md`, `specs/022-releases-github/reviews/final-review.md`
- Commit revisado: d8cb04b1fd9f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es d8cb04b1fd9f y el árbol está limpio. d8cb04b solo cambia `tasks.md` respecto de 13e4f93 |
| Lectura del diff de 13e4f93 | `TAG` pasa a `[0-9]+`. `sections` localiza los encabezados con `document_text` (que conserva las líneas) y toma el cuerpo del texto íntegro. Se añaden `test_code_blocks_are_kept` y el caso `v٢.1.0` en `test_malformed_tag_calls_nothing` |
| `./custodia test` | 547 pruebas, OK, 1 omitida |
| `notas` de las 18 versiones del registro, antes (b8d8c86) y después | Salida idéntica byte a byte en todas. El registro actual no tiene bloques de código ni comentarios |
| `notas "٢.1.0"` y `publicar "v٢.1.0"` | Rechazadas con error y código 1; `publicar` no llega a invocar `gh` |
| Uso de `TAG` | Las tres comprobaciones usan `fullmatch`, de modo que el cambio cubre `notas`, `comprobar` y `publicar` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| Ninguno | | | | R1-03 y R1-04 de la auditoría final quedan corregidos. Una sección con bloque de código lo conserva, un `## ` dentro del bloque no abre sección y las notas actuales no cambian | |

### Limitaciones

No se comparó el texto con el cuerpo de las releases ya publicadas, porque requiere `gh` autenticado y consultar GitHub. Se comprobó en su lugar que la salida coincide con la del commit anterior, que produjo esas releases según T004. No bloquea la aceptación.

- Veredicto: APPROVED
