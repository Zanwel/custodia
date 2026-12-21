# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: auditoría final de la especificación completa, tareas T001 a T004 y convergencia a la versión 2.8.1
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/019-integracion-continua/spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `checklists/requirements.md`, `reviews/spec-review.md`, `reviews/T001-review.md` a `reviews/T004-review.md`, `.github/workflows/suite.yml`, `.github/ci/package.json`, `.github/ci/package-lock.json`, `tests/test_review_cost.py`, `tests/live_review.py`, `docs/development/testing.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `CHANGELOG.md`, `core/common.py`, `specs/index.md`, `specs/roadmap.md`, y el diff completo `b20a3c0..8d24c5a` (base: `main` en 2.8.0)
- Commit revisado: 8d24c5ac9427

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `8d24c5ac9427…`, árbol limpio |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales, Python 3.14.4 | 527 pruebas OK, 1 omitida (`test_display`, pantalla virtual sin preparar). Incluye `test_evidence` y `test_unexpected_structures_close_with_a_controlled_error` |
| `./custodia test` con Python 3.11.17 (intérprete de `uv`) y datos temporales | 527 pruebas OK, 1 omitida |
| `python3 tests/vigencia.py` | SPEC-019: spec-review, T001, T002, T003 y T004 `vigente`. Código 1 por candidatos en SPEC-016, entre ellos `4a1c48c tests/test_review_cost.py` de esta especificación (ver R1-02) |
| `git diff b20a3c0 8d24c5a -- core web custodia` | Solo `VERSION` 2.8.0 → 2.8.1 en `core/common.py`. Ningún cambio de producto (NFR-001) |
| Lectura de `.github/workflows/suite.yml` (AC-003) | `permissions: contents: read`; disparadores `push` y `pull_request` a `main` y `workflow_dispatch`; sin `secrets` ni `pull_request_target`; `persist-credentials: false`; OpenCode 2.6.3 con `sha256sum --check --strict`; Playwright con `npm ci --ignore-scripts` desde un lockfile con `integrity` sha512; `set -euo pipefail` en los pasos; `fetch-depth: 0` en la suite |
| `gh api repos/actions/{checkout,setup-python}/git/ref/tags/…` (lectura pública) | `v7.0.1` → `3d3c42e5aac5…` y `v7.1.0` → `6d4fd22b2046…`, iguales a los SHA del flujo |
| Documentación de GitHub Actions sobre `concurrency` (Context7) | Por defecto (`queue: single`) solo puede haber una ejecución pendiente por grupo: una nueva cancela la pendiente anterior, aunque `cancel-in-progress` sea falso (ver R1-01) |
| `gh run list` y `gh run view` de la propuesta de prueba (lectura) | Ejecución de `7cb3342`: éxito en 4 min 15 s (12:36:33 → 12:40:48). Suite con Python 3.14.10 y 3.11.18: 527 pruebas OK, 1 omitida, `test_evidence` ejecutada. Versiones impresas: bubblewrap 0.9.0, opencode v2.6.3, git 2.56.1, Node v22.23.5. Token con `Contents: read`. Recorrido de Chromium con Playwright 1.65.2: `es` y `en` a 320, 360, 390 y 1280 OK |
| Ejecuciones negativas (AC-002) | `d954ab5` (prueba que falla a propósito): los dos trabajos de la suite fallan en «Ejecutar la suite» con `FAIL: test_falla_a_proposito`, navegador omitido. `b8dd4fe` (sin OpenCode en el `PATH`): fallan en «Mostrar las versiones» con `##[error]Falta opencode`. `65f3673` (antes de T004): 3.11 pasa y 3.14.10 falla en `test_unexpected_structures_close_with_a_controlled_error` |
| `git diff 7cb3342 8d24c5a -- .github tests core web custodia` | Solo `VERSION`: el flujo y las pruebas auditados son los que se ejecutaron en GitHub. `tests/test_ci_fallo.py` no existe en el commit revisado |
| Mutación de T004 en una copia exportada con `git archive`: sin `RecursionError` en la captura de `tests/live_review.py:757` | Con pila de 8 MiB la prueba falla en la línea 809 (caso real); con `ulimit -s unlimited` falla en el doble de la línea 821. La prueba original pasa con ambas pilas |
| `json.loads` de 100 000 niveles con Python 3.14.4 | `RecursionError` con `ulimit -s 8192`; lista con `ulimit -s unlimited`. Confirma la explicación de `testing.md` y de la aclaración |
| Órdenes de reproducción de `docs/development/testing.md` (AC-005) | `node --check web/app.js` OK; `npm ci` desde `.github/ci/` OK; `playwright install chromium`; recorrido `es` y `en` a los cuatro anchos OK. Coinciden con el flujo salvo `--with-deps`, que requiere `sudo` y es razonable omitir en local |
| Versionado (DoD 13) | Tipo Proceso → mínimo `PATCH`; `main` en 2.8.0; 2.8.1 en `VERSION`, cabecera de `spec.md`, sección `## 2.8.1 · 2026-12-21` de `CHANGELOG.md` con `Incremento: PATCH` y `Especificaciones: SPEC-019`, y `docs/reference/configuration.md`. El diff de la primera convergencia (`8d24c5a`) solo toca esos archivos, el estado y el índice |
| Trazabilidad | 9 requisitos con criterio y tarea; las cuatro tareas `[x]` `VERIFIED` con última ronda `APPROVED`; commits citados existen y están en el commit revisado; `specs/index.md` en `IN_FINAL_REVIEW`; el roadmap retira la propuesta de integración continua |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `.github/workflows/suite.yml:15-18`; `specs/019-integracion-continua/plan.md:39` y `:102` | SPEC-019-FR-001 | El grupo de concurrencia es `${{ github.workflow }}-${{ github.ref }}` también para `push` a `main`, y solo `cancel-in-progress` depende del evento. Según la documentación de GitHub Actions, con la cola por defecto (`queue: single`) un grupo admite una ejecución en curso y una pendiente, y cada ejecución nueva cancela la pendiente anterior. Con tres envíos a `main` durante una ejecución de unos 4 minutos, el segundo queda cancelado y su commit sin resultado. Lo mismo ocurre si un `workflow_dispatch` sobre `main` coincide con un envío. Incumple «Las ejecuciones de `main` no se cancelan entre sí» y contradice el comentario de la línea 17 y el plan («Las de `main` se ejecutan todas»). La ejecución en GitHub no lo detectó porque solo hubo eventos `pull_request` | Dar a cada ejecución que no sea de una propuesta su propio grupo, por ejemplo `group: ${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref \|\| github.run_id }}`, o usar `queue: max` sin combinarlo con `cancel-in-progress: true`. Corregir el punto 1 de Diseño y la sección Concurrencia de `plan.md` con la gestión de cambios que corresponda, y registrar la comprobación (lectura del flujo y, si se autoriza, una ejecución) |
| R1-02 | LOW | Cuerpo del commit `8d24c5a` | Flujo de trabajo, [Trazabilidad](../../workflow.md#trazabilidad) | `python3 tests/vigencia.py` lista `4a1c48c tests/test_review_cost.py`, de esta especificación, como candidato contra SPEC-016 T001 y T002, que están `VERIFIED` y tienen ese archivo en `Archivos`. El commit que pide la auditoría solo dice que las tareas de SPEC-019 están vigentes y no registra la decisión sobre ese candidato. El cambio no afecta a SPEC-016: la prueba modificada procede de SPEC-008 y no cubre sus criterios, así que no hay invalidación, pero la decisión debe constar | Registrar en el próximo commit de la especificación, por ejemplo el que pida la siguiente ronda, por qué `4a1c48c` no invalida SPEC-016 T001 y T002 |
| R1-03 | LOW | `.github/workflows/suite.yml:55` y `:113` | SPEC-019-FR-002 | `sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` falla con `set -e` si la clave no existe, por ejemplo en una imagen sin esa restricción, aunque Bubblewrap funcionara. El fallo no es silencioso, así que FR-002 se cumple, pero el mensaje sería el de `sysctl` y no la causa real. Con `ubuntu-24.04` fijado no ocurre hoy | Aplicar el ajuste solo si existe `/proc/sys/kernel/apparmor_restrict_unprivileged_userns` y dejar que la comprobación de `bwrap` decida. Puede quedar como deuda |

### Limitaciones

- R1-01 se basa en el comportamiento documentado de GitHub Actions, consultado el 2026-12-21. No se provocó en GitHub porque exigiría envíos a `main` que requieren autorización expresa del responsable. Todavía no hay ninguna ejecución en `main`.
- Las ejecuciones en GitHub se consultaron en modo lectura con `gh`; no se lanzó ninguna. Corresponden a `7cb3342`, cuyo flujo y pruebas coinciden con el commit revisado, salvo `VERSION`.
- La suma SHA-256 de OpenCode no se recalculó localmente: la acredita el paso `sha256sum --check --strict` de la ejecución correcta, que imprimió `opencode v2.6.3`.
- El recorrido de navegador local reutilizó un Chromium ya presente en la caché de Playwright del equipo.
- No se leyó `.local/` ni ningún archivo ignorado. La copia mutada se hizo fuera del repositorio.
- R1-01 incumple un requisito MUST y bloquea la aceptación. R1-02 y R1-03 no la bloquean.

- Veredicto: CHANGES_REQUESTED
