# Revisión · SPEC-020 · T003

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: T003, leer rutas con tildes y espacios (SPEC-020-FR-002, SPEC-020-FR-006, SPEC-020-AC-001, SPEC-020-AC-006)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/vigencia.py`, `tests/test_vigencia.py`, `specs/020-vigencia-aprobaciones/tasks.md`
- Commit revisado: 3497500bb48f

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 3497500bb48f, árbol limpio |
| `python3 -m unittest discover -s tests -p test_vigencia.py` | 13 pruebas, OK |
| `./custodia test` | 504 pruebas, OK, 1 omitida |
| `python3 tests/vigencia.py` | Código 1 por candidatos esperables (SPEC-016, T001 por f412568 y spec-review por tasks.md). Sin errores |
| Regresión de las pruebas nuevas contra el padre de f412568 (worktree temporal, retirado) | Las dos pruebas nuevas fallan sin la corrección y pasan con ella |
| Lectura del diff de f412568 | `-z` con campos separados por NUL, anchura 3 para R y C, cabecera de `cat-file` leída por los dos últimos campos, `missing` y `ambiguous` dan contenido ausente |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/vigencia.py:134` | SPEC-020-FR-002 | `normalize` ahora descarta el espacio en blanco de los bordes de cualquier archivo, no solo de `tasks.md`. Es coherente con el caso de la tarea nueva, pero no figura en la Implementación ni en la Aceptación de T003 y amplía el criterio de cambio no invalidante | Mencionarlo en la Implementación de T003 o limitarlo a `tasks.md`. No bloquea |

### Limitaciones

No se probaron rutas con saltos de línea, que la lectura de contenidos por líneas no admite. No afecta a las rutas de este repositorio. No se ejecutó nada sobre `.local/` ni con inferencia real.

- Veredicto: APPROVED
