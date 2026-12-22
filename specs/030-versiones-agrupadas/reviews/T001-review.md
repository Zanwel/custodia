# Revisión · SPEC-030

## Ronda 1 · 2026-12-22

- Especificación: SPEC-030
- Alcance: T001
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/030-versiones-agrupadas/` (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `docs/development/release-process.md`, `docs/development/testing.md`, `tests/test_docs.py`, `tests/release_notes.py`, `tests/vigencia.py` y el diff de `e5f3394`
- Commit revisado: 068fcbf6cff1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `./custodia test` | 721 pruebas, OK |
| `git show --stat e5f3394` y `git diff --check` | Seis archivos: los cinco de la tarea y `tasks.md`. Sin cambios en `core/`, `web/` ni `custodia` (AC-009) |
| `git diff --stat main...HEAD` sobre `CHANGELOG.md`, `CLAUDE.md` y la constitución | Sin cambios. Se cumplen los invariantes |
| Lectura de Versionado en `specs/workflow.md` | Cumple AC-001, AC-002, AC-010 y AC-011, con los ejemplos pedidos. El ejemplo de `3.2.1` a `3.3.0` y los de `2.5.2`, `2.6.0` y `2.6.1` son correctos |
| Lectura de Invalidación en `specs/qa-policy.md` | Enumera los ajustes por incorporación, cancelación e integración y asigna la incorporación a la auditoría de la que se incorpora (AC-005). Matiz en R1-01 |
| Lectura de `AGENTS.md` y de Versión en la guía de publicación | Resumen la regla y enlazan Versionado y su apartado Versiones compartidas (AC-006) |
| `check_release_specs` con nueve secciones sintéticas del revisor | Acepta `MINOR` con `MINOR` y `PATCH`, `MAJOR` con los tres niveles y `MINOR` con una legada y `PATCH`. Rechaza, con la sección y los valores, `PATCH` con una `MINOR`, `MINOR` con solo `PATCH`, una legada con otra que supera la sección, la sección sin incremento y las cabeceras sin incremento o con uno no válido. Ninguna lanza una excepción (AC-003, AC-004) |
| `tests.test_docs` con `- Incremento: grande` en el registro real, en un worktree temporal | Falla con mensajes y sin excepción |
| `tests.test_docs` con SPEC-030 (`PATCH`) incorporada a la sección `3.2.0` (`MINOR`), en el mismo worktree | 58 pruebas, OK. La regla funciona con el registro real |
| Seis mutaciones de la comprobación: la versión anterior, sin límite superior, sin límite inferior, ignorar las legadas, sin proteger el incremento de sección ausente y mínimo en lugar de máximo | Todas hacen fallar al menos una prueba. Con la comprobación anterior fallan las dos pruebas nuevas |
| Contraste con `propose` y `chain_head` de `tests/release_notes.py` | El texto de integración es coherente con la cadena de verificaciones que exige la herramienta |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/qa-policy.md:119`, `specs/workflow.md:167` | SPEC-030-FR-006, SPEC-030-FR-003 | Al cancelar una especificación de una sección compartida, el flujo manda retirar su texto. La política solo cuenta como administrativa «la retirada de la sección cancelada» y dice que se conserva «el texto de las secciones vigentes». Leída al pie de la letra, esa retirada no es administrativa, y queda la duda de si invalida las aprobaciones de las demás especificaciones de la sección. FR-006 se cumple, porque solo enumera el número de versión y las dos líneas de metadatos | Aceptable como deuda: el texto retirado es de la cancelada y no cambia lo que se auditó de las demás. Si se vuelve a editar el párrafo, añadir la retirada del texto de la especificación cancelada en una sección compartida |

R3-01 de la revisión de especificación sigue aceptado como deuda: el texto implementado es el aprobado.

### Limitaciones

- La cancelación, la integración de ramas y la reapertura son reglas que aplica el coordinador. Se revisaron por lectura, sin ensayarlas en un historial. No bloquea.
- La suite no comprueba si una versión está publicada, como recoge AN-02. No bloquea.

- Veredicto: APPROVED
