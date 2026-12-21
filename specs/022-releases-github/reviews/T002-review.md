# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: T002 (orden `publicar` de `tests/release_notes.py`, `.github/workflows/release.yml` y `tests/test_release_workflow.py`)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `.github/workflows/release.yml`, `tests/release_notes.py`, `tests/test_release_workflow.py`, `specs/022-releases-github/spec.md`, `plan.md`, `tasks.md`
- Commit revisado: 2022086d3e04

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 2022086d3e04 y el árbol está limpio |
| Diff de 4efe8ac3e094 (commit de implementación) | Solo el flujo, la herramienta, las pruebas y el estado de T002; el commit posterior solo cambia `tasks.md` |
| `./custodia test` | 546 pruebas, OK, 1 omitida |
| `python3 tests/test_release_workflow.py` | 8 pruebas, OK |
| Lectura de `release.yml` | Disparadores por etiqueta `v*.*.*` y manual; sin `pull_request`; `contents: write` como único permiso; acciones fijadas por SHA idénticos a `suite.yml`; sin `secrets.`; checkout de `main` con `fetch-depth: 0` y `persist-credentials: false`; `TAG` solo por `env`; un único paso `run` sin `${{` que invoca la herramienta; condición `github.ref == 'refs/heads/main'` para la ejecución manual |
| Clave `concurrency.queue: max` | Existe en la documentación de GitHub Actions y es compatible con `cancel-in-progress: false` |
| Lectura de `publicar` | Valida con `fullmatch` (rechaza `v2.1.0\n`); comprueba el commit solo al crear; crea con `--verify-tag`, título `Custodia X.Y.Z`, notas y `--latest=false`; edita si existe sin comprobar el commit; marca la mayor versión por orden numérico; los errores de `gh` terminan con código 1; el archivo temporal se elimina |
| Pruebas de `publicar` | Cubren etiqueta mal formada sin llamadas, otro commit, creación, edición sin comprobar el commit, orden numérico de la mayor versión y fallo de `gh` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/release_notes.py` (`publicar`, comprobación con `release view`) | SPEC-022-FR-003 | Cualquier fallo de `gh release view` (red, permisos) se interpreta como que la release no existe y se intenta crear. Si existía, `create` falla con error visible y no se duplica nada, pero el diagnóstico es menos claro y se aplicaría la comprobación de commit a una release ya publicada. | Opcional: distinguir «no encontrada» de otros errores por `stderr`, o aceptarlo como está. |
| R1-02 | LOW | `tests/test_release_workflow.py` | SPEC-022-AC-003 | El rechazo de ejecuciones manuales fuera de `main` se comprueba solo como texto del flujo; la suite no puede ejecutarlo. | Opcional: verificarlo en T004 lanzando el flujo desde otra rama y registrando que el trabajo se omite. |

### Limitaciones

El flujo no se ejecutó en GitHub (corresponde a T004), de modo que la validez en el ejecutor, la presencia de las etiquetas tras el checkout y el comportamiento de `queue: max` solo se comprobaron por lectura y por la documentación. No bloquea la aceptación de T002.

- Veredicto: APPROVED
