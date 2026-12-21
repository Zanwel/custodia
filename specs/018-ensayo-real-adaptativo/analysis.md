# Análisis · SPEC-018

## Cobertura

Medidas obtenidas con `python3 -m unittest discover -s tests -p test_docs.py`, que comprueba requisitos sin criterio o sin tarea, criterios sin tarea, referencias inexistentes y ciclos, y con la lectura de `spec.md` y `tasks.md`.

| Medida | Resultado |
| --- | --- |
| Requisitos | 9: siete funcionales y dos no funcionales |
| Requisitos con criterio de aceptación | 9 de 9 |
| Requisitos con tarea | 9 de 9 |
| Criterios con tarea | 5 de 5 |
| Tareas sin requisitos o sin criterios | 0 |
| Referencias a identificadores inexistentes | 0 |
| Criterios que no se pueden verificar | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

El plan concreta la regla de FR-004 con umbrales y las variantes de las aclaraciones. La exclusión del trabajo visual y de Predeterminado del motor consta en el fuera de alcance. La regla de decisión aplica el protocolo de SPEC-001 comparando con cada variante fija por separado.

## Dependencias

T001, T002 y T003 son secuenciales. T003 necesita la autorización del responsable. La especificación depende de SPEC-012, SPEC-013 y SPEC-017, verificadas. Sin ciclos.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | La ejecución real puede superar un día de motor | El plan fija plazos y presupuesto. La autorización se pedirá con la estimación |
| AN-02 | LOW | Los umbrales del 10 % se fijan sin datos previos | Se fijan antes de medir para no ajustarlos a los resultados |
| AN-03 | LOW | Extraer el bucle de `plan()` toca el banco de QA, que comparten SPEC-016 y SPEC-021 | Las pruebas del banco deben pasar sin cambios. El plan fija el orden de integración y la huella del ensayo de SPEC-016 |

Ronda 1 de revisión. R1-01: la regla exige mayoría de tríos emparejados además de la mediana. R1-02: FR-003 y el plan definen el coste por nivel de las variantes fijas. R1-03: las variantes derivan de una base adaptativa que supera `local_checks` sin modificar `live_review.py`, y `run_plan` no exige la política. R1-04: el plan comprueba los oráculos con soluciones de referencia antes de reservar y detecta la degradación con un observador de decisiones. R1-05: el plan define la unidad, los denominadores y el orden de los resultados, y AC-002 usa sus nombres. R1-06: el plan concreta `Exigente` y su solución ingenua, y su falta de subidas es un límite informado. R1-07: AC-005 y T002 cubren el informe. R1-08: los riesgos del plan fijan la coordinación con SPEC-016 y SPEC-021.

Ronda 2 de revisión. R2-01: FR-004 define las mediciones insuficientes o no válidas, que dan sin veredicto, y la falta de mayoría, que da sin ventaja; la alternativa de cinco repeticiones dice lo mismo. R2-02: la regla decide solo con el tiempo por unidad, define el voto de un trío con peso correcto 0 y AC-002 añade el caso de tokens mayores. R2-03: la huella incluye los módulos del banco. R2-04: el observador cuenta las subidas y el resumen informa el escenario sin subidas.

Ronda 3 de revisión. R3-01: el plan define la ejecución terminada y el plan sin completar; la insuficiencia cuenta ejecuciones terminadas, de modo que un Adaptativo sin peso correcto da veto, y AC-002 lo incluye. R3-02: las subidas cuentan también la primera, por `failure` o `rejection`.

## Resultado

Sin hallazgos CRITICAL ni HIGH. Puede pasar a revisión de especificación.
