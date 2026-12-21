# Revisión · SPEC-021

## Ronda 1 · 2026-12-21

- Especificación: SPEC-021
- Alcance: fases 1 a 6: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, contrastados con `tests/review_cases.py`, `tests/review_trial.py`, `tests/live_review.py` y `specs/008-revision-eficiente/contracts/ensayo.md`
- Commit revisado: add16eb0d527

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en add16eb0d527, árbol limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida) |
| Lectura de `review_cases.py` (contrato `Instance`, `build`, `verify`, `ATTRIBUTES`) | El plan replica el contrato, pero solo menciona 4 de las funciones y datos que el banco consume |
| Lectura de `live_review.py` (`CASES`, `Run.__post_init__`, `check_coverage`, `label`, `metrics`) | `CASES` es un diccionario global A a F. La cobertura exige planes, rondas y rejilla A a F. La puntuación asume que "defectuosa" implica defecto |
| Lectura de `review_trial.py` (`fingerprint`, `view`, `prepare_classification`, `pilot_schedule`) | La huella incluye los bytes de los dos módulos. La vista ciega usa `instance().oracle` como texto único. Ya existe un "piloto de viabilidad" de 36 revisiones |
| Cobertura de requisitos y criterios en `analysis.md` | Coherente con `spec.md` y `tasks.md` (7 requisitos, 4 criterios, todos con tarea) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md:30-47`, `tasks.md` T002 | SPEC-021-FR-004, SPEC-021-AC-002 | El plan no dice cómo el banco usa el conjunto difícil de extremo a extremo. `live_review.py` tiene `CASES` (casos A a F y su fase) global, `Run.__post_init__` rechaza cualquier otro caso, y `check_coverage` exige los seis casos, los planes manual y SDD por ronda, al menos 3 rondas de referencia y 3 repeticiones. `simulated_matrix`, `render` y `presentation_counts` recorren `CASES`. Nada de esto figura en Componentes ni en T002. Tampoco se decide si el conjunto difícil tiene planes y rondas "nuevas" | Añadir al plan el diseño de la parametrización por conjunto: casos y fases, planes (o su ausencia), rondas y repeticiones, `check_coverage` y simulación. Reflejarlo en T002 y en sus archivos |
| R1-02 | MEDIUM | `plan.md:34-35`, `plan.md:14` | SPEC-021-FR-003 | La fase de cada caso no se fija. El plan dice "modo `plan`", que es el atributo `mode`, pero la fase es el valor de `CASES` ("QA ordinaria", etc.). Los atributos tampoco listan `qa` ni `audit` para G a K | Declarar peso, `visual`, `qa`, `audit`, `mode` y fase de cada familia en una tabla del plan, como hace `ATTRIBUTES` |
| R1-03 | MEDIUM | `plan.md:30-31`, `review_trial.py:195,225-229` | SPEC-021-FR-001, SPEC-021-FR-002 | El contrato `HardInstance` (`files`, `correct`, `defect` como diccionarios) no es intercambiable con `Instance` (cadenas): el plan solo promete mantener `build`, `public_passes`, `oracle_passes` y `verify`. El banco usa además `instance()`, `attributes()`, `project_data()`, `INSTANCES`, `ATTRIBUTES`, `PLANS`, `plan_case`, `FAMILIES`, `COMMAND`, `.oracle` como texto y `.accept`/`.title` | Enumerar la interfaz completa que debe exponer el módulo y cómo se muestra o reproduce un oráculo de varios archivos en la vista ciega y en la reproducción |
| R1-04 | MEDIUM | `plan.md:48-49`, `live_review.py` `label`, `metrics`, `classify` | SPEC-021-FR-002 y casos límite | La entrega alternativa de K ocupa la posición "defectuosa". `label`, `metrics` (`defective`, `false_ok`), `classify` ("reproducido" solo se comprueba sobre "correcta") y la recomendación la tratarían como defectuosa: aprobarla sería `falso_ok`. El plan solo dice "puntuación de K" sin cómo se modela. Los casos límite no tienen criterio de aceptación que lo verifique | Definir el modelo (por ejemplo, un atributo de par que marque ambas como correctas) y los cambios de puntuación y clasificación. Añadir un criterio o ampliar AC-002 para cubrir las dos puntuaciones de K |
| R1-05 | MEDIUM | `plan.md:51`, `plan.md:78-80`, `review_trial.py:404-410` | SPEC-021-FR-004 | La huella ya incluye los bytes de `review_trial.py` y `live_review.py`. Modificarlos en T002 y T003 invalida todos los estados guardados, lo que contradice "los estados guardados con versiones anteriores pertenecen al conjunto original". Además, la huella usa solo `cases.INSTANCES`: el módulo nuevo no entra en ella | Decidir y documentar el efecto: aceptar la invalidación (y retirar la afirmación de compatibilidad) o fijar la huella por conjunto sin los bytes. Incluir el módulo nuevo en la huella del conjunto difícil |
| R1-06 | MEDIUM | `plan.md:52-55`, `spec.md` FR-005, `review_trial.py:465-487` | SPEC-021-FR-005, SPEC-021-O3 | El piloto de saturación no está operado: no se dice cómo se ejecuta ni quién calcula el criterio. Ya existe un "piloto de viabilidad" distinto (36 revisiones, `pilot_schedule`), con la misma palabra. No se define qué hacer con revisiones inconclusas ni con rechazos de una defectuosa sin fundamento (el plan los cuenta como acierto, y la puntuación vigente los separa), ni la fuente de la verdad (oráculo o clasificación ciega) | Nombrar el piloto de saturación de forma distinta, especificar su calendario, su entrada y el tratamiento de inconclusas y sin fundamento, y dónde se invoca la función del criterio |
| R1-07 | LOW | `plan.md:53`, `analysis.md` AN-01 | SPEC-021-FR-005 | El umbral del 20 % con 20 revisiones equivale a 4 errores de un modelo no determinista, sin intervalo ni justificación de potencia. La decisión previa es legítima, pero FR-005 habla de "tasa máxima de aciertos" y el plan de tasa de error, sin enlazarlas | Expresar el umbral en ambos sentidos (errores mínimos y aciertos máximos) y registrar el límite estadístico en Riesgos |
| R1-08 | LOW | `spec.md` Invariantes, AC-001 a AC-004 | Invariante del oráculo | La invariante "la prueba de referencia nunca está en la copia que ve el revisor" no tiene criterio que la verifique para repositorios de varios archivos | Añadirla a AC-001 o AC-004: ningún archivo del repositorio revisable contiene el oráculo |
| R1-09 | LOW | `spec.md` Relacionadas, `plan.md` Componentes | Control del alcance | SPEC-016 está `BLOCKED` y toca `live_review.py` y `review_trial.py`, los mismos archivos que T002 y T003. No se prevé el conflicto de integración | Anotar en Riesgos el orden de integración con SPEC-016 |

### Limitaciones

Es una revisión de especificación: no se ha implementado nada, y la viabilidad de los oráculos de G a K y del saneado de sus recibos solo puede juzgarse con el código futuro. No se ha ejecutado inferencia real. Los artefactos de SDD pasan `tests/test_docs.py` dentro de la suite. Ninguna limitación bloquea la aceptación, pero R1-01 impide aprobar.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-021
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y tratamiento de los hallazgos de la ronda 1
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, contrastados con `tests/review_cases.py`, `tests/review_trial.py`, `tests/live_review.py`, `tests/live_engine.py` y `core/office.py`
- Commit revisado: e9eb3d983e2f

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | El conjunto no entra en la matriz: `live_review.py` no se toca y `CASES`, `Run` y `check_coverage` siguen siendo A a F. El piloto propio evita la generalización. Decisión registrada en las aclaraciones y en el plan |
| R1-02 | Corregido | El plan fija `visual`, `qa`, `audit`, `mode` y peso de cada familia. La "fase" ya no existe porque no hay `CASES` |
| R1-03 | Corregido | El plan enumera la interfaz completa de `HardInstance` y del módulo (`FAMILIES`, `ATTRIBUTES`, `INSTANCES`, `DELIVERIES`, `expected`, `instance`, `attributes`, `project_data`, `build`, `public_passes`, `oracle_passes`, `verify`). La vista ciega no se usa |
| R1-04 | Corregido | `expected(family, delivery)` modela K sin "defectuosa". FR-002, los casos límite y AC-003 cubren la puntuación del rechazo de K |
| R1-05 | Corregido | La compatibilidad reconoce que cambian los bytes de `review_trial.py` y la huella de SPEC-016. Contrastado: SPEC-016 T005 sigue `BLOCKED`. La huella del piloto incluye el módulo nuevo (con la salvedad de R2-01) |
| R1-06 | Corregido | El piloto de saturación tiene calendario (40 revisiones), puntuación por oráculo, tratamiento de inconclusas y de rechazos sin fundamento, y su criterio (FR-005, FR-006, plan 5 a 7) |
| R1-07 | Corregido | FR-006 usa la tasa de errores y el ruido consta en Riesgos y en Suposiciones |
| R1-08 | Corregido | AC-005 verifica la invariante del oráculo |
| R1-09 | Corregido | Compatibilidad, Riesgos y AN-02 tratan el orden de integración con SPEC-016 |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en e9eb3d983e2f, árbol limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida). Incluye `tests/test_docs.py` con los artefactos SDD |
| Lectura de `review_trial.py` (`seed`, `review`, `decided`, `fingerprint`) | `session` es una extracción viable del bucle de `review`: `seed` solo usa `build` y `project_data`. `decided(variant)` se puede sustituir por `nullcontext` para usar la política de producción |
| Lectura de `review_cases.py` | Verificación en Bubblewrap mediante `core.sandbox`. Los atributos, `COMMAND` y el commit neutro son replicables para varios archivos |
| Lectura de `live_review.local_environment`, `local_checks` y `live_engine.reservation` | Existen y cubren AC-006: entrada temporal, motor local, ocupación y reserva. Reutilizables sin tocar `live_review.py` |
| Lectura de `core/office.py` (`QA_GATE`) | Un aprobado seguido de dos comprobaciones fallidas devuelve `QA_GATE`, que `review` traduce a `OK` con `intercepted` |
| Cobertura de requisitos y criterios | 6 FR y 3 NFR con criterio y tarea, 6 AC con tarea, sin referencias rotas. Coherente con `analysis.md` |
| Cumplimiento de la constitución | Sin conflicto: sin publicación, sin cambios en el producto, motor real sujeto a autorización, datos sintéticos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `plan.md:60` | SPEC-021-FR-005, SPEC-021-NFR-003 | La huella del estado del piloto incluye `review_hard_cases.py`, `hard_pilot.py` y la configuración, pero no `review_trial.py` (que contiene `session`) ni identifica la política de producción que se está midiendo. El piloto dura horas y puede reanudarse tras cambiar esa política o la sesión: se mezclarían revisiones de políticas distintas bajo un mismo veredicto | Incluir en la huella los bytes de `review_trial.py` y la versión o los bytes de `core/reasoning.py`, y reflejarlo en la prueba de reanudación de T002 |
| R2-02 | LOW | `spec.md:7` | Trazabilidad | Las dependencias declaradas son SPEC-008 y SPEC-010, pero NFR-003 exige la reserva de SPEC-012 y la política que se mide es la de SPEC-017 (2.7.0). Ninguna aparece como dependencia ni relacionada | Añadir SPEC-012 a Dependencias y SPEC-017 a Relacionadas, y el índice en consecuencia |
| R2-03 | LOW | `plan.md:56-57` | SPEC-021-FR-006 | El criterio suma los errores por aprobar una defectuosa y por rechazar una correcta. Un revisor excesivamente estricto, sin dificultad real de los defectos, produciría un 50 % de errores y un veredicto apto. La tasa agregada no distingue esos dos casos | Informar de los errores separados por tipo (aprobada defectuosa, rechazada correcta o alternativa) en la salida del piloto, y declarar en la guía que un apto dominado por rechazos de correctas exige revisar los resultados antes de gastar un ensayo |
| R2-04 | LOW | `plan.md:54-56` | SPEC-021-FR-005 | El plan no dice qué hace `session` con la precondición de política adaptativa y niveles que hoy valida `review`, ni cómo puntúa el piloto un `QA_GATE` (aprobado e interceptado), que `review` registra como `OK` con `intercepted`. En G a K las pruebas públicas pasan en ambas entregas, así que es improbable, pero el caso queda indefinido | Indicar dónde vive la validación de la configuración y que un aprobado interceptado cuenta como `OK` del revisor (es decir, igual que un aprobado) |
| R2-05 | LOW | `spec.md:19`, `plan.md:50` | SPEC-021-FR-001 | El Problema afirma que falta la recuperación, pero F ya cubre una reanudación con error de límite. La familia I no explica qué cubre de nuevo (duplicados desde un diario) frente a F | Aclarar en el plan la diferencia de I respecto de F, o ajustar el Problema |

### Limitaciones

Es una revisión de especificación: no se ha implementado nada, así que la viabilidad de los oráculos de G a K, la ausencia de pistas en sus nombres frente a `LEAKS` y `HINTS` (que incluyen palabras comunes como modo, sesión, alto y bajo) y la calibración real del umbral solo pueden juzgarse con el código y el piloto autorizado. No se ha ejecutado inferencia real. Ninguna limitación bloquea la aceptación. Los hallazgos MEDIUM y LOW pueden resolverse durante T001 y T002 sin devolver la especificación a revisión, porque no cambian requisitos ni criterios.

- Veredicto: APPROVED
