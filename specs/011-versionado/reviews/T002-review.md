# Revisión · SPEC-011

## Ronda 1 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T002 — Asignar la versión retroactiva y actualizar `VERSION`. Commit de implementación `bd8dd2eaec7c`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution.md,workflow.md,qa-policy.md,index.md}`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md,reviews/T001-review.md}`, `specs/004` a `specs/011` (cabeceras `spec.md`), `CHANGELOG.md`, `docs/reference/configuration.md`, `core/{common.py,httpd.py,update.py}`, `custodia`, `web/app.js` y `tests/test_core.py`.
- Commit revisado: 9da6f1606ee1a406b619b0ed6f08742b0940853c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor bd8dd2eaec7c HEAD` y `git diff --check bd8dd2eaec7c^ HEAD` | HEAD coincide y el árbol estaba limpio. El commit revisado contiene la entrega. El diff pasa la comprobación de espacios y se limita a los artefactos de la tarea y su registro de estado. T001 figura verificada con revisión aprobada. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 343 pruebas pasan. |
| `python3 -m unittest -v tests.test_core.BrowserAPI.test_api_version` con raíz y datos temporales | Pasa la prueba específica de AC-001 y AC-015. Usa el mismo servidor y la misma instantánea para las dos versiones. |
| Peticiones independientes a `/api/state` y `/api/ping` contra una misma instancia en loopback con instantánea sintética | Ambas devuelven HTTP 200 y reflejan `2.0.0` durante la sustitución temporal de `core.httpd.VERSION` y `2.5.0` al restaurarla. El resto de cada JSON coincide. |
| `git grep` de `VERSION` y lectura del consumo de `version` en el panel | La constante de `core/common.py` alimenta las dos respuestas y el mensaje de `serve`. El panel muestra el valor recibido. `core/update.py` sigue usando la referencia de Git. |
| `git log --first-parent --reverse --format=%h main`, `git show --no-patch --format=%cs` y comprobación estructural de `CHANGELOG.md` | Se verifican nueve hitos del historial y las fechas de las ocho secciones. El orden descendente es `2.5.0`, `2.4.0`, `2.3.0`, `2.2.2`, `2.2.1`, `2.2.0`, `2.1.0`, `2.0.0`. Las secciones llevan los metadatos exactos y los enlaces de las especificaciones correspondientes, con la excepción prevista para la base. `2.1.0` incluye el commit de `custodia update`. |
| Contraste de las cabeceras, `VERSION` y el valor documentado con `CHANGELOG.md` | SPEC-005 a SPEC-009 tienen sus incrementos y las versiones `2.2.1`, `2.2.2`, `2.4.0`, `2.5.0` y `2.3.0`, respectivamente. SPEC-004, SPEC-010 y SPEC-011 declaran su incremento y conservan `pendiente`. SPEC-011 ya tenía ambos campos. La constante y Configuración coinciden con `2.5.0`. |
| `git diff bd8dd2eaec7c^ HEAD -- core/` y lectura del diff de la prueba y las cabeceras | La única línea ejecutable de producción modificada es la asignación de `VERSION`. Se conservan el actualizador, el estado persistente, el aislamiento, los permisos y los informes históricos. La prueba usa solo la biblioteca estándar y cierra las conexiones y el servidor. |

### Hallazgos

Sin hallazgos.

### Limitaciones

Las fechas y el orden se contrastaron con el historial local de `main`. Las pruebas usaron datos temporales y una instancia sintética. La tarea carece de cambios en `web/` y se verificó sin navegador ni inferencia real. Las comprobaciones nuevas del validador documental corresponden a T003.

- Veredicto: APPROVED
