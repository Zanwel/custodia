# Revisión · SPEC-016

## Ronda 1 · 2026-12-21

- Especificación: SPEC-016
- Alcance: auditoría final de la especificación completa (T001 a T006 y la versión 2.9.1)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/016-segunda-ronda-ensayo-qa/` (`spec.md`, `plan.md`, `tasks.md`, `quickstart.md` y `reviews/`), `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `docs/development/validation.md`, `specs/008-revision-eficiente/contracts/ensayo.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md` y `specs/index.md`, además de la normativa (`AGENTS.md`, constitución, flujo de trabajo, política de QA y Definition of Done)
- Commit revisado: dec16b429b12

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es dec16b429b12 y el árbol está limpio |
| Diff de los commits de la especificación | Leídos `51e38a8`, `61ba3ef` (T001), `5108af4` (T002), `738e03b`, `948006e` (T003), `610e0b5` (T004), `202ba1e` (T005), `2af03b8` (T006) y `dec16b4` (convergencia). `git diff main...dec16b4` solo cambia la versión, `CHANGELOG.md`, el registro de validación, los artefactos SDD y el índice: el código ya está en `main` desde 2.7.0 |
| `./custodia test` con datos temporales | 582 pruebas OK, 1 omitida |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 71 pruebas OK |
| `python3 -m unittest discover -s tests -p test_review_cost.py` | 62 pruebas OK |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` | Código 0. Informa «presentables entre rechazos de defectuosas: vigente 60/60, uniforme 60/60, candidata 60/60» |
| `python3 tests/vigencia.py` | Código 1 con candidatos para T001 a T006 y spec-review. Revisados a mano: ver R1-01 y la evaluación de vigencia |
| FR-001 y FR-002 (lectura de `NOTE`, `canonical` y `sanitize`, y sondeo propio con siete notas sintéticas) | El encargo exige las cuatro etiquetas de una frase sin identificadores, rutas, versiones ni duraciones. El recibo conserva solo la primera frase de cada campo y descarta soluciones y texto sin etiqueta. `sanitize` descarta segmentos con pistas (modo, variante, modelo, duraciones fuera de una expresión funcional) en vez de invalidar, conserva «límite alto» y exige Criterio y Pasos. No depende de la variante |
| FR-003, FR-004 y FR-008 (lectura de `evidence`, `presentation_counts` y `run`) | El rechazo no presentable pasa a dictamen nulo (inconcluso, en el denominador). Cota con fracciones exactas: denominador cero, menos de 2/3 o diferencia mayor de 1/10 cierran con causa y recuentos. La matriz emparejada anula la terna por `Run.key` (ronda, caso, entrega y repetición, sin variante). Discrepancia o alternativa ganadora con evidencia incompleta cierran sin veredicto. La conservación declara falta de evidencia sin afirmar equivalencia. Pruebas `test_exact_presentation_limits` y `test_no_advantage_from_style_or_missing_controls` cubren AC-002, AC-005 y AC-006, con permutación de filas |
| FR-005, FR-006, FR-009 y FR-010 (lectura de `conduct`, `measure_pilot`, `validate_state`, `fails_digest`, `ask_person`) | Piloto de 36 revisiones defectuosas, dos por familia y variante, guardado fila a fila y comprobado antes de la matriz. Estado validado antes de reservar el motor y conservado intacto si es inválido. Huella de la vista con semilla y versión (huella que incluye el código de `live_review.py`). Parada con código 1 y número de pendientes. Clasificación provisional marcada como no citable. Cubierto por las pruebas de T003 (`test_pilot_resumes_...`, `test_pending_and_saved_...`, `test_invalid_times_...`, `test_sanitizer_source_...`, `test_a_provisional_classification_marks_the_verdict`) |
| Evidencia de la ejecución real (T005), sin inferencia | Se leyó el estado privado conservado de la ejecución y solo se extrajeron agregados: configuración con un carril, sin Internet, tres rondas y tres repeticiones; piloto temporal de 20,5, 16,4 y 11,3 s y plan de 72,6 s; 36 filas de viabilidad, 12 rechazos por variante con 6, 7 y 7 presentables y 200, 248 y 192 s; ninguna revisión ni plan de la matriz y sin clasificación. Coincide con la tabla del registro de validación |
| Código medido | La huella guardada coincide con `fingerprint()` en un worktree temporal de `7f8cfc8` (2.8.2) y no con la de HEAD, como declara el registro. Entre `7f8cfc8` y HEAD, `live_review.py` no cambia y en `review_trial.py` solo cambian los planes (extracción de `run_plan` de SPEC-018) |
| Reproducción del cierre sin motor | Con una copia del estado y el código de `7f8cfc8`, `conduct` con revisiones, planes, reserva y comprobación simulados se interrumpe con «menos de dos tercios presentables … vigente 6/12, uniforme 7/12, candidata 7/12», sin ninguna medición nueva y con el estado intacto (sha256 igual). La copia y el worktree se eliminaron después |
| FR-007 y AC-004 (registro de validación) | Contiene resultado (sin veredicto), causa, cobertura (matriz no ejecutada), proporciones por variante, tiempos y límites parciales. Solo agregados, el modelo por defecto que ya documenta Configuración y el commit. Sin recibos, sesiones, rutas ni identificadores |
| NFR-001 | Autorización registrada en las aclaraciones de `spec.md` (2026-12-21). El estado confirma un carril y sin Internet. Comandos de proyecto y oráculo por Bubblewrap en el código revisado (`reproduce` y casos) |
| Versión (DoD 13) | `main` en 2.9.0 (SPEC-018). Tipo Corrección con incremento PATCH: 2.9.1. Coinciden la cabecera de `spec.md`, la sección `## 2.9.1 · 2026-12-21` con sus líneas de metadatos, `VERSION` y Configuración. La sección es la más reciente |
| Estados e índice | Seis tareas en `VERIFIED` con casilla y revisión `APPROVED` en su última ronda. `spec-review.md` aprobada. `spec.md` e índice en `IN_FINAL_REVIEW` en el mismo commit |
| Compatibilidad | Sin cambios en `core/` (salvo `VERSION`), CLI, configuración, panel, API ni estado de producción. Las opciones y códigos de `tests/live_review.py` se conservan (`--simulate` con código 0, pruebas de CLI en verde). El cambio del contrato de SPEC-008 está documentado en su sección |
| Documentación | `testing.md`, el contrato de SPEC-008 y `validation.md` coinciden con el código leído. `CHANGELOG.md` describe el cierre y remite a 2.7.0 |

Evaluación de vigencia. Los candidatos de `tests/vigencia.py` no invalidan las aprobaciones: los de T001 a T003 son commits posteriores de la propia especificación, de SPEC-017, SPEC-019, SPEC-021 y la fusión con SPEC-018, revisados en sus especificaciones y sin cambiar el recibo, el saneado, la cota ni la reanudación (comprobado en el diff de `7f8cfc8` a HEAD y con la suite). Los de T004 a T006 en `validation.md` añaden secciones ajenas o son los commits aprobados de T005 y T006. El de spec-review es el registro administrativo de la autorización.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | Mensaje de `dec16b4` | Trazabilidad (flujo de trabajo, comprobación de vigencia) | Los candidatos de T004 `202ba1e` y `2af03b8` reescriben el párrafo de `validation.md` que produjo T004 («La medición real y la clasificación humana siguen pendientes»). La justificación los agrupa en «los justificados en 7f8cfc8», que es anterior a ambos y no los menciona. No invalida T004: son los commits de T005 y T006, revisados y aprobados, y el resto de lo que produjo T004 no cambia | En el commit que registre esta auditoría, indicar que esos dos candidatos de T004 son los cambios aprobados de T005 y T006 |
| R1-02 | LOW | `docs/development/validation.md:225` | SPEC-016-FR-007 | Los límites de la medición real están dispersos e incompletos. Constan la matriz no ejecutada y la falta de clasificación, pero no se dicen expresamente la muestra pequeña del piloto (12 rechazos por variante), la ejecución única ni que el cierre no estima la calidad de las variantes. Basta para aprobar porque el cierre no atribuye ventajas | Añadir una frase de límites a la sección en un cambio editorial o en una especificación posterior |

### Limitaciones

- No se repitió la ejecución real con el motor local: excede el papel del revisor y requeriría una autorización propia. Las cifras se contrastaron con el estado privado conservado (solo agregados) y con una reproducción del cierre sin inferencia. No bloquea.
- No se pudo verificar de forma independiente que el servicio del responsable estuviera en pausa durante la ejecución, como afirman el registro y las aclaraciones. No bloquea: la autorización está registrada y el estado confirma un carril sin Internet.
- FR-005 y FR-006 no se ejercitaron con una persona real porque el piloto cerró el ensayo antes de la clasificación, como prevé la aceptación de T006. Quedan cubiertos por las pruebas sintéticas de T003. No bloquea.
- Las validaciones de `quickstart.md` requieren el motor y la autorización del responsable. Se sustituyeron por las comprobaciones anteriores. No bloquea.

- Veredicto: APPROVED
