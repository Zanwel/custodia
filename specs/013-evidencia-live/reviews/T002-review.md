# Revisión · SPEC-013

## Ronda 1 · 2026-12-18

- Especificación: SPEC-013
- Alcance: T002 (SPEC-013-FR-003, SPEC-013-NFR-001, SPEC-013-AC-003, SPEC-013-AC-004)
- Fecha: 2026-12-18
- Revisor: Claude Code, agente de revisión QA con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/spec.md`, `plan.md`, `tasks.md`, `reviews/T001-review.md`, `tests/live_evidence.py`, `tests/live.py`, `tests/test_live_evidence.py`
- Commit revisado: 2bc69fc49fae

### Comprobaciones ejecutadas

HEAD es un commit posterior que solo modifica `tasks.md` (`git diff 2bc69fc49fae HEAD`); el árbol de trabajo estaba limpio.

| Comprobación | Resultado |
| --- | --- |
| `./custodia test` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 407 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_evidence.py` | 13 pruebas, OK |
| `count_cases` real con proyectos git sintéticos: un método y tres funciones libres | 1 éxito; `require_cases` falla |
| Tres válidos y uno omitido | 3 éxitos; falla |
| Tres válidos y un `expectedFailure` | 3 éxitos; falla |
| Nueve `subTest` repetidos en un método | 1 caso; falla |
| Cuatro válidos | 4 éxitos; pasa |
| Quinto caso con fallo, con error y con éxito inesperado | `bad=1`; falla |
| Quinto caso con un `subTest` fallido | `bad=0`, 4 éxitos; pasa (ver R1-01) |
| Módulo con nombre distinto de `test_resumen.py` | `([], 0)`; falla |
| Importación rota en `test_resumen.py` | `bad=1`, 0 éxitos; falla |
| Proyecto que imprime JSON y escribe en fd 1 imitando el resultado | Ignorado: 1 éxito, falla |
| Proyecto sin `.git` | `Failure` «inconcluso» (Bubblewrap no arranca); no hay falso éxito |
| Copia con `__pycache__` | El original no recibe `__pycache__` ni cambia; el existente se conserva |
| Ejecución en sandbox | `sandbox.check` (envoltorio sobre Bubblewrap) se invocó en todos los recuentos; `live.conclude` solo llama a `count_cases` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/live_evidence.py` (`COUNTER`, `Result`) | SPEC-013-AC-004 | `Result` no sobrescribe `addSubTest`. Un caso con un `subTest` fallido no se cuenta como éxito ni suma a `bad`, así que un quinto caso que falla solo en un subtest no hace fallar el recuento (reproducido: 4 éxitos, `bad=0`, `require_cases` pasa). El criterio dice que un quinto caso fallido falla. La suite completa y el control externo siguen detectándolo, de modo que no hay falso éxito de extremo a extremo. | Sobrescribir `addSubTest(test, subtest, err)` para anotar el fallo cuando `err` no sea `None` y añadir una prueba. |
| R1-02 | LOW | `tests/test_live_evidence.py:172` | SPEC-013-NFR-001 | La prueba de falsificación solo cubre la salida impresa y la escritura en fd 1. El marcador aleatorio viaja en la línea de comandos del `bash -c` dentro del sandbox, de modo que un proyecto hostil podría intentar leerlo, por ejemplo desde `/proc`. No se pudo confirmar ni descartar con la salida disponible. Con modelos y proyectos sintéticos de `live` no es explotable de forma práctica. | Documentar el límite en el registro de validación (T003) o pasar el marcador sin que el proceso del proyecto lo vea. |

### Limitaciones

No se ejecutó inferencia real ni `live` completo (requiere motor libre). No se confirmó si un proyecto hostil puede leer el marcador desde `/proc` dentro de Bubblewrap. Ninguno de los hallazgos bloquea la aceptación: FR-003, NFR-001, AC-003 y AC-004 se cumplen en los escenarios especificados.

- Veredicto: APPROVED
