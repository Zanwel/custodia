# Revisión · SPEC-015

## Ronda 1 · 2026-12-18

- Especificación: SPEC-015
- Alcance: auditoría final de la especificación completa (T001), todos los requisitos y criterios, la Definition of Done y el diff de asignación de versión 2.5.3 (`core/common.py`, cabecera, `CHANGELOG.md`, Configuración)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/015-validacion-versiones/` (spec, plan, tasks, analysis, checklists, reviews), `tests/test_docs.py`, `docs/development/testing.md`, `docs/reference/configuration.md`, `CHANGELOG.md`, `core/common.py`, `specs/index.md`
- Commit revisado: 1a1101e693ab

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | HEAD es 1a1101e693ab y el árbol está limpio: se examina ese commit sin worktree adicional |
| `git diff b079e50..HEAD --stat` | 13 archivos: `tests/test_docs.py`, `docs/development/testing.md`, `core/common.py`, `docs/reference/configuration.md`, `CHANGELOG.md`, `specs/index.md` y artefactos de la especificación. Sin cambios fuera de alcance ni en `web/`, CLI o contratos |
| `./custodia test` con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales | 380 pruebas, OK (incluye `tests/test_docs.py`, que verifica la correspondencia de casillas, revisiones, índice y versión) |
| AC-001 sobre una copia temporal de `git archive` del commit (el repositorio no se tocó): `## 2.6.0 · 2026-12-18` con 1, 2 y 3 espacios antes de 2.5.1 | `check_versions` falla con `encabezado de versión no canónico` y el encabezado afectado, en `CHANGELOG.md` |
| AC-001: tabulación tras `##`, sección 2.6.0 completa sangrada, encabezado sangrado tras la base 2.0.0 | Los tres fallan con el mismo diagnóstico |
| AC-002: quitar SPEC-003, SPEC-002 o SPEC-001 de su línea `- Especificaciones:` con la mención narrativa intacta | Cada caso falla con `SPEC-00N: asignación histórica esperada en X, encontrada en ninguna versión` |
| AC-003: SPEC-003 desplazada a 2.1.0, y duplicada en 2.1.0 y 2.2.0 | Falla nombrando SPEC-003 y las versiones (`esperada en 2.2.0, encontrada en 2.1.0` y `encontrada en 2.2.0, 2.1.0`) |
| AC-003/AC-004: registro íntegro sin modificar | `check_versions` devuelve lista vacía |
| Lectura de `NONCANONICAL_HEADING`, `parse_changelog` y `check_release_specs` | La expresión se aplica sobre `document_text`, así que cercas de código y comentarios quedan excluidos. Excluye `##x`, sangrado de cuatro posiciones o tabulación inicial y niveles superiores. La tabla `HISTORY` se comprueba siempre y no depende de las carpetas presentes. `found != [expected]` cubre ausencia, desplazamiento y duplicación. Solo lectura, sin ejecutar el módulo inspeccionado (NFR-001) |
| Lectura de las pruebas nuevas | `VersionHistory` cubre AC-001 a AC-004 con fixture derivada, incluido el caso posterior a la base, ejemplos en cercas y comentarios, borrador sin versión y comprobación de bytes sin cambios. `Detection` sustituye `HISTORY` en memoria |
| Diff de asignación 2.5.3 (DoD 13) | `VERSION = "2.5.3"` y Configuración `2.5.3` coinciden con la sección más reciente del registro. La cabecera `Versión: 2.5.3` e `Incremento: PATCH` coinciden con la sección `## 2.5.3 · 2026-12-18` (`- Incremento: PATCH`, `- Especificaciones: SPEC-015`). PATCH sobre 2.5.2 da 2.5.3 y es el mínimo para el tipo Corrección, sin exigir justificación. Los commits citados existen. Fecha de primera convergencia coherente |
| Estado administrativo | `spec.md` e `index.md` en `IN_FINAL_REVIEW`. T001 `[x]` VERIFIED con revisión T001 `APPROVED` sobre `cef93d09dce6`. Desde ese commit solo cambian artefactos administrativos y el versionado (invalidación no aplicable, según `qa-policy.md#invalidación`) |

### Contraste con la Definition of Done

| # | Resultado |
| --- | --- |
| 1 | FR-001, FR-002, FR-003 y NFR-001 satisfechos según lo comprobado arriba |
| 2 | T001 verificada con revisión `APPROVED`; la suite comprueba la correspondencia |
| 3 | `./custodia test` pasa (380). La especificación no tiene `quickstart.md` |
| 4 | No se observan regresiones: el diff solo añade comprobaciones documentales y las suites completas pasan |
| 5 | Sin hallazgos CRITICAL ni HIGH abiertos en ninguna revisión |
| 6 | Sin cambios en panel, Bubblewrap, pasarela ni secretos: las garantías de los principios III y IV no se ven afectadas. Los ejemplos usan datos sintéticos |
| 7 | Sin cambios en CLI, API, estado, configuración funcional ni contratos, como declara Compatibilidad |
| 8 | `docs/development/testing.md` documenta la cobertura y sus límites. `CHANGELOG.md` y Configuración reflejan 2.5.3 |
| 9 | Esta ronda es la auditoría final independiente |
| 10 | Las mutaciones y la suite se reprodujeron por medios propios |
| 11 | Árbol limpio y commits citados en `tasks.md` y en las revisiones |
| 12 | Las limitaciones están documentadas en `testing.md` (sin intérprete Markdown general) y abajo |
| 13 | Verificado en la fila del diff de asignación |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| Ninguno | — | — | — | No se encontraron hallazgos. El caso posterior a la base, señalado como LOW en la revisión de T001, ya tiene regresión (`test_heading_after_the_base_is_rejected`) | — |

### Limitaciones

No se ejecutaron pruebas con inferencia real ni se inspeccionó el panel: el cambio solo afecta a validación documental y no toca `web/`. Las mutaciones se ensayaron sobre una copia temporal, no sobre el repositorio. El validador no interpreta Markdown general, límite documentado y fuera de alcance. Ninguna limitación bloquea la aceptación.

- Veredicto: APPROVED
