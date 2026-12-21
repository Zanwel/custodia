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
