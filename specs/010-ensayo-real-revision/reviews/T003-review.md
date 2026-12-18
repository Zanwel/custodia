# Revisión · SPEC-010 · T003

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T003, clasificación ciega por entrada estándar y clasificadora provisional
- Fecha: 2026-12-18
- Revisor: Claude Code, agente de QA independiente
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/010-ensayo-real-revision/` (spec, plan, tasks, reviews), `specs/008-revision-eficiente/contracts/ensayo.md`, `tests/review_trial.py`, `tests/live_review.py`, `tests/review_cases.py`, `tests/test_review_trial.py`
- Commit revisado: 0005c982e751

HEAD (648ff9c3cc09) solo cambia `tasks.md` respecto al commit revisado (comprobado con `git diff`), por lo que se examinó el árbol de trabajo limpio.

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_review_trial.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 31 pruebas, OK |
| `./custodia test` (entorno temporal) | 443 pruebas, OK |
| Sonda: `prepare_classification` con tres rechazos (familias A y B, una entrega correcta) y búsqueda de «vigente», «uniforme», «candidata», «correcta», «defectuosa» en todos los archivos | Sin coincidencias. Solo `vista.txt`, `entrega-N/` (sin `.git`) y `referencia-N.py`. La palabra «defecto» aparece únicamente en el texto genérico de instrucciones |
| Sonda de `classify_stdin`: entrada con línea vacía final, con más líneas, con mayúsculas y CRLF | La línea vacía final y la respuesta de más interrumpen con `Interrupted`; mayúsculas y espacios se normalizan. Entrada vacía, inválida, de menos, de más y `invalidar` interrumpen (prueba existente) |
| Reproducibilidad | La permutación se calcula sobre los FAIL ordenados por (variante, clave) y la semilla, así que no depende del orden de entrada. Verificado con la lista invertida |
| «Reproducido» sobre entrega correcta | `Interrupted` (prueba y sonda). «Sin fundamento» sobre correcta pasa |
| Lectura de `view`, `classify_stdin`, `prepare_classification`, `provisional`, `blind_cases`, `classify` y `sanitize` | La vista solo contiene «Caso X · entrega N», el recibo saneado y la prueba de referencia de la instancia. La prueba de referencia es idéntica para la entrega correcta y la defectuosa de una familia, así que no revela la variante. El código de la entrega delata correcta o defectuosa, lo inevitable del contenido |
| `git status` tras las pruebas | Limpio salvo este informe |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/review_trial.py:156-168` (`classify_stdin`) y `prepare_classification` | SPEC-010-FR-002, contrato de SPEC-008 (reproducción en copia limpia con Bubblewrap) | La Implementación de T003 menciona «el asistente de reproducción en Bubblewrap». La ruta de la persona (`classify_stdin`) solo muestra la vista y lee respuestas: no crea las copias `entrega-N` ni `referencia-N.py`, y no ofrece ningún comando sandboxeado. `prepare_classification` solo se usa en la ruta provisional, y su texto indica `python3 ../referencia-N.py` sin Bubblewrap. En la sesión provisional el aislamiento lo da el `Office`, pero para la persona el contraste quedaría fuera de la sandbox, o sin hacerse | Antes de T005, que `classify_stdin` o T005 prepare las copias en un directorio temporal y ofrezca la reproducción mediante `core.sandbox` (con una prueba de que el comando va a Bubblewrap), o dejar el hueco registrado en T005/T006 como deuda justificada |
| R1-02 | LOW | `tests/review_trial.py:210-235` (`provisional`) | SPEC-010-FR-002, aclaración de `spec.md` | La sesión provisional trabaja sobre la propia carpeta de material, no sobre una copia desechable. Nada impide que modifique `entrega-N` o `vista.txt`: la comprobación solo valida `respuestas.txt`. Las respuestas no afectan a la integridad del material medido, pero el «No modifiques ningún otro archivo» no se aplica | Opcional: comprobar con `git status` que solo cambió `respuestas.txt` en `check` o al leer |
| R1-03 | LOW | `tests/test_review_trial.py` (`Blind`) | SPEC-010-AC-002, SPEC-010-AC-009 | Las pruebas son más débiles que la intención. `self.root / ".state" in p.parents` es vacuamente falso, porque la carpeta de clasificación no cuelga de `.state`. Los `SECRETS` de la vista se comprueban con recibos que ya no contienen pistas, de modo que no ejercitan el saneamiento. La prueba provisional solo comprueba que «provisional» está en la constante `PROVISIONAL`, sin que `provisional()` la devuelva ni la use, y el bucle `for variant in ("vigente",)` sobra | Opcional: comprobar que el directorio de la sesión no contiene la ruta del estado ni su contenido, añadir un recibo con pista para verificar la interrupción, y cerrar el uso de `PROVISIONAL` en T005 |

### Evaluación por dimensiones

- Corrección y requisitos: la vista ciega, la permutación reproducible, el enlace por posición y todas las interrupciones (vacía, inválida, de más, de menos, fin de entrada, `invalidar`, «reproducido» sobre correcta) cumplen FR-002 y AC-002. La clasificadora provisional usa un `Office` real, comprueba la disponibilidad antes de cada turno y propaga `Unavailable` con el motor ocupado (AC-007 en lo que toca a T003). La marca está disponible como `PROVISIONAL`; FR-007 y AC-009 se cierran en T005 y no se evalúan aquí.
- Privacidad y seguridad: el directorio de la clasificadora no contiene el estado privado, asignación, medidas, notas completas ni el `.git` original; el `git init` posterior crea un repositorio nuevo con un solo commit «Material». No se encontró fuga de variante ni de nivel. La reproducción por la persona fuera de Bubblewrap queda como R1-01.
- Pruebas: pasan y cubren los caminos principales; ver R1-03 sobre sus puntos débiles.
- Mantenibilidad y alcance: cambio acotado a los dos archivos de la tarea, sin dependencias nuevas.
- Documentación: no cambia comportamiento de la CLI; sin cambios en `docs/` en esta tarea.

### Limitaciones

No se ejecutó una sesión real con el motor local, como exigía el encargo. La sesión provisional solo se verificó con un `Office` doble que sustituye `execute`; la ejecución con el motor y la sandbox real queda para T005 y T006. No se leyeron `.local/` ni archivos ignorados.

- Veredicto: APPROVED
