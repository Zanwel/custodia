# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: T003, documentar la publicación de versiones (commit de implementación 237b2fc5d67c)
- Fecha: 2026-12-21
- Revisor: Claude Code, revisor QA independiente con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `docs/development/release-process.md`, `docs/development/testing.md`, `CHANGELOG.md`, `tests/release_notes.py`, `.github/workflows/release.yml`, `specs/022-releases-github/spec.md`, `plan.md`, `tasks.md`
- Commit revisado: 94c30d59ab2b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en 94c30d59ab2b, árbol limpio |
| `./custodia test` | 546 pruebas OK, 1 omitida |
| `python3 tests/release_notes.py --ref HEAD versiones` | 18 versiones, `citada` solo en 2.0.0, 2.1.0 y 2.2.0, código 0 |
| `python3 tests/release_notes.py --ref HEAD notas 2.8.1` | Notas sin encabezado, enlaces absolutos a `v2.8.1` |
| Contraste de la guía con `release_notes.py` y `release.yml` | `--ref` antes del subcomando, estados `sin etiqueta`, código 1 por versión sin commit o etiqueta en otro commit, push de etiqueta, entrada `tag` y `--ref main` coinciden |
| Diff de 237b2fc5d67c | Solo los tres archivos del campo Archivos y sin cambios de producto |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/release-process.md`, párrafo inicial de «Releases en GitHub» | SPEC-022-FR-005 | Dice que las versiones «anteriores a las especificaciones con `spec.md`» usan el commit citado. La regla real es `citada` cuando alguna especificación de la versión no tiene commit de verificación. Hoy solo afecta a 2.0.0, 2.1.0 y 2.2.0, pero la descripción es imprecisa para versiones futuras. | Reformular: la regla `citada` se aplica cuando la sección no tiene todas sus especificaciones verificadas. |

### Limitaciones

No se ejecutó el flujo real ni `gh`, porque no se consumen recursos externos. Su validación real corresponde a T004. Las órdenes se contrastaron con el código de la herramienta y el flujo. El hallazgo no afecta a las órdenes documentadas y no bloquea la aceptación.

- Veredicto: APPROVED
