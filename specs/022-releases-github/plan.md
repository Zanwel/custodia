# Plan · SPEC-022

## Resumen técnico

`tests/release_notes.py`, con la biblioteca estándar, extrae las notas de una versión del registro y propone el commit de cada versión. El flujo `.github/workflows/release.yml` crea o actualiza la release de una etiqueta con esas notas. La guía de publicación añade el paso de etiquetar. Las decisiones están en la [investigación](research.md).

## Contexto arquitectónico

El registro sigue el formato de la regla de [versionado](../workflow.md#versionado), que `tests/test_docs.py` valida. `tests/vigencia.py` es el precedente de herramienta de proceso en `tests/` con pruebas en repositorios temporales. El flujo de SPEC-019 fija acciones por SHA y usa permisos mínimos.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Cuatro tareas con QA propia |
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
| `docs/development/release-process.md` | Paso de etiquetar y publicar la release |
| `docs/development/testing.md` | Pruebas de la herramienta |
| `CHANGELOG.md` | Introducción: dónde se ven las releases |
| `docs/development/validation.md` | Resultado de la publicación |

## Diseño propuesto

1. **Notas.** `python3 tests/release_notes.py notas X.Y.Z [--repo OWNER/REPO]` imprime, a partir del `CHANGELOG.md` del árbol de trabajo, la sección de `X.Y.Z` sin su encabezado ni líneas en blanco de los extremos. Los enlaces Markdown con destino relativo (sin esquema ni `#` inicial) se reescriben como `https://github.com/OWNER/REPO/blob/vX.Y.Z/RUTA`, con la ruta resuelta desde la raíz. `--repo` toma por defecto `GITHUB_REPOSITORY` y, si falta, `Zanwel/custodia`. Código 1 si la sección falta o queda vacía.
2. **Commits.** `python3 tests/release_notes.py versiones [--ref main]` lista cada versión del registro, en orden, con su commit propuesto, la regla que lo eligió (`verificada` o `citada`) y si ya existe la etiqueta local. Regla `verificada`: para cada especificación de la línea `- Especificaciones:` se recorren, del más reciente al más antiguo, los commits de `git log -G '^- Estado: VERIFIED' REF -- specs/NNN-*/spec.md` y se toma el primero cuyo `spec.md` está en `VERIFIED` y cuyo `core/common.py` tiene una `VERSION` no mayor que la de la sección. Si todas lo tienen, se elige el que desciende de los demás. Regla `citada`: si alguna especificación no lo tiene, los hashes entre comillas invertidas de la sección que existen y son ancestros de `REF`, y se elige el que desciende de todos los demás. Sin cadena de descendencia, error. Código 1 si alguna versión no tiene commit determinable, con la causa.
3. **Flujo.** `release.yml` con `on: push: tags: ['v*.*.*']` y `workflow_dispatch` con la entrada `tag`. `permissions: contents: write`. Un trabajo en `ubuntu-24.04`, con la condición de que el evento sea un envío de etiqueta o una ejecución manual sobre `refs/heads/main`. La etiqueta llega a los pasos solo por `env` (`TAG` desde `github.ref_name` o desde la entrada) y se valida con `^v[0-9]+\.[0-9]+\.[0-9]+$` antes de cualquier otro uso. Hace checkout de `main` con `fetch-depth: 0`, etiquetas y `persist-credentials: false`, de modo que la herramienta y el registro son siempre los de `main`. Instala Python 3.14, ejecuta `release_notes.py comprobar "$TAG" --ref origin/main`, que falla si la etiqueta no apunta al commit propuesto, extrae las notas y llama a `gh release create "$TAG" --verify-tag --title "Custodia X.Y.Z" --notes-file` o, si la release existe, a `gh release edit "$TAG" --title ... --notes-file`, ambas con `--latest=false`. Al final marca con `gh release edit MAYOR --latest` la release de la mayor versión con etiqueta remota que tenga release. `GH_TOKEN` es el `GITHUB_TOKEN` del flujo.
4. **Comprobación.** `python3 tests/release_notes.py comprobar vX.Y.Z [--ref main]` aplica la misma regla de `versiones` y compara con el commit de la etiqueta. Así las versiones retroactivas y las ordinarias se comprueban igual.
5. **Procedimiento.** Al publicar una versión nueva, tras integrar y enviar `main`, el coordinador ejecuta `versiones`, crea `git tag -a vX.Y.Z COMMIT -m "Custodia X.Y.Z"` y pide autorización para `git push origin vX.Y.Z`, que crea la release. Para las versiones existentes, la misma tabla, el envío de todas las etiquetas y una ejecución manual del flujo por etiqueta desde `main`.

## Flujo de datos

Registro y historia de Git → `release_notes.py` → etiqueta autorizada → flujo → release de GitHub.

## Interfaces y contratos

Las tres órdenes de la herramienta y el formato de etiqueta `vX.Y.Z`. No cambia ningún contrato del producto.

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

T001 crea la herramienta y sus pruebas. T002 crea el flujo. T003 documenta. T004 publica las etiquetas y releases existentes, con autorización, y registra el resultado, incluida la primera ejecución real del flujo y su repetición sin duplicar.

## Estrategia de pruebas

Pruebas de `notas` con el registro real y con registros sintéticos: base, retroactivas, enlaces relativos, anclas, URL absolutas, versión inexistente y vacía. Pruebas de `versiones` en repositorios temporales con versiones introducidas, recalculadas, retroactivas con varios hashes citados y sin commit determinable. El flujo se comprueba en T002 por lectura y ejecutando en local sus pasos de comprobación y extracción, con `gh` sustituido por un registro de las llamadas. La ejecución real se hace en T004 con la primera etiqueta autorizada, repitiendo la ejecución para comprobar que edita en lugar de duplicar.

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
