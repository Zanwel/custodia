# Revisión · SPEC-014

## Ronda 1 · 2026-12-18

- Especificación: SPEC-014
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y Definition of Ready
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/014-decision-ensayo-qa/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `specs/definition-of-ready.md`, `specs/008-revision-eficiente/contracts/ensayo.md`, `tests/live_review.py`, `tests/test_review_cost.py`
- Commit revisado: cf264ed1ebec

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse --short=12 HEAD` y `git status --short` | `cf264ed1ebec`, árbol limpio: se revisa el commit indicado sin worktree |
| Lectura de `AGENTS.md`, constitución (X.2, XI), `workflow.md`, `qa-policy.md` y plantilla | Completada |
| `./custodia test` con HOME, `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 380 pruebas, OK |
| Reproducción del problema 1 con `simulated_matrix()` en memoria: repetición cero del caso A defectuoso de vigente y candidata pasada a OK en las cuatro rondas, `blind_cases`, `classify`, `recommend` | Devuelve `adoptar candidata` con uniforme y candidata sin notas de regresión: el defecto existe como describe el apartado Problema |
| Reproducción del problema 3 con `sanitize` | «QA en modo alto», «QA en modo bajo», «QA EN MODO ALTO» y «Modelo demo, 164 s, 8200 tokens, sesión sintética» se devuelven íntegros: el defecto existe |
| Lectura de `recommend` (coste con `math.inf` para el dato ausente y `min` sobre `passing`) y de `metrics` | Confirma el mecanismo del problema 2 (el desconocido es infinito y el primero de la lista desempata). No se ejecutó la matriz de 500 segundos |
| Contraste de requisitos, criterios y tareas (spec, tasks, analysis, índice) | 6 de 6 requisitos con criterio y tarea, 6 de 6 criterios con tarea, dependencias coherentes con `specs/index.md` y con SPEC-010 |

### Valoración de los tres puntos pedidos

- (a) Autorización. La delegación general del responsable («continúa… termina todo… no me preguntes… hasta el resto de las specs») es suficiente para el criterio 13. La regla «calidad antes de coste, conservar la vigente ante conflicto o empate» es una heurística del banco de pruebas: no cambia el servicio, los permisos ni la producción, de modo que ningún caso de X.2 ni de la lista del criterio 13 la exige. La delegación cubre además la decisión de producto menor de elegirla. Queda un defecto de registro, no de fondo (R1-06).
- (b) Viabilidad de `tests/live_review.py`. Es viable: `Run`, `Plan`, `Matrix`, `blind_cases`, `classify`, `metrics` y `recommend` ya operan con datos sintéticos en memoria y reproducen los problemas 1 y 3 sin red ni motor. El problema 2 se deriva de `cost()` y es reproducible con `Plan` sintéticos. Hay lagunas de diseño en la segmentación y la lista de pistas (R1-01, R1-02).
- (c) Verificabilidad de AC-001 a AC-006. Son verificables con el diseño. AC-002 a AC-006 fijan matrices y observaciones concretas. AC-001 y AC-002 tienen redacción mejorable (R1-05).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `plan.md`, Diseño propuesto 1 | SPEC-014-FR-001 | Segmentar «por punto o punto y coma» parte decimales, versiones y nombres de archivo («tests.py», «v1.2», «3.5 s»). Las partes sin etiqueta se descartan en silencio y pueden eliminar pasos necesarios para reproducir. FR-001 exige invalidar si ocultar impide reproducir, pero el plan solo invalida cuando no queda ningún segmento «Pasos». | Segmentar solo por punto seguido de espacio o fin de texto, punto y coma y salto de línea. Invalidar si un segmento autorizado se trunca o si el descarte de segmentos sin etiqueta deja un recibo sin los segmentos que exige la reproducción. Añadir una prueba con «v1.2» y «tests.py». |
| R1-02 | MEDIUM | `plan.md`, Diseño propuesto 1 | SPEC-014-FR-001, SPEC-014-AC-001 | La lista de pistas («nivel, política, variante, modelo, sesión, tokens, duraciones, coste, ejecución o identidad») no nombra «alto», «bajo», «modo», «QA en modo X» ni los nombres de nivel (`low`, `high`, `xhigh`). `LEAKS` actual solo detecta «Alto» y «Bajo» con mayúscula inicial. AC-001 exige cubrir las variantes en mayúsculas. Un «Observado: QA en modo alto» dentro de un segmento autorizado no queda cubierto por la redacción del plan. | Enumerar los patrones tras retirar las expresiones funcionales (alto y bajo sin distinguir mayúsculas, `low`, `high`, `xhigh`, modo, nombres de política, modelo, sesión, cifras con unidad de tiempo o de tokens) y normalizar con NFKC y minúsculas antes de comparar. Prueba explícita con «QA EN MODO ALTO» dentro de «Observado:». |
| R1-03 | LOW | `plan.md`, Diseño propuesto 2 y Riesgos | SPEC-014-NFR-001 | «Aritmética con `Fraction`» no basta si se suman primero `float` y se convierten después: `metrics` suma hoy con `sum()` de `float`, y la suma depende del orden. Además `Fraction(0.1)` y `Fraction(0.3) - Fraction(0.2)` difieren. | Convertir cada duración a `Fraction` antes de sumar y fijar cómo se interpreta la entrada decimal (por ejemplo `Fraction(str(valor))` o milisegundos enteros). Cubrirlo con una prueba de permutación con duraciones no representables. |
| R1-04 | LOW | `tasks.md`, T001 y T002 | SPEC-014-FR-001 | T001 cambia lo que ve el clasificador, pero `docs/development/testing.md` y `validation.md` solo se actualizan en T002. AGENTS.md exige actualizar la documentación en el mismo cambio que el comportamiento. | Añadir `docs/development/testing.md` a los archivos de T001 y describir allí las reglas de la vista ciega. |
| R1-05 | LOW | `spec.md`, Problema 1, AC-001, AC-002 | SPEC-014-AC-001, SPEC-014-AC-002 | «Cuatro falsos OK en cada una» es ambiguo: son uno por ronda, cuatro en total por variante. AC-002 termina en «el informe permite verificar la diferencia» sin observación concreta. AC-001 no dice con qué recibo se prueban los textos del problema (sin etiqueta se descartan y provocan invalidación por falta de «Pasos», no una vista limpia). | Reformular con «cuatro falsos OK en total». Fijar en AC-002 que el informe muestra 4 frente a 0 falsos OK y el criterio decisivo «calidad». Fijar en AC-001 la forma del recibo de prueba y el resultado esperado de cada caso (conservado, descartado o invalidado). |
| R1-06 | LOW | `spec.md`, Aclaraciones | Criterio 13 de la DoR | La autorización no cita la frase del responsable y la primera aclaración sigue diciendo «se propone». El criterio 13 pide cada autorización con su fecha, y la fuente solo existe en la conversación. | Citar literalmente la delegación en la aclaración con su fecha, indicar que la base principal es que no se reserva ningún caso de X.2 y que la delegación cubre además la elección de la regla, y sustituir «se propone» por «se decide». |
| R1-07 | LOW | `spec.md`, Casos límite | SPEC-014-FR-001 | Las expresiones funcionales permitidas («límite bajo», «valor alto») también podrían servir como canal para delatar el nivel, y el recibo conserva otras señales (longitud, estilo). El plan no declara este límite. | Declarar en Seguridad o en Suposiciones que la vista ciega elimina pistas explícitas, no estilísticas, y que los casos distinguibles solo por una de esas expresiones se invalidan. |

### Limitaciones

- No se ejecutó la reproducción del problema 2 con planes de 500 segundos. Se verificó por lectura de `recommend` y `metrics`.
- No existe código de SPEC-014 que probar: la revisión es de diseño. La viabilidad se contrastó con el código vigente de `tests/live_review.py` y con las pruebas existentes (380 pruebas en verde).
- No se pudo comprobar la cita de la delegación del responsable más que por el encargo de revisión. Su registro textual en `spec.md` queda en R1-06.
- Ninguna limitación bloquea la aceptación.

- Veredicto: APPROVED
