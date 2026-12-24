# Revisión · SPEC-035 · T001

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T001, con FR-001, FR-002, FR-003, FR-012, FR-013, NFR-001, NFR-002, AC-001, AC-002, AC-010 y AC-011 en la parte que corresponde a la tarea. Commit de la tarea: cfab5fedefc9
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/035-fallos-completos/` (`spec.md`, `plan.md`, `tasks.md` y `reviews/spec-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/stream.py`, `core/sandbox.py`, `core/office.py`, `tests/test_check_report.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`, `docs/architecture/state-and-persistence.md`, `docs/guides/troubleshooting.md` y `docs/development/coding-standards.md`
- Commit revisado: ccc6abfcaa05

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `ccc6abfcaa05` y árbol limpio. Desde cfab5fedefc9 solo cambian campos administrativos de `tasks.md`. Las pruebas se ejecutaron en un worktree temporal del commit |
| `./custodia test` | 800 pruebas, 0 fallos, 2 omitidas por falta de pantalla virtual |
| `tests/test_check_report.py` con el código anterior a la tarea | No pasa: 3 fallos y 27 errores en 19 pruebas |
| Once variantes del código de la tarea | Las pruebas nuevas detectan nueve. No detectan la que quita el límite de la lista de pruebas inestables (R1-01) ni otra que retira la regla final de forma equivalente |
| AC-001 y AC-011. Playwright 1.66.1 real en `sandbox.check`, con reintentos, dos proyectos, pasos anidados, etiquetas, títulos en la misma línea, `beforeAll` roto y tiempo agotado | Playwright indica 14 fallidas y 10 inestables. El resumen cuenta, describe y enumera las 14. Sin `Error Context` |
| Playwright real fuera del aislamiento, con los formatos `line`, `dot` y `github`, con color y con `--max-failures` | Reconoce los encabezados en todos |
| AC-001. Vitest 4.1.12 y 5.1.2 reales en `sandbox.check`, con proyectos, un archivo que no carga, `beforeAll` roto y un grupo con nombre de archivo | 12 encabezados y 12 pruebas, con archivos, nombres y proyectos correctos |
| AC-001. Registros sin formatos reconocibles: 5000 combinaciones con el código anterior y con el nuevo | Mismo resumen en todas |
| AC-001. 3000 enumeraciones aleatorias de 1 a 200 archivos y hasta 1000 pruebas | Ninguna supera 1200 caracteres. Los recuentos de pruebas y archivos que faltan son correctos |
| AC-001. Enumeraciones con muchos proyectos de nombre largo | No nombran ninguna prueba (R1-02) |
| NFR-002. Registros sintéticos de 1 a 49 MB | Las líneas se leen acotadas y las expresiones no se degradan. La lista de inestables crece sin límite (R1-01) |
| AC-002. Turnos completos con `sandbox.check` real y 35 fallos de `unittest` en 8 archivos | Las 35 llegan en las continuaciones, en las sesiones nuevas tras agotar los avisos, en la ronda de recuperación y tras `YIELD`, `SILENT` y `ROTATE`. Desaparecen con la entrega y el historial no las repite. En las sesiones nuevas aparece además una copia cortada (R1-03) |
| AC-002. Lectura de `finish`, `recover`, `nudge`, `brief`, `memory`, `check_delivery` y `finish_assist` | Pausa, entrega sin cambios, `FAIL` de 2048 caracteres, fallo técnico y reinicio conservan la enumeración. Las dos ejecuciones tras el dictamen se unen en una |
| AC-010 y NFR-001. Diff de la tarea | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración |
| FR-012. Documentación | `orchestration.md` y `troubleshooting.md` describen el comportamiento. `state-and-persistence.md` figura en los archivos de la tarea y no cambia: no describe la nota, así que no queda desactualizado |
| `ruff check core tests` antes y después | Los mismos 14 avisos previos. Ninguno nuevo |
| Privacidad del diff y del mensaje del commit | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/stream.py:57` | SPEC-035-NFR-002, SPEC-035-AC-001 | El límite de 1000 se aplica a las claves de `aside` (archivo, línea y proyecto), pero cada clave guarda una lista de títulos sin límite. Con `1 flaky` seguido de 200.000 pruebas creadas en la misma línea, quedan 200.000 títulos en memoria con una sola clave. NFR-002 exige 1000 pruebas como máximo, sea cual sea el tamaño del registro. Además, el filtro de la línea 78 compara cada prueba fallida con todos esos títulos: con 1000 fallidas, un registro de 1,2 MB tarda 1,4 s, uno de 9,7 MB, 11 s, y uno de 49 MB, 54 s y 263 MB de memoria. El plan prevé menos de un segundo para 1 MB. Ninguna prueba cubre este límite | Acotar las pruebas inestables que se guardan, no solo sus claves, o retirar cada una de `tests` al leer su línea en la lista final, sin guardarla. Añadir una prueba con más de 1000 inestables en la misma línea |
| R1-02 | MEDIUM | `core/stream.py:139` | SPEC-035-FR-001 | Si el primer lugar de un archivo no cabe en su espacio, `fitted` devuelve una cadena vacía y el bucle termina. Se omiten ese archivo y todos los siguientes, aunque quepan. Ocurre cuando una prueba falla en muchos proyectos de nombre largo. Con 10 proyectos de 27 caracteres y 5 archivos, la enumeración es solo `y 5 archivos más`. Con un archivo que falla en 30 proyectos y otros 20 con una prueba cada uno, es `y 21 archivos más`. El recuento es correcto, pero la corrección no recibe ninguna prueba y se pierde el objetivo O1 | Recortar también la lista de proyectos cuando no quepa, por ejemplo con cuántos faltan, y seguir con los demás archivos si uno no cabe. Añadir una prueba con muchos proyectos |
| R1-03 | LOW | `core/office.py:2679` | SPEC-035-FR-003 | `handoff` guarda los primeros 260 caracteres de la nota, que ahora incluyen el principio de la enumeración. Una sesión nueva tras varios `GATE` recibe la enumeración completa y, en «Motivo del relevo», otra que empieza por «Corrige todas las que fallaron» y se corta a mitad de un nombre. En el ensayo con 35 fallos citaba 3 de los 8 archivos, sin decir que faltan | Guardar en `handoff` la nota sin la enumeración, con `split_failures` |
| R1-04 | LOW | `core/stream.py:27` | SPEC-035-FR-001 | `unittest` presenta con `UNEXPECTED SUCCESS: prueba (ubicación)` las pruebas marcadas con `expectedFailure` que pasan, y por ellas falla la suite. El resumen no las cuenta: con una prueba fallida y dos de estas, describe solo la primera y no enumera las otras dos | Reconocer también ese encabezado o indicar en la especificación que queda fuera |
| R1-05 | LOW | `core/stream.py:79` | SPEC-035-FR-013 | Una prueba inestable cuenta como fallida si su título supera el ancho de la regla de Playwright, termina en espacio y falla dentro de un paso. La línea de la lista pierde ese espacio al limpiarse y el encabezado lo conserva antes de ` › `. Observado con Playwright real: 16 pruebas en lugar de 14 | Comparar los títulos sin espacios finales en cada parte, o aceptarlo como deuda por su rareza |

### Limitaciones

- No se comprobaron los registros de la suite real que cita el mensaje del commit, porque son privados. Se sustituyeron por ejecuciones reales de Playwright, Vitest y `unittest` con pruebas sintéticas. No bloquea la aceptación.
- La repetición de AC-011 depende del umbral de T002. En este commit se repite cualquier comprobación que falla tras el dictamen, así que se cumple.
- El ensayo con un modelo real de AC-007 corresponde a T003.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T001, con los mismos requisitos y criterios que la ronda 1. Commits de la tarea: cfab5fedefc9 y 546c6312ebf4
- Fecha: 2026-12-24
- Revisor: el mismo subagente de Claude Code que hizo la ronda 1, sin participación en las correcciones
- Modelo: Claude Opus 5.6
- Documentos evaluados: los de la ronda 1 y el diff entre los dos commits revisados
- Commit revisado: 53e4b3eacb4a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la ronda 1 | HEAD en `53e4b3eacb4a` y árbol limpio. Desde ccc6abfcaa05 cambian `core/stream.py`, una línea de `core/office.py`, las pruebas, `orchestration.md`, `tasks.md` y el informe. La ronda 1 se conserva íntegra. Las pruebas se ejecutaron en un worktree temporal |
| `./custodia test` | 802 pruebas, 0 fallos, 2 omitidas por falta de pantalla virtual |
| NFR-002. Registros de 1,2, 9,7 y 49 MB con 1000 fallos y hasta un millón de inestables en la misma línea | 0,07 s, 0,59 s y 2,8 s. El pico de memoria es de 0,7 MB en los tres |
| AC-001 y AC-011. Playwright 1.66 real en `sandbox.check`, con 12 proyectos de nombre largo, reintentos, pasos, etiquetas, títulos en la misma línea y títulos largos con espacio final | Playwright indica 144 fallidas y 48 inestables. El resumen cuenta 144 y enumera los 5 archivos con sus líneas |
| AC-001. Vitest 4.1 y `unittest` reales en `sandbox.check`, con `expectedFailure` que pasa y que falla | Recuentos y nombres correctos. Solo cuentan las que pasan |
| AC-001. 4000 enumeraciones aleatorias de 1 a 200 archivos, con 1 a 15 proyectos de nombre corto y largo | Ninguna supera 1200 caracteres ni queda sin pruebas. Los recuentos de pruebas, proyectos y archivos que faltan son correctos. La concordancia del texto falla en algunos casos (R2-02) |
| AC-001. 5000 registros sin formatos reconocibles, con el código anterior a la tarea y con el actual | Mismo resumen en todos |
| AC-002. Turnos completos con `sandbox.check` real y 35 fallos en 8 archivos, con una nota de 2048 caracteres | Las 35 llegan una sola vez en las continuaciones, en las sesiones nuevas y tras `YIELD`, `SILENT`, `ROTATE`, `FAIL`, `STOP`, `RETRY` y `REFOCUS`. Desaparecen con la entrega y el historial no las repite |
| Siete variantes defectuosas de las correcciones, y las pruebas nuevas con el código de la ronda 1 | Las pruebas detectan cinco variantes. Con el código de la ronda 1 fallan las de R1-02, R1-03 y R1-04, pero no las de R1-01 y R1-05 (R2-01) |
| `ruff check core tests` | Los mismos 14 avisos previos |
| `python3 tests/vigencia.py` | Los candidatos de la revisión de especificación son de 9d476092af7b, que aplica un apunte LOW y no cambia requisitos ni criterios |
| AC-010, FR-012 y privacidad del diff | Sin campos nuevos en el estado ni cambios de contratos. `orchestration.md` describe los cambios. Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido. Las inestables se guardan en un conjunto de 1000 como máximo y cada fallo se busca en él sin recorrerlo |
| R1-02 | Corregido. Una lista larga de proyectos se resume y un archivo que no cabe no oculta los siguientes |
| R1-03 | Corregido. El motivo del relevo no incluye la enumeración |
| R1-04 | Corregido |
| R1-05 | Corregido. Comprobado con Playwright real |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `tests/test_check_report.py:105`, `tests/test_check_report.py:212` | SPEC-035-NFR-002, SPEC-035-FR-013 | Dos pruebas de regresión pasan también con el código defectuoso de la ronda 1, en contra del principio VIII.1. La de memoria usa 20.000 inestables y un límite de 4 MiB, y el código anterior consumía 2 MiB. La de los espacios añade la regla final de Playwright, que conserva el espacio, y el defecto solo aparece sin regla, con un título de más de 100 columnas. Tampoco hay una prueba que falle si un archivo que no cabe vuelve a ocultar los siguientes | Bajar el límite de memoria o subir el número de inestables hasta que el código anterior falle: con 60.000 consumía 4,2 MiB y el actual, 1 MiB. Quitar la regla en el caso de los espacios. Añadir un caso con un archivo pequeño detrás de uno que no cabe |
| R2-02 | LOW | `core/stream.py:120` | SPEC-035-FR-001 | El resumen de proyectos no distingue el singular ni el caso de un solo proyecto. Con dos proyectos que suman más de 60 caracteres escribe `y 1 proyectos más`, y con uno solo de más de 60, `y 0 proyectos más` | Escribir `y 1 proyecto más` y, con un solo proyecto, recortar el nombre sin añadir nada |
| R2-03 | LOW | `specs/035-fallos-completos/plan.md:49` | SPEC-035-FR-001, SPEC-035-FR-013, SPEC-035-NFR-002 | Tres decisiones de la corrección figuran en `orchestration.md`, pero no en `spec.md` ni en `plan.md`: `UNEXPECTED SUCCESS` cuenta como fallo, la lista larga de proyectos se resume y se guardan 1000 inestables además de las 1000 fallidas. La última tiene una consecuencia sin registrar: por encima de 1000 inestables, algunas cuentan como fallidas si el registro no las presenta en el orden de la lista final. Con 1500 desordenadas y ninguna fallida, el resumen dice «al menos 337» | Registrar las tres en las aclaraciones de `spec.md` o en el diseño de `plan.md`, con el límite de las inestables |

Ninguno impide la aprobación. R2-01 no afecta al comportamiento, que se comprobó por separado, y debe corregirse antes del cierre de la especificación. En R2-03, el límite de 1000 pruebas que fija NFR-002 obliga a perder precisión por encima de esa cifra, igual que con las fallidas, y nunca aprueba una entrega.

### Limitaciones

- NFR-002 se interpreta como un límite de 1000 para cada lista. El consumo es constante, sea cual sea el tamaño del registro.
- Siguen sin comprobarse los registros privados de la suite real que cita el mensaje de cfab5fedefc9. No bloquea la aceptación.
- La repetición de AC-011 y el ensayo de AC-007 corresponden a T002 y T003.

- Veredicto: APPROVED
