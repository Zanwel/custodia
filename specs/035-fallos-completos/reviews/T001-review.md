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
