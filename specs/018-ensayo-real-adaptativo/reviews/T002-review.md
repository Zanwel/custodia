# Revisión · SPEC-018

## Ronda 1 · 2026-12-21

- Especificación: SPEC-018
- Alcance: T002 (resumir, decidir y reanudar)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/spec.md`, `plan.md`, `tasks.md`, `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`, `docs/development/testing.md`
- Commit revisado: bbaba0212a52

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es bbaba0212a52 y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_adaptive_trial.py` | 34 pruebas, OK |
| `./custodia test` | 525 pruebas, OK (1 omitida) |
| `PYTHONPATH=. python3 tests/adaptive_trial.py --simulate` | 27 planes terminados, código 0. Informe sin rutas, sesiones, recibos ni código |
| Lectura de `compare`, `vote`, `summarize`, `observed` | La regla reproduce los ocho resultados de AC-002 (las pruebas `Rule` los cubren). Los tríos con peso correcto 0 votan según el plan. Un escenario sin subidas se informa como límite. La primera subida por un rechazo se cuenta |
| Lectura de `entry`, `run_local`, `main` | Entorno no temporal, motor ocupado, perfil sin `low`, `high` o `xhigh` y oráculo que falla con la referencia se rechazan antes de reservar. `--local` sin `--run` no ejecuta nada |
| Lectura de `fingerprint`, `load`, `conduct` | Estado con huella, validación de filas y escritura atómica. Un estado ajeno o dañado se conserva. La reanudación no repite planes guardados |
| Lectura de `report` y `from_row` | Se reconstruye solo con campos numéricos y nombres conocidos; los campos desconocidos se descartan |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/adaptive_trial.py` (`summarize`, `report`) | SPEC-018-FR-003, SPEC-018-AC-004 | `summarize` calcula cierres (bloqueos), relevos y consumo de los planes sin completar, pero `report` no los publica. Tampoco muestra el peso aprobado en plazo ni la cobertura de tokens, y el consumo de un escenario sin completar solo aparece mezclado en el coste por nivel. FR-003 exige registrarlos por variante y escenario, el plan pide informar aparte el consumo de un plan sin completar, y T003 publica solo lo que genera `report`. Los datos están en las filas guardadas, pero no en el registro de validación | Añadir al informe columnas o líneas por escenario y variante con bloqueos y otros cierres, relevos, peso aprobado, cobertura de tokens y consumo (tiempo y tokens) de los planes sin completar, con una prueba que lo compruebe |

### Limitaciones

El modo real no se ejecutó (requiere autorización expresa, tarea T003). La simulación valida el mecanismo, no la calidad de un motor real. No se ejercitó Bubblewrap más allá de lo que cubre la suite.

- Veredicto: CHANGES_REQUESTED
