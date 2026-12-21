# Revisión · SPEC-017

## Ronda 1 · 2026-12-21

- Especificación: SPEC-017
- Alcance: T003 (SPEC-017-FR-005; SPEC-017-AC-003), que atiende R1-01 y R1-02 de `reviews/final-review.md`. Commit de implementación: 4f6d7fffbb8d
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/017-adaptativo-tres-niveles/` (spec, tasks, reviews/final-review.md), `web/app.js`, `tests/panel_reasoning.cjs`, `docs/reference/glossary.md`, `docs/development/validation.md`, `docs/architecture/reasoning.md`
- Commit revisado: 0f059b7673a3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 0f059b7673a3 y el árbol está limpio. El único cambio posterior a 4f6d7ff es el registro en `tasks.md` |
| `git show 4f6d7ff` | Cinco archivos: la tarjeta de la guía en ambos idiomas, el glosario, la comprobación del recorrido, `validation.md` y el estado de T003. Sin cambios fuera del alcance |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 491 pruebas, OK |
| `node --check web/app.js` | OK |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con Playwright externo | es y en a 320, 360, 390 y 1280 px: OK. El recorrido abre la guía, comprueba el texto nuevo y la ausencia del texto de 2.6.0, y verifica el desbordamiento |
| Búsqueda de la política de 2.6.0 en `web/`, `docs/` y README | Sin descripciones vigentes de la política anterior. Las coincidencias restantes son los motivos del panel, `reasoning.md` y el README, todos coherentes con la escala de tres niveles |
| Lectura del glosario frente a `docs/architecture/reasoning.md` | La definición resume la política y enlaza la escala sin copiar la tabla. Coincide con la tabla por peso, trabajo visual, fallos, rechazos y tipo de revisión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | INFO | `tests/panel_reasoning.cjs` | SPEC-017-AC-003 | La comprobación de la guía busca una frase concreta y su ausencia; no cubre otras redacciones antiguas. Suficiente para el criterio | Ninguna |

### Limitaciones

El recorrido usó un Playwright y un Chromium ajenos al repositorio. No se usó inferencia real. Ninguna limitación bloquea la aceptación. R1-01 y R1-02 de la auditoría final quedan corregidos; la auditoría final debe repetirse según el flujo.

- Veredicto: APPROVED
