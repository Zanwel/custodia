# Revisión · SPEC-009

## Ronda 1 · 2026-12-17

- Especificación: SPEC-009
- Alcance: T002, SPEC-009-FR-003, SPEC-009-FR-004, SPEC-009-NFR-001 y sus criterios asociados.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto del implementador.
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution,workflow,index,qa-policy}.md`, `specs/009-capturas/{spec,plan,tasks,analysis}.md`, `specs/009-capturas/contracts/capturas.md`, `specs/009-capturas/reviews/{spec-review,T001-review}.md`, `docs/README.md`, `docs/development/{setup,testing}.md` y `docs/architecture/orchestration.md`.
- Commit revisado: 7eacbd9ad3f5

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log`, `git diff` y `git diff --check 19a4117..7eacbd9` | Se examinó el commit solicitado con árbol limpio y sin errores de formato. Se comprobó el punto de llamada después de guardar DEV o FIX, fuera del mutex global. Inicialización, REFOCUS, QA, supervisor y documentación quedan fuera de ese punto. El evento respeta el cierre con `_finishing`. Los umbrales de 128 MiB por checkpoint y 2 GiB de almacén, y su deduplicación, conservan el código existente. |
| `./custodia test` con raíz y datos temporales | 260 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_qa_copies.py -k ImageCheckpoints` | Cinco pruebas superadas. En repositorios SHA-1 y SHA-256 se midieron una alta, una actualización y 1024 bytes únicos, con eliminación, renombre, mayúsculas, salto de línea y enlace. El historial de dos commits y un turno vacío conservó el aviso físico separado. Se ejecutaron las pruebas de fallo, formato, plazo sin salida y cancelación de un proceso en curso. |
| Consultas independientes a repositorios temporales con límites reales | 4096 rutas que comparten un blob de un byte dan 4096 altas y un byte lógico. Con 4097 rutas el resultado es incompleto. También es incompleto cuando 2100 rutas largas exceden conjuntamente los 2 MiB de salida. Se comprobó que un cambio de gitlink a archivo regular se cuenta como actualización del archivo. |
| Comparación independiente de DEV y FIX mediante `Office.execute` y `Office.finish`, con agente simulado | Se compararon el caso de control, un fallo de consulta y un límite de salida reducido. Para cada fase coincidieron el SHA, el árbol y el resultado del turno. Los casos incompletos dejaron el aviso fijo. El nombre con salto de línea, el enlace sintético y el texto del fallo quedaron fuera del diagnóstico. El árbol de trabajo quedó limpio. |
| `PYTHONPATH=.:tests python3 tests/test_qa_copies.py ImageCheckpoints` | La ejecución directa falla al encontrar `unittest.main()` antes de la clase nueva. La ejecución por descubrimiento anterior sí la ejecuta. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_qa_copies.py:371` | SPEC-009-AC-003, SPEC-009-AC-004, SPEC-009-AC-006 | El punto de entrada directo del archivo se ejecuta antes de declarar `ImageCheckpoints`. La ejecución directa omite los casos nuevos y falla si se pide esa clase. Se acepta como deuda menor porque la suite y la ejecución focalizada por descubrimiento incluyen los cinco casos. | Mover el bloque `if __name__ == "__main__"` al final del archivo. |

### Limitaciones

Los turnos de comparación usaron un agente simulado. Las consultas y los commits se ejecutaron con Git real en repositorios temporales. No se usó inferencia real. Estas limitaciones no impiden aprobar T002.

- Veredicto: APPROVED
