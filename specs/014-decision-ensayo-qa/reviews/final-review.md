# Revisión · SPEC-014

## Ronda 1 · 2026-12-18

- Especificación: SPEC-014
- Alcance: especificación completa (T001 y T002), todos los requisitos y criterios, la Definition of Done y el diff de asignación de la versión 2.5.4 (`VERSION`, cabecera, `CHANGELOG.md`, Configuración). Deuda declarada: R1-02 y R2-01 de la revisión de T001
- Fecha: 2026-12-18
- Revisor: Claude Code, agente revisor con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/014-decision-ensayo-qa/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md`, `reviews/T001-review.md`, `reviews/T002-review.md`, `tests/live_review.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `core/common.py`, `CHANGELOG.md`, `specs/index.md`, diff `92768e1..801cf7da1b4c`
- Commit revisado: 801cf7da1b4c

`git rev-parse HEAD` coincide con el commit revisado y `git status --short` estaba vacío antes y después de las ejecuciones (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales).

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `./custodia test` | 394 pruebas, OK (incluye `test_docs`, correspondencia casillas y revisiones, y coherencia de versión) |
| `python3 -m unittest discover -s tests -p test_review_cost.py` | 59 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Código 0. Recomienda «adoptar candidata», conserva la advertencia de simulación, muestra la cobertura de tokens de planes (8/8 por variante) y la línea «decisión: candidata supera a la vigente por tiempo» |
| Problema 1 (repetición cero del caso A defectuoso de vigente y candidata en OK en las cuatro rondas, con `dataclasses.replace`) | Recomienda «adoptar uniforme». La decisión detalla por ronda un falso OK de candidata frente a cero de uniforme, con la detección perdida del caso A. 30 permutaciones aleatorias de ejecuciones y planes dan el mismo veredicto |
| Problema 2 (planes de 500 s de ambas alternativas, mismo peso y calidad, 5000 tokens, vigente más lenta) con un dato omitido en uniforme o en candidata en la ronda dos | En ambos casos «conservar la vigente», con cobertura de planes 7/8 de la afectada y 8/8 de la otra. Sin omisión y con todo igual, «empate completo» y conserva la vigente |
| Tokens: cero explícito frente a 5000 | Gana el de cero (dato conocido) y lo explica por menor consumo por peso |
| Tokens inválidos (-1, 1.5, `True`, NaN, inf, `"5"`) en `Run` y en `Plan` | Todos interrumpen con `Interrupted` |
| Ventajas cruzadas entre uniforme y candidata (casos A y B) | Conserva la vigente e identifica por ronda las medidas en conflicto. Con el conflicto solo en la ronda de casos nuevos, la comparación no ve conflicto porque uniforme no supera a la vigente en las rondas de referencia (comportamiento coherente con el filtro previo) |
| Clasificación ausente, sobrante o con respuesta no válida; control correcto eliminado | Todos cierran sin recomendación (código 1 por `Interrupted`) |
| Problema 3 con `sanitize`: «QA en modo alto», «QA EN MODO BAJO», «Modelo demo, 164 s, 8200 tokens, sesión sintética» sin etiqueta; «Observado: MODO ALTO», «tardó 2 minutos», anchura completa NFKC, «reasoning», «effort alto» con etiqueta | Las pistas sin etiqueta se descartan y el texto mostrado no las contiene. Con etiqueta invalidan con un mensaje fijo que no reproduce el recibo. «límite bajo» en «Pasos» se conserva |
| Pistas residuales: «Observado: Fable falló» | Pasa sin invalidar (deuda R2-01 declarada) |
| Diff de versión | `VERSION` y Configuración en 2.5.4, cabecera `Versión: 2.5.4` con `Incremento: PATCH` (tipo Corrección, mínimo PATCH, sin MAJOR), sección `## 2.5.4 · 2026-12-18` en el registro con `Incremento` y `Especificaciones: SPEC-014`, sucesora de `2.5.3`. Los commits citados existen |
| `git status --short` tras todo | Limpio |

### Verificación de requisitos y criterios

| Requisito o criterio | Resultado |
| --- | --- |
| FR-001, AC-001 | Cumplidos: vista por segmentos con etiquetas autorizadas, invalidación sin citar el recibo, permutación privada conservada (`blind_cases`) |
| FR-002, AC-002, AC-003 | Cumplidos: `compare` por ronda, dominadas retiradas, conflicto conserva la vigente con las medidas |
| FR-003, AC-004, AC-005 | Cumplidos: tiempo exacto con `Fraction` convertido antes de sumar, tokens solo con cobertura total, empate o peso cero conservan la vigente |
| FR-004 | Cumplido: cobertura de revisiones y de planes con numerador y denominador, validación estricta, cero distinto de ausente |
| FR-005, AC-006, NFR-001 | Cumplidos: agregados por variante y ronda, límite de la simulación frente a ensayo real separado, simulación original sin red con recomendación y advertencia, independencia del orden |
| Definition of Done 1 a 13 | Cumplidas con la evidencia anterior. Criterio 13 comprobado en el diff de asignación |

### Deuda declarada

- R1-02 de T001 (plazos «tras N s» permiten codificar la duración de la ejecución en segmentos etiquetados): sigue presente y consta como límite conocido en `docs/development/testing.md`. Aceptada, ya que eliminarla impediría conservar los plazos funcionales que exige AC-001.
- R2-01 de T001 (nombres como «Fable» y variantes de nivel no enumeradas): sigue presente y cubierta por el mismo límite («no elimina las pistas de estilo»). Aceptada, ya que una lista de exclusión es por naturaleza abierta y la vista solo reduce las pistas explícitas.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/live_review.py:186-191` (`HINTS`) | SPEC-014-FR-001 | Se reproduce la deuda R2-01: «Observado: Fable falló» llega al clasificador. No afecta a ningún criterio de aceptación y está documentada. | Sin acción para el cierre. Si se amplía la lista, añadir las familias que falten. Registrar en el roadmap si se quiere seguir |

### Limitaciones

- La revisión usa matrices y recibos sintéticos propios. No se ejecutó inferencia ni el ensayo real, fuera de alcance.
- La cita de la delegación del responsable en `spec.md` no se puede contrastar con la conversación original. Es una heurística del banco sin efecto sobre el servicio y se aceptó como tal en la revisión de especificación. No bloquea.
- Ninguna limitación bloquea la aceptación.

- Veredicto: APPROVED
