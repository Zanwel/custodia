# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y la Definition of Ready, incluida la autorización del responsable (criterio 13)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/010-ensayo-real-revision/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `specs/definition-of-ready.md`. Contrastados con `specs/008-revision-eficiente/contracts/ensayo.md`, `specs/004-razonamiento-qa/spec/testing.md`, `tests/live_review.py`, `tests/live_evidence.py`, `tests/live_engine.py`, `tests/live_queue.py`, `core/office.py` (`claim`, `execute`, `finish`), `core/reasoning.py` y `core/sandbox.py`
- Commit revisado: f89bdd9acf8c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `f89bdd9acf8c`, árbol limpio. Se examina el commit sin worktree |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas correctas: enlaces, índices, trazabilidad de requisitos, criterios, tareas y dependencias |
| Lectura de `core/office.py` (`claim`, `execute`, `finish`) | `finish` deja el proyecto en `queued` con la tarea en FIX tras `FAIL` o `QA_GATE`. Nada lo detiene si no lo hace el ejecutor antes del siguiente `claim` |
| Lectura de `core/reasoning.py` y `tests/live_review.py` (`candidate`, `uniform`) | La candidata solo difiere de la vigente con `weight >= 5`, tarea visual o `qa >= 2`. La uniforme solo cambia la razón `review` |
| Lectura de `core/sandbox.py` (`isolated`) | El agente solo ve `/work` y su hogar. En QA trabaja sobre una copia en un directorio temporal. Colocar el oráculo fuera de esas rutas es viable |
| Recuentos de cobertura | 6 pares × 2 entregas × 3 variantes × 3 repeticiones × 3 rondas más 36 de casos nuevos suman 360 revisiones. 2 planes × 3 variantes × 4 rondas suman 24 planes. Coinciden con el plan |
| Estado de dependencias | SPEC-008, SPEC-012, SPEC-013 y SPEC-014 figuran como `VERIFIED` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `spec.md:80-81` (aclaración sobre el clasificador), `spec.md:50`, `spec.md:73`, `plan.md:101`, `tasks.md:47-61` (T003) | SPEC-010-FR-002, SPEC-010-AC-002, SPEC-010-NFR-001 | FR-002 (MUST) y AC-002 exigen una persona independiente, y el [contrato de SPEC-008](../../008-revision-eficiente/contracts/ensayo.md) también. La aclaración la sustituye por un agente con contexto nuevo sin autorización del responsable. Un MUST no admite una desviación registrada, y la decisión afecta a una exigencia de la especificación (X.2, criterio 13). La aclaración no dice qué agente es. Un subagente de Claude consumiría cuota de nube, lo que choca con NFR-001 y con la alternativa descartada en `plan.md` ("la nube como clasificadora queda excluido"). Un agente local compartiría el único carril. Además el contrato exige que la reproducción contra la prueba de referencia se haga en una copia limpia con Bubblewrap. T003 solo imprime la vista ciega y lee líneas, y nadie ejecuta esa reproducción. La vista ciega, saneada, no permite reproducir | Reformular FR-002 y AC-002 de modo que el clasificador sea una persona o un agente independiente, y obtener la confirmación expresa del responsable. Indicar qué agente es y de dónde sale su cuota (local o autorizada). Definir quién reproduce cada rechazo y cómo, y añadir la prueba a T003. Si no se resuelve, el ensayo termina sin veredicto por AC-007 |
| R1-02 | MEDIUM | `plan.md:30` (T002), `tasks.md:26-27` | SPEC-010-FR-001, SPEC-010-FR-004, SPEC-010-O2 | El diseño dice que la sesión se detiene en el primer dictamen aplicado, pero no cómo. Según `finish`, tras `FAIL` o `QA_GATE` el proyecto queda `queued` en FIX. El mismo hilo vuelve a llamar a `claim` en cuanto `finish` devuelve el control, y `live_queue` solo sondea cada 0,5 s. Es viable, por ejemplo con una subclase que ponga `stop` o pause el proyecto dentro del `finish` envuelto, antes de volver. Ni el plan ni T002 lo piden, y ninguna aceptación comprueba que FIX no arranque ni modifique la entrega | Especificar el mecanismo de parada atómico dentro de `finish`. Añadir a T002 una prueba con `Office` simulado en la que, tras `FAIL` y `QA_GATE`, no se reserve ninguna sesión FIX y el HEAD permanezca igual |
| R1-03 | MEDIUM | `plan.md:30` (T002), `plan.md:32` (T004), `tests/live_review.py:46-54` | SPEC-010-FR-001, SPEC-010-FR-003, SPEC-010-O2 | La candidata solo difiere de la vigente cuando la tarea tiene peso 5 o más, es visual o lleva `qa >= 2`. El plan siembra `qa=1` en D y no fija el peso en ninguna fila. Los planes usan pesos 1, 2 y 3 sin tareas visuales. Si el peso es menor que 5, la candidata equivale a la vigente en las revisiones A a D y en los planes, y las diferencias serían ruido. El veredicto `adoptar candidata` o `conservar la vigente` no probaría nada sobre la candidata | Fijar en T001 y T004 pesos o atributos con los que la candidata se active y se active menos, o declarar que la comparación en esas filas solo mide ruido. Añadir una prueba que compruebe que `decide` produce niveles distintos en la variante esperada |
| R1-04 | MEDIUM | `tasks.md:26-27` (T002), `tasks.md:75-76` (T005), `spec.md:39` (FR-004), `spec.md:67` (AC-005) | SPEC-010-FR-004, SPEC-010-AC-005 | AC-005 exige que el oráculo no sea visible para el agente y que la configuración conste. Las aceptaciones de T001, T002, T004 y T005 no tienen ninguna comprobación sobre el oráculo fuera de los montajes. Tampoco indican dónde se registra la configuración fija (en el estado privado o en el registro público) ni cómo se prueban los plazos de 45 minutos y cuatro horas. El plan solo dice "plazo" sin reloj inyectable. Con el código existente se puede lograr, porque el agente ve solo `/work` y la copia de QA, pero falta la prueba | Añadir a T002 y T004 pruebas con reloj inyectado para ambos plazos. Añadir una prueba que liste los montajes o el contenido visible del agente y demuestre que el oráculo no está. Indicar en T005 dónde y cuándo se registra la configuración |
| R1-05 | MEDIUM | `plan.md:77` (Rendimiento), `plan.md:117` (Riesgos), `analysis.md:30` | SPEC-010-FR-004, SPEC-010-NFR-001 | El peor caso es muy superior a lo razonable: 360 revisiones de hasta 45 minutos y 24 planes de hasta cuatro horas con un solo carril. La duración se mide en T006 con una revisión previa, pero no hay criterio de continuar o abortar. La reserva del motor y los bloqueos se mantendrían durante días y la autorización no cubre un uso prolongado sin límite. Con el estado en el directorio temporal, un borrado del sistema pierde lo medido | Fijar un presupuesto total y un criterio de continuar o cerrar, a decidir con el responsable. Valorar un directorio de estado que sobreviva a reinicios y registrar el comportamiento si se borra |
| R1-06 | MEDIUM | `spec.md:5-9`, `spec.md:78`, `plan.md:41`, `plan.md:103`, `analysis.md:25` | SPEC-010-FR-006 | La cabecera lista como dependencias SPEC-008, SPEC-012 y SPEC-014, y SPEC-013 solo como relacionada. La aclaración del 2026-12-18 dice que no se requiere SPEC-013, pero el plan, T002 y el análisis dependen de `Evidence`, `watch_finish` y `first_verdict`, que provienen de SPEC-013 (`tests/live_evidence.py`). Los criterios 8 y 11 exigen dependencias coherentes entre cabecera y plan | Añadir SPEC-013 a las dependencias de `spec.md` y del índice, o rehacer el plan sin ella. Ajustar la frase de la aclaración |
| R1-07 | LOW | `spec.md:78-80` | SPEC-010-NFR-001 | Conviven tres textos de autorización con sentidos contrarios. El del 2026-12-18 autoriza el motor. Otro entrada del mismo día dice "El responsable ha excluido el uso de su motor local". Una más antigua dice que los artefactos de las fases 1 a 6 están pendientes. Los dos últimos están obsoletos y solo se corrigen en parte con "Sustituye a la exclusión anterior" (IX.3 impide borrarlos) | Marcar las entradas obsoletas como superadas, con su fecha, sin borrarlas |
| R1-08 | LOW | `plan.md:30` (T002) | SPEC-010-FR-001 | El plan siembra `audit=True` en E y F pero no el modo del proyecto. La vigilancia (F) y SDD (E) dependen de `p["mode"]` (`watch` y `spec`) en `execute` y en la política de turnos. Sin el modo, la fila F no se parece a una auditoría de vigilancia | Indicar el modo que se siembra en cada fila A a F |
| R1-09 | LOW | `plan.md:57` (T006), `tasks.md:80-92` | SPEC-010-AC-006 | T006 valida solo con `./custodia test`, que no ejecuta el ensayo. La evidencia depende del registro en `validation.md` y de la revisión de la tarea | Añadir a la validación de T006 la comprobación explícita del registro (cobertura, agregados, ausencia de contenidos de sesión) y el comando que lanza el ensayo con sus variables temporales |

Criterios de la Definition of Ready:

| # | Estado | Evidencia propia |
| --- | --- | --- |
| 1 | Cumple | Objetivos O1 y O2 con resultados observables |
| 2 | Cumple | Alcance y fuera de alcance delimitados |
| 3 | Cumple | 7 requisitos MUST, cada uno con criterio. La suite de documentos pasa |
| 4 | Cumple | Criterios Given/When/Then con recuentos y salidas observables, con las lagunas de R1-04 |
| 5 | No cumple | R1-01 deja abierta una decisión que afecta al diseño (clasificador) |
| 6 | Cumple | `plan.md` completo, con los reparos R1-02, R1-03 y R1-08 |
| 7 | Cumple | Seis tareas con todos los campos. La suite no informa de requisitos ni criterios sin tarea |
| 8 | No cumple | R1-06 |
| 9 | Cumple | Cinco riesgos con su mitigación. Faltan los de R1-05 |
| 10 | Cumple con reparos | Tabla de los once principios. Los principios III, IV y V quedan cubiertos solo si se resuelve R1-01 (cuota de nube) |
| 11 | Cumple | `analysis.md` sin hallazgos CRITICAL o HIGH abiertos, aunque no detectó R1-01 ni R1-06 |
| 12 | Pendiente | Depende de esta revisión |
| 13 | Cumple con reparos | La autorización del 2026-12-18 consta con fecha, alcance (un carril, sin nube ni Internet, perfil, datos y raíz temporales, solo agregados) y exclusión de la política de producción. No cubre la sustitución de la persona por un agente (R1-01) ni un uso prolongado (R1-05) |

Comprobaciones específicas:

- Detener la sesión antes de FIX: viable (R1-02), con el mecanismo sin especificar.
- Oráculo fuera de los montajes: viable porque el agente solo ve `/work` y su hogar, pero sin prueba (R1-04).
- Decisiones en ausencia del responsable: la cobertura mantiene la de SPEC-008. El estado reanudable es compatible con V.1 y V.2. El clasificador agente incumple FR-002, el contrato de SPEC-008 y NFR-001 según su implementación (R1-01). Los tokens ausentes frente a cero son coherentes con SPEC-008.
- Plazos de 45 minutos y cuatro horas: comprobables solo con reloj inyectable, que no se especifica (R1-04).
- Trazabilidad: cada requisito y criterio tiene tarea, como confirma la suite.

### Limitaciones

No se ejecutó el motor local, la nube ni el ensayo, como ordena el encargo. La viabilidad se evaluó solo por lectura del código. La autorización del responsable se comprobó únicamente como texto fechado en `spec.md`. No se ha verificado cómo se concedió, y la conversación no es fuente de verdad. Ninguna de estas limitaciones bloquea la revisión, pero R1-01 exige una decisión del responsable.

- Veredicto: CHANGES_REQUESTED
