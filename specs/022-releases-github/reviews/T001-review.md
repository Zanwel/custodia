# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: T001 (órdenes `notas`, `versiones` y `comprobar` de `tests/release_notes.py` y sus pruebas)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/release_notes.py`, `tests/test_release_notes.py`, `specs/022-releases-github/spec.md`, `plan.md`, `tasks.md`
- Commit revisado: 7e737106550a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 7e737106550a y el árbol está limpio |
| Diff de 17b87abd6978 (commit de implementación) | Solo `tests/release_notes.py`, `tests/test_release_notes.py` y artefactos de estado |
| `./custodia test` | 538 pruebas, OK, 1 omitida |
| `python3 tests/release_notes.py versiones` | 18 versiones, código 0; `citada` solo en 2.0.0, 2.1.0 y 2.2.0 y `verificada` en las demás; ninguna etiqueta existe |
| `python3 tests/release_notes.py notas 2.2.0` y `notas 2.8.1` | Sección sin encabezado; enlaces a `main` cuando el destino no existe en el commit y a `v2.8.1` cuando existe |
| Lectura del código | `notas`, `versiones`, `comprobar`, reglas `verificada` y `citada`, condición de `VERSION`, cadena de descendencia, aviso de etiqueta en otro commit y errores sin commit determinable coinciden con FR-001, FR-002 y el plan |
| Código de `CODE_SPAN` y `MD_LINK` | Sin grupos de captura internos, por lo que la partición del código en línea es correcta |
| Biblioteca estándar y sin dependencias | Solo `argparse`, `os`, `posixpath`, `re`, `subprocess`, `sys`, `pathlib` y los analizadores de `tests/test_docs.py` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_release_notes.py:222` | SPEC-022-AC-002 | La prueba sobre la historia real se omite si el clon es superficial o falta el commit base, de modo que en una integración continua con historial parcial esa evidencia no se ejecuta. Las pruebas sintéticas cubren las reglas. | Opcional: indicar en T004 o en la guía que la validación real es `versiones` sobre un clon completo. |

### Limitaciones

No se comprobaron las órdenes `publicar` ni el flujo (T002), ni la documentación (T003), ni la publicación real (T004), que están fuera del alcance. No se ejecutó ninguna operación contra GitHub.

- Veredicto: APPROVED
