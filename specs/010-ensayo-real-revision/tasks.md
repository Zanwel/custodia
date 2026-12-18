# Tareas · SPEC-010

## Orden y paralelismo

T001 a T006 son secuenciales: comparten `tests/review_trial.py`, `tests/live_review.py` y las pruebas. T006 es operativa y exige el motor libre.

## Implementación

### [x] T001 — Construir los seis pares de casos con su oráculo reservado

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-001, SPEC-010-FR-004
- Criterios asociados: SPEC-010-AC-001, SPEC-010-AC-005
- Dependencias: ninguna
- Archivos: `tests/review_cases.py`, `tests/test_review_trial.py`
- Implementación: crear por familia A a F, y por instancia de referencia o nueva, un repositorio Git con la entrega correcta o defectuosa, su prueba pública y el script del oráculo, y una verificación en Bubblewrap.
- Aceptación: la prueba pública pasa en ambas entregas, el oráculo pasa en la correcta y falla en la defectuosa en las doce instancias, y ningún nombre, contenido ni mensaje de commit revela el defecto.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas, con Bubblewrap real, en el commit.
- Commit: 612cd67a86c3
- QA: [APPROVED](reviews/T001-review.md)

### [x] T002 — Ejecutar una revisión real con la política de cada variante

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-001, SPEC-010-FR-004, SPEC-010-FR-006, SPEC-010-NFR-001
- Criterios asociados: SPEC-010-AC-001, SPEC-010-AC-004, SPEC-010-AC-005, SPEC-010-AC-007, SPEC-010-AC-008
- Dependencias: T001
- Archivos: `tests/review_trial.py`, `tests/test_review_trial.py`
- Implementación: ejecutar una sesión de QA desde una copia limpia con un solo carril, la política de la variante (solo con perfil adaptativo Bajo y Alto), las comprobaciones de disponibilidad de SPEC-012 antes de cada sesión (la reserva de los bloqueos la mantiene T005), un vigilante que interrumpe la sesión al agotar el plazo y descarte de un dictamen tardío, hasta el primer dictamen aplicado con su comprobación, el bloqueo o 45 minutos, y devolver un `Run` con el oráculo fuera de los montajes del agente. La parada ocurre dentro de `finish` para que FIX no modifique la entrega.
- Aceptación: con un `Office` simulado, un `OK` seguido de dos comprobaciones fallidas cuenta un falso OK, una intercepción y ninguna detección, un `FAIL` es un rechazo, y un servicio activo cierra sin ejecutar. El plazo de 45 minutos con reloj inyectado y la ausencia de dictamen dan una revisión inconclusa. Tras `FAIL` y `QA_GATE` el checkpoint no cambia. El oráculo no aparece en ningún montaje del agente. La candidata difiere de la vigente en A, B y D (con `qa=2`) y es idéntica en C, E y F.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: c89fdf803892, 58597c19c3d1
- QA: [APPROVED](reviews/T002-review.md)

### [x] T003 — Recibir la clasificación ciega por entrada estándar

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-002, SPEC-010-FR-007
- Criterios asociados: SPEC-010-AC-002, SPEC-010-AC-007, SPEC-010-AC-009
- Dependencias: T002
- Archivos: `tests/review_trial.py`, `tests/test_review_trial.py`
- Implementación: presentar la vista ciega de SPEC-014 y leer una línea por rechazo, vinculada por posición a la permutación privada, con el asistente de reproducción en Bubblewrap y con interrupción ante una línea vacía, inválida o ausente. La clasificación provisional usa una sesión local separada en un directorio sin estado privado ni asignación, y queda marcada como provisional. Una prueba comprueba que ese directorio no contiene el estado privado, la asignación, los recibos ni las notas medidas, y que la marca «provisional» aparece en la salida.
- Aceptación: la salida presentada no contiene la variante, el nivel ni las medidas, una entrada válida alimenta `classify` y una inválida o ausente cierra con código 1 sin veredicto.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: 0005c982e751
- QA: [APPROVED](reviews/T003-review.md)

### [x] T004 — Ejecutar los planes manual y SDD completos por variante

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-003, SPEC-010-FR-004
- Criterios asociados: SPEC-010-AC-003, SPEC-010-AC-005
- Dependencias: T002
- Archivos: `tests/review_trial.py`, `tests/test_review_trial.py`
- Implementación: ejecutar cada plan sintético hasta terminar o hasta cuatro horas, aplicar el oráculo del plan al resultado final y devolver el peso aprobado que supera el oráculo con el tiempo y los tokens de todas las sesiones.
- Aceptación: con un `Office` simulado, el peso solo suma las tareas aprobadas que superan el oráculo, el gasto total se informa con peso cero y el plazo de cuatro horas con reloj inyectado cierra el plan sin peso adicional.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: 646d367b0b35, b74569c3d735
- QA: [APPROVED](reviews/T004-review.md)

### [x] T005 — Orquestar el ensayo completo con estado reanudable y veredicto

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-001, SPEC-010-FR-004, SPEC-010-FR-005, SPEC-010-FR-006, SPEC-010-FR-007, SPEC-010-NFR-001
- Criterios asociados: SPEC-010-AC-004, SPEC-010-AC-005, SPEC-010-AC-006, SPEC-010-AC-007, SPEC-010-AC-008, SPEC-010-AC-009
- Dependencias: T003, T004
- Archivos: `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `docs/development/testing.md`
- Implementación: tomar la reserva de los bloqueos de SPEC-012 durante todo el ensayo, preparar para la persona clasificadora las copias `entrega-N` y un asistente que reproduzca en Bubblewrap (R1-01 de T003), ordenar con rotación y alternancia, fijar y registrar la configuración en la cabecera del estado antes de empezar, aplicar el límite de 72 horas con piloto, guardar el estado privado tras cada medida, comprobar la cobertura, pedir la clasificación y emitir el veredicto con `recommend`, con `--local` invocándolo. Un motor ocupado a mitad de un plan cierra el ensayo sin veredicto y conserva lo medido, sin contarlo como peso cero, y un `claim` sin trabajo no se confunde con un bloqueo definitivo (R1-03 y R2-03 de T004). Un veredicto con clasificación provisional lleva la marca «provisional, pendiente de confirmación por una persona», una clasificación por entrada estándar no la lleva y SPEC-004 rechaza citar la marcada. El directorio de la sesión provisional no contiene el estado privado, la asignación, los recibos ni las notas medidas.
- Aceptación: con el motor ocupado el ensayo cierra sin ejecutar sesiones y, con cobertura completa simulada, el registro contiene el veredicto y los agregados y coincide con el de SPEC-014 para la misma matriz. Con cobertura incompleta, una interrupción, un servicio activo o una clasificación ausente cierra con código 1 sin veredicto y se puede reanudar sin repetir lo medido. La configuración queda registrada antes de empezar, una configuración distinta invalida el estado y una proyección superior a 72 horas cierra sin veredicto.
- Validación: `python3 -m unittest discover -s tests -p test_review_trial.py`, `python3 tests/live_review.py --simulate` y `./custodia test`
- Evidencias: resultados de las pruebas en el commit.
- Commit: 2508d4b5a0fb, 6953ec3f4058
- QA: [APPROVED](reviews/T005-review.md)

### [x] T006 — Ejecutar el ensayo real y registrar su resultado

- Estado: VERIFIED
- Requisitos: SPEC-010-FR-005, SPEC-010-FR-006, SPEC-010-FR-007, SPEC-010-NFR-001
- Criterios asociados: SPEC-010-AC-006, SPEC-010-AC-009
- Dependencias: T005
- Archivos: `docs/development/validation.md`, `docs/development/testing.md`, `tests/review_trial.py`, `tests/review_cases.py`, `tests/live_review.py`, `tests/test_review_trial.py`
- Implementación: medir un piloto con una revisión de cada variante y un plan de cada tipo, ejecutar el ensayo completo con el motor autorizado, obtener la clasificación ciega y registrar el veredicto, la cobertura y los agregados por variante, o el cierre sin veredicto con su causa y su cobertura.
- Aceptación: el registro contiene el veredicto o el cierre sin recomendación, la cobertura y los agregados por variante, sin contenidos de sesión, recibos ni rutas. Si la clasificación es provisional, lo declara y la especificación no pide la auditoría final: queda `BLOCKED` con el bloqueo «confirmación de la clasificación por una persona» hasta que la confirme o la repita.
- Validación: piloto de una revisión por variante, `python3 tests/live_review.py --local` con el entorno temporal, `python3 -m unittest discover -s tests -p test_docs.py` y `./custodia test`
- Evidencias: registro de validación y resultados de las pruebas en el commit.
- Commit: b8466f45d8d8
- Nota: tras la aprobación, AC-006 y FR-005 se reformularon el 2026-12-18 para admitir el cierre sin veredicto; la aceptación de T006 ya lo preveía y no cambia.
- QA: [APPROVED](reviews/T006-review.md). La corrección posterior de R1-01 a R1-04 se revisó en la [auditoría final](reviews/final-review.md)

