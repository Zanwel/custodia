# Revisión · SPEC-009

## Ronda 1 · 2026-12-17

- Especificación: SPEC-009
- Alcance: T003, SPEC-009-FR-005, SPEC-009-NFR-001 y sus criterios asociados.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto del implementador.
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution,workflow,index,qa-policy,definition-of-done}.md`, `specs/009-capturas/{spec,plan,tasks,analysis,quickstart}.md`, `specs/009-capturas/reviews/{spec-review,T001-review,T002-review}.md`, `docs/README.md`, `docs/development/{setup,testing,validation}.md`, `docs/architecture/orchestration.md`, ambos README y `CHANGELOG.md`.
- Commit revisado: e878114b5450

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log`, `git diff` y `git diff --check b221ff0..e878114` | Se examinó el commit solicitado con árbol limpio y sin errores de formato. El diff añade documentación y cobertura de adopción. Conserva el código de ejecución, el aislamiento, los contratos y los avisos ya revisados. Ambos README describen el mismo cambio y el registro de versiones cita commits existentes. |
| `./custodia test` con raíz y datos temporales | 261 pruebas superadas. |
| `PYTHONPATH=. python3 -m unittest discover -s tests -p test_qa_copies.py -k CaptureHistory` | Un caso ejecutado. Los generadores se ejecutaron en Bubblewrap. Hubo un evento de imágenes en la variante temporal y tres en el control. La salida distinguió un recurso nuevo, tres cambios de la referencia seguida y el turno final sin commit. |
| `git ls-files`, `git diff-tree`, `git log` y `git count-objects` durante el recorrido, más comparación de los conjuntos de blobs entre checkpoints | Un arnés de revisión ejecutó las consultas antes de que terminara la prueba y clasificó los identificadores de `rev-list --objects` con `git cat-file -t`. Todos los blobs iniciales siguieron alcanzables. La variante temporal sumó únicamente el blob del recurso y el último commit mostró su alta. El control sumó el mismo recurso y tres blobs de la referencia, con una modificación en el último commit. Ningún repositorio siguió `diagnostico.png`. |
| `PYTHONPATH=. python3 tests/test_qa_copies.py ImageCheckpoints` | Cinco pruebas ejecutadas, incluidas las comprobaciones de fallo, límite, parada, rutas adversas y enlaces. El punto de entrada directo ya recoge el grupo y resuelve T002 R1-01. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `docs/architecture/orchestration.md:86`, `specs/009-capturas/quickstart.md:19`, `tests/test_qa_copies.py:538` | SPEC-009-FR-005, SPEC-009-AC-005 | La guía pide ejecutar cuatro consultas en el repositorio sintético y remite al recorrido que elimina ambos repositorios al terminar. Ese recorrido solo imprime recuentos y no muestra las consultas ni ofrece pasos para reproducir los repositorios fuera de la prueba. Para ejecutar la parte manual hizo falta instrumentar la prueba durante la revisión. | Ejecutar y mostrar las consultas dentro del recorrido antes de eliminar los temporales, o documentar una preparación sintética que permita al lector ejecutarlas directamente. Alinear la guía y los resultados esperados con el método elegido. |

### Limitaciones

La comparación usa contenidos sintéticos y repositorios temporales. El hallazgo afecta a la reproducción de las instrucciones publicadas. El arnés de revisión confirmó los resultados técnicos de las consultas.

- Veredicto: CHANGES_REQUESTED
