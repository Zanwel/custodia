# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: revisión de especificación, fases 1 a 6
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `contracts/state.md`, `quickstart.md`, `checklists/requirements.md`, `checklists/riesgos.md` y `analysis.md`. Contraste con `docs/architecture/orchestration.md`, `docs/architecture/telemetry.md`, `docs/architecture/state-and-persistence.md`, `docs/architecture/frontend.md`, `docs/integrations/inference-engines.md` y las guías de pruebas y entorno de desarrollo.
- Commit revisado: 351d13cbae5d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, `git diff --stat baf55a1..HEAD` y `git diff --check baf55a1..HEAD` | Commit solicitado, árbol limpio, cambios limitados a la carpeta y al índice, sin errores de formato. SPEC-006 figura verificada. |
| `./custodia test` con raíz y datos temporales | 253 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_docs.py`, recuentos con `grep -c` y cruce manual | 31 pruebas superadas. Seis FR, un NFR, siete criterios y tres tareas en secuencia, sin referencias huérfanas. La cobertura formal deja las ambigüedades indicadas abajo. |
| Lectura de `core/office.py`, `core/sandbox.py`, `core/telemetry.py`, `core/spec.py`, `tests/test_core.py`, `tests/test_transport.py` y `tests/test_qa_recovery.py` | AC-001 a AC-005 y AC-007 tienen puntos de instrumentación en las copias, los intentos, el cierre de petición y la reserva de turno. Se puede observar QA_DIRTY antes de HALT, distinguir QA_GATE y excluir auditorías. La actualización bajo `_finishing` permite conservar la exclusión de cierres duplicados. |
| Cálculos independientes en Python y prueba de `Stream.feed` con reloj simulado | Se reproducen 10 s residuales, 12/33/15 s interiores, 4 unidades/h, 45 min, 1500/300 tokens, 50 %, una vuelta y 30 % de descarte. Se reprodujo el caso de R1-02. |
| `node --check web/app.js` y lectura de `statsCard`, `tests/panel_reasoning.py` y `tests/panel_reasoning.cjs` | Sintaxis válida. Es viable ampliar el recorrido bilingüe con vistas a 360 px y 1280 px. AC-006 requiere precisar los datos de entrada. |
| Contraste con los once principios y la Definition of Ready | Alcance delimitado, sin nuevos permisos ni dependencias de ejecución. La definición de los escenarios y la comprobación independiente por tarea requieren los ajustes siguientes. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `spec.md:84`, `contracts/state.md:12` y `contracts/state.md:14` | SPEC-007-FR-005, SPEC-007-FR-006, SPEC-007-AC-006 | La cobertura global de salida 1/2 y cero aprobaciones no determinan el guion exigido para el descarte. Con una petición DEV sin salida y una QA con 20 tokens que termina en FAIL, se cumple el Given. La cobertura QA es 1/1 y el contrato da 0 % de descarte. Si falta la salida de QA, da null. | Precisar que falta la salida de una petición QA y qué cobertura se muestra. Comprobar también el caso inverso para preservar el cociente de QA cuando solo falta la salida de DEV. |
| R1-02 | MEDIUM | `plan.md:39`, `core/telemetry.py:236` | SPEC-007-FR-002, SPEC-007-AC-002 | El plan remite a la detección de Stream sin precisar qué fragmento inicia la generación. Un evento inicial de rol con contenido vacío fija `first` aunque todavía no haya texto. También basta una clave de metadatos que empiece por reasoning. Así se puede atribuir a generación la espera real de la respuesta. | Definir qué cuenta como primer fragmento para este indicador y probar un evento vacío o de metadatos antes del primer contenido útil, preservando la telemetría previa. |
| R1-03 | MEDIUM | `tasks.md:17`, `tasks.md:26` y `tasks.md:30` | SPEC-007-FR-002, SPEC-007-FR-006, SPEC-007-AC-002 | T001 pide mostrar los tiempos cuando solo entrega instrumentación. T002 implementa la API, pero FR-006 solo figura en T003, que modifica el panel. Queda ambiguo qué observación permite aprobar cada tarea por separado. | Distinguir la comprobación del registro efímero en T001, la del contrato de estado en T002 y la visual en T003. Vincular FR-006 y la comprobación de cobertura de la API a T002. |

### Limitaciones

El commit contiene la propuesta. Las pruebas de productividad y el recorrido ampliado de navegador se crearán en las tareas. Node tampoco resolvió el módulo Playwright en el entorno actual. Estas limitaciones no bloquean la revisión de diseño. Se deberá comprobar el recorrido en la fase de implementación. No se usaron motores reales ni datos privados.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-17

- Especificación: SPEC-007
- Alcance: revisión de especificación, fases 1 a 6 y resolución de los tres hallazgos previos
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto independiente del autor, mismo revisor de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `contracts/state.md`, `quickstart.md`, `checklists/requirements.md`, `checklists/riesgos.md`, `analysis.md` y la ronda 1 de `reviews/spec-review.md`.
- Commit revisado: 960e74b0a718

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15`, `git diff --check 351d13cbae5d..HEAD` y comparación entre rondas | Commit solicitado, árbol limpio al inicio, sin errores de formato. Los artefactos de SPEC-007 coinciden con los de 1d15f1d. La normativa, el código, las pruebas y la documentación técnica revisados en la primera ronda no cambiaron. Las propuestas posteriores quedan fuera de esta revisión. |
| `./custodia test` con raíz y datos temporales | 253 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_docs.py`, recuentos con `grep -c`, cruce de tareas y `node --check web/app.js` | 31 pruebas documentales superadas y sintaxis válida. Los siete requisitos y siete criterios tienen cobertura en las tres tareas. La dependencia SPEC-006 sigue verificada. |
| Cálculos independientes en Python de AC-001 a AC-006 y lectura de `Stream.feed` con una prueba de reloj simulado | Se reproducen tiempos y cocientes. Las dos variantes de AC-006 arrojan cobertura global 1/2 y cobertura QA 0/1 y 1/1 respectivamente. El descarte queda indefinido en la primera y vale 0 % en la segunda. El contenido vacío activa la medición antigua, lo que justifica medir aparte el primer delta útil. |
| Contraste con AC-007, la constitución y la Definition of Ready | El diseño mantiene la reserva de turno, la persistencia atómica y los límites de datos. Se prevén pruebas de duplicados, reinicio, rotación y corrupción. El alcance y las autorizaciones se mantienen. |

### Hallazgos

- R1-01 corregido. AC-006 y `contracts/state.md` separan la cobertura global de la de QA y especifican las dos distribuciones de datos ausentes.
- R1-02 corregido. El plan define el primer delta útil y conserva la detección de velocidades. AC-002 y T001 incluyen los eventos vacíos y los metadatos previos.
- R1-03 corregido. T001 comprueba el registro efímero, T002 vincula FR-006 y AC-006 al estado público y T003 verifica ambas variantes en la vista bilingüe.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos nuevos | — |

### Limitaciones

La aprobación cubre el diseño. Las pruebas específicas y el recorrido ampliado en navegador corresponden a la implementación y aún no existen en el commit. Esto no bloquea la revisión de especificación. No se usaron inferencia real ni datos privados.

- Veredicto: APPROVED
