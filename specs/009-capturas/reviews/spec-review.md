# Revisión · SPEC-009

## Ronda 1 · 2026-12-17

- Especificación: SPEC-009
- Alcance: artefactos de las fases 1 a 6 y condiciones para iniciar la implementación
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `specs/009-capturas/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `research.md`, `contracts/capturas.md`, `quickstart.md`, `checklists/requirements.md` y `checklists/riesgos.md` de la misma carpeta. También `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/index.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `docs/architecture/orchestration.md`, `docs/architecture/sandbox-and-security.md` y `docs/reference/agent-environment.md`.
- Commit revisado: 960e74b0a718

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, `git diff --stat e6d5baa HEAD` y `git diff --check e6d5baa HEAD` | Árbol limpio al inicio. Solo cambian la propuesta y el índice. Sin errores de formato. La revisión concurrente de SPEC-007 queda fuera del alcance. |
| `./custodia test` y `python3 -m unittest discover -s tests -p test_docs.py` con raíz y datos temporales | 253 y 31 pruebas superadas, respectivamente. |
| Recuento con `grep -c`, contraste de criterios, tareas, dependencias y referencias de SPEC-006 | Los cinco requisitos funcionales y el no funcional tienen criterio y tarea. Seis criterios, tres tareas en secuencia y dependencia verificada. Las cifras de crecimiento corresponden a observaciones previas. |
| Lectura de `core/sandbox.py`, `core/office.py`, `core/spec.py`, `core/common.py` y pruebas de transporte, ciclo y copias | El entorno comparte constructor y separa los temporales. La rama ordinaria de DEV y FIX permite medir después del checkpoint y registrar el resumen junto al evento sin tocar los umbrales de crecimiento. La lectura visual presenta el problema R1-01. |
| OpenCode en Bubblewrap con `sandbox.invoke`, visión habilitada y servidor simulado de `tests/test_transport.py` en loopback | La herramienta `shell` creó un PNG sintético de 68 bytes en `/tmp/custodia-capturas` y confirmó su tamaño. La herramienta `read` devolvió `permission.rejected` por `external_directory`. Con el mismo PNG en una carpeta nueva de la copia de prueba bajo `/work`, el modelo recibió una imagen. |
| `git diff-tree` y `git cat-file --batch-check` sobre árboles sintéticos en repositorios SHA-1 y SHA-256 | En ambos casos se observó un alta y una modificación con un único blob de 1024 bytes. Se diferenciaron el enlace, el borrado y el archivo de código incluso con salto de línea y mayúsculas en el nombre de la imagen. |
| `PYTHONPATH=. python3 -m unittest discover -s tests -p test_qa_copies.py -k CaptureHistory` | Cero casos en este commit. T003 prevé incorporar la clase durante la implementación. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md:37`, `tasks.md:18`, `core/sandbox.py:330`, `core/office.py:564` | SPEC-009-FR-001, SPEC-009-FR-002, SPEC-009-AC-001, SPEC-009-AC-002 | El plan exige conservar la inspección visual. OpenCode deniega la lectura de la imagen en el destino propuesto. Tres escrituras aisladas y la lectura desde shell pueden pasar aunque el modelo con visión nunca reciba la captura. | Precisar en el diseño y en T001 cómo examinar la captura con los permisos vigentes. Una opción es una copia auxiliar de nombre exclusivo solo en la copia desechable de QA, sin tocar referencias ni el original. Exigir una prueba de transporte con visión y modelo simulado que compruebe la recepción efectiva de la imagen y la integridad del repositorio. |
| R1-02 | LOW | `quickstart.md:15` | SPEC-009-AC-001, SPEC-009-AC-003, SPEC-009-AC-006 | El resultado esperado atribuye a la comprobación manual escenarios que sus pasos no reproducen, entre ellos los blobs compartidos de 1024 bytes y los fallos de consulta. | Delimitar qué evidencia aporta el recorrido de adopción y remitir a los casos complementarios de T001 y T002 para los criterios restantes. |

### Limitaciones

Se evaluó la viabilidad del diseño con datos sintéticos, sin inferencia real. La falta de las pruebas futuras de T001 a T003 corresponde a la fase y no bloquea la revisión. R1-01 impide dar por resuelta la lectura visual antes de implementar.

- Veredicto: CHANGES_REQUESTED
