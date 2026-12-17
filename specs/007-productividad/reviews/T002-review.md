# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T002 — Consolidar el coste al cerrar la tarea
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto al implementador
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `data-model.md`, `contracts/state.md` y las revisiones vigentes de la especificación y de T001. Contraste con `docs/architecture/state-and-persistence.md`, `docs/reference/api.md` y `docs/guides/spec-driven-development.md`.
- Commit revisado: 4b6c15807084

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check a79050f1b28b..HEAD` | El árbol estaba limpio y el commit coincide con el encargo. Se comprobó el diff de T002 y la aprobación de su dependencia T001. El diff pasa la comprobación de formato. |
| `./custodia test` con raíz y datos temporales | 278 pruebas superadas. Se verificaron la reapertura SDD, la exclusión de vigilancia y auditoría, la edición de un criterio en curso, la corrupción, la recuperación, la rotación de 201 eventos y el tamaño estable tras 1.000 cierres. |
| Ensayo independiente de `GET /api/state` en loopback con reservas y cierres sintéticos | Con dos aprobaciones, 90 minutos activos, pesos 2 y 4 y entrada neta de 3.000 tokens, se obtienen 4 unidades/h, 45 min, 1.500 tokens de entrada y 300 de salida por aprobación. Una de dos aprobaciones llega en la primera QA, con una vuelta a FIX de media. Las dos variantes de cobertura exponen 1/2 global y 0/1 o 1/1 en QA. El descarte vale `null` o 0 %, respectivamente, y el coste por aprobación es `null` cuando faltan aprobaciones. |
| Ensayo independiente de cambios en copias con `Office.execute` y `Office.finish` | Tres revisiones modificaron un archivo versionado en copias desechables y el tercer descarte bloqueó la tarea. Los 30 de 100 tokens forman el 30 % descartado. Los 20 tokens de un FAIL permanecen en la base sin sumarse al descarte. El original conserva su contenido. |
| Ensayo independiente de cierre tardío y recarga | Un cierre anterior se descartó con otra reserva activa de la misma tarea. Tras rotar 201 eventos y reiniciar antes de cerrar esa reserva nueva, quedó una sola sesión medida. La copia persistida carece de `ratios`. |
| Lectura de la reserva, el cierre, la relectura SDD, la migración y la API | Los acumulados se escriben en la misma operación que el estado de la tarea bajo la reserva vigente. Los límites, tipos y sumas se validan. El trabajo anterior a la medición queda fuera de las muestras incompletas de primera QA. Los agregados añaden cifras y un indicador booleano de cobertura de ciclo. El cálculo público no cambia las decisiones, las estadísticas anteriores ni los permisos. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos | — |

### Limitaciones

Para AC-006 se verificó la API. La presentación en escritorio y a 360 px corresponde a T003. Se emplearon repositorios, datos y respuestas sintéticos.

- Veredicto: APPROVED
