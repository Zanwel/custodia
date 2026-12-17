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
