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

## Ronda 2 · 2026-12-21

- Especificación: SPEC-022
- Alcance: auditoría final de la especificación completa (T001 a T005, versión 2.8.2 y etiquetas y releases publicadas en el repositorio de GitHub, consultadas en modo lectura)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/022-releases-github/spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, `reviews/`, `tests/release_notes.py`, `tests/test_release_notes.py`, `tests/test_release_workflow.py`, `tests/test_docs.py` (analizadores reutilizados), `.github/workflows/release.yml`, `docs/development/release-process.md`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `CHANGELOG.md`, `core/common.py`, `specs/index.md`
- Commit revisado: 5674be0d7093

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | FR-002 (`spec.md:56`) y el Diseño 2 del plan aplican la regla `citada` solo si la sección no nombra especificaciones o alguna no tiene `spec.md`, y dan error si todas lo tienen y alguna no está verificada. Coincide con `propose` (`tests/release_notes.py:116-140`) y con `test_unverified_spec_with_spec_file_is_an_error_not_a_citation`. La decisión está fechada en `spec.md` y la revisó la ronda 5 de la revisión de especificación. Los ajustes posteriores de b8d8c86 (R5-01 y R5-02) solo alinean el texto con el comportamiento revisado; los he contrastado con el código |
| R1-02 | Corregido | El Diseño 4 usa `--ref origin/main publicar "$TAG"`, igual que el flujo |
| R1-03 | Corregido | `TAG` usa `[0-9]` (`tests/release_notes.py:30`). `v\u0662.1.0` está en `test_malformed_tag_calls_nothing` y no llega a invocar `gh` |
| R1-04 | Corregido | `sections` localiza los encabezados en `document_text` y toma el cuerpo del texto íntegro. En un registro sintético se conservan un bloque cercado y un comentario de dos líneas, y el enlace relativo de dentro del bloque no se reescribe. El de fuera sí se reescribe |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en 5674be0d7093, árbol limpio |
| `git diff --stat f9669b4 HEAD` y diff de b02e48c a HEAD | 24 archivos. En `core/`, `web/` y `custodia` solo cambia `VERSION`. Después de la ronda 1 cambian `release_notes.py` y sus pruebas (13e4f93), FR-002, el plan, el análisis, las tareas, los informes y una frase de la sección 2.8.2 |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 547 pruebas, OK, 1 omitida (ajena a SPEC-022) |
| `python3 -m unittest -v tests/test_release_notes.py tests/test_release_workflow.py` | 20 pruebas OK. `RealHistory.test_known_versions` se ejecuta |
| `release_notes.py --ref origin/main versiones` y `--ref HEAD versiones` | 2.0.0 a 2.8.1 tienen commit y están `etiquetada`; `citada` solo en 2.0.0, 2.1.0 y 2.2.0. 2.8.2 da error y código 1 en ambas, con la causa: en `origin/main` no hay `spec.md` ni commits citados; en HEAD, SPEC-022 aún no está verificada |
| `VERSION` y asunto de cada commit propuesto | Desde 2.5.1, `VERSION` coincide con la sección y el commit registra la auditoría final y verifica la especificación. De 2.2.1 a 2.5.0, el commit es el de verificación con `2.0.0`. 2.0.0, 2.1.0 y 2.2.0 usan el commit citado. Se cumple AC-002 |
| Simulación de la publicación de 2.8.2 en un clon temporal | Con un commit sintético que deja SPEC-022 en `VERIFIED`, `versiones` propone ese commit como `verificada` y `sin etiqueta`, y `comprobar v2.8.2` lo acepta tras etiquetarlo. `notas 2.8.2` enlaza `blob/v2.8.2/...`. `publicar v2.8.2` con un `gh` simulado llama a `release view`, `release create --verify-tag --title "Custodia 2.8.2" --notes-file ... --latest=false`, `release list` y `release edit v2.8.2 --latest`, e ignora una etiqueta no SemVer |
| `git ls-remote --tags origin` | 18 etiquetas anotadas, de `v2.0.0` a `v2.8.1`, con el mensaje «Custodia X.Y.Z». El commit de cada una coincide con la tabla de `versiones` y con `validation.md` |
| `gh release list` y `gh release view` (lectura) | 18 releases «Custodia X.Y.Z», sin borradores, preliminares ni etiquetas duplicadas. `releases/latest` es `v2.8.1` |
| Cuerpo publicado frente a `--ref origin/main notas X.Y.Z` con el código de HEAD | Idénticos en las 18 versiones, salvo el salto de línea final. Dos ejecuciones dan la misma salida. El cambio de T005 no altera las notas publicadas |
| Destinos de los enlaces absolutos publicados | 20 enlaces únicos. Cada ruta existe en la etiqueta que nombra. Los tres que apuntan a `main` (SPEC-001 a SPEC-003) existen en `origin/main` y no en su etiqueta |
| `notas 9.9.9` | Error y código 1 |
| Lectura de `release.yml` | Se dispara con etiquetas `v*.*.*` y a mano. No tiene `pull_request` ni `pull_request_target`. Su único permiso es `contents: write`. Las acciones están fijadas por el mismo SHA que en `suite.yml` y no usa `secrets.`. Lleva `persist-credentials: false`, exige `main` en la ejecución manual y pasa `TAG` solo por `env`. Su único `run` invoca la herramienta, con concurrencia por etiqueta y sin cancelaciones (FR-003, FR-004) |
| `docs/development/release-process.md`, `testing.md`, introducción de `CHANGELOG.md` | Las órdenes `versiones`, `notas`, `git tag -a`, `git push origin vX.Y.Z` y `gh workflow run release.yml --ref main -f tag=vX.Y.Z` coinciden con la herramienta y el flujo. La autorización nombra la etiqueta, el commit, la release y las ejecuciones manuales (AC-004) |
| Versión (DoD 13) | `PATCH`, el mínimo para Proceso. Coinciden la cabecera, la sección `## 2.8.2 · 2026-12-21` con `SPEC-022`, `VERSION` y Configuración. `origin/main` sigue en 2.8.1 sin avances, así que no hace falta recalcular. Los commits citados en la sección existen y su descripción es correcta, incluida la frase añadida en 5674be0 sobre 13e4f93 |
| `python3 tests/vigencia.py` | Para SPEC-022 salen candidatos en T001 y T002 (13e4f93; T001 también 4efe8ac), en T003 (b02e48c y 5674be0, sección 2.8.2) y en la revisión de especificación (b8d8c86). Ninguno invalida la aprobación correspondiente. 13e4f93 es el commit de T005, aprobado y auditado aquí, y las pruebas de T001 y T002 siguen pasando. Los cambios del registro forman parte de la asignación de versión que audita esta ronda. b8d8c86 alinea FR-002 y AN-02 con el comportamiento ya revisado. Los candidatos de SPEC-016 quedan fuera del alcance |
| Privacidad del diff | Sin rutas personales, correos, tokens ni identificadores de sesión. Las notas proceden del registro público |
| Definition of Done | Se cumplen los criterios 1 a 8 y 10 a 13. El 9 depende de este veredicto |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/022-releases-github/spec.md:121` | SPEC-022-FR-002 | La aclaración fechada que registra la decisión de R1-01 está al final del archivo, bajo `## Criterios de éxito`, y no en `## Aclaraciones` (`spec.md:99-109`). La [gestión de cambios](../../workflow.md#gestión-de-cambios) pide registrarla en la sección de aclaraciones. Leída donde está, parece un criterio de éxito | Mover el párrafo al final de `## Aclaraciones` sin cambiar su texto |
| R2-02 | LOW | `specs/022-releases-github/plan.md:15`, `specs/022-releases-github/plan.md:79`, `specs/022-releases-github/analysis.md:30` | SPEC-022-FR-003, SPEC-022-FR-006 | Restos de versiones anteriores del plan y del análisis. La comprobación de la constitución habla de «Cuatro tareas» y ya hay cinco. La estrategia de implementación no menciona T005 y atribuye a T004 «la primera ejecución real del flujo». AN-01 hace de esa ejecución parte de la aceptación de T004 y de AC-005. Ambas afirmaciones contradicen la aclaración de implementación y el Diseño 6, que la dejan para la etiqueta de la versión de SPEC-022, después de verificarla | Actualizar las tres frases según la aclaración de implementación y añadir T005 a la estrategia |

### Limitaciones

- El flujo `.github/workflows/release.yml` todavía no se ha ejecutado en GitHub. Lo comprobé leyéndolo, con las pruebas que sustituyen `gh` por un simulador y con una simulación local de la publicación de 2.8.2. Según la aclaración de implementación, su primera ejecución será la de la etiqueta `v2.8.2`, después de verificar la especificación. Hasta entonces, AC-005 se cumple para las 18 versiones ya integradas en `origin/main`. No bloquea la aceptación.
- No repetí `publicar` contra GitHub porque modificaría el remoto. Comprobé su efecto: no hay releases duplicadas y las notas son idénticas.
- La autorización del responsable para publicar las etiquetas y releases no se puede verificar desde el repositorio. Consta en `validation.md` y en el commit 80af2cc.
- Todas las consultas a GitHub fueron de solo lectura. No usé el motor de inferencia.

- Veredicto: APPROVED
