# Revisión · SPEC-018

## Ronda 1 · 2026-12-21

- Especificación: SPEC-018
- Alcance: auditoría final de la especificación completa (T001 a T003) y de la asignación de la versión 2.9.0
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/` (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `reviews/`), `tests/adaptive_trial.py`, `tests/test_adaptive_trial.py`, `tests/review_trial.py`, `tests/review_cases.py`, `docs/development/testing.md`, `docs/development/validation.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`, `specs/index.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`
- Commit revisado: 29ff57e44450

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `29ff57e44450…`, árbol limpio |
| `git diff c0bcdaa 29ff57e` (base común con `main`) | 19 archivos. Fuera de `specs/`, `tests/` y `docs/` solo cambian `VERSION` en `core/common.py`, `CHANGELOG.md` y la fila de Configuración. Sin cambios en `core/` (salvo la constante), `web/`, `tests/live_review.py` ni `tests/live_engine.py` |
| `./custodia test` con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 582 pruebas, OK, 1 omitida |
| `python3 -m unittest discover -s tests -p test_adaptive_trial.py` | 35 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 71 pruebas, OK: el banco de QA conserva su comportamiento tras extraer `run_plan()` |
| `PYTHONPATH=. python3 tests/adaptive_trial.py --simulate` | Código 0. 27 planes terminados, tríos con orden rotado, informe solo con agregados. Ventaja frente a Muy alto y sin ventaja frente a Bajo (el coste simulado es proporcional al nivel), subidas en `exigente` y límite en los otros dos escenarios |
| `python3 tests/vigencia.py` | Código 1. Candidatos en T001 (7805fb8, 7c17150, f9089ab), T002 (f9089ab, 2a1bdda), T003 (a5c06dd) y spec-review (d268195). Revisados a mano: los dos primeros son la implementación de T002, revisada; las fusiones solo añaden secciones de SPEC-020 y SPEC-021 a `testing.md` y `validation.md` y separan `session()` en `review_trial.py` sin tocar `run_plan`, `plan` ni `seed_plan`; d268195 añade la aclaración de la autorización y el desbloqueo. Coincide con la justificación del cuerpo de 29ff57e. Ninguno invalida una aprobación, y esta auditoría cubre igualmente el estado fusionado |
| Lectura de `core/reasoning.py` y `core/office.py:1785` | `Office` llama a `reasoning.decide` por el módulo, así que el observador de `observed()` ve cada decisión real. Es una función pura y el observador no altera su resultado |
| Comprobación aritmética de los agregados publicados en `validation.md` | Las sumas de tiempo por unidad × peso correcto coinciden con el tiempo activo total de cada fila (por ejemplo, exigente adaptativo 25,2 + 22,0 + 38,3 = 85,5 × 6 = 513 s). Los tokens por variante suman 282.628, 460.223 y 384.370, iguales al coste por nivel. 1 − 384370/460223 = 16,5 %. 3.132 s activos = 52 min |
| Aplicación manual de la regla del plan a los agregados publicados | Frente a Muy alto: sencillo favorable (8,8 ≤ 0,9 × 11,8 y 2 tríos), exigente favorable (25,2 ≤ 32,2 y 3 tríos), auditoría neutra, sin regresión ni degradación: ventaja. Frente a Bajo: tres escenarios desfavorables, sin regresión (el fallo de oráculo es de Bajo): sin ventaja. Coincide con lo registrado |
| Orden de autorización y ejecución | La aclaración de la autorización (d268195) precede al registro del ensayo (eccc021), que declara haberse ejecutado desde d268195. Entre d268195 y 29ff57e solo cambia `VERSION` fuera de la documentación |
| Versionado | Tipo Funcionalidad, incremento MINOR: 2.8.2 → 2.9.0, asignado en 29ff57e, el commit que pasa por primera vez a `IN_FINAL_REVIEW`. Cabecera, sección `## 2.9.0 · 2026-12-21` con sus metadatos, `VERSION` y Configuración coinciden |
| Privacidad de los artefactos | Sin rutas personales, sesiones, recibos ni código generado en `validation.md`, `CHANGELOG.md` ni los artefactos. El nombre del modelo y los SHA ya aparecen en registros anteriores |

#### Requisitos y criterios

| Requisito o criterio | Evidencia | Resultado |
| --- | --- | --- |
| FR-001 | `variant_conf` solo cambia política y nivel sobre una base común con `internet=False`, `parallel=1` y sin escalado. `schedule()` rota el orden por repetición en tríos seguidos. Cada plan en un `TemporaryDirectory` nuevo. Pruebas `Variants`, `Schedule`, `Simulation` | Cumple |
| FR-002 | Escenarios `sencillo` (pesos 3, 5 y 2), `auditoria` (SDD con auditoría final) y `exigente` (`Fechas`). Oráculos ocultos ejecutados en Bubblewrap con `sandbox.check`. La referencia los pasa y la solución ingenua de `exigente` supera las pruebas públicas y falla los tres oráculos | Cumple. En la ejecución real `exigente` no provocó subidas, lo que la especificación trata como límite y el registro declara |
| FR-003 | `PlanRun` y `summarize` registran tiempo, tokens con cobertura, peso aprobado y correcto, rechazos, cierres, relevos, oráculos, degradadas, subidas y coste por nivel. Mediana y rango del tiempo. Ver R1-01 sobre la dispersión de los tokens en el informe | Cumple |
| FR-004 | `compare` y `vote` siguen el punto 8 del plan, incluido el orden sin veredicto → veto → ventaja → sin ventaja | Cumple |
| FR-005 | `entry` aplica `local_checks`, exige `xhigh` y los oráculos de referencia antes de `run_local`. Estado con huella y escritura atómica (`write_json`), sin guardar planes interrumpidos | Cumple |
| FR-006 | `report` reconstruye las filas con `from_row` y descarta cualquier otro campo. El registro solo contiene agregados | Cumple |
| FR-007 (SHOULD) | `--simulate` recorre los 27 planes dentro de la suite | Cumple |
| NFR-001 | Sin cambios de producto salvo `VERSION`. Sin dependencias nuevas. `local_environment` exige hogar, datos y raíz temporales | Cumple |
| NFR-002 | Autorización registrada en las aclaraciones antes de la ejecución | Cumple |
| AC-001 | `Simulation.test_every_plan_runs_in_the_scheduled_order`, `test_each_variant_uses_its_own_configuration`, `test_copies_are_independent_and_removed` y ejecución propia de `--simulate` | Cumple |
| AC-002 | Clase `Rule`: los ocho casos dan ventaja, sin ventaja, sin ventaja, ventaja, veto, veto, sin veredicto y sin veredicto, con su causa | Cumple |
| AC-003 | `LocalEntry.test_refused_before_reserving` (motor ocupado, no disponible, sin Muy alto, oráculo roto y `HOME` no temporal, sin reservar) y `State.test_resume_does_not_repeat_finished_plans` | Cumple |
| AC-004 | Sección «Ensayo real del adaptativo (SPEC-018)» de `validation.md`: agregados, los dos resultados y sus límites | Cumple. Ver R1-02 sobre su presentación |
| AC-005 | `Report.test_report_has_no_paths_sessions_receipts_or_code` | Cumple |

#### Definition of Done

| # | Resultado |
| --- | --- |
| 1 | Los requisitos MUST se cumplen, según la tabla anterior |
| 2 | T001, T002 y T003 en `[x]` `VERIFIED`, con última ronda `APPROVED` en sus revisiones. La suite comprueba la correspondencia |
| 3 | `./custodia test` pasa. No hay `quickstart.md` |
| 4 | Diff completo revisado. Las 71 pruebas del banco de QA pasan sin cambios en sus expectativas |
| 5 | Sin hallazgos CRITICAL ni HIGH abiertos. Quedan como deuda R1-01 de T001 (corregido después en la prueba) y R2-01 de T002 (LOW, tokens de los planes sin completar, sin efecto en la ejecución real, que no tuvo ninguno) |
| 6 | Principios III y IV: planes en Bubblewrap sin red, entorno temporal obligatorio, sin tocar `.local/`, informe filtrado. Sin cambios en el panel |
| 7 | Sin cambios en la CLI, la API, la configuración, el estado ni `custodia-sdd/1`. `plan()` conserva su firma |
| 8 | `testing.md`, `validation.md` y `CHANGELOG.md` actualizados |
| 9 | Esta ronda |
| 10 | Reproducido: suite, pruebas del ensayo y `--simulate`. La ejecución real no se repite (ver Limitaciones) |
| 11 | Árbol limpio y commits citados en `tasks.md` existentes |
| 12 | Límites del ensayo en `validation.md` y en esta sección |
| 13 | 2.9.0 coherente en cabecera, registro, constante y Configuración |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/adaptive_trial.py:412-413` (`report`), `docs/development/validation.md:282-292` | SPEC-018-FR-003 | `summarize` calcula `tokens_range` (línea 323) y el punto 7 del plan pide «mediana y rango del tiempo y de los tokens por unidad», pero `report` solo publica la mediana de los tokens por unidad. El registro de validación no muestra la dispersión de los tokens. No afecta al veredicto: los tokens son contexto y no deciden | Añadir el rango de tokens por unidad al informe, con su prueba, en una especificación posterior o como deuda registrada |
| R1-02 | LOW | `docs/development/validation.md:313-323`, `tests/adaptive_trial.py:438-447` (`report`) | SPEC-018-AC-004 | `report` escribe las líneas «Límite: …», el resultado de cada comparación y su lista sin líneas en blanco. En Markdown las tres líneas de límite y «Adaptativo frente a bajo: …» forman un solo párrafo, y «Adaptativo frente a muy-alto: ventaja. …» queda como continuación perezosa del elemento «exigente» de la lista de Bajo. El veredicto frente a Muy alto aparece renderizado dentro de la comparación con Bajo. El párrafo «Resultado según SPEC-018-FR-004» lo aclara, por eso no impide la aceptación. También sobra una línea en blanco tras «Coste por nivel solicitado» | Separar con líneas en blanco esos bloques en `report` y en el registro, o convertir los límites y los resultados en elementos de lista |

### Limitaciones

- No se repitió la ejecución real con `--local --run`: ocuparía el motor local cerca de una hora y la auditoría no debe consumir el motor ni reservarlo. Tampoco se ejecutó `--local` sin `--run`, que necesita un perfil temporal con el servidor y el modelo reales. La evidencia de la ejecución real es el registro de validación, cuya coherencia aritmética y la aplicación de la regla se comprobaron a mano, y las pruebas que cubren la entrada local con una sonda simulada. No bloquea la aceptación.
- La comprobación del oráculo de referencia en Bubblewrap sí se ejecutó, dentro de la suite (`test_reference_check_passes_with_the_real_oracles`).
- La conclusión del ensayo depende de tres repeticiones, un modelo y planes pequeños, como declara el propio registro. La auditoría valida el procedimiento y la fidelidad del registro, no la generalidad del resultado.

- Veredicto: APPROVED
