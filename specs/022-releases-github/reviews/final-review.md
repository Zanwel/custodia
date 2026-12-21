# Revisión · SPEC-022

## Ronda 1 · 2026-12-21

- Especificación: SPEC-022
- Alcance: auditoría final de la especificación completa (T001 a T004, asignación de la versión 2.8.2 y etiquetas y releases publicadas en el repositorio de GitHub, consultadas en modo lectura)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/022-releases-github/spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `reviews/`, `tests/release_notes.py`, `tests/test_release_notes.py`, `tests/test_release_workflow.py`, `.github/workflows/release.yml`, `docs/development/release-process.md`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `CHANGELOG.md`, `core/common.py`, `specs/index.md`
- Commit revisado: b02e48ceb950

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en b02e48ceb950, árbol limpio |
| `git diff --stat f9669b4 HEAD` | 22 archivos: herramienta, pruebas, flujo, guías, registro, versión y artefactos SDD. En `core/` solo cambia `VERSION` |
| `./custodia test` | 546 pruebas, OK, 1 omitida (`test_display`, pantalla virtual, ajena a SPEC-022) |
| `python3 -m unittest -v tests/test_release_notes.py tests/test_release_workflow.py` | 19 pruebas OK; `RealHistory.test_known_versions` se ejecuta (clon completo) |
| `python3 tests/release_notes.py --ref origin/main versiones` y `--ref HEAD versiones` | 2.0.0 a 2.8.1 con commit propuesto y `etiquetada`; `citada` solo en 2.0.0, 2.1.0 y 2.2.0. 2.8.2 da error en ambas (aún sin verificar), código 1 |
| `VERSION` en cada commit propuesto | Igual a la de la sección desde 2.5.1; `2.0.0` en 2.0.0 a 2.5.0, como prevé AC-002. Los 18 commits son ancestros de `origin/main` y los `verificada` son los commits que verifican su especificación |
| `git ls-remote --tags origin` | 18 etiquetas anotadas `v2.0.0` a `v2.8.1`; el commit de cada una coincide con la tabla de `versiones` y con `validation.md` |
| `gh release list` y `gh release view` (lectura) | 18 releases «Custodia X.Y.Z», sin borradores ni preliminares, sin duplicados; `v2.8.1` es `Latest` (también por `releases/latest`) |
| Notas publicadas frente a `--ref origin/main notas X.Y.Z` | Idénticas en las 18 salvo el salto de línea final; dos ejecuciones de `notas` dan la misma salida (determinismo) |
| Destinos de los enlaces absolutos de las 18 releases | 20 enlaces; cada ruta existe en la etiqueta que nombra o, si enlaza a `main`, en `origin/main` |
| `gh run list --workflow release.yml` | El flujo no existe aún en la rama por defecto, como declaran la aclaración y `validation.md` |
| Lectura de `release.yml` | Disparo por etiqueta `v*.*.*` y manual; sin `pull_request`; `contents: write` único permiso; acciones por SHA; sin `secrets.`; `persist-credentials: false`; condición de `main` para la ejecución manual; `TAG` solo por `env`; un único `run` que invoca la herramienta |
| `concurrency.queue: max` (documentación de GitHub Actions vía Context7) | Clave válida; incompatible solo con `cancel-in-progress: true`, que no se usa |
| Lectura de `tests/release_notes.py` | `notas`, `versiones`, `comprobar` y `publicar` según el plan, salvo lo indicado en R1-01 y R1-03 |
| `python3 tests/vigencia.py` | Candidatos en T001 (4efe8ac, commit de T002), T003 (b02e48c, sección 2.8.2) y spec-review (105826a, orden de opciones de R4-01). Las justificaciones del cuerpo de b02e48c son correctas: ninguno invalida su aprobación |
| Diff de b02e48c (asignación de versión) | `VERSION`, cabecera, sección `## 2.8.2 · 2026-12-21` con `PATCH` y `SPEC-022`, y Configuración en 2.8.2. `PATCH` es el mínimo para el tipo Proceso |
| Definition of Done | Criterios 2, 3, 5 a 8 y 10 a 13 satisfechos; 1 y 4 condicionados por R1-01 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/release_notes.py:116`, `tests/release_notes.py:127`; `tests/test_release_notes.py:176`; `specs/022-releases-github/spec.md:56`; `specs/022-releases-github/plan.md:43` | SPEC-022-FR-002, SPEC-022-AC-002 | FR-002 y el Diseño 2 del plan dicen que, si no todas las especificaciones de la sección tienen commit de verificación, se aplica la regla `citada`. El código solo aplica `citada` cuando falta algún `spec.md`; si todos existen y alguno no está verificado, termina con error. La prueba `test_unverified_spec_with_spec_file_is_an_error_not_a_citation` fija ese comportamiento contrario al requisito. Se reproduce en el commit revisado: `--ref HEAD versiones` da «2.8.2: SPEC-022 no tiene un commit que la verifique», cuando la lectura literal de FR-002 propondría `80af2cc` por la regla `citada`. El comportamiento implementado es el más seguro, porque impide etiquetar un estado no auditado. Coincide con la decisión de `research.md`, con la guía de publicación y con la sección 2.8.2 del registro («en las versiones sin `spec.md`»). Pero contradice el requisito MUST aprobado y el plan, y la discrepancia no está registrada como exige [Discrepancias](../../workflow.md#discrepancias). R1-01 de la revisión de T003 la detectó, pero la atribuyó a la guía | Aplicar la [gestión de cambios](../../workflow.md#gestión-de-cambios): registrar la decisión en las aclaraciones de `spec.md` y reformular FR-002 (y, si procede, AC-002) y el Diseño 2 del plan. La regla `citada` solo se aplica cuando alguna especificación de la sección no tiene `spec.md`, y una especificación con `spec.md` sin commit de verificación válido es un error. Después, pedir la revisión de los artefactos y una nueva ronda de auditoría. La alternativa, cambiar el código para que cumpla FR-002 al pie de la letra, no se recomienda |
| R1-02 | LOW | `specs/022-releases-github/plan.md:45` | SPEC-022-FR-003 | El Diseño 4 escribe `publicar "$TAG" --ref origin/main`, con la opción después de la orden. Con `argparse` esa forma falla con código 2. El flujo y la guía usan el orden correcto. La corrección R4-01 de la revisión de especificación arregló las órdenes 1, 2, 3 y 5, pero no la 4 | Escribir `python3 tests/release_notes.py --ref origin/main publicar "$TAG"` en el Diseño 4, junto con la corrección de R1-01 |
| R1-03 | LOW | `tests/release_notes.py:30` | SPEC-022-FR-004 | `TAG` usa `\d`, que en Python acepta dígitos Unicode: `v٢.1.0` pasa la validación (comprobado). El plan fija `^v[0-9]+\.[0-9]+\.[0-9]+$`. No hay riesgo práctico: no existe la sección y los argumentos se pasan sin shell. Aun así, la validación es más laxa que la del plan | Usar `[0-9]` o `re.ASCII` y añadir el caso a `test_malformed_tag_calls_nothing` |
| R1-04 | LOW | `tests/release_notes.py:75` | SPEC-022-FR-001 | `sections` toma el cuerpo de `document_text`, que elimina los bloques de código cercados y los comentarios. Si una sección futura contiene un bloque de código, sus notas lo pierden sin aviso, y FR-001 pide el contenido de la sección. Hoy el registro no tiene bloques cercados, así que no afecta a las releases publicadas | Tomar el cuerpo del texto original y usar `document_text` solo para localizar las secciones, o rechazar con error una sección con bloques. Añadir una prueba sintética |

### Limitaciones

- El flujo `.github/workflows/release.yml` no se ha ejecutado en GitHub. Según la aclaración de implementación, su primera ejecución será con la etiqueta `v2.8.2` después de la verificación. Su validez en el ejecutor solo se comprobó por lectura, por la documentación de GitHub Actions y con las pruebas que usan un `gh` simulado. No bloquea la aceptación.
- No volví a ejecutar `publicar` para comprobar que una repetición edita sin duplicar, porque modificaría el repositorio remoto. Comprobé el efecto: 18 releases sin duplicados y notas idénticas a la salida de `notas`.
- La autorización del responsable para publicar las etiquetas y releases no puede verificarse desde el repositorio. Consta en `validation.md` y en el commit 80af2cc.
- Todas las consultas a GitHub fueron de solo lectura.

- Veredicto: CHANGES_REQUESTED
