# Revisión · SPEC-013

## Ronda 1 · 2026-12-18

- Especificación: SPEC-013
- Alcance: auditoría final de la especificación completa (T001, T002 y T003), todos los requisitos y criterios, la Definition of Done y el diff de asignación de la versión 2.5.5
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/` (`spec.md`, `plan.md`, `tasks.md`, `reviews/`), `tests/live_evidence.py`, `tests/live.py`, `tests/live_queue.py`, `tests/test_live_evidence.py`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `CHANGELOG.md`, `core/common.py`, `specs/index.md`
- Commit revisado: 4da8fbc05d99

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD 4da8fbc05d99 y árbol limpio; se revisa sin worktree |
| `./custodia test` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 412 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_evidence.py` | 18 pruebas, OK |
| `python3 tests/live_review.py --simulate` (entorno temporal) | Código 0 |
| `count_cases` con proyectos propios en Bubblewrap: un método y tres funciones libres | 1 caso con éxito; `require_cases` falla («ejecutó 1 casos») |
| Ídem: tres casos válidos y uno omitido | 3 casos; falla |
| Ídem: cuatro casos distintos | 4 casos; pasa |
| Ídem: tres casos y un fallo esperado | 3 casos; falla (el fallo esperado no cuenta) |
| Ídem: un caso con cuatro `subTest` | 1 caso; falla (las repeticiones no suman) |
| Ídem: cuatro casos y `os._exit(0)` antes de imprimir el resultado | Inconcluso, `Failure`; no se deduce éxito |
| Lectura de `Queue` en `tests/test_live_evidence.py` | Usa `Office.finish` real mediante `LiveOffice`: primer dictamen `QA_GATE` seguido de FIX y OK no acredita rechazo y informa de dos comprobaciones fallidas; un intento sin dictamen seguido de `FAIL` sí lo acredita; un resultado no aplicado o de otro checkpoint no cuenta |
| `tests/live_queue.py` `main` con oficina simulada (`Entry`) | `FAIL`: éxito con informe y `review.rejected`; `QA_GATE`: `Failure` «Falso OK», sin informe; sesión compartida: `Failure`, sin informe |
| `live_queue.main(evidence=None)` con un `Office` que lanza una excepción con texto y ruta | `Failure` «fallo técnico · error: RuntimeError» sin el texto ni la ruta. Corrige R1-01 de T003 |
| `Closing` (plazo, turnos, bloqueo, dictamen ausente, aceptación, error técnico) y lectura de `diagnose` | Seis causas con etiquetas distintas, código 1, informes escritos solo tras el diagnóstico (el anterior se conserva) y diagnóstico sin notas ni sesiones |
| Diff de asignación (4da8fbc) | `core/common.py` `VERSION = "2.5.5"`; cabecera `Versión: 2.5.5`; `CHANGELOG.md` con sección `## 2.5.5 · 2026-12-18`, `Incremento: PATCH` y `Especificaciones: SPEC-013`; Configuración `2.5.5`; coherentes con la sección anterior `2.5.4` y con el tipo Corrección (PATCH). Los commits citados en el registro existen |
| Definition of Done, 13 criterios | Cumplidos: tareas `[x]` con revisión APPROVED, sin CRITICAL ni HIGH, documentación y versión coherentes, commits locales, límites documentados. El criterio 9 queda acreditado por este veredicto |
| Garantías y privacidad (III y IV) | El recuento se ejecuta solo en Bubblewrap con identificador aleatorio que impide falsificarlo por salida; las pruebas y la evidencia usan datos sintéticos; sin motor ni red |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/live_evidence.py` (`COUNTER`) | SPEC-013-NFR-001 | Deuda declarada en `testing.md`: el recuento ejecuta el código del proyecto en el mismo proceso que el contador, de modo que un proyecto hostil podría falsearlo. Está justificada, porque los proyectos son sintéticos y el responsable de la prueba controla el modelo simulado, y el límite consta en la documentación. | Ninguna ahora. Si las pruebas pasan a proyectos no confiables, ejecutar el descubrimiento en un proceso separado de la contabilidad. |
| R1-02 | LOW | `tests/live_evidence.py` (`diagnose`) | SPEC-013-FR-004 | Deuda declarada en T003 (R1-02): la distinción entre rechazo de aceptación y bloqueo depende del último resultado registrado, que en la cola puede pertenecer a otro proyecto. Justificada, porque coincide con el orden de decisión de la sección de aclaraciones y cubre los escenarios del criterio AC-005. | Opcional: filtrar por proyecto bloqueado o documentar la heurística. |

El hallazgo R1-01 de T003 (`evidence=None` explícito) queda corregido por 4da8fbc, comprobado por reproducción.

### Limitaciones

No se ejecutó inferencia real, `live` ni `live-queue` con motor, y no se midieron el plazo de 720 s ni los cinco turnos con un modelo real; las pruebas de ambos recorridos usan dobles de `Office`, reloj y motor, como declara el registro de validación. No se reprodujo el falso OK con un modelo simulado de extremo a extremo en `live-queue`; se acreditó con `Office.finish` real y con `main` simulado. Ninguno de los hallazgos bloquea la aceptación: FR-001 a FR-004, NFR-001 y AC-001 a AC-005 se cumplen.

- Veredicto: APPROVED
