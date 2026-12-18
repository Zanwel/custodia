# Revisión · SPEC-012

## Ronda 1 · 2026-12-18

- Especificación: SPEC-012
- Alcance: T002, commit `d48589d7ced8`, corrección de R1-01 de `reviews/final-review.md`, FR-002, FR-004, NFR-001, AC-001, AC-002 y AC-004
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo, independiente de la implementación
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/012-disponibilidad-motor/` (tareas y auditoría final), `docs/development/testing.md`, `docs/development/validation.md`, `tests/live_engine.py` y `tests/test_live_engine.py`
- Commit revisado: d48589d7ced8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y `git diff d48589d HEAD` | HEAD es `1065458`. La única diferencia con el commit revisado es `tasks.md` (solicitud de QA). Código, pruebas y documentación coinciden con `d48589d7ced8`. Árbol limpio. |
| Lectura de `read_chunks` y de `busy` | Cada línea de tamaño se lee con límite de 128 bytes y exige hexadecimal más CRLF. Se exigen los datos completos, el CRLF del fragmento y el fragmento final cero con su CRLF y la línea vacía. Extensiones, cabeceras finales, tamaños inválidos, exceso de 512 KiB (datos y delimitadores) y lecturas cortas devuelven `None`, es decir, ocupación desconocida. Se conservan `valid_framing` y el tratamiento de actividad y cola de T001. |
| Sondeo independiente con socket crudo (hogar, raíz y datos temporales) | Cuerpo completo de dos fragmentos con cola 1: `True`. Con solo actividad 0: `False`. Todos los cortes posibles (cada longitud de prefijo, tras el primer fragmento) de ambas respuestas devolvieron `None`, incluidos el corte tras el primer cero del tamaño y el corte antes del delimitador final. Cabecera final, extensión de fragmento y bloqueo con retraso: `None`. Sin fugas. |
| `python3 -m unittest discover -s tests -p test_live_engine.py` y `... test_review_cost.py` | Pasaron 12 y 45 pruebas. Las regresiones cubren el control libre, el corte en el cero y antes del delimitador final en las tres entradas con solo GET al catálogo y a métricas, y los fragmentos inválidos o excesivos. |
| `python3 tests/live_review.py --simulate` y la misma ejecución en un worktree de `44d0d85` | Código 0 y mismo SHA-256 de la salida. |
| `./custodia test` | Pasaron las 371 pruebas. |
| Documentación | `testing.md` y `validation.md` describen el alcance de la lectura (hasta 126 dígitos, sin extensiones ni cabeceras finales) de forma coherente con el código. |
| NFR-001 y principios III y IV | Solo lectura en loopback, sin redirecciones ni credenciales, con límites de tamaño y de espera. Sin cambios en el panel, Bubblewrap ni los permisos. |

### Hallazgos

Sin hallazgos. R1-01 de la auditoría final queda corregido: el corte reproducido ya cierra las tres entradas por ocupación desconocida y no se reserva trabajo ni se sustituyen informes.

### Limitaciones

Solo dobles de loopback y datos temporales. No se consultó el motor del operador ni se ejecutó inferencia real, conforme a la tarea. La lectura libre sigue siendo puntual. No bloquea la aceptación.

- Veredicto: APPROVED
