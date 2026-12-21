# Plan · SPEC-022

## Resumen técnico

`tests/release_notes.py`, con la biblioteca estándar, extrae las notas de una versión del registro y propone el commit de cada versión. El flujo `.github/workflows/release.yml` crea o actualiza la release de una etiqueta con esas notas. La guía de publicación añade el paso de etiquetar. Las decisiones están en la [investigación](research.md).

## Contexto arquitectónico

El registro sigue el formato de la regla de [versionado](../workflow.md#versionado), que `tests/test_docs.py` valida. `tests/vigencia.py` es el precedente de herramienta de proceso en `tests/` con pruebas en repositorios temporales. El flujo de SPEC-019 fija acciones por SHA y usa permisos mínimos.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Cinco tareas con QA propia |
| II. Simplicidad arquitectónica | Un script de la biblioteca estándar y un flujo, sin dependencias |
| III. Seguridad y privacidad | Escritura solo de contenido, sin secretos propios, acciones fijadas, sin ejecución en propuestas |
| IV. Aislamiento de proyectos | No afecta a los proyectos gestionados |
| V. Resiliencia e integridad | El flujo falla si la etiqueta y la versión no coinciden o si falta la sección |
| VI. Verificación independiente | Las notas salen del registro ya auditado de cada especificación |
| VII. Compatibilidad | Sin cambios en la CLI, la API ni `custodia update` |
| VIII. Calidad y pruebas | Pruebas de extracción y de selección de commits en repositorios temporales |
| IX. Trazabilidad | Cada release apunta a su etiqueta y a su sección |
| X. Autonomía controlada | El coordinador prepara la tabla; el responsable autoriza |
| XI. Git y publicación | Etiquetas y releases solo con autorización expresa (XI.4) |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/release_notes.py` | Herramienta nueva |
| `tests/test_release_notes.py` | Pruebas nuevas |
| `.github/workflows/release.yml` | Flujo nuevo |
| `tests/test_release_workflow.py` | Lectura del flujo y orden `publicar` con `gh` simulado |
| `docs/development/release-process.md` | Paso de etiquetar y publicar la release |
| `docs/development/testing.md` | Pruebas de la herramienta |
| `CHANGELOG.md` | Introducción: dónde se ven las releases |
| `docs/development/validation.md` | Resultado de la publicación |

## Diseño propuesto

1. **Notas.** `python3 tests/release_notes.py [--repo OWNER/REPO] notas X.Y.Z` imprime, a partir del `CHANGELOG.md` del árbol de trabajo, la sección de `X.Y.Z` sin su encabezado ni líneas en blanco de los extremos, con su texto íntegro, incluidos los bloques de código. Los enlaces Markdown con destino relativo (sin esquema ni `#` inicial) se reescriben como `https://github.com/OWNER/REPO/blob/vX.Y.Z/RUTA`, con la ruta resuelta desde la raíz, si `RUTA` existe en el commit propuesto para la versión, y como `.../blob/main/RUTA` si no. `--repo` toma por defecto `GITHUB_REPOSITORY` y, si falta, `Zanwel/custodia`. Código 1 si la sección falta o queda vacía.
2. **Commits.** `python3 tests/release_notes.py [--ref main] versiones` lista cada versión del registro, en orden, con su commit propuesto, la regla que lo eligió (`verificada` o `citada`) y si ya existe la etiqueta local. Regla `verificada`: para cada especificación de la línea `- Especificaciones:` se recorren, del más reciente al más antiguo, los commits de `git log -G '^- Estado: VERIFIED' REF -- specs/NNN-*/spec.md` y se toma el primero cuyo `spec.md` está en `VERIFIED` y cuyo `core/common.py` tiene una `VERSION` no mayor que la de la sección. Si todas lo tienen, se elige el que desciende de los demás. Regla `citada`: si la sección no nombra especificaciones o alguna no tiene `spec.md` en `REF`, los hashes entre comillas invertidas de la sección que existen y son ancestros de `REF`, y se elige el que desciende de todos los demás. Si todas tienen `spec.md` y alguna no tiene commit de verificación, error. Sin cadena de descendencia, error. Si la etiqueta `vX.Y.Z` existe en otro commit, la fila lo señala con `etiqueta en otro commit` y la orden termina con código 1; la etiqueta no se mueve sin autorización. Código 1 si alguna versión no tiene commit determinable, con la causa.
3. **Publicación.** `python3 tests/release_notes.py --ref REF [--repo OWNER/REPO] publicar TAG` valida `TAG` con `^v[0-9]+\.[0-9]+\.[0-9]+$`, solo con dígitos ASCII. Si la release no existe, comprueba que la etiqueta apunta al commit propuesto y la crea con `gh release create TAG --verify-tag --title "Custodia X.Y.Z" --notes-file F --latest=false`. Si existe, la edita con el mismo título y notas, sin comprobar el commit, porque la etiqueta ya está publicada. Al final marca con `gh release edit MAYOR --latest` la mayor versión con release. El ejecutable de `gh` se toma de la variable `GH_BIN`, por defecto `gh`, para que las pruebas lo sustituyan.
4. **Flujo.** `release.yml` con `on: push: tags: ['v*.*.*']` y `workflow_dispatch` con la entrada `tag`. `permissions: contents: write`. Un trabajo en `ubuntu-24.04`, con la condición de que el evento sea un envío de etiqueta o una ejecución manual sobre `refs/heads/main`. La etiqueta llega al paso solo por `env` (`TAG` desde `github.ref_name` o desde la entrada). Hace checkout de `main` con `fetch-depth: 0`, etiquetas y `persist-credentials: false`, de modo que la herramienta y el registro son siempre los de `main`. Instala Python 3.14 y ejecuta `python3 tests/release_notes.py --ref origin/main publicar "$TAG"`. `GH_TOKEN` es el `GITHUB_TOKEN` del flujo.
5. **Comprobación.** `python3 tests/release_notes.py [--ref main] comprobar vX.Y.Z` aplica la misma regla de `versiones` y compara con el commit de la etiqueta. Así las versiones retroactivas y las ordinarias se comprueban igual.
6. **Procedimiento.** Al publicar una versión nueva, tras integrar y enviar `main`, el coordinador ejecuta `versiones`, crea `git tag -a vX.Y.Z COMMIT -m "Custodia X.Y.Z"` y pide autorización para `git push origin vX.Y.Z`, que crea la release. Para las versiones existentes, la misma tabla, el envío de todas las etiquetas y la orden `publicar` por etiqueta desde el equipo del coordinador, porque el flujo no está en `main` hasta integrar SPEC-022 y la auditoría final necesita T004 verificada. El flujo se ejecuta por primera vez en GitHub con la etiqueta de la versión de SPEC-022, después de verificarla, y su resultado se registra en el registro de validación.

## Flujo de datos

Registro y historia de Git → `release_notes.py` → etiqueta autorizada → flujo → release de GitHub.

## Interfaces y contratos

Las cuatro órdenes de la herramienta y el formato de etiqueta `vX.Y.Z`. No cambia ningún contrato del producto.

## Archivos relevantes

- `CHANGELOG.md` y `core/common.py`.
- `tests/test_docs.py`: analizador de secciones del registro, reutilizable.
- `tests/vigencia.py`: precedente de herramienta de proceso.
- `.github/workflows/suite.yml`: acciones fijadas por SHA.

## Dependencias

`actions/checkout` y `actions/setup-python` con los SHA de SPEC-019. `gh` viene instalado en los ejecutores de GitHub.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Notas generadas por GitHub a partir de los commits | Duplican el registro con otro texto y otro criterio |
| Crear las releases desde el equipo del coordinador con `gh` | Funciona, pero deja el resultado sin registro en GitHub y depende de su sesión |
| Una acción de terceros de releases | Añade una dependencia para algo que `gh` ya hace |
| Etiquetar solo las versiones futuras | La página de releases quedaría incompleta |

## Estrategia de implementación

T001 crea la herramienta y sus pruebas. T002 crea el flujo. T003 documenta. T004 publica las etiquetas y releases existentes con la orden `publicar`, con autorización, y registra el resultado, incluida una repetición sin duplicar. T005 corrige los hallazgos menores de la auditoría final. La primera ejecución real del flujo será la de la etiqueta `v2.8.2`, tras la verificación.

## Estrategia de pruebas

Pruebas de `notas` con el registro real y con registros sintéticos: base, retroactivas, enlaces relativos, anclas, URL absolutas, versión inexistente y vacía. Pruebas de `versiones` en repositorios temporales con versiones introducidas, recalculadas, retroactivas con varios hashes citados y sin commit determinable. En T002, `tests/test_release_workflow.py` lee `release.yml` como texto y comprueba disparadores, condición de `main`, permisos, SHA de las acciones, ausencia de secretos y de `pull_request_target`, que `TAG` llega por `env` y que el único paso de publicación invoca la herramienta; y ejecuta `publicar` en repositorios temporales con un `gh` simulado que registra las llamadas: etiqueta mal formada, etiqueta en otro commit, creación, edición sin comprobar el commit y marca de la mayor versión. T004 publica las versiones existentes con la misma orden y repite una publicación para comprobar que edita en lugar de duplicar. La primera ejecución del flujo en GitHub será la de la etiqueta de la versión de SPEC-022, tras integrarla, y se anotará en el registro de validación.

## Seguridad

`contents: write` permite crear releases y etiquetas, y también escribir en ramas. El flujo solo se dispara con etiquetas o a mano sobre `main`, nunca en propuestas, y no ejecuta código de terceros: solo la herramienta de `main` y `gh`. La etiqueta se valida antes de usarla y nunca se interpola en el texto de los pasos. Una etiqueta solo la puede enviar quien tiene escritura en el repositorio.

## Privacidad

Las notas son el registro público. No se leen datos de `.local/`.

## Rendimiento

Una ejecución por etiqueta, de menos de un minuto.

## Concurrencia

Grupo de concurrencia por etiqueta, sin cancelar: dos ejecuciones de la misma etiqueta se serializan y la segunda edita la release.

## Persistencia

Las etiquetas y releases viven en GitHub. El repositorio solo guarda el procedimiento.

## Recuperación

Si el flujo falla, la etiqueta queda sin release y se repite a mano con la entrada `tag`. Una etiqueta errónea se corrige borrándola en GitHub, con autorización.

## Compatibilidad

Sin cambios en el producto.

## Migraciones

Ninguna.

## Rollback

Borrar las releases y etiquetas, con autorización, y revertir los commits.

## Riesgos

- Elegir mal el commit de una versión retroactiva. La tabla se revisa en QA y se muestra al responsable antes de autorizar.
- Que `--latest` marque una versión antigua. Cada ejecución crea o edita con `--latest=false` y al final marca la mayor.
