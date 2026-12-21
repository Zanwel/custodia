# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: T004, publicar las versiones existentes (commit de implementación 80af2cc408a3; etiquetas y releases en el repositorio de GitHub, consultadas en modo lectura)
- Fecha: 2026-12-21
- Revisor: Claude Code, revisor QA independiente con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `docs/development/validation.md`, `specs/022-releases-github/spec.md`, `tasks.md`, `tests/release_notes.py`
- Commit revisado: 70c342be034d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en 70c342be034d, árbol limpio |
| `./custodia test` | 546 pruebas OK, 1 omitida |
| `python3 tests/release_notes.py versiones` | 18 versiones, `citada` solo en 2.0.0, 2.1.0 y 2.2.0, todas etiquetadas; coincide con la tabla de `validation.md` |
| `git ls-remote --tags origin` | 18 etiquetas `v2.0.0` a `v2.8.1`, todas anotadas (objeto de etiqueta distinto del commit); el commit al que apuntan coincide con la tabla en las 18 |
| Ascendencia del commit de 2.8.1 | `487ffe4` es ancestro de `origin/main`; el diff posterior a 2.8.1 solo toca `docs/development/validation.md` |
| `gh release list` | 18 releases «Custodia X.Y.Z», ninguna borrador ni preliminar, solo `v2.8.1` marcada `Latest` |
| Notas de cada release frente a `--ref origin/main notas X.Y.Z` | Idénticas en las 18 |
| Repetición de `publicar v2.8.1` | Consistente con lo registrado: sigue habiendo 18 releases y notas iguales a `notas 2.8.1` (la ejecución repetida no se reproduce para no modificar nada) |
| Diff de 80af2cc408a3 | Solo `docs/development/validation.md`; sin cambios de producto ni dependencias |
| Ejecuciones de `release.yml` | Ninguna, como declara `validation.md` (el flujo aún no está en `main`) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| Sin hallazgos | | | | | |

### Limitaciones

No se volvió a ejecutar `publicar` para comprobar la idempotencia, porque modificaría el repositorio remoto. Se verificó el efecto: 18 releases sin duplicados y notas coincidentes. La autorización del responsable no es verificable desde el repositorio; consta en el commit. No bloquea la aceptación.

- Veredicto: APPROVED
