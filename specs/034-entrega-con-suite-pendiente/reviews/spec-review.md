# Revisión · SPEC-034

## Ronda 1 · 2026-12-23

- Especificación: SPEC-034
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance, `specs/index.md`, la constitución, el flujo de trabajo, la política de QA y la Definition of Ready. Como contraste, `core/office.py`, `core/common.py`, `tests/test_review_first.py`, `tests/test_long_checks.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md` y `docs/development/validation.md`
- Commit revisado: 31996c535b6b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit esperado y árbol limpio |
| Suite completa, repartida por módulos en procesos paralelos | 770 pruebas, 0 fallos |
| Lectura de `receipt`, `check_order`, `brief`, `nudge`, `Office.memory`, `Office.execute`, `Office.save_turn`, `Office.finish` y `Office.escalate` | El problema y el comportamiento existente están bien descritos. `stalls` se pone a cero con cualquier checkpoint nuevo |
| Prototipo de los puntos 1 a 6 del plan en un worktree temporal, ya retirado, con la suite completa | Ninguna prueba existente falla. El diseño es viable |
| Prototipo: cinco `YIELD` seguidos de desarrollo que solo editan un documento versionado | El tercero abre la ronda de recuperación y los checkpoints se conservan. La sesión 4, tras tres relevos sin avance, no recibe el aviso de FR-005 (R1-01) |
| Prototipo: `YIELD` de QA, `FAIL` de QA y corrección | El encargo de corrección afirma que el relevo anterior no cambió código (R1-02) |
| Prototipo: `YIELD` con solo documentos y después una sesión con código que termina en `SILENT` o falla la comprobación | El encargo siguiente también lo afirma, aunque la sesión anterior cambió código (R1-02) |
| Prototipo: corrección con `YIELD` sin cambios y `OK` sin cambios | El `OK` que pide el aviso termina en `NOCHANGE` y suma un fallo (R1-08) |
| `git diff --raw` y `git diff-tree -r --raw` en un repositorio temporal con submódulo | Con `ignore = all` en `.gitmodules`, las dos órdenes omiten el cambio del submódulo. Con `--ignore-submodules=none`, `git diff --raw` lo muestra (R1-07) |
| Trazabilidad e identificadores | 7 requisitos, 6 criterios y 2 tareas enlazados. Sin ciclos. Incremento `PATCH` correcto para una corrección |
| Autorizaciones | La aclaración del 2026-12-23 cubre el ensayo con el modelo del responsable. No hay cambios de seguridad ni de permisos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/034-entrega-con-suite-pendiente/plan.md:42` | SPEC-034-FR-005, SPEC-034-AC-004 | El aviso depende de `stalls` mayor que cero, pero `Office.escalate` pone `stalls` a cero en el tercer relevo sin avance. La sesión siguiente, que es la que sigue a la cadena completa, no lo recibe. Solo recibe `RECOVERY`, que pide cambiar de estrategia y escribir «la versión mínima», lo contrario de entregar una tarea terminada. FR-005 y AC-004 no exceptúan ese caso, así que el diseño los incumple | Definir en el plan cómo llega el aviso a la sesión que sigue a una ronda abierta por relevos sin avance y cómo convive con `RECOVERY`, sin campos nuevos en el estado. Añadir ese caso a AC-004 y a las pruebas. Si se quiere excluir, declararlo en FR-005 con su motivo |
| R1-02 | HIGH | `specs/034-entrega-con-suite-pendiente/plan.md:42` | SPEC-034-FR-005, SPEC-034-AC-004 | `stalls` mayor que cero no equivale a que la sesión anterior terminara sin avance. El contador lo comparten QA y desarrollo, y no se reinicia con `FAIL` de QA, `SILENT`, `RETRY`, `GATE` ni `REFOCUS`. Tras un `YIELD` y un `FAIL` de QA, el encargo de corrección dice «El relevo anterior no cambió código ni pruebas… si el criterio está cumplido… entrega con OK» junto al defecto que QA acaba de rechazar. Tras una sesión que sí cambió código y no pasó la comprobación ocurre lo mismo. El texto es falso y empuja a entregar sin corregir | Condicionar el aviso a que la última sesión de la tarea fuera un relevo sin avance de desarrollo o corrección, no solo al contador. Añadir a los casos límite, a AC-004 y a las pruebas el rechazo de QA tras un `YIELD` de QA y la sesión con código que termina en `SILENT`, `GATE` o `REFOCUS` |
| R1-03 | MEDIUM | `specs/034-entrega-con-suite-pendiente/tasks.md:29` | SPEC-034-FR-006, SPEC-034-AC-006 | `docs/reference/configuration.md:87` describe el límite como «3 relevos sin cambios», que dejará de ser exacto. Ni el plan ni las tareas incluyen ese archivo | Añadirlo a los archivos relevantes del plan y a T002 |
| R1-04 | MEDIUM | `specs/034-entrega-con-suite-pendiente/plan.md:78` | SPEC-034-AC-005 | El ensayo que decide AC-005 no se puede repetir con lo escrito. Faltan el proyecto sintético, su comando y la duración recordada, la fase, la nota del relevo, cómo se cuentan los fallos técnicos y cómo se decide que una sesión «da por superada» la suite. Tampoco se dice si el ensayo incluye el aviso de T002, que cambia el mismo encargo después de medirlo. Un revisor no podría comprobar el criterio (VIII.1) | Describir en el plan esas condiciones y la regla de recuento, indicar qué evidencia publicable quedará en el registro de validación, y decidir si se repite tras T002 o se declara como límite |
| R1-05 | LOW | `specs/034-entrega-con-suite-pendiente/plan.md:37` | SPEC-034-FR-001 | La continuación `FAIL` de desarrollo pide usar `YIELD` si «falta algo externo», y el recibo nuevo reserva `YIELD` para trabajo propio sin terminar. El mismo mensaje tendría las dos instrucciones | Ajustar una de las dos frases para que un impedimento externo real siga teniendo salida |
| R1-06 | LOW | `specs/034-entrega-con-suite-pendiente/spec.md:55` | SPEC-034-FR-001 | El aviso también aparece con comandos cortos o de duración desconocida, que el agente sí debe ejecutar. La frase «Si solo falta la ejecución completa que hace Custodia, emite OK» puede leerse como permiso para no ejecutarlos. La comprobación lo detectaría, a costa de un fallo de entrega | Limitar la frase a la ejecución que el encargo permite dejar pendiente, o anotar el efecto como riesgo aceptado |
| R1-07 | LOW | `specs/034-entrega-con-suite-pendiente/plan.md:39` | SPEC-034-FR-003 | `git diff --raw` omite los cambios de un submódulo con `ignore = all`, en la configuración o en `.gitmodules`. Un relevo que cambie el submódulo y un documento contaría como sin avance, aunque FR-003 cuenta «cualquier otra ruta» como avance | Añadir `--ignore-submodules=none` a la orden |
| R1-08 | LOW | `specs/034-entrega-con-suite-pendiente/plan.md:42` | SPEC-034-FR-005 | En una corrección sin cambios desde el rechazo, o en un desarrollo sin ningún cambio, `wip` es falso. El `OK` que sugiere el aviso termina en `NOCHANGE` y suma un fallo | Omitir la invitación a entregar cuando no hay trabajo guardado, o registrar el caso límite |
| R1-09 | LOW | `specs/034-entrega-con-suite-pendiente/spec.md:27` | SPEC-034-FR-003 | O2 promete la recuperación de una cadena sin avance «sea cual sea su causa», pero el alcance excluye `ROTATE`, las tareas sin comando y los relevos que crean archivos. En el prototipo, un `ROTATE` con solo documentos entre dos `YIELD` pone el contador a cero | Acotar O2 a los relevos que cubre FR-003 |

### Limitaciones

- No se repitió el ensayo con un modelo real ni se comprobaron los datos citados (14 relevos, 4 de 5 `YIELD` y 10 `OK` de 10). El encargo excluye el motor local. No bloquea esta revisión, pero AC-005 necesitará evidencia propia en T001.
- El caso de `REFOCUS` de R1-02 se dedujo de la lectura de `Office.finish`. Los demás casos se ejecutaron con agentes simulados.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-034
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `quickstart.md`, `checklists/requirements.md` y los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 1
- Modelo: Claude Opus 5.6
- Documentos evaluados: los del alcance. Como contraste, `core/office.py`, `core/sandbox.py`, `core/common.py` y `docs/development/testing.md`
- Commit revisado: ec2031d700f2

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde 31996c535b6b | Commit esperado, árbol limpio y cambios solo en la carpeta de la especificación |
| Suite completa, repartida por módulos en procesos paralelos | 770 pruebas, 0 fallos |
| Prototipo de los puntos 1 a 6 del plan corregido en un worktree temporal, ya retirado, con la suite completa | Ninguna prueba existente falla |
| Prototipo: cinco `YIELD` de desarrollo que solo editan un documento versionado, con un reinicio | El tercero abre la recuperación. Las sesiones 2 a 5 reciben el aviso, también la que sigue a la ronda. El historial y el relevo guardan la nota original |
| Prototipo: `YIELD` y `FAIL` de QA, y `YIELD` sin avance seguido de `SILENT` o de una comprobación fallida | El encargo siguiente no lleva el aviso |
| Prototipo: corrección con `YIELD` sin cambios tras un rechazo | El aviso pide completar lo que falte y no menciona `OK` |
| Prototipo: archivo nuevo, permiso de ejecución, sustitución por un enlace y borrado | Cada uno pone el recuento a cero |
| Guion de `quickstart.md` con `sandbox.invoke` y la configuración simulados, en sus dos variantes | Funciona con las firmas actuales. La variante con relevo recibe el aviso de `stalled_note` |
| Lectura de `sandbox.invoke` | Un corte por tiempo devuelve `STOP` y no lanza `Stop` (R2-01) |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido. El aviso va en la nota, que `escalate` conserva. Queda un matiz sobre su convivencia con `RECOVERY` (R2-03) |
| R1-02 | Corregido. Cada turno sustituye la nota. FR-005, AC-004 y los casos límite lo recogen |
| R1-03 | Corregido en el plan y en T002 |
| R1-04 | Corregido. `quickstart.md` fija el proyecto, el guion y las reglas de recuento, y el ensayo se repite tras T002 |
| R1-05 | Corregido. El recibo admite `YIELD` si falta algo externo |
| R1-06 | Corregido. La indicación exige que el comando dure 10 minutos o más |
| R1-07 | Corregido con `--ignore-submodules=none` |
| R1-08 | Corregido. Sin trabajo guardado, el aviso no invita a entregar |
| R1-09 | Corregido. O2 coincide con FR-003 |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/034-entrega-con-suite-pendiente/quickstart.md:88` | SPEC-034-AC-005 | Las reglas citan `TIEMPO`, pero `sandbox.invoke` captura el corte y devuelve `STOP`. Además, el guion solo imprime las líneas de evidencia que nombran CA-3 o la suite: si el estado está en la línea siguiente a un encabezado, la lectura daría la sesión por fallida sin serlo | Contar como no entregada cualquier sesión sin `OK` e imprimir `evidencia.md` completo |
| R2-02 | LOW | `specs/034-entrega-con-suite-pendiente/plan.md:42` | SPEC-034-FR-005 | «En ese caso» sigue a la frase sobre `ROTATE` y no aclara que se refiere a un `YIELD` sin avance. El plan y `tasks.md:5` aún dicen que las dos tareas modifican `brief`, y T002 ya no lo hace. T002 cubre AC-005 sin citar FR-001 | Precisar la condición, actualizar el motivo de la dependencia y añadir FR-001 a T002 |
| R2-03 | LOW | `specs/034-entrega-con-suite-pendiente/plan.md:42` | SPEC-034-FR-005 | Tras abrir una ronda, el encargo lleva el aviso y también `RECOVERY`, que pide cambiar de estrategia y escribir primero la versión mínima. Para una tarea terminada son indicaciones opuestas, y el plan no lo menciona | Registrarlo como riesgo aceptado o indicar cuál prevalece |

Los tres pueden corregirse durante la implementación o aceptarse como deuda: no cambian requisitos ni criterios.

### Limitaciones

- No se ejecutó el ensayo con un modelo real, porque el encargo excluye el motor local. No bloquea esta revisión: AC-005 se comprueba en T002.
- Las cifras del problema y del prototipo anterior con modelo real no se pudieron contrastar.

- Veredicto: APPROVED
