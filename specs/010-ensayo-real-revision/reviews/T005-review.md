# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T005, orquestación del ensayo completo con estado reanudable y veredicto
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/review_trial.py`, `tests/live_review.py`, `tests/test_review_trial.py`, `tests/test_live_engine.py`, `tests/test_review_cost.py`, `docs/development/testing.md`, `specs/010-ensayo-real-revision/{spec,plan,tasks}.md`
- Commit revisado: 2508d4b5a0fb

### Comprobaciones ejecutadas

HEAD (`bed0caed3140`) solo difiere del commit revisado en `tasks.md` (2 líneas): se examina el árbol de trabajo sin cambios locales. Todas las órdenes con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. No se usó el motor ni se ejecutó `--local --run`.

| Comprobación | Resultado |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 57 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Recomendación simulada correcta |
| `./custodia test` | 469 pruebas, OK |
| Lectura de `schedule`, `fixed_config`, `conduct`, `ask_person`, `reproduce`, `conduct_local` y del `main` modificado | Calendario de 360 revisiones y 24 planes, 120 revisiones por variante, rotación por ronda y repetición, controles alternados por `(rep+índice)`. La matriz pasa `check_coverage` y el veredicto coincide con `recommend` (prueba existente). Configuración fija escrita antes de medir. Estado ilegible o sin formato: se conserva sin tocar. Configuración distinta: `Interrupted` sin escribir. Reanudación por clave, sin repetir. Piloto y proyección frente a `--budget-hours`. Clasificación inválida se valida con `classify` antes de guardarse. Marca provisional en texto, estado y resultado. Falsos OK interceptados aparte y dentro del total. `ensayo-qa.json` sin recibos. `--run` sin `--local` da 2 y `--local` sin `--run` no ejecuta. |
| Sonda propia con dobles: busy en la clasificadora provisional | `Unavailable` escapa de `conduct` (no es `Interrupted`); `main` solo captura `Interrupted`, así que sale con traza |
| Sonda propia: reserva real anidada | Segunda `reservation()` anidada lanza `Unavailable` (locks no reentrantes), pero el código no anida: el segundo `guard()` queda fuera del primer `with`. Ninguna sesión de `review`, `plan` ni `provisional` toma los bloqueos de DATA ni ROOT (usan directorios temporales), así que no hay interbloqueo |
| Sonda propia: estado con claves válidas y sin `pilot`, o con filas mal formadas | `KeyError: 'pilot'` (traza) |
| Sonda propia: modo de `ensayo-estado.json` | 0644 (los recibos son privados) |
| Sonda propia: `reproduce` con número no numérico | `ValueError` sin tratar |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/review_trial.py:478-481` | SPEC-010-FR-006, SPEC-010-AC-005, SPEC-010-AC-007 | La fase de clasificación provisional queda fuera del `try ... except Unavailable` de las medidas. Si el motor está ocupado (`check` dentro de `provisional`) o el segundo `guard()` no obtiene los bloqueos, `Unavailable` (una `common.Fault`, no `Interrupted`) sale de `conduct` y `live_review.main` termina con una traza en lugar de «Ensayo cerrado sin recomendación» y código 1 con mensaje. Se conserva lo medido, pero no se cumple el cierre limpio sin veredicto. Ninguna prueba lo cubre. | Convertir `Unavailable` de la fase de clasificación en `Interrupted` con mensaje sin contenido de sesión, indicando que lo medido se conserva, y añadir una prueba con una clasificadora que lance `Unavailable` y otra con `guard` que falle |
| R1-02 | LOW | `tests/review_trial.py:440,479` | SPEC-010-NFR-001, plan de SPEC-010 | La reserva se suelta tras las medidas y se vuelve a tomar para la clasificadora provisional, en lugar de mantenerse durante todo el ensayo. En ese intervalo no se usa el motor, pero un servicio activo podría ocupar los bloqueos y desembocar en R1-01. Todas las pruebas de `conduct` usan `contextlib.nullcontext`, de modo que ninguna ejercita los bloqueos reales. | Mantener un único `with guard()` desde el piloto hasta el final de la clasificadora provisional (la clasificación por persona no necesita el motor y puede quedar fuera) o documentar la liberación intermedia. Añadir una prueba con `reservation` real sobre datos temporales que compruebe que no hay anidamiento |
| R1-03 | LOW | `tests/review_trial.py:300-307` | SPEC-010-FR-004 | `read_state` solo exige las claves `config`, `runs` y `plans`. Un estado sin `pilot` o `classification`, o con filas mal formadas, produce `KeyError` o `TypeError` en `conduct` y `to_run`, con traza. No se sobrescribe, pero el cierre no es limpio. | Validar también `pilot`, `classification` y la forma de las filas, y convertir el fallo en `Interrupted` conservando el estado |
| R1-04 | LOW | `tests/review_trial.py:296-300` | SPEC-010-NFR-001 | `write_json` crea `ensayo-estado.json` (con los recibos, privados) y `ensayo-qa.json` con los permisos por defecto (0644) y el directorio con el modo por defecto. | Crear los archivos con 0600 y, si no existe, el directorio con 0700 |
| R1-05 | LOW | `tests/review_trial.py:536` | SPEC-010-FR-001 | `reproduce` con un número no numérico lanza `ValueError` sin tratar desde la CLI. El resto de mensajes de `reproduce` y de los cierres no revela contenido de sesión (Bubblewrap, copia limpia sin variante, solo la cola de la salida de la prueba de referencia que debe ver la persona). | Convertir el fallo en un mensaje de uso con código 2 |

Nota (sin hallazgo): la regla «SPEC-004 rechaza citar un veredicto marcado» solo se materializa como texto en el veredicto, el estado, el resultado y la documentación; no existe ninguna comprobación automática en SPEC-004. Se considera cubierta por el plazo de T006 y por la documentación; el coordinador debe confirmarlo en esa tarea.

### Limitaciones

No se ejecutó el ensayo real ni se usó el motor (prohibido por el encargo); el comportamiento con inferencia real, la duración y el rendimiento del piloto quedan sin verificar y corresponden a T006. Las pruebas de `conduct` sustituyen `review` y `plan` por dobles y el guard por `nullcontext`; las sondas con la reserva real se limitaron a la estructura de los bloqueos. Las pruebas de Bubblewrap dependen de que el entorno lo permita (pasaron). Nada de esto bloquea la aceptación salvo R1-01.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T005, verificación de R1-01 a R1-05 y búsqueda de problemas nuevos
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/review_trial.py`, `tests/test_review_trial.py`, `tests/live_engine.py`, diff desde `2508d4b5a0fb`, `specs/010-ensayo-real-revision/{spec,plan,tasks}.md`, ronda 1
- Commit revisado: 6953ec3f4058

### Comprobaciones ejecutadas

HEAD coincide con el commit revisado y el árbol de trabajo estaba limpio. Todas las órdenes con HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales. No se usó el motor ni se ejecutó `--local --run`.

| Comprobación | Resultado |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_review_trial.py` | 62 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Recomendación simulada correcta |
| `./custodia test` | 474 pruebas, OK |
| Reversión en worktree temporal (retirado después) de `review_trial.py` a `2508d4b5a0fb` | Fallan las pruebas de clasificadora ocupada (R1-01), de claves y filas (R1-03), de modo 0600 (R1-04) y de entrega no numérica (R1-05). La prueba de reserva (R1-02) pasa también sin el cambio, como se espera: R1-02 no tenía arreglo de código, solo una prueba de no anidamiento |
| Reversión parcial: quitar solo el `chmod` y dejar el modo 0644 en `os.open` | La prueba de modo falla |
| Sonda propia con dobles: interrupción a mitad, estado real con `pilot`, reanudación con clasificadora provisional (clasificación y filas completas), segunda reanudación sobre estado completo | `read_state` acepta todos los estados reales producidos por `conduct`; el veredicto se alcanza y la segunda reanudación no repite trabajo |
| Sonda propia: reemplazo con `ensayo-estado.json` en 0644 y `.tmp` previo en 0644 | Tras `write_json` queda 0600 (el `chmod` cubre el `.tmp` preexistente y `os.replace` conserva su modo) |
| Lectura de la prueba de reserva real | Usa `common.DATA` y `common.ROOT` parcheados a directorios temporales; no toca los datos reales. Comprueba que la segunda reserva anidada falla con `Unavailable` y que la secuencial funciona |

### Estado de los hallazgos de la ronda 1

| Id | Estado | Evidencia |
| --- | --- | --- |
| R1-01 | Resuelto | `Unavailable` de la clasificadora provisional (`check` o `guard`) se convierte en `Interrupted` con mensaje sin contenido de sesión y se conserva lo medido; prueba que lo falla sin el arreglo |
| R1-02 | Resuelto | Prueba con contador de profundidad (pico 1) y con bloqueos reales sobre DATA y ROOT temporales. La liberación entre medidas y clasificadora sigue existiendo, pero su fallo ahora cierra limpio (R1-01) |
| R1-03 | Resuelto | `read_state` valida `config`, `runs`, `plans`, `pilot`, `classification` y las claves de las filas; completa `pilot` y `classification` ausentes. No rechaza estados reales |
| R1-04 | Resuelto | Archivos creados en 0600 con `chmod` explícito, también si hay un `.tmp` previo |
| R1-05 | Resuelto | `reproduce` rechaza números no enteros con `Interrupted`, cubierto por prueba |

### Hallazgos nuevos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `tests/review_trial.py:383-384` | SPEC-010-NFR-001 | `write_json` sigue creando la carpeta de datos con el modo por defecto (la parte de R1-04 sobre el directorio 0700 no se aplicó). En la práctica la carpeta suele ser `CUSTODIA_DATA`, ya creada con 0700 por `reservation`, y los archivos son 0600, por lo que el riesgo es bajo | Crear con `mkdir(mode=0o700)` o documentar que se hereda el modo de la carpeta de datos |

Observación sin hallazgo: la validación de filas exige solo la presencia de claves, no tipos; basta para el cierre limpio ante estados incompletos, no ante valores de tipo erróneo en un estado alterado a mano.

### Limitaciones

No se ejecutó el ensayo real ni se usó el motor (prohibido por el encargo); el rendimiento con inferencia real queda para T006. Las pruebas de `conduct` usan dobles de `review` y `plan`. No bloquea la aceptación.

- Veredicto: APPROVED
