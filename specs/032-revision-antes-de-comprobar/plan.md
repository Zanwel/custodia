# Plan · SPEC-032

## Resumen técnico

`Office.execute` omite la comprobación de una entrega si su duración recordada es larga. El camino de QA sin evidencia, que ya existe, la ejecuta tras el dictamen. Los encargos explican el nuevo reparto. Dos avisos dejan de repetirse.

## Contexto arquitectónico

[Ciclo de una tarea](../../docs/architecture/orchestration.md) describe `execute`, `check_delivery`, `finish` y `reusable_check`. [Vigilancia y recuperación](../../docs/architecture/recovery.md) describe `QA_GATE`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Sigue esta especificación |
| II. Simplicidad arquitectónica | Reutiliza el camino de QA sin evidencia. Sin módulos ni estados nuevos |
| III. Seguridad y privacidad | Sin cambios de permisos. El estado guarda una huella del comando y una duración |
| IV. Aislamiento de proyectos | La comprobación sigue en una copia aislada y sin red. Las pruebas usan repositorios temporales |
| V. Resiliencia e integridad | El checkpoint se guarda antes, como ahora. Los reinicios se tratan en Recuperación |
| VI. Verificación independiente | Se conservan las dos condiciones de aprobación, como exige VI.4. Solo cambia su orden |
| VII. Compatibilidad | Campos opcionales. Ver Compatibilidad |
| VIII. Calidad y pruebas | Pruebas con Git real y agentes simulados. Una por requisito |
| IX. Trazabilidad | Las tareas citan requisitos y criterios |
| X. Autonomía controlada | La petición del responsable está registrada en las aclaraciones |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/office.py` | Duración recordada, orden de la comprobación, encargos y avisos |
| `core/sandbox.py` | `check` distingue un comando sin resultado de uno que no llegó a ejecutarse |
| `tests/test_review_first.py` | Pruebas nuevas |
| `docs/` | Ciclo de una tarea, recuperación, persistencia y límites |

## Diseño propuesto

1. **Duración.** `check_key(command, tid)` sustituye las apariciones completas de `tid` en el comando por `{id}` y devuelve los 16 primeros caracteres de su SHA-256. `p["check_times"]` es un diccionario de clave a milisegundos con un máximo de `CHECK_TIMES = 20` entradas, sin las más antiguas. `expected_check(p, t)` devuelve la duración si es un entero válido, o `None`. `remember_check(p, key, ms)` sustituye un campo mal formado y coloca la entrada al final.
2. **Medida.** `check_delivery` calcula la duración también cuando `sandbox.check` termina con una excepción. Al terminar cada intento llama a `note_check(p, t, command, ok, ms)`, que con el cerrojo de la oficina escribe en el estado vigente, no en la instantánea, y lo guarda:
   - Superada: recuerda la duración y retira `check_first`.
   - `CheckFailed`: pone `check_first` y recuerda la duración si `ms >= REUSE_MIN`.
   - `CheckUnfinished`: pone `check_first`, sin recordar la duración.
   - Una parada o cualquier otro error: nada.
3. **Orden.** `review_first(p, t)` devuelve la duración si la fase es `DEV` o `FIX`, el modo es `plan` o `spec`, la tarea no es de auditoría, hay comando, `t["check_first"]` no es `True` y `expected_check(p, t) >= REUSE_MIN`. Si no, devuelve `None`. `execute`, después de `save_turn`, anota `out["deferred"] = ms` y no llama a `check_delivery`. La condición de `NOCHANGE` se evalúa antes, como ahora.
4. **Fallo previo.** `check_first` cambia solo en `note_check`, al aprobar la tarea y con la acción `edit`, que lo retiran. Como se guarda en cada intento, sobrevive a una repetición interrumpida y a un reinicio. Un relevo de recuperación (`escalate`) lo conserva.
5. **Comprobación sin resultado.** En `core/sandbox.py`:
   - `CheckUnfinished(Fault)` indica que el comando se ejecutó y no dio un resultado.
   - El guion de `check` escribe `started` en `check.status` justo antes del comando y lo sustituye por el código al terminar. Bubblewrap y la pantalla virtual ya están preparados en ese momento.
   - La marca es la existencia de `check.status` como archivo regular con contenido, sea `started` o un código. Con ella, `check` lanza `CheckUnfinished` si `run` termina con un `Fault` o un `SubprocessError`, o si el código no es un resultado válido (124 o más, o distinto del anotado). Sin la marca, el error es el mismo que ahora. Los textos no cambian.

   En `check_delivery`, si `ordinary_review(p, t)`, `CheckUnfinished` se trata como `GATE`: sigue el camino existente de la repetición y de `QA_GATE`. No conserva adjuntos. En las demás fases y modos sigue siendo `RETRY`, porque hereda de `Fault`.
6. **Historial.** Con `out["deferred"]`, el evento de paso a QA es «T001 · Entrega guardada. La comprobación completa, de unos 51 min, se ejecutará tras la revisión.» en lugar de «Pruebas superadas. Pendiente de revisión.».
7. **Encargos.** Constantes y funciones en `core/office.py`:
   - `check_order(p, t)`: texto de FR-006 en `DEV` y `FIX` con comando, también en el modo vigilancia y en la corrección de una auditoría. Texto de FR-007 en la QA ordinaria sin evidencia reutilizable cuya duración recordada es larga. En otro caso, vacío. Con una duración larga, los dos textos terminan con «Donde se te pida ejecutar la comprobación, usa pruebas focalizadas», como `reuse_order`. Así corrigen `NUDGE["SILENT"]`, su variante de QA y `QA_LIMIT_GUIDANCE` sin cambiar esos textos, que siguen siendo válidos con comandos cortos.
   - `RUN_ORDER`: texto de FR-008, en las tres fases. No pide ejecutar en primer plano, porque OpenCode pasa por su cuenta a segundo plano las órdenes largas. Pide esperar a que terminen. Se conservan los límites de [Vigilancia](../../docs/architecture/recovery.md): 60 minutos en primer plano y 4 horas en segundo plano.
   - `CRITERION_ORDER`: prevalencia del criterio, en `DEV` y `FIX`.
   - `QA_METHOD` gana las frases de FR-009 y FR-010. Lo usan `brief` y `nudge` en la QA ordinaria.
   - `brief` y `nudge` insertan `check_order` junto a `reuse_order`. Los dos textos son excluyentes.
   - `receipt` gana el parámetro `detailed`, verdadero en la QA ordinaria. `receipt_prompt` no cambia, porque solo corrige recibos `OK` y `DONE`. Con `detailed`, la línea del límite dice que un `FAIL` admite hasta 1800 caracteres y que prevalece sobre cualquier otro límite. `core/sandbox.py` responde «Resume la evidencia en 900 caracteres.» a un recibo de más de 2048, y esa nota puede llegar a la continuación. Se conserva ese texto porque vale para los demás recibos.
   - El recibo admite ya 2048 caracteres (`Reply.result`) y la nota llega entera al encargo de `FIX`. Solo cambia la indicación.
8. **Tamaño del almacén.** `GROWTH_STEP = 1 << 30`. En `finish`:
   - `kinds` son los umbrales que supera este punto de control, avisados o no.
   - El motivo `delta` es nuevo si no está en `t["growth_warned"]`, que deja de guardar `total`.
   - El motivo `total` es nuevo si `p["growth_total"]` no es un entero válido o si el almacén lo supera en más de `GROWTH_STEP`.
   - Si hay algún motivo nuevo se registra un aviso. `p["growth_total"]` se actualiza solo si `total` es un motivo nuevo.
   - `growth_note(growth, kinds)` cita el aumento y el total si `delta` está en `kinds`, y solo el total en otro caso.
9. **Pausa.** `save_turn` guarda la señal de `stopper(p)` en una variable y omite la nota si la medición es `None` y la señal está activa.
10. **Razonamiento adaptativo.** `reasoning.quality` no cambia. Un `OK` aplazado pone a cero los fallos seguidos de desarrollo, como una entrega comprobada. `QA_GATE` ya no contaba como fallo ni como rechazo. Si la corrección vuelve a fallar, se comprueba antes de la revisión y cuenta como `GATE`. El efecto es retrasar como máximo un fallo la subida de nivel, y se acepta.

## Flujo de datos

```mermaid
flowchart TD
    A[OK de DEV o FIX] --> B[Checkpoint]
    B --> C{¿Duración larga y última comprobación no fallida?}
    C -- no --> D[Comprobación] -- pasa --> E[QA con evidencia]
    D -- falla --> F[Se pide corregir. Comprobar primero]
    C -- sí --> G[QA con la comprobación pendiente]
    E -- OK --> H[Reutiliza la evidencia y aprueba]
    G -- FAIL --> I[Corrección]
    E -- FAIL --> I
    G -- OK --> J[Comprobación] -- pasa --> K[Aprueba]
    J -- falla dos veces --> L[Corrección. Comprobar primero]
```

## Interfaces y contratos

Sin cambios en la CLI ni en las acciones de la API. `projects[].check_times`, `projects[].growth_total` y `projects[].tasks[].check_first` aparecen en `/api/state`. Se describen en [data-model.md](data-model.md).

## Archivos relevantes

- `core/office.py`: orden, encargos y avisos. `core/sandbox.py`: clasificación del resultado de `check`.
- `tests/test_review_first.py`: pruebas nuevas. `tests/test_qa_copies.py`: avisos.
- `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/development/testing.md`, `docs/development/validation.md`.

## Dependencias

SPEC-025, verificada. Sin dependencias externas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Revisar siempre antes de comprobar | Con una comprobación corta, el fallo se detecta antes y más barato sin gastar una sesión de QA |
| Ejecutar la comprobación y la revisión a la vez | Es la contención que se midió: ralentiza el modelo y produce fallos por tiempo agotado |
| Pedir al usuario que declare qué comandos son largos | Exige configuración nueva. La duración ya se mide |
| Aceptar como evidencia la suite que ejecuta el agente | Los agentes no pueden crear evidencia (SPEC-025) |
| Reconocer por su duración las comprobaciones sin resultado | Un código 127 o un aborto tardan segundos y repetirían la revisión hasta bloquear la tarea |
| Cortar las suites completas que lance el agente | Requiere reconocer comandos arbitrarios. Un corte erróneo perdería trabajo |
| Guardar la duración en la tarea | La primera entrega de cada tarea volvería a esperar la suite |

## Estrategia de implementación

T001 cambia el orden, T002 los encargos, que usan funciones de T001, y T003 los avisos. Las tres tocan `core/office.py`, así que se hacen en serie.

## Estrategia de pruebas

`tests/test_review_first.py` usa la clase `Turns` de `tests/test_long_checks.py`, con Git real, agentes simulados y duraciones inyectadas. Un recorrido usa `sandbox.check` real en Bubblewrap. Cada prueba de comportamiento se ejecuta contra el código anterior para ver que falla.

## Seguridad

La superficie no cambia. El comando puede escribir en `check.status`, como ahora. Falsearlo no aprueba nada, porque se exige que coincida con el código de salida del proceso. El comando se guarda como huella, no como texto.

## Privacidad

Sin datos nuevos del usuario.

## Rendimiento

Evita una comprobación larga por cada rechazo de QA. A cambio, una comprobación que falla tras el dictamen cuesta más que antes: una revisión, la repetición completa y una sesión nueva de corrección, en lugar de continuar la del desarrollador. Con un límite superado, la repetición puede durar hasta 4 horas. Puede ocurrir más de una vez en una tarea, porque una comprobación superada y un rechazo posterior vuelven a aplazar la siguiente. Cada vez exige un dictamen favorable y suma una vuelta de QA, que el límite de 4 vueltas por ronda ya acota.

## Concurrencia

`note_check` y `finish` escriben los campos nuevos con el cerrojo de la oficina. `execute` los lee de la instantánea del turno. Durante una sesión no se puede editar la tarea ni retirar el proyecto.

## Persistencia

Tres campos opcionales en `projects.json`, con la escritura atómica existente.

## Recuperación

Si Custodia se detiene después del checkpoint y antes de `finish`, la recuperación existente repite la entrega. Con la tarea ya en QA, la falta de `checked` obliga a comprobar. `check_first` se guarda al terminar cada intento. Repetir un turno no duplica entradas, porque la clave es la misma.

## Compatibilidad

Compatible en los dos sentidos: los campos se ignoran en una versión anterior y su ausencia conserva el orden de siempre.

## Migraciones

No aplica.

## Rollback

Revertir los commits de las tareas. Las tareas con la comprobación pendiente la ejecutan tras el dictamen con el código anterior.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| QA dedica una sesión a una entrega que no compila | El encargo pide al desarrollador pruebas focalizadas y las partes rápidas del comando. QA ejecuta las suyas |
| El agente declara completa una suite que no ha ejecutado | El encargo pide declararla pendiente. Custodia la ejecuta siempre antes de aprobar |
| El revisor emite un `FAIL` por la evidencia pendiente | Su encargo indica que la ejecución de Custodia cubre esa parte |
| Una revisión más larga por recorrer todo el criterio | Unos minutos más de QA frente a una vuelta completa |
| Las comprobaciones de un proyecto fallan a menudo tras el dictamen y el orden nuevo sale más caro | Se comprueba primero desde el primer fallo hasta que una pasa. En el caso medido, las tres comprobaciones pasaron y los dos rechazos fueron del revisor |
| Un fallo del equipo, como falta de memoria, interrumpe el comando y se toma por un defecto | Se repite una vez antes de pasar a corrección, y la corrección recibe el motivo |
