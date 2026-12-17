# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: auditoría final de la especificación completa (T001 a T004) contra la Definition of Done, con las validaciones de `quickstart.md`, incluidos los tres hallazgos bajos de la quinta ronda de T004 corregidos en `2955e83`
- Fecha: 2026-12-17
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, todos los artefactos de `specs/008-revision-eficiente/` (spec, plan, tasks, research, contrato del ensayo, quickstart, análisis, listas de comprobación y las cinco revisiones), el borrador `specs/010-ensayo-real-revision/spec.md`, `CHANGELOG.md`, `docs/architecture/orchestration.md`, `docs/development/testing.md`, `docs/development/validation.md` y el diff de `core/`, `tests/` y `docs/` entre `891aba1` (antecesor de `850019e`) y el commit revisado
- Commit revisado: 430f61f0256c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 430f61f0256c y el árbol está limpio al empezar y tras las pruebas. Se revisa directamente, sin worktree. |
| Alcance del diff: `git log 850019e^..HEAD` y `git diff --stat 850019e^..430f61f` | Los 41 commits del rango son de `spec-008`. Cambian `core/office.py`, `core/spec.py`, cuatro archivos de pruebas, `tests/live_review.py`, tres documentos de `docs/`, `CHANGELOG.md`, `specs/index.md`, los artefactos de SPEC-008 y el borrador SPEC-010. No cambian `web/`, `custodia`, `core/reasoning.py`, README ni otras especificaciones. Sin cambios fuera de alcance. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` en directorios temporales nuevos | `Ran 342 tests`, `OK`, código 0, incluidas `test_docs.py` (correspondencia de tareas, revisiones y commits), `test_review_cost.py`, `test_qa_copies.py` (clase `Release`), `test_qa_recovery.py` (`QAVerdict`) y `test_session_integrity.py` (`ReviewContext`). Sin pruebas omitidas. Árbol limpio después. |
| Quickstart paso 1: `PYTHONPATH=. python3 tests/live_review.py --simulate` | Código 0. Tabla por variante y ronda y por variante, fase y caso, con detecciones, falsos OK, rechazos injustificados, sin fundamento, inconclusas, mediana y rango, cobertura de tokens, peso correcto, coste por peso y gasto total. Recomienda «adoptar candidata» por construcción (mismos resultados de calidad y menor tiempo prefijado) y añade el aviso de que no es evidencia de rendimiento real. |
| Quickstart: códigos de salida | Sin opción: 2. `--simulate --local`: 2. Opción desconocida: 2. `--simulate`: 0. Los tres casos de código 2 terminan sin abrir conexiones. |
| Quickstart paso 2 y AC-009: `--local` en subprocesos reales, con `HOME`, datos y raíz en directorios temporales nuevos, perfil temporal con un proveedor de loopback con variantes `low` y `high` y un servidor HTTP propio en `127.0.0.1` (detenido al terminar). Sin red externa ni cuota | Entorno válido: código 1 y «NO ESTÁ IMPLEMENTADO», sin recomendación. Hogar real: 1, «definidos y temporales». Sin `motor.json` ni perfil: 1. Perfil sin nivel Alto: 1, «no resuelve los niveles». Motor ocupado por `server.lock`: 1, «ocupados». Motor detenido: 1, «no está disponible». Todos sin traza. |
| Sondas de R5-01 a R5-03 (`2955e83`), con subprocesos reales | `motor.json` y perfil con 100 000 corchetes: 1 con mensaje controlado. Perfil con `provider` y `providers` a la vez: 1, «a la vez». `Plan` con peso `inf`, `nan`, `True`, 2,5 o -1 se rechaza y con 3 se acepta. La redacción de `testing.md` ya no corta la lista de condiciones. Corregidos. |
| AC-006: `reasoning.decide` y `candidate`/`uniform` de `tests/live_review.py`, pruebas `Selection` y `Reservation` | Ordinaria Bajo, peso 5 Alto, visual Alto y dos vueltas Alto. Peso 4 Bajo. Bajo si falta Alto, `auto` si falta Bajo o se rechazó el parámetro. Nunca `xhigh`. Delega en la decisión original en el resto de casos. `core/reasoning.py` no cambia. La reserva real de QA con `Office` lleva el esfuerzo de la candidata. |
| AC-007, sondas propias con la API del banco | Un falso OK adicional de la candidata más rápida: «conservar la vigente». Un FAIL del caso B sin fundamento frente a uno reproducido: «conservar la vigente». Clasificación incompleta, perfil ausente y variante revelada en el recibo: ensayo interrumpido. «Reproducido» sobre un control correcto: interrupción. Peso correcto cero: «conservar la vigente» con cocientes indefinidos. |
| AC-001 a AC-004: `brief` y `nudge` con tareas sintéticas | La QA ordinaria nueva y la continuación llevan «Emite FAIL solo ante…» con criterio, regresión o defecto de seguridad y pasos, esperado y observado, y la salvedad del caso mixto. La nota libre de desarrollo no aparece y se sustituye por «Revisión de la entrega actual» o «Nueva revisión tras N vueltas…». QA_DIRTY conserva la indicación del supervisor. La auditoría y FIX conservan su encargo anterior. La deduplicación de `spec.context` conserva la primera copia de cada bloque idéntico antes del límite y el aviso de recorte. |
| AC-005 y seguridad de T003: sonda propia sobre `release_copy` | Un árbol con enlaces a un directorio y a un archivo externos y carpetas sin permisos se elimina entero, y el contenido externo y sus permisos se conservan. Un `review` que es un enlace se desvincula sin tocar el destino. Solo acepta `review`, `gate-1` y `gate-2`: `work`, `light-git`, `../outside`, `/etc`, `gate-3` y la cadena vacía se rechazan. Los hermanos de la carpeta temporal se conservan. La llamada en `execute` va tras `changed_review_files` y la de `check_delivery` tras `sandbox.check` y `artifacts.preserve`. |
| AC-008 y NFR-001 | Las pruebas de FIX, descarte, interrupción y parada por integridad pasan. El diff de `core/office.py` no cambia la recuperación de `qa_gate`, la verificación de la base, las transiciones ni el formato del recibo. La reparación del recibo conserva su encargo. |
| Privacidad: búsqueda en el diff y en los mensajes de commit del rango | Sin rutas personales, correos, tokens ni identificadores de sesión. Los commits solo llevan `Co-Authored-By`. |
| Estado y trazabilidad | `spec.md` e `index.md` están en `IN_FINAL_REVIEW`. T001 a T004 están `[x]`/`VERIFIED` con su revisión `APPROVED`. Los commits de `tasks.md` (`00909fb88310`, `b36fa3488c9f`, `5f40abbe2c47`, `2c52b9bd6d70`) existen y cada aprobación revisó un commit que los contiene. El recuento del análisis (7 FR, 1 NFR, 9 AC y 4 tareas) coincide con `spec.md` y `tasks.md`. SPEC-010 figura en `DRAFT`. |
| Estilo | Sin importaciones sin usar en los archivos modificados. Ruff no está instalado. Ninguna f-string anidada con la misma comilla. `release_copy` no usa `onexc`. |

### Cobertura de requisitos

| Requisito y criterio | Evidencia reproducida |
| --- | --- |
| SPEC-008-FR-001 y AC-001 | `brief` y `nudge` de la QA ordinaria incluyen el criterio de rechazo y los pasos, esperado y observado. |
| SPEC-008-FR-002 y AC-002 | La preferencia sola va como observación opcional y el defecto del caso mixto exige FAIL. Pruebas `QAVerdict`. |
| SPEC-008-FR-003 y AC-003 | Una sola copia del bloque repetido, entra el distinto y se conservan criterio, comando, HEAD, reglas visuales y recibo. Pruebas `ReviewContext`. |
| SPEC-008-FR-004 y AC-004 | Sesión nueva sin notas de desarrollo y con el número de vueltas. La continuación por límite conserva su guía y la comprobación independiente. |
| SPEC-008-FR-005 y AC-005 | Una copia de trabajo activa a la vez, adjuntos del primer error disponibles y dos copias limpias. Pruebas `Release` y mis sondas. |
| SPEC-008-FR-006 y AC-006 | Selección Bajo, Alto, Alto y Alto con degradaciones. Verificado con las pruebas y con `Office` real. |
| SPEC-008-FR-007, AC-007 y AC-009 | Puntuación ciega, regla de decisión y simulación (AC-007). La entrada `--local` valida las condiciones y siempre termina con código 1 y sin recomendación, y 2 si el modo es erróneo (AC-009). |
| SPEC-008-NFR-001 y AC-008 | Recuperación, integridad y recibos sin cambios. Pruebas de las cuatro rutas. |

### Definition of Done

| # | Resultado | Evidencia |
| --- | --- | --- |
| 1 | Cumple | Los siete requisitos MUST funcionales y el no funcional están contrastados en la tabla anterior. FR-007 está acotado a la simulación y a las condiciones de `--local` por decisión del responsable, registrada en `spec.md` y reaprobada en las rondas 3 y 4 de `spec-review.md`. |
| 2 | Cumple | T001 a T004 con casilla `[x]`, `VERIFIED` y revisión `APPROVED`. `./custodia test` comprueba la correspondencia. |
| 3 | Cumple | 342 pruebas superadas y las validaciones de `quickstart.md` reproducidas (simulación, códigos 0, 1 y 2, `--local` válido e inválido). |
| 4 | Cumple | Suite completa verde y diff completo revisado, sin cambios fuera de alcance. Sin regresiones conocidas. |
| 5 | Cumple | Las cinco revisiones de T004, T001 y T003 cerraron sus hallazgos HIGH. Esta ronda no abre CRITICAL, HIGH ni MEDIUM. |
| 6 | Cumple | Principios III y IV: el banco solo contacta con `127.0.0.1` y exige `HOME`, datos y raíz temporales. `release_copy` solo borra hijos directos de nombre fijo de la carpeta temporal y no sigue enlaces. No se amplían montajes, red ni permisos. No hay secretos ni rutas personales en lo versionado. `web/` no cambia. Ninguna prueba ni el banco usan inferencia real. |
| 7 | Cumple | Sin cambios de CLI, configuración, panel, API, estado ni `custodia-sdd/1`. Los modos manual y adaptativo conservan su política. El banco no modifica la política de producción. |
| 8 | Cumple | `orchestration.md`, `testing.md`, `validation.md` y `CHANGELOG.md` describen el comportamiento, la simulación y que el ensayo real no está implementado. Los README no requieren cambios. |
| 9 | Cumple con esta ronda | Esta ronda es el veredicto de la auditoría final. |
| 10 | Cumple | Las órdenes de `quickstart.md` y mis sondas se reproducen en directorios temporales. |
| 11 | Cumple | Árbol limpio y commits citados existentes. Observación R1-01 sobre el último commit de T004. |
| 12 | Cumple | Las limitaciones están en `validation.md` y en la sección siguiente: ensayo real sin ejecutar, simulación que recomienda por construcción y Bubblewrap no ejercitado en las pruebas de copias. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/008-revision-eficiente/tasks.md:62-63` | Trazabilidad (principio IX) | El campo `Commit` de T004 cita `2c52b9bd6d70` y la aprobación cubre `a773642da178`, pero el código de T004 en HEAD incluye `2955e83`, posterior a la aprobación. Solo aparece en `analysis.md` y `validation.md`, no en `tasks.md`. Esta auditoría lo cubre y lo verifica (sondas anteriores), de modo que no afecta a la aceptación. | Añadir `2955e83` al campo `Commit` de T004 o a su nota al cerrar la especificación. Opcional. |
| R1-02 | LOW | `specs/010-ensayo-real-revision/spec.md:49,72-74` | SPEC-010 (borrador) | Permanecen los residuos que anotó la ronda 4 de la revisión de la especificación como R4-03: AC-005 figura antes que AC-004, FR-004 reúne varias obligaciones y no hay un requisito para la reproducción de cada rechazo en una copia limpia con Bubblewrap. SPEC-010 está en `DRAFT` y fuera del alcance auditado. | Resolverlo al redactar las fases 1 a 6 de SPEC-010. No bloquea SPEC-008. |

### Limitaciones

- El ensayo real con motor local no se ha ejecutado ni su ejecutor está implementado: pasa a SPEC-010, con autorización expresa del responsable. AC-006 y AC-007 se verifican con simulación y con una matriz sintética. No se atribuye ahorro ni mejora de calidad a la política candidata. La recomendación «adoptar candidata» de la simulación es consecuencia de los datos prefijados, no una medición.
- Las pruebas de copias simulan `sandbox.invoke` y `sandbox.check`: no se ejercitó Bubblewrap real. Mis sondas de `release_copy` usaron árboles sintéticos y llamadas directas, no una sesión aislada con carpetas sin permisos creadas por Bubblewrap.
- Solo hay un intérprete de Python 3.14 en este entorno. La afirmación de `validation.md` de que la suite pasó con Python 3.11.17 durante T003 se toma de su revisión: aquí no se pudo reproducir. El código revisado no usa funciones propias de 3.12 (`onexc` ni f-strings con la misma comilla anidada).
- No se ejecutó Ruff por no estar instalado. No se comprobó el navegador porque la especificación no modifica `web/`. Los ensayos de `--local` usaron un servidor HTTP de loopback propio y datos sintéticos, sin red externa, sin cuota y sin inferencia real.
- Siguen aceptados como deuda desde las rondas anteriores que «temporal» sea cualquier subdirectorio del directorio temporal del sistema, que las pistas de variante del banco sean una lista cerrada, la profundidad de recursión de `rmtree` en Python 3.11 y los dos detalles menores de T002. Ninguna afecta a la aceptación.
- No se leyeron `.local/` ni archivos ignorados por Git.

- Veredicto: APPROVED
