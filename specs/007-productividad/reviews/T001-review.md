# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T001 — Medir intervalos y uso por turno
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md`, `analysis.md`, `data-model.md`, `contracts/state.md`, `quickstart.md` y las listas de comprobación. Contraste con `docs/architecture/telemetry.md`, `docs/integrations/inference-engines.md`, `docs/development/setup.md`, `docs/development/testing.md` y `docs/development/coding-standards.md`.
- Commit revisado: 727b1ebf1a3d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check d735d921000e^..HEAD` | El árbol estaba limpio y el commit coincide con el encargo. El intervalo contiene el cambio de T001 y su solicitud de QA. El diff pasa la comprobación de formato. |
| `./custodia test` con raíz y datos temporales | 267 pruebas superadas. Se reprodujeron los 100 s del turno de AC-001, con 10 s de copia, 60 s de agente, 15 s de comprobación, 5 s de repetición, 10 s de resto y dos intentos. AC-002 da 12, 33 y 15 s para eventos de una línea. También pasan los casos de uso repetido, cero explícito, falta de primer delta, solape, petición fuera de intervalo, excepción y petición tardía. |
| Ensayo independiente de `Stream` y `Activity` con reloj simulado | Se obtienen 12, 33 y 15 s si la red reparte una sola línea `data:` entre paquetes. Para el mismo primer delta repartido entre dos líneas `data:` del mismo evento, se registra `split_turns=0`. |
| Ensayo independiente de `gateway` con un servidor HTTP sintético en loopback | La pasarela entrega ambos eventos y registra una petición y 12 tokens de salida en cada variante. El desglose temporal solo se registra en la variante cuya información cabe en una línea `data:`. |
| Lectura del diff, `Office.claim`, `Office.execute`, `Office.check_delivery`, `Office._finishing`, `Office.finish`, `Activity` y `Stream` | Los intervalos externos usan el reloj monotónico y se registran en la reserva vigente. Las excepciones cierran los bloques medidos. Los bloqueos de repositorio y pasarela, el aislamiento de las copias y la persistencia existente conservan sus rutas. T001 guarda cifras efímeras y carece de nuevos campos de API. La medición adicional de fragmentos conserva el reloj de las velocidades previas. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/telemetry.py:323`, `core/telemetry.py:343` | SPEC-007-FR-002, SPEC-007-AC-002 | El primer delta útil se pierde cuando su JSON abarca varias líneas `data:` del mismo evento SSE. `Stream.feed` intenta analizar cada línea por separado y descarta las partes. Con el reloj de AC-002 y un delta útil a los 12 s de la petición, el turno queda sin desglose y pierde los 12, 33 y 15 s esperados. | Medir el primer delta a partir de las líneas `data:` reunidas por evento SSE, preservando la detección previa de velocidades. Añadir una regresión con metadatos y un delta útil que ocupe varias líneas del mismo evento. |

### Limitaciones

Las mediciones emplearon datos sintéticos y un motor simulado. La comprobación de API y navegador corresponde a T002 y T003. Estas limitaciones permiten evaluar T001.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T001 — Medir intervalos y uso por turno
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto independiente del autor, mismo revisor de la ronda 1
- Modelo: GPT-6
- Documentos evaluados: los de la ronda 1 en la versión del commit revisado, con atención a `specs/007-productividad/tasks.md`, `docs/integrations/inference-engines.md` y la ronda 1 de este informe.
- Commit revisado: 4b8e2ec13d29

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check 727b1ebf1a3d..HEAD` | El árbol estaba limpio y el commit coincide con el encargo. Los requisitos, el plan y la normativa coinciden con la ronda anterior. El diff pasa la comprobación de formato. |
| `./custodia test` con raíz y datos temporales | 267 pruebas superadas. Se mantienen los cuatro intervalos, el resto y los dos intentos de AC-001. La regresión de AC-002 cubre un evento con varias líneas, comentario y CRLF. También pasan los casos de uso repetido, cero explícito, falta de primer delta, solape, petición fuera de intervalo, excepción y petición tardía. |
| Ensayo independiente de `Stream` y `Activity` con reloj simulado | Se obtienen 12, 33 y 15 s al dividir una línea entre paquetes y al dividir el evento entre varias líneas LF o CRLF. Con CR aislado se registra `split_turns=0`. La prueba de una primera línea con marca UTF-8 inicial tampoco detecta el delta útil. |
| Ensayo independiente de `gateway` con un servidor HTTP sintético en loopback | La pasarela entrega las variantes y registra una petición y 12 tokens de salida en cada una. Se obtiene el desglose con LF y CRLF. Con CR aislado queda incompleto. |
| Inspección y alimentación sintética del acumulador de líneas | El búfer de líneas de productividad conserva todas las líneas `data:` del evento pendiente y su tamaño crece con cada línea. Se libera al encontrar el separador. La ruta anterior libera las líneas a medida que las procesa. |
| Comparación de la implementación con el plan y con la ruta anterior | Las llamadas de reserva, comprobación y cierre y las garantías de aislamiento se conservan. La rama de velocidades, uso previo y razonamiento sigue leyendo las mismas líneas. Los nuevos riesgos se concentran en la delimitación del evento y la memoria de la medición. |

### Hallazgos

- R1-01 corregido. Un delta útil repartido en varias líneas LF o CRLF se detecta al cerrar el evento. El reloj produce los tiempos esperados y la pasarela conserva el recuento de uso.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `core/telemetry.py:324`, `core/telemetry.py:362` | SPEC-007-FR-002, SPEC-007-AC-002 | El medidor omite eventos SSE válidos con CR aislado como fin de línea. La marca UTF-8 inicial también oculta la primera línea si contiene el delta útil. En la variante de CR se pierde el desglose de AC-002 aunque la pasarela entregue el evento y registre tokens. | Reconocer LF, CRLF y CR aislado para la medición y aceptar la marca UTF-8 inicial. Probar CRLF partido entre lecturas, CR aislado y un primer delta precedido por esa marca. Conservar la detección anterior de velocidades. |
| R2-02 | MEDIUM | `core/telemetry.py:361` | SPEC-007-FR-002, rendimiento de `plan.md` | Antes del primer delta útil, el acumulador retiene todas las líneas `data:` de cada evento hasta encontrar el separador. Si la respuesta tarda en cerrar un evento, la memoria de la medición crece con el tamaño del evento. Al unir las líneas se crea otra copia de su contenido. | Acotar la memoria temporal por evento de la medición. Si se supera el límite, tratar el desglose como incompleto y conservar el reenvío y la telemetría previa. Comprobar el no crecimiento tras alcanzar el límite. |

### Limitaciones

Se usaron datos sintéticos y un motor simulado. La comprobación de API y navegador corresponde a T002 y T003. Estas limitaciones permiten evaluar T001.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T001 — Medir intervalos y uso por turno
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto independiente del autor, mismo revisor de las rondas anteriores
- Modelo: GPT-6
- Documentos evaluados: los de la ronda 1 en la versión del commit revisado y las dos rondas anteriores de este informe.
- Commit revisado: a79050f1b28b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check 4b8e2ec13d29..HEAD` | El árbol estaba limpio y el commit coincide con el encargo. Los requisitos, el plan y la normativa coinciden con la ronda anterior. El diff pasa la comprobación de formato. |
| `./custodia test` con raíz y datos temporales | 269 pruebas superadas. AC-001 conserva los 100 s totales, los bloques de 10, 60, 15 y 5 s, los 10 s de resto y dos intentos. AC-002 conserva los 12, 33 y 15 s. |
| `python3 -m unittest discover -s tests -p test_productivity.py -v` | Ocho pruebas superadas. Incluyen metadatos, deltas vacíos, uso repetido, cero explícito, falta de primer delta, solape, una petición fuera del intervalo, una excepción y una petición tardía. |
| Ensayo independiente de `Stream` y `Activity` con reloj simulado | Se reprodujeron los 12, 33 y 15 s de AC-002 en 300 combinaciones de LF, CRLF y CR aislado, con y sin marca inicial UTF-8 y con distintas divisiones de los paquetes. El primer delta útil ocupó varias líneas y los metadatos llegaron antes. |
| Ensayo independiente del límite de memoria y de `gateway` con motor simulado en loopback | El búfer de productividad se vacía al superar 1 MiB y el desglose queda incompleto. La pasarela entrega la respuesta íntegra y conserva una petición y 12 tokens de salida. También se comprobó el reenvío íntegro y el desglose de un delta de varias líneas con CR aislado y marca UTF-8. |
| Contraste del código y del diff con el plan, la política de QA y la constitución | La corrección sucede en la lectura adicional de productividad y conserva la lectura previa de velocidades y uso. Se mantienen los bloqueos, el aislamiento de copias, el descarte de resultados tardíos y la ausencia de cambios persistentes o públicos en T001. |

### Hallazgos

- R1-01 sigue corregido. Un delta útil repartido en varias líneas se reconoce al cerrar el evento.
- R2-01 corregido. La medición admite CR aislado y la marca UTF-8 inicial, incluso si la red divide el separador o la marca entre lecturas.
- R2-02 corregido. El búfer de productividad queda acotado y se libera cuando se rebasa el límite. El reenvío y el recuento de uso continúan.

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos nuevos | — |

### Limitaciones

Se usaron datos sintéticos y un motor simulado. La comprobación de la API y el navegador corresponde a T002 y T003.

- Veredicto: APPROVED
