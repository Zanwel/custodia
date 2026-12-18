# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: auditoría final de la especificación completa (T001 a T006, FR-001 a FR-007, NFR-001, AC-001 a AC-009), Definition of Done, diff de la asignación 2.6.0 (constante, cabecera, CHANGELOG, Configuración), commit `a604a41` (corrección de R1-01 a R1-04 de T006, sin revisión propia) y deuda declarada en los informes de tarea
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/010-ensayo-real-revision/{spec,plan,tasks}.md`, `specs/definition-of-done.md`, `specs/004-razonamiento-qa/spec.md` (solo la dependencia), `tests/review_cases.py`, `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `docs/development/{validation,testing}.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`
- Commit revisado: 9089ad789423

### Comprobaciones ejecutadas

HEAD es `9089ad789423` y el árbol está limpio. HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. No se usó el motor ni la nube, no se ejecutó `--local --run` y no se leyó `.local/` ni el estado privado del ensayo.

| Comprobación | Resultado |
| --- | --- |
| `./custodia test` | 477 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 65 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Termina con código 0 y «adoptar candidata». Es una simulación con datos prefijados, no evidencia de rendimiento |
| Calendario propio (`schedule()` con los valores por defecto) | 384 elementos únicos: 360 revisiones y 24 planes. Cobertura completa coherente con FR-004 |
| Huella de lo medido (`fingerprint()`) en dos procesos con `PYTHONHASHSEED` distinto | Mismo valor (`e3f9ff57cb5d590e`): es determinista y no depende de direcciones de memoria |
| `canonical()` con una nota de ejemplo | Conserva la primera frase de cada campo etiquetado, sin depender de la variante |
| Lectura de la lista de pruebas de `test_review_trial.py` | Cubren: cobertura y rotación, cierre por motor ocupado al inicio y a mitad de un plan conservando el estado, reanudación sin repetir, clasificación vacía, inválida o de más, marca provisional y su ausencia en la entrada estándar, falsos OK interceptados aparte y dentro del total, cierre limpio por recibos no presentables, oráculo fuera de los montajes del revisor y del plan, plazos con reloj inyectado, huella y configuración fija. Los escenarios que no ejecuté con dobles propios los comprobé por lectura de su prueba |
| Revisión de `a604a41` | `fingerprint()` entra en `fixed_config`, y una huella distinta invalida el estado sin tocarlo (prueba nueva con `NOTE`, `CANONICAL_VERSION` e instancias). `testing.md` documenta el recibo canónico, la instrucción de formato y el cierre sin veredicto. `validation.md` aclara el denominador (14 de 36), que los cambios posteriores no se midieron en una ejecución completa y que el estado del primer intento ya no es reanudable. Reformula la frase sobre la política vigente. R1-01 a R1-04 de T006 quedan corregidos, sin defectos nuevos |
| Versión 2.6.0 | `core/common.py` y Configuración dicen `2.6.0`. La cabecera de `spec.md` dice `Versión: 2.6.0` e `Incremento: MINOR`. `CHANGELOG.md` tiene la sección `2.6.0` con `Incremento: MINOR` y `SPEC-010`, anterior a `2.5.5`. Coherente con la DoD 13. MINOR es defendible porque añade la entrada `--run` de un ejecutor de pruebas |

### Valoración del cierre sin veredicto

- **Tareas.** T001 a T006 están `VERIFIED` con revisión `APPROVED`. Las pruebas pasan y no hay hallazgos CRITICAL ni HIGH abiertos en las revisiones de tarea. Como entrega (ejecutor, casos, estado reanudable, clasificación, cierre limpio), la especificación está cumplida y es sólida.
- **FR-001, FR-002, FR-003, FR-004, FR-006, NFR-001, AC-001 a AC-005, AC-008.** Cumplidos, con evidencia en pruebas con dobles. La ejecución real aportó cobertura completa (360 revisiones y 24 planes), pero no puedo comprobar sus cifras sin leer el estado privado.
- **AC-007 (segunda cláusula).** Cumplido: entorno válido y clasificación ciega imposible, cierre sin veredicto.
- **AC-009 y FR-007.** Cumplidos por vacuidad: no hay clasificación, ni de persona ni provisional, y por tanto nada que marcar. Lo dicen el registro y la aclaración.
- **AC-006 (primera cláusula) y FR-005.** No cumplidos tal como están redactados. AC-006 exige que con cobertura completa el registro contenga el veredicto, y FR-005 (MUST) exige registrar el veredicto para que SPEC-004 lo cite. La ejecución real tuvo cobertura completa y no emitió veredicto. AC-007 (segunda cláusula) prevé justo ese cierre, de modo que el criterio de aceptación se contradice con otro de la propia especificación. La contradicción se resolvió después de los hechos con una aclaración fechada, sin tocar los requisitos ni los criterios. La regla de [Discrepancias](../../workflow.md#discrepancias) pide no ajustar un requisito en silencio, y la [gestión de cambios](../../workflow.md#gestión-de-cambios) devuelve a revisión un cambio sustancial de un criterio aprobado.
- **Criterio de éxito.** No se alcanzó. Pide «una recomendación o la conclusión de conservar la política vigente». El cierre sin veredicto no es ninguna de las dos. El registro lo reconoce con honestidad («nada cambia, sin que el ensayo respalde ni contradiga la política»), y esa honestidad es correcta: no debe presentarse como el veredicto «conservar la vigente», que exige resultados clasificados.
- **Por qué no `VERIFIED` todavía.** La [DoD](../../definition-of-done.md) exige todos los requisitos MUST satisfechos (1) y la [política de QA](../../qa-policy.md) impide aprobar con un MUST o un criterio incumplidos. Ni `BLOCKED` ni la cancelación reflejan lo ocurrido: la entrega está completa y el resultado negativo es del motor y del formato de los recibos, no del trabajo. La salida limpia es formalizar el resultado negativo con la gestión de cambios (R1-01).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/010-ensayo-real-revision/spec.md`, FR-005, AC-006 y «Criterios de éxito»; aclaración de 2026-12-18 | SPEC-010-FR-005, SPEC-010-AC-006 | FR-005 y la primera cláusula de AC-006 exigen un veredicto con cobertura completa, y el resultado real no lo tiene. AC-007 prevé el cierre sin veredicto por clasificación imposible, por lo que los criterios se contradicen, y el criterio de éxito no se alcanzó. La aclaración posterior lo describe, pero no cambia los requisitos ni el criterio: un lector de SPEC-004 o de la DoD sigue leyendo un MUST incumplido | Aplicar la gestión de cambios: reformular FR-005, AC-006 y el criterio de éxito para admitir explícitamente «cierre sin veredicto y sin recomendación por clasificación ciega imposible, con cobertura y agregados informativos» como resultado válido pero no exitoso, retirar o precisar la primera cláusula de AC-006, devolver la especificación a revisión (`spec-review.md`, ronda nueva) y repetir la auditoría final. Alternativa: declarar `BLOCKED` con el motivo «el ensayo no produjo veredicto» hasta que una ronda nueva lo emita (nuevo formato de recibo o clasificación por persona) |
| R1-02 | MEDIUM | `specs/010-ensayo-real-revision/tasks.md`, T006 (`- Commit:`) | SPEC-010-FR-005 | `9089ad7` quitó `a604a41a3b9d` de la lista de commits de T006. Ese commit cambia código de producción del banco (`fixed_config`), documentación y pruebas, se hizo tras la aprobación de T006 y no tenía revisión propia. La DoD 11 exige commits citados en `tasks.md`, y ahora el último cambio de comportamiento de la tarea no consta. Esta auditoría lo cubre | Volver a citar `a604a41a3b9d` en T006 y referenciar esta ronda como su revisión, o declarar en T006 que su QA se completa en la auditoría final |
| R1-03 | LOW | `tests/review_trial.py`, `fingerprint` y `CANONICAL_VERSION` | SPEC-010-FR-004 | La huella solo reacciona a datos (casos, planes, atributos, `NOTE`) y a un entero que alguien debe subir a mano. Un cambio en las reglas de `canonical`, de `unpresentable` o de `sanitize` (SPEC-014) sin subir `CANONICAL_VERSION` no invalida el estado. Aceptable mientras la deuda sea conocida | Documentar en `testing.md` o en un comentario junto a `CANONICAL_VERSION` que debe subirse al cambiar `canonical` o `unpresentable`, o incluir en la huella el código fuente de ambas funciones |
| R1-04 | LOW | `specs/004-razonamiento-qa/spec.md`, líneas de «Recomendación» y de los casos límite | SPEC-004-FR-002 | SPEC-004 enumera como cierres sin recomendación el veredicto «conservar la vigente» y la cobertura incompleta, y recoge «cualquier otro cierre», pero no nombra el cierre por clasificación imposible, que es el que ocurrió. Prevé proponer la cancelación de SPEC-004 ante cualquier cierre sin recomendación, una consecuencia desproporcionada si la causa es el formato de los recibos y no la política | Cuando se repare R1-01, precisar en SPEC-004 que este cierre no equivale a «conservar la vigente» y que la cancelación la decide el responsable con ese matiz |

### Qué debe pasar con SPEC-004

- SPEC-004 sigue `READY`. No puede pasar a `IN_PROGRESS` mientras SPEC-010 no esté `VERIFIED` y, aun entonces, su T001 concluiría sin recomendación: `core/reasoning.py` no cambia (`git diff 8925a12 -- core/reasoning.py` vacío).
- La cancelación que prevé SPEC-004 es una decisión del responsable y no debe tomarse de forma automática. El ensayo no demostró que la política vigente sea mejor o suficiente: demostró que el motor y el formato de recibos no permiten una clasificación ciega. Conviene que el responsable elija entre cancelar SPEC-004, mantenerla `READY` a la espera de una segunda ronda del banco (otra especificación: recibos estructurados por formato, clasificación por una persona a partir de los recibos medidos, otro motor) o dejarla `BLOCKED` con ese motivo.
- Sin recomendación, nada cita a SPEC-004 como respaldada por SPEC-010.

### Deuda declarada y aceptada

- La aplicación efectiva del nivel de razonamiento en el servidor no es verificable desde Custodia: la medida es la del nivel solicitado. Aceptada, declarada en el registro de validación.
- Los cambios posteriores al primer intento (`NOTE`, recibo canónico, casos A y B, cierre limpio) se probaron con dobles y con un piloto de 36 revisiones (14 presentables), no en una ejecución completa nueva. Declarado en el registro.
- El estado privado del primer intento ya no es reanudable con el código actual. Declarado.

### Limitaciones

No ejecuté el ensayo ni abrí el estado privado ni los recibos, por la instrucción del encargo y por la privacidad: los agregados de la tabla informativa y las cifras «186 de 186», «0 interceptados» y «14 de 36» se comprueban solo por coherencia interna con el diff y con el informe de T006. No reproduje la imposibilidad de clasificar con recibos reales. No ejecuté el navegador, porque la especificación no toca `web/`. Los escenarios del encargo que no reproduje con un doble propio (reanudación, clasificación inválida, marca provisional, falsos OK interceptados, cierre por recibos no presentables, oráculo fuera de los montajes) los comprobé por lectura de la prueba correspondiente y por la suite. R1-01 bloquea la aprobación. R1-02 a R1-04 pueden corregirse en el mismo commit.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-010
- Alcance: auditoría final (nueva ronda) de la especificación completa (T001 a T006, FR-001 a FR-007, NFR-001, AC-001 a AC-009), Definition of Done, versión 2.6.0, reformulación de FR-005, AC-006 y el criterio de éxito (aprobada en la ronda 5 de `spec-review.md`), aclaración de SPEC-004, roadmap, commit `a604a41` (corrección de T006 sin revisión propia) y resolución de R1-01 a R1-04 de la ronda 1
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/010-ensayo-real-revision/{spec,tasks}.md`, `reviews/spec-review.md` (ronda 5), `specs/004-razonamiento-qa/spec.md`, `specs/index.md`, `specs/roadmap.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`, `docs/development/{testing,validation}.md`, `tests/review_trial.py`, `tests/test_review_trial.py`, diff de `a604a41`
- Commit revisado: 566a358493ca

### Comprobaciones ejecutadas

HEAD es `566a358493ca` y `git status --short` está vacío. HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. No se usó el motor ni la nube, no se ejecutó `--local --run` y no se leyó `.local/`.

| Comprobación | Resultado |
| --- | --- |
| `./custodia test` | 477 pruebas, OK (incluye `test_docs.py`) |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 65 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Código 0 y «adoptar candidata», marcado como simulación sin valor de evidencia |
| Diff de `a604a41` | `fingerprint()` (SHA-256 de casos, planes, atributos, `NOTE` y `CANONICAL_VERSION`) entra en `fixed_config`. La prueba nueva comprueba que cambiar `NOTE`, `CANONICAL_VERSION` o una instancia cambia la huella, que el estado guardado no se toca y que se interrumpe con «configuración fija». `testing.md` y `validation.md` documentan el recibo canónico, la huella y que lo posterior no se midió en una ejecución completa. Sin defectos de comportamiento |
| Cabecera, índice, tareas | `spec.md` e índice en `IN_FINAL_REVIEW`, tareas T001 a T006 `[x]` `VERIFIED` con QA `APPROVED`. T006 cita el commit `b8466f45d8d8`, la nota de la reformulación y la revisión de la corrección en esta auditoría |
| Versión 2.6.0 | `core/common.py`, Configuración, cabecera (`MINOR`) y sección `2.6.0` de `CHANGELOG.md` coinciden y preceden a `2.5.5` |
| Reformulación | FR-005, AC-006 y el criterio de éxito admiten el cierre sin veredicto por clasificación imposible o cobertura incompleta, sin convertirlo en recomendación. AC-006 ya no contradice a AC-007. El criterio separa «éxito de la entrega» y «objetivo de evidencia», este último declarado **no alcanzado**. La ronda 5 de `spec-review.md` la aprobó |
| SPEC-004 y roadmap | SPEC-004 (línea de cierre y aclaración fechada del 2026-12-18) distingue la clasificación imposible de «conservar la vigente»: sigue `READY`, no propone cancelar y la decisión es del responsable. El roadmap anota la segunda ronda como especificación nueva |

### Valoración

- **R1-01 resuelto.** Los requisitos y el criterio dicen ahora lo que ocurrió y no hay contradicción interna. La honestidad se mantiene: el objetivo de evidencia figura como no alcanzado y el cierre sin veredicto no puede citarlo SPEC-004.
- **R1-02 resuelto.** T006 documenta la corrección posterior y esta ronda la revisa.
- **R1-03 resuelto.** `testing.md` indica que quien cambie `canonical` o `unpresentable` debe subir `CANONICAL_VERSION`.
- **R1-04 resuelto.** SPEC-004 nombra el cierre por clasificación imposible con su consecuencia proporcionada.
- **Cumplimiento.** FR-001 a FR-004, FR-006, NFR-001, AC-001 a AC-005 y AC-008, con pruebas con dobles. FR-005 y AC-006 se cumplen en su redacción nueva (cobertura completa, agregados informativos, causa y declaración expresa de ausencia de veredicto). FR-007 y AC-009 se cumplen por vacuidad, como declara la aclaración. AC-007 cumplido.
- **VERIFIED.** Puede pasar a `VERIFIED` entendiendo, como dice el criterio de éxito, que se certifica la entrega y no la evidencia. La recomendación para SPEC-004 sigue sin existir y SPEC-004 no puede avanzar a `IN_PROGRESS` con ella.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `docs/development/validation.md` (párrafo de la clasificación imposible) y docstring de `canonical` en `tests/review_trial.py` | SPEC-010-FR-004 | La documentación dice que el recibo canónico conserva «el primer párrafo» de cada campo, pero el código conserva la primera frase (`SENTENCE.split(...)[0]`) y `testing.md` dice «la primera frase». Es una imprecisión documental sin efecto en el comportamiento | Cambiar «primer párrafo» por «primera frase» en `validation.md` y en el docstring, en el mismo commit que cierre la especificación |

### Limitaciones

No ejecuté el ensayo, ni abrí el estado privado ni los recibos. Las cifras «186 de 186», «0 interceptados» y «14 de 36» y los agregados informativos se comprueban solo por coherencia interna. No reproduje la imposibilidad de clasificar con recibos reales. No ejecuté el navegador porque la especificación no toca `web/`. No hay hallazgos CRITICAL, HIGH ni MEDIUM abiertos. R2-01 no bloquea.

- Veredicto: APPROVED
