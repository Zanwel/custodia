# Revisión · SPEC-011

## Ronda 1 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T003 — Comprobar la coherencia de la versión en la suite. Commit de implementación `286b7f86c0a1`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution.md,workflow.md,qa-policy.md,index.md}`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md,reviews/T002-review.md}`, `CHANGELOG.md`, `docs/reference/configuration.md`, `core/common.py` y `tests/test_docs.py`.
- Commit revisado: 586b540dd86aa425af529b50ccd1e08c32902af8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor 286b7f86c0a1 HEAD` y `git diff --check 286b7f86c0a1^ HEAD` | HEAD coincide y el árbol estaba limpio. El commit revisado contiene la entrega. El diff pasa la comprobación de espacios y se limita a `tests/test_docs.py` y al registro de la tarea. T002 figura verificada con revisión aprobada. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 354 pruebas pasan. |
| `python3 -m unittest -v tests.test_docs` con raíz y datos temporales | 42 pruebas pasan. |
| Lectura de `check_specs` y pruebas con árboles sintéticos de estados, cabeceras y Compatibilidad | Se detectan las cabeceras y los estados incompatibles de AC-002 y AC-003, se conserva la auditoría histórica y se rechaza una auditoría prematura con versión pendiente. Se acepta el incremento mínimo y se detecta el inferior, además de justificaciones o declaraciones ausentes o en blanco con espacios. Los metadatos de cabecera comentados y las líneas de Compatibilidad con tabuladores solos se aceptan indebidamente (R1-01 y R1-02). |
| Lectura de `check_versions` y pruebas con árboles sintéticos de las versiones del producto, Configuración y cabeceras | Las discrepancias directas de AC-008, AC-009, AC-011 y AC-016 generan los diagnósticos esperados. Una reasignación de `VERSION` o un ejemplo de Configuración que coincide con la constante puede ocultar la discrepancia (R1-03 y R1-04). |
| Pruebas independientes de los saltos y metadatos del registro | Se rechazan los cuatro saltos inválidos de AC-010 y se acepta una secuencia válida completa `2.0.0`, `2.1.0`, `2.1.1`, `2.2.0`, `3.0.0`. Se detectan los metadatos ausentes, repetidos o mal formados de AC-017 en el texto visible. Una sección con ambas líneas solo en un comentario se acepta indebidamente (R1-01). |
| Lectura del diff para comprobar alcance, compatibilidad y tratamiento de archivos | El código del supervisor, el panel, las dependencias y los permisos no cambian. Las lecturas del validador real se acotan a archivos versionados y no ejecutan el código leído. Los casos adicionales se reproducen con datos sintéticos. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/test_docs.py:490`, `tests/test_docs.py:689`, `tests/test_docs.py:758` | SPEC-011-FR-002, SPEC-011-FR-003, SPEC-011-FR-008, SPEC-011-AC-002, SPEC-011-AC-017 | Rodear ambas líneas de una cabecera con `<!--` y `-->` deja `check_specs` sin errores aunque la cabecera carezca de los campos. Rodear del mismo modo `- Incremento:` y `- Especificaciones:` en una sección deja también `check_versions` sin errores. Los comentarios satisfacen requisitos de metadatos del documento. | Excluir los comentarios y los bloques de código al leer estos campos y sus encabezados. Aplicar la misma lectura de cabecera al validar y al cruzar el registro. Añadir los casos de campos comentados. |
| R1-02 | HIGH | `tests/test_docs.py:545` | SPEC-011-FR-005, SPEC-011-FR-012, SPEC-011-AC-004 | En una Corrección con `MINOR`, una línea `- Incremento justificado:` cuyo valor es solo un tabulador pasa. Una Corrección con `MAJOR` y una declaración de incompatibilidad cuyo valor es solo un tabulador también pasa. `field` recorta espacios simples y devuelve el tabulador como contenido. | Comprobar que ambos valores conservan contenido después de recortar el espacio en blanco. Añadir ambos casos al conjunto sintético. |
| R1-03 | HIGH | `tests/test_docs.py:787` | SPEC-011-FR-009, SPEC-011-AC-008 | El validador lee la primera coincidencia textual de `VERSION`. Con dos asignaciones consecutivas, primero `2.1.0` y luego `2.1.1` o `2.1`, `check_versions` acepta la configuración y el registro en `2.1.0`, aunque Python tenga otro valor. Una asignación válida con un comentario Python al final también se rechaza como si el comentario formara parte del valor. | Leer estáticamente la asignación de Python, aceptar los comentarios y rechazar o resolver las reasignaciones para que el resultado refleje el valor efectivo. Conservar los diagnósticos con ambos valores sin ejecutar `core/common.py`. |
| R1-04 | HIGH | `tests/test_docs.py:798` | SPEC-011-FR-018, SPEC-011-AC-011 | `check_versions` acepta una tabla de Configuración que muestra `2.0.0` cuando un bloque de código anterior contiene un ejemplo de fila con `2.1.0` y la constante vale `2.1.0`. La búsqueda toma el ejemplo como valor documentado. | Leer la fila de la tabla de valores por defecto fuera de ejemplos y comentarios. Añadir el caso con ejemplo anterior y verificar que el diagnóstico muestre `2.0.0` y `2.1.0`. |

### Limitaciones

Las comprobaciones nuevas se ejecutaron con árboles temporales y documentos sintéticos. Las fechas históricas de las versiones se verificaron en T002. El alcance se limita a las pruebas documentales y se revisó sin navegador ni inferencia real.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T003 — Comprobar la coherencia de la versión en la suite. Commits de implementación `286b7f86c0a1` y `cc761d84ed3a`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution.md,workflow.md,qa-policy.md,index.md}`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md,reviews/T002-review.md,reviews/T003-review.md}`, `CHANGELOG.md`, `docs/reference/configuration.md`, `core/common.py` y `tests/test_docs.py`.
- Commit revisado: 6c5351596020a20fba29d61c0b63c8977b9c9142

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor` para ambos commits y `git diff --check 286b7f86c0a1^ HEAD` | HEAD coincide y el árbol estaba limpio. El commit revisado contiene ambas entregas. El diff se limita a las pruebas documentales, el estado de la tarea y su informe. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 357 pruebas pasan. |
| `python3 -m unittest -v tests.test_docs` con raíz y datos temporales | 45 pruebas pasan. |
| Repetición independiente de los casos de la ronda 1 | Se rechazan los campos ocultos en comentarios, los tabuladores solos, las dos asignaciones literales consecutivas y la discrepancia de Configuración que antes ocultaba el ejemplo. Una asignación literal anotada o con comentario se acepta. El validador reconoce los metadatos visibles tras un ejemplo en un bloque de código. |
| Casos sintéticos adicionales de Markdown y enlaces de nombres en Python | Un marcador de comentario dentro de código en línea elimina secciones válidas. La lectura de `VERSION` rechaza una variable local homónima y acepta una importación con alias que reemplaza la constante por otro objeto. Véanse R2-01 y R2-02. |
| Lectura comparada del resto de las comprobaciones y del diff | Se conservan las comprobaciones de fases y auditorías históricas, los incrementos mínimos, los saltos de versión y los cruces entre cabecera, registro y configuración. Los cambios se limitan a archivos de la tarea y el análisis estático no ejecuta el módulo revisado. |

### Hallazgos

| Hallazgo anterior | Estado en esta ronda |
| --- | --- |
| R1-01 | Corregido en los casos originales. La cabecera y el registro omiten metadatos en comentarios o bloques de código. La eliminación de texto válido al leer código en línea queda en R2-01. |
| R1-02 | Corregido. Las dos líneas de Compatibilidad deben conservar contenido tras recortar el espacio en blanco. |
| R1-03 | Corregido en los casos originales. Una segunda asignación literal se detecta y la asignación válida con comentario al final pasa. La distinción entre enlaces locales y de módulo queda en R2-02. |
| R1-04 | Corregido. El validador busca la fila visible en la sección de valores por defecto y detecta la diferencia frente a `VERSION`. |

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `tests/test_docs.py:82`, `tests/test_docs.py:217` | SPEC-011-FR-008, SPEC-011-AC-017 | Añadir al prólogo de un registro válido la frase «El marcador `<!--` abre un comentario Markdown» provoca que el validador descarte todo lo que sigue. El delimitador está dentro de un fragmento de código en línea. El diagnóstico afirma que faltan la última sección y la base, aunque ambas están presentes. | Reconocer los fragmentos de código en línea antes de interpretar los delimitadores de comentario de su interior. Conservar los valores entre comillas invertidas que forman parte de la fila de Configuración. Añadir la reproducción con un registro válido. |
| R2-02 | HIGH | `tests/test_docs.py:818` | SPEC-011-FR-009, SPEC-011-AC-008 | El recuento de nodos mezcla los ámbitos y omite enlaces de nombre que el AST representa sin `ast.Name`. Después de `VERSION = "2.1.0"`, `from itertools import count as VERSION` deja en el módulo un objeto no SemVer y la comprobación pasa. A la inversa, una función con una variable local llamada `VERSION` dispara el error de asignación duplicada aunque la constante de módulo conserve el valor correcto. | Distinguir los nombres locales del nombre de módulo y detectar las importaciones que vuelven a ligar el identificador de módulo. Añadir ambos casos sintéticos y mantener la lectura sin ejecutar el módulo. |

### Limitaciones

Los casos adicionales se verificaron con árboles temporales y documentos sintéticos. El alcance se limita a las pruebas documentales y se revisó sin navegador ni inferencia real.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T003 — Comprobar la coherencia de la versión en la suite. Commits de implementación `286b7f86c0a1`, `cc761d84ed3a` y `0756d24d204c`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution.md,workflow.md,qa-policy.md,index.md}`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md,reviews/T002-review.md,reviews/T003-review.md}`, `CHANGELOG.md`, `docs/reference/configuration.md`, `core/common.py` y `tests/test_docs.py`.
- Commit revisado: 9f161877ae1b89c8d8a775804abd208618ccb8f3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor` para los tres commits y `git diff --check 286b7f86c0a1^ HEAD` | HEAD coincide y el árbol estaba limpio. El commit revisado contiene las tres entregas. El diff se limita a las pruebas documentales, el estado de la tarea y su informe. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 359 pruebas pasan. |
| `python3 -m unittest -v tests.test_docs` con raíz y datos temporales | 47 pruebas pasan. |
| Reproducción independiente de R2-01 y de los ejemplos ocultos de R1-01 y R1-04 | El registro conserva las secciones si el marcador de comentario aparece dentro de código en línea con uno, dos o cinco delimitadores de acento grave, incluido un fragmento que ocupa dos líneas. Los campos que solo figuran en comentarios siguen sin contar. Configuración detecta la diferencia entre la versión visible y la constante aunque un ejemplo anterior coincida con esta. |
| Reproducción independiente de R2-02 y de los casos de asignación de R1-03 | Se acepta la asignación literal anotada o con comentario. Una variable homónima de una función, clase o comprensión deja intacta la lectura del valor de módulo. Se detectan las importaciones con alias, una reasignación condicional, un borrado y las definiciones o capturas que vuelven a ligar el identificador de módulo. Una constante numérica genera un diagnóstico que incluye su valor y el de la última sección. |
| Lectura comparada del resto de las comprobaciones y del diff | Se conservan las comprobaciones de fases y auditorías históricas, los incrementos mínimos, las líneas obligatorias, los saltos y los cruces de versión. Un caso sintético volvió a confirmar el rechazo de la justificación con solo tabulador. El análisis sigue siendo estático y los cambios permanecen en el alcance de T003. |

### Hallazgos

| Hallazgo anterior | Estado en esta ronda |
| --- | --- |
| R2-01 | Corregido. El tratamiento de Markdown conserva el texto dentro del código en línea y ya no interpreta como comentario el delimitador citado en ese contexto. |
| R2-02 | Corregido. La lectura distingue los nombres locales y detecta las importaciones con alias que vuelven a ligar `VERSION` en el módulo. |

Los cuatro hallazgos de la primera ronda permanecen corregidos. Sin hallazgos nuevos.

### Limitaciones

Los casos adicionales se verificaron con árboles temporales y documentos sintéticos. La comprobación de la constante es estática. El alcance se limita a las pruebas documentales y se revisó sin navegador ni inferencia real.

- Veredicto: APPROVED
