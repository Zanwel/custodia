# Revisión · SPEC-026

## Ronda 1 · 2026-12-22

- Especificación: SPEC-026
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/026-reloj-reciente/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 6612c385421d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `6612c385421d…`, árbol limpio |
| `./custodia test` en el commit revisado | 625 pruebas, OK |
| Lectura de `core/sandbox.py:193-240` y `:776-855` y búsqueda de `resumed` y `last_request` en `core/` | Confirmado el problema. `resumed` solo se usa en `__init__`, `follow` y `check`, y `last_request` solo recibe valores de `time.monotonic()` en `core/` |
| Registro de la integración continua de d5b8125 | En Python 3.11 y 3.14 solo falla `test_watchdog_tool_is_alive`, con `Fault not raised`, de 625 pruebas |
| Prototipo del diseño y de la prueba de AC-001 en worktrees temporales, ya retirados | La prueba falla con el valor `0` y pasa con `float("-inf")` |
| Suite con esa prueba y `time.monotonic` sustituido para empezar en 300 s | Con `0` fallan `test_watchdog_tool_is_alive` y la prueba nueva. Con el diseño, 626 pruebas, OK |
| Suite con el diseño y el reloj sustituido para empezar en 1 s y en 3.000 s | 626 pruebas, OK en ambos casos |
| Suite en un espacio de nombres de tiempo con el reloj monótono en 300 s, que también afecta a los subprocesos | Con `0` fallan las mismas dos pruebas. Con el diseño, 626 pruebas, OK |
| Diseño con la asignación de `follow` anulada y `LongWaits` | Falla: las pruebas de SPEC-025 protegen el invariante posterior a una espera |
| `python3 tests/release_notes.py --ref origin/main versiones` y lectura de `docs/development/release-process.md` | La etiqueta de 2.10.0 corresponde al commit que verificó SPEC-025, d5b8125 (R1-01) |
| Cobertura, formato, incremento, constitución y Definition of Ready | 2 requisitos, 2 criterios y 1 tarea enlazados. `PATCH` es el mínimo de una Corrección. No se necesita autorización para implementar. Los criterios 1 a 11 y 13 se cumplen, y el 12 lo resuelve este veredicto |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `spec.md:23` | — | La motivación dice que sin la integración continua en verde no se puede publicar la release de 2.10.0. La guía de publicación no impone esa condición, y la etiqueta de 2.10.0 apunta a d5b8125, cuya ejecución seguirá en rojo después de esta corrección. Lo que tendrá la integración en verde es la versión `PATCH` que se asigne a SPEC-026 | Precisar la motivación. Es opcional: no afecta a requisitos ni criterios |
| R1-02 | LOW | `tasks.md:18`; `plan.md`, «Estrategia de pruebas» | SPEC-026-FR-001 | La validación con el reloj desplazado a 300 segundos no indica la orden, así que otro agente tiene que inventar el método. Sustituir `time.monotonic` en el proceso no alcanza a los subprocesos | Anotar en las evidencias del commit de T001 la orden usada. `unshare -U --map-current-user -T --monotonic=-N --fork`, con N igual a los segundos de encendido menos 300, desplaza también los subprocesos |

Ambos hallazgos se aceptan sin otra ronda: no cambian el diseño ni impiden verificar los criterios, que usan un reloj simulado.

### Limitaciones

- La corrección solo se puede comprobar en la integración continua después de un envío autorizado, como recoge AN-01. No bloquea: el fallo se reproduce en local con las mismas pruebas afectadas.
- Las ejecuciones en worktrees temporales omitieron `test_display`, porque la pantalla virtual no está preparada en ellos. La ejecución en el repositorio no omitió ninguna prueba.

- Veredicto: APPROVED
