# Revisión · SPEC-027

## Ronda 1 · 2026-12-22

- Especificación: SPEC-027
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/027-internet-permanente/`, constitución, flujo de trabajo, política de QA, Definition of Ready e índice
- Commit revisado: 7a9bfbafb42b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio |
| Módulos `tests/test_*.py` con `unittest`, en procesos simultáneos y con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 22 módulos, 626 pruebas, todos OK, 1 omitida. Incluye `test_docs` (56) y `test_transport` (13) |
| `node --check web/app.js` | Correcto |
| `python3 tests/panel_reasoning.py`, como lo escribe `tasks.md` | Falla: `ModuleNotFoundError: No module named 'core'` |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` | Falla: Node no encuentra el módulo `playwright` en este entorno |
| Lectura de los lectores de `internet` (`common.validate`, `sandbox.profile`, `sandbox.invoke`, `office.execute`) y búsqueda en `core/`, `web/`, `tests/`, `docs/` y README | El inventario de lectores y textos es correcto. `conduct_local`, `live`, `live_queue`, `hard_pilot` y `adaptive_trial` siguen forzando `internet=False` en memoria |
| `spec.authoring_prompt` ejecutado con un proyecto sintético | El encargo no contiene «Tienes Internet» ni menciona el proxy |
| `sandbox.profile` con `DEFAULT` sin el campo | Hoy queda sin Context7: confirma que hay que cambiar el valor por defecto |
| `git diff --stat main` | Solo artefactos de SPEC-027 y la fila del índice |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/027-internet-permanente/plan.md:35`, `specs/027-internet-permanente/tasks.md:15`, `core/office.py:2528` | SPEC-027-FR-001, AC-001 | FR-001 exige que toda sesión de OpenCode lo indique en su encargo. La documentación con OpenCode llama a `sandbox.invoke` con `spec.authoring_prompt` (`core/office.py:2533`), que no dice nada de la red. El diseño solo cambia el valor que `execute` pasa a `brief`, y `core/spec.py` no figura en la tarea. Con el plan aprobado, el MUST quedaría incumplido | Incluir en el diseño, la tarea y las pruebas la indicación de red en el encargo de documentación con OpenCode, o limitar expresamente FR-001 a las sesiones de desarrollo, corrección, revisión y auditoría y justificarlo |
| R1-02 | MEDIUM | `specs/027-internet-permanente/plan.md:118`, `core/office.py:2109` | SPEC-027-FR-001, FR-004 | Una tarea con sesión reanudable continúa con `nudge`, que no repite el estado de la red. Si la sesión empezó con la opción desactivada, su contexto conserva «No hay acceso a Internet.» aunque ya tenga proxy y Context7. El plan y los casos límite no lo tratan | Decidir y registrar el comportamiento: indicar la red en la continuación, abrir una sesión nueva o aceptar la limitación y acotar FR-001 |
| R1-03 | MEDIUM | `specs/027-internet-permanente/plan.md:48`, `specs/027-internet-permanente/spec.md:87` | SPEC-027-FR-005, AC-005 | FR-005 exige que la ayuda del panel explique qué implica la salida permanente para el contenido del proyecto. El texto de ayuda diseñado solo menciona el envío a proveedores de Claude Code y Codex, no que el modelo local pueda enviar contenido a sitios públicos. AC-005 solo lo comprueba en el entorno de los agentes, así que nada detectaría la omisión | Añadir esa advertencia al texto de ayuda diseñado, en los dos idiomas, y exigirla en AC-005 |
| R1-04 | MEDIUM | `specs/027-internet-permanente/plan.md:91`, `specs/027-internet-permanente/plan.md:136` | SPEC-027-AC-001 | La tabla de riesgos promete una prueba del perfil, del proxy y del encargo, pero la estrategia de pruebas no comprueba que `sandbox.invoke` arranque el proxy con una configuración validada. Además, «`Office.execute` o `brief`» permite probar solo `brief`, que no cubre el valor por defecto que cambia en `execute` | Prever una prueba de `invoke` (con doble de `net.services`) y una del encargo a través de `Office.execute` |
| R1-05 | MEDIUM | `specs/027-internet-permanente/tasks.md:18` | SPEC-027-AC-002 | La validación `python3 tests/panel_reasoning.py` falla tal como está escrita. La orden documentada en el registro de validación y usada por SPEC-017 lleva `PYTHONPATH=.` | Escribir `PYTHONPATH=. python3 tests/panel_reasoning.py` y anotar que requiere Playwright |
| R1-06 | LOW | `specs/027-internet-permanente/tasks.md:18` | SPEC-027-AC-006 | `git diff --stat main -- core/net.py` no cubre montajes, herramientas denegadas ni `sandbox.check`, y queda vacío por construcción si se ejecuta ya integrado en `main` | Comparar contra el commit base fijo e incluir la revisión del diff de `core/sandbox.py` |
| R1-07 | LOW | `specs/027-internet-permanente/plan.md:55` | SPEC-027-FR-005 | `configuration.md` debe citar «la versión asignada», que no existe hasta la convergencia, posterior a T001 | Indicar que ese número se añade al asignar la versión, o redactarlo sin número |

Resto de dimensiones: el tipo Seguridad, la autorización de III.7, el incremento MAJOR con su justificación e incompatibilidad y la trazabilidad de identificadores son correctos. El alcance está bien delimitado y la solución es viable y proporcionada.

### Limitaciones

No se ejecutó `./custodia test` como una sola orden secuencial: se ejecutaron todos los módulos en procesos simultáneos. No se hizo el recorrido en navegador porque falta Playwright. No bloquea esta revisión de especificación, pero AC-002 y el principio VIII.3 lo exigirán al revisar la tarea. No se ejecutó inferencia real ni se leyeron `.local/` ni archivos ignorados.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-027
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code, el mismo de la ronda 1, sin participación en el trabajo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/027-internet-permanente/` e índice
- Commit revisado: d9db08cdc376

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio |
| `git diff 7a9bfba d9db08c` | Solo cambian artefactos de SPEC-027. Sin cambios en `core/`, `web/`, `tests/` ni `docs/` |
| Módulos `tests/test_*.py` en procesos simultáneos, con datos temporales | 22 módulos, 626 pruebas, todos OK, 1 omitida |
| `node --check web/app.js` | Correcto |
| `git merge-base HEAD main` y `git diff --stat 9ac3522 -- core/net.py` | El commit base es `9ac3522` y no hay diferencias |
| Lectura de `nudge`, `Office.document`, `Office.cycle` y las pruebas que usan `nudge` | El diseño es viable y las pruebas actuales usan comparaciones parciales |
| Contraste del texto de red de `brief` (`core/office.py:846`) con `spec.authoring_prompt` (`core/spec.py:465`) | Contradicción descrita en R2-01 |

### Hallazgos

Estado de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido: FR-001, AC-001, el plan y las pruebas cubren la documentación con OpenCode. El texto elegido introduce R2-01 |
| R1-02 | Corregido: `nudge` indica la red y hay un caso límite registrado |
| R1-03 | Corregido: el texto de ayuda y AC-005 incluyen el envío a sitios públicos en los dos idiomas |
| R1-04 | Corregido: se prevén pruebas de `invoke` y de `Office.cycle` |
| R1-05 | Corregido: la orden lleva `PYTHONPATH=.` y anota Playwright |
| R1-06 | Corregido: compara con el commit base e incluye la lectura del diff de `core/sandbox.py` |
| R1-07 | Corregido: no cita la versión |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `specs/027-internet-permanente/plan.md:45`, `core/spec.py:465`, `core/office.py:849` | SPEC-027-FR-001 | El diseño añade al encargo de documentación la constante `NETWORK` completa, que termina en «La comprobación de Custodia se ejecuta sin Internet: deja en /work las dependencias que necesiten las pruebas». `authoring_prompt` ordena lo contrario: «En /work solo van la documentación y los recursos», sin carpetas auxiliares ni prototipos. El agente documentador recibiría dos órdenes incompatibles | Separar en `NETWORK` la indicación de acceso de la orden sobre dependencias y enviar a `document` solo la primera. Añadir a la prueba del encargo de documentación que no contiene esa orden |
| R2-02 | LOW | `specs/027-internet-permanente/spec.md:57`, `specs/027-internet-permanente/spec.md:85` | SPEC-027-FR-001, AC-001 | AC-001 exime el mensaje que solo corrige el formato del recibo, pero FR-001 exige la indicación al continuar una sesión guardada, sin excepción. Además, a la enumeración del Then de AC-001 le falta la conjunción | Recoger la excepción en FR-001 y arreglar la frase |

### Limitaciones

No se repitió el recorrido en navegador: falta Playwright y `web/` no ha cambiado. No bloquea esta revisión. No se ejecutó `./custodia test` como una sola orden secuencial, ni inferencia real, ni se leyeron `.local/` o archivos ignorados.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-027
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code, el mismo de las rondas anteriores, sin participación en el trabajo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/027-internet-permanente/` e índice
- Commit revisado: 234f58ba05ae

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio |
| `git diff d9db08c 234f58b` | Solo cambian `spec.md`, `plan.md`, `analysis.md` y este informe. Sin cambios en `core/`, `web/`, `tests/` ni `docs/` |
| Contraste del nuevo diseño de `NETWORK` con `brief` y `spec.authoring_prompt` | La parte de acceso no contiene órdenes de implementación y `brief` conserva su texto |
| Coherencia entre FR-001, AC-001, plan y tarea | La excepción del recibo y la ausencia de la orden de dependencias coinciden |
| Módulos `tests/test_*.py` en procesos simultáneos, con datos temporales | 22 módulos, 626 pruebas, ningún fallo |
| `node --check web/app.js` | Correcto |

### Hallazgos

| Id | Estado |
| --- | --- |
| R1-01 a R1-07 | Corregidos, como registra la ronda 2 |
| R2-01 | Corregido: `document` recibe solo `NETWORK` y AC-001 exige que no aparezca la orden sobre las dependencias |
| R2-02 | Corregido: FR-001 recoge la excepción y la frase de AC-001 está completa |

No hay hallazgos nuevos.

### Limitaciones

No se repitió el recorrido en navegador: falta Playwright y `web/` no ha cambiado. AC-002 y el principio VIII.3 lo exigirán al revisar T001. No se ejecutó `./custodia test` como una sola orden secuencial, ni inferencia real, ni se leyeron `.local/` o archivos ignorados. Nada de esto bloquea la aceptación.

- Veredicto: APPROVED
