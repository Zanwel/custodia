# Revisión · SPEC-032-T004

## Ronda 1 · 2026-12-23

- Especificación: SPEC-032
- Alcance: T004, commit 531a955, con FR-002, FR-003, AC-002 y AC-004 en lo que describen los README
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `README.md`, `README.en.md`, `spec.md`, `plan.md`, `tasks.md` y `reviews/final-review.md` de `specs/032-revision-antes-de-comprobar/`, `docs/architecture/orchestration.md`, `core/office.py` y `tests/test_review_first.py`
- Commit revisado: 3a1607c1d7e1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio, antes de escribir este informe |
| `./custodia test` | 769 pruebas en 169 s, 0 fallos. Incluye la sincronía de secciones y enlaces de los dos README |
| Diff de 531a955 y 3a1607c | Solo cambian un párrafo de cada README y los campos administrativos de T004. Sin código, pruebas ni datos privados |
| Lectura del párrafo frente a `review_first`, `reusable_check`, `note_check`, `check_delivery` y `execute` | Cada frase coincide con el código: umbral de 10 minutos incluido, orden, reutilización durante 24 horas sobre el mismo commit, vuelta al orden habitual tras un fallo y ejecución en la auditoría final |
| Lectura del párrafo frente al ciclo de una tarea, en `docs/architecture/orchestration.md` | Mismo orden, mismas condiciones y mismo ámbito: planes manuales y SDD |
| Comparación de las dos versiones, frase a frase | Describen el mismo orden, con las mismas condiciones y en la misma secuencia |
| Sonda propia con Git real, agente y comprobación simulados y duraciones inyectadas: comprobación corta | Se ejecuta antes y después de la revisión |
| La misma sonda en el umbral | Con 10 minutos exactos, la entrega pasa a QA sin comprobar y el comando se ejecuta una vez tras el dictamen. Con 1 ms menos, se comprueba antes |
| La misma sonda con evidencia larga del mismo commit | Con 23 horas no se repite. Pasadas 24 horas se ejecuta |
| La misma sonda con fallos tras el dictamen | La tarea no se aprueba. Las correcciones se comprueban antes de la revisión hasta que una pasa, y después se vuelve a aplazar |
| La misma sonda con una auditoría y evidencia que sería reutilizable en una revisión ordinaria | El comando se ejecuta |
| Resto de menciones a la comprobación y la revisión en los dos README | Sin contradicciones con el orden nuevo. La introducción resume el proceso sin detallar las excepciones |

El hallazgo R1-01 de la auditoría final queda corregido en los dos README. Se cumple la aceptación de la tarea.

### Hallazgos

Ninguno.

### Limitaciones

- No hubo inferencia real y las duraciones se inyectaron. No bloquea la aceptación, porque la tarea solo cambia documentación.
- Los README resumen «falló o terminó sin resultado» como «un fallo» y no enumeran todas las condiciones de la reutilización. El detalle está en `docs/architecture/orchestration.md`. No bloquea la aceptación.

- Veredicto: APPROVED
