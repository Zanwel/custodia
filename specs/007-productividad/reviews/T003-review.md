# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T003 — Presentar los resultados en Seguimiento
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto al implementador
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `data-model.md`, `contracts/state.md`, `quickstart.md` y las revisiones vigentes de la especificación, T001 y T002. Contraste con `docs/architecture/frontend.md` y `docs/development/validation.md`.
- Commit revisado: 9730dd8c2046

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check 4b6c15807084..HEAD` | Árbol limpio al inicio, commit solicitado y diff sin errores de formato. T002 figura verificada. |
| `./custodia test` con raíz y datos temporales | 278 pruebas superadas. |
| `node --check web/app.js` | Sintaxis válida. |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con datos temporales y Chromium 149.0.7827.55 | Seguimiento pasó en español e inglés a 360 y 1280 px. La parte de razonamiento del recorrido también pasó a 320 y 390 px en ambos idiomas. |
| Criterios AC-001 a AC-005 del recorrido de Chromium | En QA se ven 100 s activos, 10 s de copia, 60 s de agente, 15 s de comprobación, 5 s de repetición, 10 s restantes y dos intentos. El desglose interior muestra 12, 33 y 15 s. Se verificaron el inicio del periodo, 4 unidades/h, 45 min, 1.500 y 300 tokens por aprobación, 50 % (1/2), una vuelta por aprobación y 30 % de descarte. Dos aprobaciones permanecen visibles tras refrescar. |
| Criterio AC-006 y estados de conexión del recorrido de Chromium | Cobertura de salida global 1/2 en ambos casos. En QA se muestran 0/1 y un guion en el primer caso, y 1/1 y 0 % en el segundo. Los costes sin aprobaciones aparecen como guiones. La vista recuperó sus valores tras la carga inicial y el 503 simulado. No hubo desbordamiento ni excepciones de página. Los errores de consola correspondieron al fallo inducido. |
| Ensayo independiente de Chromium con un proyecto SDD y otro de vigilancia, a 360 y 1280 px | Se cambió el idioma desde el menú real de la ficha. Se observaron separadores decimales locales, 0,02 s o 0.02 s en corrección, 0,01 s o 0.01 s en espera QA y un guion en DEV con cobertura temporal 1/2. Los rótulos y valores permanecieron dentro de sus filas y la consola quedó limpia. Vigilancia carece de bloque de productividad. |
| Lectura del diff, `productivityStats`, `statsCard` y las reglas de la vista | El bloque consume los cierres de la API. Formatea y escapa los valores dinámicos y conserva el cálculo de cobertura por fase. La presentación agrega texto y estilos locales. No introduce acciones, permisos, dependencias de ejecución ni escrituras. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos | — |

### Limitaciones

La validación usó proyectos y respuestas sintéticos. Los mensajes globales de carga y pérdida de conexión se presentan en español en ambos idiomas. Se verificó la traducción de los indicadores y estados vacíos de productividad.

- Veredicto: APPROVED
