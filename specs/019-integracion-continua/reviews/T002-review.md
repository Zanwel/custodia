# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: T002, ejecutar el recorrido de navegador en GitHub Actions (FR-005, NFR-002, AC-004)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `.github/workflows/suite.yml`, `.github/ci/package.json`, `.github/ci/package-lock.json`, `tests/panel_reasoning.py`, `specs/019-integracion-continua/tasks.md` y `spec.md`
- Commit revisado: 0b74377b830c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 0b74377b830c; sin cambios locales |
| `git diff e505719e739d HEAD -- .github` | Vacío: el flujo y el archivo de bloqueo revisados son los que se ejecutaron en GitHub |
| Lectura del trabajo `browser` | Depende de `suite`, Python 3.14, `npm ci --ignore-scripts` desde el archivo de bloqueo con integridad sha512, Chromium de esa versión, `NODE_PATH`, ejecuta `tests/panel_reasoning.py`; permisos de solo lectura, acciones fijadas por SHA, sin secretos, timeout de 20 min |
| `tests/panel_reasoning.py` | Recorre `es` y `en` por 320, 360, 390 y 1280 px; `check=True` y las aserciones hacen fallar el trabajo ante cualquier error |
| `./custodia test` | 527 pruebas, OK, 1 omitida |
| `gh run view 50802079158` (solo lectura) | Suite 3.14 en 2m15s, Suite 3.11 en 2m58s y navegador en 1m11s, todos correctos, sobre el commit 7cb3342 de árbol idéntico al de 4a1c48c; flujo completo de unos 4 min 15 s, bajo los 15 minutos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `.github/workflows/suite.yml:117-118` | SPEC-019-AC-003 | La descarga de Chromium no tiene suma propia. Está declarada como desviación aceptada en el propio flujo y el trabajo no tiene secretos ni escritura. Comprobar que el registro de la desviación figura en las aclaraciones de `spec.md` (SHOULD) antes del cierre. | Confirmar en la auditoría final que la aclaración existe. No bloquea T002 |

### Limitaciones

- La ejecución en GitHub se verificó por la consulta de solo lectura de `gh`, no reejecutándola. El árbol ejecutado (7cb3342) se tomó de lo registrado en el commit 39b4180; los cambios posteriores a e505719 en `.github` son nulos.
- No se reprodujo el recorrido de Chromium en local (requiere Playwright y Chromium, no disponibles aquí).

Se cumplen FR-005, NFR-002 y AC-004: el recorrido pasa en ambos idiomas y anchos y el flujo completo dura menos de 15 minutos.

- Veredicto: APPROVED
