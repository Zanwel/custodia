# Revisión · SPEC-018

## Ronda 1 · 2026-12-21

- Especificación: SPEC-018
- Alcance: fases 1 a 6: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/{spec,plan,tasks,analysis}.md`, `specs/018-ensayo-real-adaptativo/checklists/requirements.md`
- Commit revisado: a84f23325e3c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es a84f23325e3c y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida), incluidas las de `tests/test_docs.py` |
| Lectura de `core/reasoning.py` (`decide`, `effort_level`, `record_effort`) y `core/office.py` (cierre de intento) | Los niveles por peso coinciden con el plan. `adaptive_effort` solo se registra con política `adaptive` (ver R1-02) |
| Lectura de `tests/review_trial.py` (`plan`, `decided`) y `tests/live_review.py` (`local_checks`) | `plan()` y `local_checks` exigen política adaptativa y niveles Bajo y Alto (ver R1-03) |
| Lectura de `tests/review_cases.py` (planes `Texto` y `Numeros`) | Pesos 3, 5 y 2 y oráculos reservados confirmados |
| Contraste con `specs/001-razonamiento-adaptativo/spec/testing.md` | La unidad aprobada se define allí por peso aprobado por QA (ver R1-05) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `plan.md:62-68`, `spec.md` Suposiciones | SPEC-018-FR-004 | La suposición dice que, si la dispersión impide decidir, el ensayo se cierra sin veredicto. La regla del plan solo exige dos repeticiones completas y no tiene criterio de dispersión. Con tres repeticiones, medianas y umbral del 10 % sobre un motor no determinista, una recomendación puede salir del ruido. FR-004 exige cerrar sin veredicto si las mediciones son inconsistentes. | Añadir a la regla un criterio numérico y fijado antes de medir (por ejemplo, rango intercuartílico o rango relativo máximo por escenario) que produzca «sin veredicto», y cubrirlo en la matriz sintética de T002. |
| R1-02 | MEDIUM | `plan.md:55-56` (agregados), `core/reasoning.py:166-170` | SPEC-018-FR-003 | `effort_level` devuelve `None` salvo con política `adaptive`. Bajo fijo y Muy alto fijo usan `configured`, así que no producen `stats.adaptive_effort`. FR-003 exige el desglose por variante, y el plan no dice cómo se obtiene para las variantes fijas ni acota el desglose a Adaptativo. | Indicar que el desglose por nivel solo existe para Adaptativo y que las variantes fijas se resumen con `stats.evaluation`. Ajustar FR-003 o el plan para que sea verificable, y añadirlo a la aceptación de T002. |
| R1-03 | MEDIUM | `plan.md:63-64`, `tasks.md` T001 y T002 (Archivos), `tests/live_review.py:688-693`, `tests/review_trial.py:303-305` | SPEC-018-FR-005, SPEC-018-NFR-001 | El plan dice que `local_checks` se reutiliza y que el perfil debe ofrecer `low`, `high` y `xhigh`. Hoy esa función exige política adaptativa y solo `low` y `high`, y `plan()` lanza `Interrupted` sin política adaptativa. Las variantes fijas tienen política `configured`. Cambiar o envolver `local_checks` toca `live_review.py`, que no figura en los archivos de ninguna tarea. Además, SPEC-016, que el índice marca BLOCKED, comparte esos archivos. | Decidir si se parametriza `local_checks` o se envuelve, listar `tests/live_review.py` en los archivos de T001 o T002 con sus pruebas de no regresión, y precisar cómo `run_plan` evita la comprobación de política de `plan()`. |
| R1-04 | MEDIUM | `spec.md` Escenarios de error y Casos límite, `plan.md` Diseño y Estrategia de pruebas | SPEC-018-FR-004, SPEC-018-FR-005 | Dos comportamientos exigidos no tienen diseño ni tarea. (a) Cerrar antes de medir si las pruebas de referencia fallan con la entrega de referencia: el plan solo prueba el oráculo de `Exigente` en pruebas unitarias, no una comprobación previa en tiempo de ejecución de los tres escenarios. (b) Detectar que el perfil degradó un nivel (regla «sin veredicto»): no se indica cómo se observa, aunque `decide` ya registra los motivos `fallback` y `limited`. | Añadir al diseño y a T001 o T002 la comprobación previa de la entrega de referencia con su prueba, y definir la señal de degradación (por ejemplo, los motivos `fallback` o `limited` en la decisión) con su prueba. |
| R1-05 | MEDIUM | `plan.md:55-62`, `spec.md` AC-002, `checklists/requirements.md` CHK-002 | SPEC-018-FR-003, SPEC-018-FR-004, SPEC-018-AC-002 | Los términos clave están sin precisar. «Unidad aprobada» no se define en el plan, pese a que CHK-002 afirma lo contrario. SPEC-001 la define como el peso nuevo aprobado por QA, pero el plan resume «tiempo por unidad» y «peso correcto mediano» sin decir qué denominador usa. La condición de veto «algún oráculo falla en un plan que la variante fija completó correctamente en todas sus repeticiones» admite varias lecturas. AC-002 habla de «conservación» y el plan define «sin ventaja». | Definir en el plan el denominador (peso aprobado por QA, correcto o ambos), el tratamiento de peso cero, la condición de veto en términos operativos y alinear los nombres de los resultados entre AC-002 y la regla. Corregir CHK-002. |
| R1-06 | LOW | `plan.md:44-47` | SPEC-018-FR-002 | El plan `Exigente` solo se describe como «tres tareas de peso 2 con casos límite». El requisito de que provoque varios intentos depende de la conducta del modelo y no hay criterio de aceptación para comprobar que lo hará. | Describir las tres tareas y sus oráculos o remitirlos a T001, y registrar que, si no hay rechazos, el escenario no discrimina y se informa como tal. |
| R1-07 | LOW | `tasks.md` T002 y T003, `spec.md` AC-004 | SPEC-018-FR-006 | El flujo de datos termina en un «informe de agregados», pero ninguna tarea lo implementa ni prueba que esté libre de rutas, sesiones o código. AC-004 solo se comprueba a mano en T003. | Añadir a T002 la generación del informe de agregados y una prueba de que no contiene rutas, identificadores ni código. |
| R1-08 | LOW | `analysis.md` AN-03 | Control del alcance | AN-03 habla de resolver conflictos con SPEC-016 «en `main`», pero el índice marca SPEC-016 como BLOCKED y no hay plan de coordinación si vuelve a modificar `review_trial.py`. | Registrar la dependencia práctica de SPEC-016 en el plan o en Riesgos, con la forma de resolverla. |

### Limitaciones

No se ejecutó inferencia real ni el ejecutor, que aún no existe. La viabilidad de la duración (27 planes con plazo de dos horas) y de que `Exigente` provoque rechazos solo puede confirmarse al implementar. No bloquea la revisión de los artefactos. El informe lo escribe el propio revisor, sin transcripción del coordinador.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-018
- Alcance: fases 1 a 6 y tratamiento de los hallazgos de la ronda 1: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/{spec,plan,tasks,analysis}.md`, `specs/018-ensayo-real-adaptativo/checklists/requirements.md`
- Commit revisado: 2c7f52823d1c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 2c7f52823d1c y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida), incluidas las de `tests/test_docs.py` |
| Lectura de `core/reasoning.py` (`decide`, `effort_level`, `record_effort`) | Con política `configured` no hay desglose por nivel, y `decide` devuelve el esfuerzo manual en todas las fases. El plan lo trata como coste íntegro del nivel único (R1-02 resuelto) |
| Lectura de `tests/review_trial.py` (`plan`, `decided`, `fingerprint`) y `tests/live_review.py` (`local_checks`) | `local_checks` exige política `adaptive` y niveles `low` y `high`: la base adaptativa del plan lo supera sin modificarlo. `plan()` mantiene su comprobación y `run_plan` queda fuera de ella (R1-03 resuelto). `decided()` sustituye también `quality` e `intervene`: el plan declara que el ensayo no sustituye nada, lo que es coherente con medir la política de producción |
| Lectura de `core/common.py` y `core/office.py` (validación de `reasoning_effort`, aplicación de la decisión) | `configured` con `low` o `xhigh` es una configuración válida y se aplica a todos los turnos locales |
| Contraste de la regla (plan, punto 8) con FR-003, FR-004 y AC-002 | Los seis casos de AC-002 se corresponden con los cuatro resultados del plan. Hay dos desajustes (R2-01, R2-02) |

### Estado de los hallazgos de la ronda 1

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | La regla exige mayoría de tríos emparejados además de la mediana, con criterio numérico fijado antes de medir y caso sintético en la matriz de pruebas. Queda la tensión con FR-004 (R2-01) |
| R1-02 | Corregido | FR-003 y plan (punto 6) acotan el coste por nivel: desglose en Adaptativo y nivel único en las fijas |
| R1-03 | Corregido | Variantes derivadas de una base adaptativa, `run_plan` sin comprobación de política y `live_review.py` intacto. Verificado contra el código |
| R1-04 | Corregido | Comprobación previa de oráculos con la referencia (punto 3) y observador de decisiones con motivos `fallback`, `limited` y `unknown` (punto 5), ambos en T002 |
| R1-05 | Corregido | Unidad, denominador, peso cero, veto y nombres de resultados definidos en puntos 6 y 8. Persiste la ambigüedad de la métrica (R2-02) |
| R1-06 | Corregido | `Exigente` concretado con tareas, oráculos y solución ingenua. Su falta de subidas se informa como límite |
| R1-07 | Corregido | `report()` en el punto 11, AC-005 y T002 |
| R1-08 | Corregido | La fila de riesgos fija la coordinación con SPEC-016 y SPEC-021 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | MEDIUM | `spec.md` FR-004, `plan.md:63-68` y Alternativas | SPEC-018-FR-004, SPEC-018-AC-002 | FR-004 (MUST) manda cerrar sin veredicto si las mediciones son «inconsistentes». La regla del plan solo produce sin veredicto por menos de dos planes completos o por decisiones degradadas. La dispersión o la falta de mayoría emparejada llevan a «sin ventaja», como fija AC-002. La fila de Alternativas aún dice «Se cierra sin veredicto si la dispersión impide decidir». Requisito, criterio y plan se contradicen. | Redefinir «inconsistentes» en FR-004 como la falta de datos o la degradación, y corregir la fila de Alternativas. O bien añadir al plan un criterio de inconsistencia que produzca sin veredicto y reflejarlo en AC-002. |
| R2-02 | MEDIUM | `plan.md:62-64` | SPEC-018-FR-004 | La métrica del escenario favorable es ambigua. «Tiempo por unidad, o tokens por unidad si hay cobertura completa» no dice si la segunda sustituye a la primera o si basta con cualquiera. FR-004 admite «tiempo o tokens». Con tiempo menor y tokens mayores el escenario sería favorable y desfavorable a la vez. Tampoco se dice cómo se compara un trío en el que una variante tiene peso correcto 0 y por tanto no tiene coste por unidad. | Fijar una métrica por escenario con una regla de selección y de desempate, y definir el voto del trío con peso correcto 0 (por ejemplo, pierde quien no completa). Añadir un caso sintético a T002. |
| R2-03 | LOW | `plan.md:68` (punto 10) | SPEC-018-FR-005 | La huella del estado cubre `adaptive_trial.py` y `review_cases.py`, pero no `review_trial.py` ni `live_review.py`, que contienen `run_plan` y las comprobaciones. Un cambio en ellos no invalidaría un estado guardado. El banco de QA sí incluye `live_review.py` en la suya. | Incluir `review_trial.py` y `live_review.py` en la huella del ensayo. |
| R2-04 | LOW | `plan.md` puntos 6 y 7, `tasks.md` T002 | Caso límite de `Exigente` | Se promete informar que `Exigente` no provoca subidas de nivel en Adaptativo, pero ni el resumen ni T002 indican cómo se detecta (por ejemplo, ausencia de filas `high` o `xhigh` en `adaptive_effort`) ni que lo imprime el informe. | Definir la señal y añadirla al resumen, al informe y a la aceptación de T002. |

### Limitaciones

No se ejecutó el ejecutor ni inferencia real, que aún no existe. La duración, la discriminación de `Exigente` y la ausencia de degradación en el perfil real solo se comprueban al implementar y en T003. No bloquea la revisión de los artefactos. El informe lo escribe el propio revisor.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-21

- Especificación: SPEC-018
- Alcance: fases 1 a 6 y tratamiento de los hallazgos de las rondas 1 y 2: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/{spec,plan,tasks,analysis}.md`, `specs/018-ensayo-real-adaptativo/checklists/requirements.md`
- Commit revisado: b0b779c1ec01

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es b0b779c1ec01 y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida), incluidas las de `tests/test_docs.py` |
| Lectura de `core/reasoning.py` (`decide`) | Con política `configured` los motivos son `default` o `manual`, nunca `fallback`, `limited` ni `unknown`: el observador solo puede degradar en Adaptativo. Los motivos `rejections` y `failures` (plural) exigen dos acumulados. Con uno solo el motivo es `rejection` o `failure` y el destino es Alto |
| Lectura de `tests/review_trial.py` (`plan`, `decided`) y `tests/live_review.py` (`local_checks`) | Confirmado que `plan()` conserva su comprobación y que `local_checks` se supera con la base adaptativa sin modificarlo. `local_checks` solo exige `low` y `high`, y el plan añade `xhigh` aparte |
| Contraste de AC-002 con la regla (plan, punto 8) | Los siete casos de AC-002 dan los resultados esperados |
| Contraste de FR-004 y Suposiciones con el plan y la fila de Alternativas | Consistentes. R2-01 queda resuelto |

### Estado de los hallazgos de la ronda 2

| Id | Estado | Justificación |
| --- | --- | --- |
| R2-01 | Corregido | FR-004 define insuficientes o no válidas como causa de sin veredicto, y la falta de mayoría como sin ventaja. Suposiciones y Alternativas coinciden con la regla |
| R2-02 | Corregido | El tiempo por unidad es la única métrica que vota, los tokens se informan, y el voto de un trío con peso correcto 0 está definido. AC-002 incluye el caso de tokens mayores |
| R2-03 | Corregido | La huella del punto 10 incluye `review_trial.py`, `live_review.py` y `live_engine.py` |
| R2-04 | Parcial | El punto 7, el punto 5 y T002 definen la señal y el informe, pero la señal omite las subidas a Alto (ver R3-02) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | MEDIUM | `plan.md:48` y `plan.md:56` (puntos 6 y 8) | SPEC-018-FR-004, SPEC-018-AC-002 | «Plan completo» se usa en la regla sin definición. El punto 6 dice que un plan con peso correcto 0 es «sin completar», y el punto 10 y Recuperación llaman «planes completos» a las ejecuciones terminadas. Según la primera lectura, si Adaptativo logra peso correcto 0 en dos de tres repeticiones de un escenario, la condición «menos de dos planes completos por variante» da sin veredicto antes de evaluar la regresión. La regresión más grave queda oculta bajo «insuficiente» y AC-002 («regresión» frente a «repeticiones insuficientes») no se distingue en ese caso. Tampoco se dice si un plan con peso correcto mínimo cuenta como completo. | Definir «plan completo» (por ejemplo, peso correcto mayor que 0) y distinguirlo de la ejecución terminada. Evaluar la regresión de peso correcto mediano antes de la condición de insuficiencia cuando es la propia Adaptativo la que no completa, o justificar el orden y añadir ese caso a la matriz de T002. |
| R3-02 | LOW | `plan.md:47` (punto 5), `plan.md:49` (punto 7), `core/reasoning.py:58-67` | SPEC-018-FR-002 | Las subidas se cuentan con los motivos `failures` o `rejections`, que exigen dos acumulados. Una primera subida a Alto tras un rechazo o un fallo (`rejection`, `failure`) no cuenta. El resumen podría informar «el escenario no provocó subidas de nivel» aunque Adaptativo haya pasado de Bajo a Alto. | Contar las subidas por nivel resuelto superior al base de la tarea o incluir los motivos `rejection` y `failure`, y cubrirlo en la prueba del resumen sin subidas de T002. |

### Limitaciones

No se ejecutó el ejecutor ni inferencia real, que aún no existe. La duración, la discriminación de `Exigente` y la ausencia de degradación en el perfil real solo se comprueban al implementar y en T003. No bloquea la revisión de los artefactos. El informe lo escribe el propio revisor.

- Veredicto: CHANGES_REQUESTED

## Ronda 4 · 2026-12-21

- Especificación: SPEC-018
- Alcance: fases 1 a 6 y tratamiento de los hallazgos de las rondas anteriores: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/{spec,plan,tasks,analysis}.md`, `specs/018-ensayo-real-adaptativo/checklists/requirements.md`
- Commit revisado: b35feef728a8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es b35feef728a8 y el árbol está limpio |
| `./custodia test` | 491 pruebas, OK (1 omitida), incluidas las de `tests/test_docs.py` |
| Lectura de `core/reasoning.py` (`decide`) | Las decisiones de trabajo con motivo `rejection` o `failure` existen con un solo acumulado, de modo que la primera subida por un rechazo se cuenta con la definición actual (R3-02). Un peso 3 ya resuelve Alto por `intermediate` (ver R4-01) |
| Contraste de AC-002 con la regla (plan, punto 8) | Los ocho casos de AC-002 dan los resultados listados. El caso de Adaptativo sin peso correcto en dos de tres ejecuciones terminadas pasa la condición de insuficiencia (ejecuciones terminadas) y lo recoge la regresión de peso correcto mediano: veto |
| Contraste de FR-003, FR-004, plan (puntos 5 a 8), tareas y análisis | Consistentes. «Ejecución terminada» y «plan sin completar» están definidos y se usan igual en la regla, la recuperación y las pruebas de T002 |

### Estado de los hallazgos de la ronda 3

| Id | Estado | Justificación |
| --- | --- | --- |
| R3-01 | Corregido | El punto 6 distingue ejecución terminada de plan sin completar. La insuficiencia cuenta ejecuciones terminadas y la regresión se evalúa después. AC-002 y la estrategia de pruebas incluyen el caso |
| R3-02 | Corregido | El punto 5 cuenta también `failure` y `rejection`, y la estrategia de pruebas cubre la primera subida por un rechazo. Persiste una imprecisión menor (R4-01) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R4-01 | LOW | `plan.md:47` (punto 5) y `core/reasoning.py:58-70` | SPEC-018-FR-002 | La subida se define como una decisión con motivo `failure` o `rejection`, «que elevan el nivel por encima del que corresponde al peso». En una tarea de peso 3 el nivel por peso ya es Alto, así que `rejection` o `failure` no elevan nada, pero se contarían como subida. El escenario `sencillo` podría informar subidas sin que haya subido ningún nivel. El escenario `exigente` (peso 2) no se ve afectado. | Contar la subida comparando el nivel resuelto con el que daría el peso sin acumulados, o precisar en T002 que el recuento es indicativo, y añadir el caso de peso 3 a la prueba del resumen. No bloquea la aprobación. |

### Limitaciones

No se ejecutó el ejecutor ni inferencia real, que aún no existe. La duración (27 planes con un plazo de dos horas), la discriminación de `Exigente` y la ausencia de degradación en el perfil real solo se comprueban al implementar y en T003, que además exige autorización expresa. No bloquea la aprobación de los artefactos. El informe lo escribe el propio revisor.

- Veredicto: APPROVED
