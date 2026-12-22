# Revisión · SPEC-025

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: auditoría final de la especificación completa, commits de `main` (0cfcc3c4134d) a bf2b59bb65c4, y Definition of Done
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/025-comprobaciones-largas/` (`spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y los hallazgos de `reviews/`), y el diff completo de `core/`, `tests/`, `docs/`, los README y `CHANGELOG.md`
- Commit revisado: bf2b59bb65c4

### Comprobaciones ejecutadas

Las sondas y las mutaciones son propias de esta revisión y se ejecutaron fuera del repositorio, con proyectos y datos temporales.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `bf2b59bb65c4…`, árbol limpio al empezar y antes de escribir el informe |
| `./custodia test` | 625 pruebas en 127 s, OK, sin pruebas omitidas. Incluye el transporte con OpenCode instalado y modelo simulado |
| Sonda de `sandbox.run` con procesos reales y límites de segundos | Una espera activa supera los límites sin acciones y de herramienta, y se corta al llegar al de espera. Con `jobs` vacío se aplica el de herramienta y tras un recibo, el de falta de acciones. Al cerrar la espera no hay corte falso y el límite cuenta desde ese momento. La espera no provoca el relevo y el trabajo sí |
| Sonda del ciclo con `Office`, Git y `sandbox.check` reales, agente simulado, `REUSE_MIN` de 1 s y recarga del estado entre desarrollo y QA | Comprobación larga: 1 ejecución, aviso en el encargo y en el historial, tarea aprobada, y el comando encuentra el árbol limpio. Corta: 2 ejecuciones y sin aviso. Larga con el comando cambiado: 2 ejecuciones. Larga con rechazo de QA: pasa a `FIX` sin anotar reutilización |
| 13 mutaciones de `core/office.py` y `core/sandbox.py` en un clon temporal, con `test_long_checks`, `test_core` y `test_transport` | 12 hacen fallar al menos una prueba: commit, pantalla, duración mínima, cambio concurrente, checkpoint en `finish`, borrado por edición y por fallo, relevo, recibo, `resumed`, CPU de `opencode` e hijos terminados. La que quita el tope total deja sin terminar `test_endless_output_is_cut`, interrumpida a los 30 s en una ejecución aislada. El clon sin mutar pasa: 129 pruebas, 1 omitida |
| Comparación de `profile` e `isolated` entre 0cfcc3c y bf2b59b, y diff de `core/net.py`, `core/agents.py`, `web/`, `custodia` y `.gitignore` | Funciones idénticas y diff vacío |
| `python3 tests/vigencia.py` | T002 y T005, vigentes. Candidatos en T001, T003, T004, T006, T007 y la revisión de especificación |
| Valoración de los candidatos | Se deben a archivos compartidos con tareas posteriores ya revisadas, a las aclaraciones de b2d0a64 pedidas por la ronda 3 y a la precisión de `validation.md` pedida por R1-02 de T007. No cambian el comportamiento aprobado. El conjunto se ha revisado aquí |
| Búsqueda de rutas personales, credenciales e identificadores de sesión en el diff y en los mensajes de los commits | Sin resultados |

Requisitos:

| Requisito | Resultado |
| --- | --- |
| FR-001, FR-002, FR-003 | Cumplen: `Reply.wait`, `Reply.feed`, `Watchdog.follow`, `Watchdog.check` y `run`. Comprobados con la sonda, las mutaciones y `LongWaits` |
| FR-004 | Cumple: `cpu_ticks` omite `opencode`, recorre sus hijos y suma los terminados. La prueba de transporte lo confirma con la versión instalada |
| FR-005 | Cumple: `CHECK_SILENCE`, `CHECK_CAP` e `idle=900`, con motivos distintos |
| FR-006, FR-008 | Cumplen: `save_turn` precede a `check_delivery` y la evidencia exige que el HEAD final sea el comprobado. Sin una condición, el comando se ejecuta |
| FR-007, FR-009 | Cumplen: `reusable_check` aplica las cinco condiciones, `verify_qa_base` se conserva y el historial cita registro y duración |
| FR-010, FR-012 (SHOULD) | Cumplen: `reuse_order` en `brief` y `nudge`, y `TOOLS_ORDER` en `brief` |
| FR-011 | Cumple en desarrollo, corrección, revisión y auditoría |
| NFR-001 | Cumple: sin cambios de permisos, montajes, red ni credenciales |
| NFR-002 | Cumple: `valid_checked` descarta los valores mal formados sin error |
| NFR-003 | Cumple: `finish` conserva el checkpoint y sus avisos tras un fallo posterior, y `recover` lo adopta tras un corte |

Definition of Done:

| Criterio | Resultado |
| --- | --- |
| 1, 3, 4, 10 | Requisitos MUST satisfechos, suite completa en verde, sin regresiones detectadas y resultados reproducidos. No hay `quickstart.md` |
| 2, 5 | Siete tareas `[x]` con revisión `APPROVED`. Ninguna revisión deja hallazgos CRITICAL ni HIGH, y los MEDIUM están corregidos |
| 6 | Se conservan los principios III y IV. La evidencia solo la escribe el supervisor, fuera de los montajes de los agentes |
| 7 | `checked` es opcional, no requiere migración y está declarado en la compatibilidad, también para `/api/state` |
| 8 | `docs/`, ambos README y `CHANGELOG.md` describen el comportamiento nuevo y coinciden con el código |
| 9 | La acredita el veredicto de esta ronda |
| 11 | Los ocho commits citados existen y el commit revisado los contiene |
| 12 | Límites registrados en `docs/development/validation.md` y en esta ronda |
| 13 | `MINOR` corresponde a una Funcionalidad: de 2.9.3 a 2.10.0. Coinciden `VERSION`, la cabecera, `CHANGELOG.md` y Configuración, asignados en el commit que pide la auditoría |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/025-comprobaciones-largas/tasks.md:57`, `plan.md:50` | SPEC-025-FR-008 | T004 y la tabla de componentes citan `tests/test_qa_recovery.py` entre los archivos que cambian, pero ningún commit de la rama lo modifica. Los casos previstos están en `tests/test_long_checks.py`, así que no falta cobertura | Ninguna obligatoria. Se acepta como deuda: solo amplía el alcance que examina la comprobación de vigencia |

### Limitaciones

- Los límites de 15, 40 y 60 minutos, 2 y 4 horas, 10 minutos y 24 horas se comprobaron con valores reducidos, reloj simulado o evidencias modificadas. En esta ronda no se repitió la espera real de 15 minutos que registra la revisión de T007. No bloquea.
- No se usó inferencia real ni cuota externa. No se puede afirmar cuánto tiempo se ahorra en un proyecto real ni si el encargo reduce las llamadas fallidas. No bloquea: la especificación aplaza esas medidas al uso real.
- El corte abrupto se evaluó con las pruebas de la suite, que lo simulan con una excepción, no con la muerte del proceso. No bloquea.
- Las medidas del proyecto gestionado y la autorización citada en las aclaraciones no se pueden contrastar con fuentes del repositorio.
- Sin cambios en `web/`, no procede la comprobación en navegador.

- Veredicto: APPROVED
