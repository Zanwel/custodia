# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T006, registro del ensayo real y cambios de código que lo acompañaron (diff desde `6953ec3f4058`)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `docs/development/validation.md` (sección «Ensayo real de QA (SPEC-010)»), `docs/development/testing.md`, `tests/review_trial.py`, `tests/review_cases.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `specs/010-ensayo-real-revision/{spec,plan,tasks}.md`
- Commit revisado: b8466f45d8d8

### Comprobaciones ejecutadas

HEAD (`ff8f2ee4d6f7`) solo difiere del commit revisado en `tasks.md` (3 líneas, estado de T006). Árbol limpio. HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. No se usó el motor ni se ejecutó `--local --run`; el estado privado y los recibos no se buscaron.

| Comprobación | Resultado |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 64 pruebas, OK (31 s) |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK |
| `./custodia test` | 476 pruebas, OK |
| Doble sin motor del alias `sys.modules.setdefault("live_review", ...)` | Con el módulo cargado como script y el alias, `review_trial.Interrupted is live_review.Interrupted` es `True`. Sin el alias es `False` (dos clases, y `main` no capturaría la de `review_trial`). El alias es correcto y arregla la doble clase. `setdefault` no pisa un módulo ya importado |
| Lectura de `canonical`, `unpresentable`, `conduct` y los casos A y B | `canonical` solo depende de la nota: no recibe la variante ni el orden, igual para todas. `unpresentable` reutiliza `sanitize` de SPEC-014 sin relajarlo. En `conduct` se evalúa antes de `classify`: sin ensayo-qa.json, estado intacto (prueba nueva: 360 filas, `classification` nulo). Los atributos (pesos 2 y 5, visual, vueltas) no cambian en las reescrituras de A y B y la prueba de oráculo de las doce instancias sigue pasando |
| Coherencia de la tabla | 3 variantes × 120 = 360 revisiones. Por variante, 60 defectuosas (60/60 rechazadas) y 60 correctas (1+59, 2+58, 3+57 = 60). 186 rechazos = 180 + 6, igual que la cifra del commit. 8 planes por variante × 10 de peso = 80, en 24 planes |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/review_trial.py:399` (`fixed_config`) | SPEC-010-FR-004 | La configuración fija no incluye una huella de los casos, de `NOTE` ni de la versión del recibo canónico. Tras este commit, el estado privado del primer intento (casos antiguos, instrucción antigua, recibos sin canónico) sigue siendo válido para el código nuevo. Reanudar o repetir mezclaría medidas de dos versiones del banco sin aviso, y `unpresentable` evaluaría recibos crudos junto a canónicos. Hoy no afecta al resultado (cobertura completa, nada que reanudar), pero la deuda no está declarada | Añadir a `fixed_config` un hash de las instancias, de `NOTE` y de una versión de `canonical` (con prueba), o declararlo en la deuda del registro y exigir borrar el estado antes de otro intento |
| R1-02 | LOW | `docs/development/validation.md`, primer párrafo de la sección | SPEC-010-FR-005, AC-006 | «Se conserva la política vigente» usa el mismo vocabulario que el veredicto del banco («conservar la vigente») justo después de decir que no hay veredicto. Es el statu quo, no un veredicto, y SPEC-004 podría malinterpretarlo | Reescribir: «no cambia nada; la política vigente sigue en uso por defecto, sin que el ensayo la respalde» |
| R1-03 | LOW | `docs/development/validation.md`, párrafo de la clasificación ciega | SPEC-010-NFR-001 | «14 recibos presentables» no indica el denominador (rechazos del piloto de 36 revisiones). Tampoco dice que los cambios posteriores (recibo canónico, `NOTE`, casos A y B, cierre limpio) solo se probaron con dobles y no con una ejecución completa; el cierre limpio descrito se verifica por prueba, no por el ensayo real | Indicar «14 de N rechazos» y que los cambios posteriores no se midieron en una ejecución completa |
| R1-04 | LOW | `docs/development/testing.md` (párrafos de `--local --run`) | SPEC-010-FR-005 | Figura en los archivos de T006, pero no se actualizó: no menciona el recibo canónico de cuatro campos, la instrucción de formato ni el cierre sin veredicto por recibos no presentables, que son comportamiento nuevo | Añadir dos frases y un enlace a la sección del registro |

### Valoración de las preguntas del encargo

- (a) El registro es honesto y fiel: declara cierre sin veredicto ni recomendación, agregados informativos y sin clasificar, configuración del primer intento y lo que cambió después, límites y deuda. No contiene contenidos de sesión, recibos, identificadores ni rutas. Matiz de lectura: «una diferencia de tiempo pequeña» es informativa y no atribuye ventaja, pero conviene mantenerla tal cual (sin ordenar variantes). El nombre del modelo es la configuración pública por defecto.
- (b) Coherente con AC-006 (cláusula del cierre sin veredicto), AC-007 (segunda cláusula: entorno válido y clasificación imposible) y SPEC-008/SPEC-014 (un recibo no presentable invalida la comparación). Sin veredicto no existe marca provisional que registrar (FR-007/AC-009): satisfecho por vacuidad, y el registro lo dice (ninguna clasificación, ni de persona ni provisional).
- (c) Los cambios no rompen los controles: sin fugas nuevas (prueba de fugas limpia), atributos intactos, oráculo distingue las doce instancias, recibo canónico independiente de la variante, regla de SPEC-014 intacta (solo se añade un recuento previo).
- (d) El alias es correcto (véase la tabla).
- (e) Cifras coherentes (véase la tabla).
- (f) Aceptable: la Aceptación de T006 admite «el veredicto o el cierre sin recomendación, la cobertura y los agregados por variante», y el registro aporta los tres. AC-006 (primera cláusula) exige veredicto solo con cobertura completa y clasificación posible. La imposibilidad de clasificar la cubre AC-007. T006 puede pasar a `VERIFIED`, pero SPEC-010 queda sin recomendación que SPEC-004 pueda citar y su criterio de éxito («una recomendación o la conclusión de conservar la política vigente») no se alcanza: la especificación debe decidir en su cierre si abre una nueva ronda (formato de recibo estructurado o clasificación humana) o se cierra con esta conclusión negativa.

### Limitaciones

No se ejecutó el ensayo ni se leyó el estado privado: la veracidad de los agregados y de «186 de 186» se comprueba solo por coherencia interna y con el commit. No se verificó el comportamiento de `canonical` frente a notas reales del modelo. Ningún hallazgo bloquea la aceptación; R1-01 puede aceptarse como deuda si se declara en el registro.

- Veredicto: APPROVED
