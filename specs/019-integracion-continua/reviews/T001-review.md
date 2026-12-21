# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: T001 (commit de implementación e505719e739d; ejecuciones en GitHub registradas en el commit 39b4180)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `.github/workflows/suite.yml`, `.github/ci/package.json`, `.github/ci/package-lock.json`, `specs/019-integracion-continua/spec.md`, `plan.md`, `tasks.md`
- Commit revisado: 0b74377b830c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 0b74377b830c; árbol limpio |
| `git diff e505719 HEAD -- .github` | Sin cambios: el flujo revisado es el de la ejecución en GitHub |
| `git diff 4a1c48c 7cb3342` | Vacío: el commit ejecutado en GitHub tiene el árbol de 4a1c48c, como se declara |
| `./custodia test` | 527 pruebas, OK, 1 omitida (pantalla virtual) |
| Lectura del flujo (AC-003) | `permissions: contents: read`; las dos acciones fijadas por SHA de 40 caracteres con comentario de versión; sin `secrets` ni `pull_request_target`; OpenCode 2.6.3 con SHA-256 y `sha256sum --check --strict`; Playwright con `npm ci --ignore-scripts` y lockfile con integridad; `concurrency` cancela solo en `pull_request`; `fetch-depth: 0`; `set -euo pipefail` en cada paso |
| `gh run view 50802079158` (solo lectura) | Éxito sobre 7cb3342: Suite 3.14 y 3.11 y Chromium correctos |
| Registro de esa ejecución | `bubblewrap 0.9.0`, `opencode v2.6.3`, 527 pruebas; `test_docs.Repository.test_evidence` pasa (no se omite); `node --check` correcto |
| `gh run view 50799505205` | Fallo sobre d954ab5 (prueba fallida a propósito) en los dos trabajos de suite; navegador omitido |
| `gh run view 50800052624` | Fallo sobre b8dd4fe (sin OpenCode) en los dos trabajos con «Falta opencode» |
| `git diff` de producto | Ningún cambio en `custodia`, `core/` ni `web/` en los commits de T001 (NFR-001) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `.github/workflows/suite.yml:79` | SPEC-019-FR-002 | La ausencia de OpenCode falla en el paso de versiones, no en la suite. El resultado es el exigido (el trabajo falla con un mensaje que nombra la herramienta), pero un OpenCode retirado del PATH después de ese paso no se detectaría. Sin impacto actual. | Ninguna obligatoria. |

### Limitaciones

- La ejecución correcta es de 7cb3342, no del commit revisado. Se acepta porque el flujo no cambia desde e505719 y el árbol coincide con el de 4a1c48c.
- El alcance de esta ronda es T001. El trabajo `browser` (T002) y la prueba de T004 se revisan en sus propios informes, aunque su ejecución aparece en las mismas ejecuciones.
- Las ejecuciones de GitHub se consultaron en solo lectura; no se lanzó ninguna.

- Veredicto: APPROVED
