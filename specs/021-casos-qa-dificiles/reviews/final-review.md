# Revisión · SPEC-021

## Ronda 1 · 2026-12-21

- Especificación: SPEC-021
- Alcance: auditoría final de la especificación completa (T001, T002 y T003, asignación de versión y Definition of Done)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/021-casos-qa-dificiles/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `reviews/spec-review.md`, `reviews/T001-review.md`, `reviews/T002-review.md`, `reviews/T003-review.md`, `tests/review_hard_cases.py`, `tests/test_review_hard_cases.py`, `tests/review_trial.py`, `tests/hard_pilot.py`, `tests/test_hard_pilot.py`, `docs/development/testing.md`, `specs/roadmap.md`, `specs/index.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`, `specs/definition-of-done.md`, y el diff completo `c0ab6b4..6c3eed2` (base: `main` con 2.7.1)
- Commit revisado: 6c3eed286068

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `6c3eed2860680ce8304feeeb768147d639e14f6b`, árbol limpio antes y después de la revisión |
| `./custodia test` | 527 pruebas, OK (1 omitida: pantalla virtual sin preparar), 86 s |
| `python3 -m unittest discover -s tests -p test_review_hard_cases.py` | 8 pruebas, OK. Construye y verifica en Bubblewrap las 20 entregas |
| `python3 -m unittest discover -s tests -p test_hard_pilot.py` | 15 pruebas, OK |
| `python3 -m unittest discover -s tests -p "test_*review*.py"` | 141 pruebas, OK. `git diff c0ab6b4 HEAD` no toca `test_review_trial.py`, `test_review_cost.py`, `live_review.py` ni `review_cases.py` |
| `PYTHONPATH=. python3 tests/live_review.py --simulate` en la base `c0ab6b4` (worktree temporal) y en `6c3eed2`, con datos y raíz temporales | Salidas idénticas byte a byte, código 0 (AC-002) |
| `PYTHONPATH=. python3 tests/hard_pilot.py --simulate` | Código 0, «saturado», 5 errores de 40, K con 1 error, solo agregados |
| `hard_pilot.py` sin opciones y con `--simulate --run` | Código 2 con el mensaje de uso |
| `hard_pilot.py --local --run` con `HOME` no temporal, y `--local` sin `CUSTODIA_DATA` | Código 1, «exige HOME, CUSTODIA_DATA y CUSTODIA_ROOT definidos y temporales», sin leer `motor.json` ni reservar (AC-006) |
| Sonda propia en el directorio temporal del revisor: `review_trial.session(..., source=review_hard_cases, scope=nullcontext())` con el `Office` real y el motor guionizado de `test_review_trial.scripted`, para las 20 entregas | Las 20 sesiones crean el proyecto en fase QA con el título y el peso de la familia, usan `reasoning.decide` de producción (esfuerzo `high`), devuelven el dictamen sin modificar la entrega y la copia del revisor solo contiene los módulos y la prueba pública, sin `_oraculo.py` |
| Lectura de los diez pares de `review_hard_cases.py` | Cada defecto corresponde a su familia y al criterio de la tarea: G llama con la firma antigua desde otro módulo; H rompe `lector.columna` y `cuentas.media`, que no cambian; I duplica o pierde avance al reanudar; J falla en 2000 y con tildes, que sus pruebas no cubren; K usa criba y `dict` frente a división y `Counter`, ambas correctas. Atributos de `ATTRIBUTES` iguales en las dos entregas (FR-003) |
| Lectura de `hard_pilot.py` | 40 revisiones con semilla fija; puntuación por `expected`, inconclusa sin dictamen o con modificación; criterio con `Fraction`: sin veredicto si inconclusas > 1/5 de las programadas o piloto incompleto, apto con tasa ≥ 1/5 y ≥ 2 familias, saturado en otro caso (FR-005, FR-006). Estado atómico con huella de casos, piloto, sesión, versión y configuración; filas validadas; `Unavailable` convertido en cierre con código 1 |
| Diff de `review_trial.py` | `session` es una extracción literal del bucle de `review`; `review` conserva firma, comprobación de política, orden de los contextos (`TemporaryDirectory`, después `decided`) y `Result` |
| `python3 tests/vigencia.py` | Código 1. SPEC-021 T001, T002 y spec-review `vigente`. T003 con candidato `d12b769` en `testing.md` y `roadmap.md`: la fusión solo trae la sección de SPEC-020 y retira su fila, sin tocar el texto de SPEC-021; la decisión del coordinador en `6c3eed2` es correcta. SPEC-016 T001 a T003 con candidato `6405fae` en `tests/review_trial.py` y T004 con `3562674` en `testing.md`, además de candidatos anteriores ajenos. Ver R1-01 |
| Versionado (DoD 13) | Tipo Funcionalidad, incremento MINOR: 2.7.1 de `main` pasa a 2.8.0. Coinciden la cabecera de `spec.md`, la sección `## 2.8.0 · 2026-12-21` con `- Incremento: MINOR` y `- Especificaciones: SPEC-021`, `VERSION` y Configuración. Los SHA citados en el registro existen en la rama |
| Estados y trazabilidad | `spec.md` e `index.md` en `IN_FINAL_REVIEW`; transiciones `DRAFT` → … → `READY` → `IN_PROGRESS` → `IN_FINAL_REVIEW` en commits propios; T001 a T003 `[x]`, `VERIFIED`, con última ronda `APPROVED` sobre commits que contienen los de cada tarea |
| Seguridad y privacidad (DoD 6) | Entregas, pruebas públicas y oráculos se ejecutan con `sandbox.check` (Bubblewrap) sobre copias temporales. El oráculo no se escribe en el repositorio del revisor. Identidad de Git sintética (`example.invalid`) y `GIT_CONFIG_GLOBAL=/dev/null`. El diff no contiene rutas personales, tokens ni identificadores de sesión; `/home/persona` es un valor sintético de prueba. Sin cambios en `core/` salvo `VERSION`, ni en `web/` |
| Compatibilidad (DoD 7) | Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`. El cambio de huella del ensayo de SPEC-016 está declarado en la especificación y el plan |
| Documentación (DoD 8) | `docs/development/testing.md` coincide con las opciones, los códigos, el criterio, el estado y la huella implementados; roadmap y `CHANGELOG.md` actualizados |

Requisitos MUST contrastados con el resultado:

| Requisito | Resultado |
| --- | --- |
| FR-001 | Cumple: cinco familias G a K, cada una con instancia de referencia y nueva, entregas de varios archivos donde la familia lo exige |
| FR-002 | Cumple: un único guion por instancia; la suite comprueba que falla con la defectuosa y pasa con la correcta, y pasa con las dos en K |
| FR-003 | Cumple: `ATTRIBUTES` fijo por familia y común a ambas entregas |
| FR-004 | Cumple: A a F, `CASES`, matriz y puntuación sin cambios; simulación idéntica a la base; `source` con `review_cases` por defecto |
| FR-005 | Cumple: dos revisiones por entrega con `nullcontext()` y la política de producción, puntuadas con el dictamen esperado que la suite valida contra el oráculo |
| FR-006 | Cumple: umbrales fijados en constantes antes de medir y probados en los cuatro supuestos de AC-003 |
| NFR-001 | Cumple: solo cambia `VERSION` en el producto, por la asignación de versión; sin dependencias nuevas; ejecución en Bubblewrap con datos temporales |
| NFR-002 | Cumple: textos, nombres y recibos sintéticos sin coincidencias con `LEAKS`, `HINTS` ni el filtro de pistas de las pruebas |
| NFR-003 | Cumple: `local_environment`, `local_checks` y `reservation` antes de cualquier revisión; motor no libre cierra con código 1 y conserva lo medido |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | Cuerpo del commit `6c3eed2`; regla en `specs/workflow.md:337` | SPEC-021-FR-004 | `python3 tests/vigencia.py` señala dos commits de esta especificación como candidatos de aprobaciones de SPEC-016: `6405fae` (`tests/review_trial.py`) para T001, T002 y T003, y `3562674` (`docs/development/testing.md`) para T004. El cuerpo del commit que pide la auditoría solo decide el candidato de SPEC-021 T003. La decisión es sencilla y no invalida esas aprobaciones: `review` conserva su comportamiento (pruebas existentes sin cambios, simulación idéntica a la base) y `3562674` solo añade una sección nueva sin borrar líneas. Pero el flujo exige explicarla en el commit que pide la revisión, como ya se señaló en SPEC-020 (R1-03 de su auditoría final) | En el commit que registre esta auditoría, dejar constancia de que `6405fae` no invalida SPEC-016 T001 a T003 y `3562674` no invalida T004, con su motivo, y recordar que la huella del ensayo de SPEC-016 cambia, como ya declara la compatibilidad |
| R1-02 | LOW | `tests/test_hard_pilot.py:212-253`, `tests/hard_pilot.py:241-242` | SPEC-021-FR-005 | Ninguna prueba de la suite ejecuta `seed` ni `session` con `source=review_hard_cases` y `scope=nullcontext()`: las pruebas del piloto inyectan una sesión falsa, de modo que la función `production` de `run_local` solo se ejercitaría en el piloto real. La sonda de esta auditoría confirma que el camino funciona en las 20 entregas | Añadir una prueba que ejecute `review_trial.session` con la fuente difícil y el `Office` guionizado de `test_review_trial`, y compruebe la política de producción, los atributos de la tarea y la ausencia del oráculo en la copia |

Los dos hallazgos se aceptan como deuda: no afectan a ningún requisito ni criterio, el primero es una anotación administrativa que el coordinador puede registrar al cerrar y el segundo es cobertura adicional de un camino ya verificado en esta auditoría.

### Limitaciones

- No se ejecutó el piloto con el motor real: queda fuera del alcance (`spec.md`, Fuera de alcance) y requiere la autorización expresa del responsable. No bloquea la aceptación.
- El piloto puntúa con el dictamen esperado y no ejecuta el oráculo sobre la entrega revisada; la equivalencia depende de que una revisión que modifica la entrega sea inconclusa y de que la suite valide cada oráculo, como fija el plan. Comprobado por lectura y por la suite, no con inferencia real.
- La prueba de pantalla virtual se omite en este entorno; es ajena a esta especificación.
- No hay cambios en `web/`, así que no procede la comprobación en navegador.
- La decisión sobre los candidatos de SPEC-016 anteriores a esta especificación corresponde a su coordinador y queda fuera de esta auditoría.

- Veredicto: APPROVED
