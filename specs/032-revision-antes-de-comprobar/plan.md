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
| `tests/test_review_first.py` | Pruebas nuevas |
| `docs/` | Ciclo de una tarea, recuperación, persistencia y límites |

## Diseño propuesto

1. **Duración.** `check_key(command, tid)` sustituye las apariciones completas de `tid` en el comando por `{id}` y devuelve los 16 primeros caracteres de su SHA-256. `p["check_times"]` es un diccionario de clave a milisegundos con un máximo de `CHECK_TIMES = 20` entradas, sin las más antiguas. `expected_check(p, t)` devuelve la duración si es un entero válido, o `None`. `remember_check(p, key, ms)` descarta un campo mal formado y coloca la entrada al final.
2. **Medida.** `check_delivery` calcula la duración también cuando `sandbox.check` lanza `CheckFailed`. Anota `out["check_time"] = (clave, ms)` si la comprobación pasa, o si falla con `ms >= REUSE_MIN`. `finish` llama a `remember_check`. Una parada, un `OSError` u otro `Fault` no anotan nada.
3. **Orden.** `review_first(p, t)` devuelve la duración si la fase es `DEV` o `FIX`, el modo es `plan` o `spec`, la tarea no es de auditoría, hay comando, `t["check_first"]` no es `True` y `expected_check(p, t) >= REUSE_MIN`. Si no, devuelve `None`. `execute`, después de `save_turn`, anota `out["deferred"] = ms` y no llama a `check_delivery`. La condición de `NOCHANGE` se evalúa antes, como ahora.
4. **Fallo previo.** `finish` pone `t["check_first"] = True` con los resultados `GATE` y `QA_GATE`, y lo retira cuando una comprobación pasa y al aprobar. La acción `edit` lo retira. Un relevo de recuperación (`escalate`) lo conserva.
5. **Historial.** Con `out["deferred"]`, el evento de paso a QA es «T001 · Entrega guardada. La comprobación completa, de unos 51 min, se ejecutará tras la revisión.» en lugar de «Pruebas superadas. Pendiente de revisión.».
6. **Encargos.** Constantes y una función nuevas en `core/office.py`:
   - `check_order(p, t)`: texto de FR-006 en `DEV` y `FIX`, y de FR-007 en la QA ordinaria sin evidencia reutilizable cuya duración recordada es larga. Está vacío sin comando y en la auditoría. En el modo vigilancia muestra el texto de FR-006.
   - `RUN_ORDER`: texto de FR-008, en las tres fases.
   - `CRITERION_ORDER`: prevalencia del criterio, en `DEV` y `FIX`.
   - `QA_METHOD` gana las frases de FR-009 y FR-010. Lo usan `brief` y `nudge` en la QA ordinaria.
   - `brief` y `nudge` insertan `check_order` junto a `reuse_order`. Los dos textos son excluyentes.
   - El recibo admite ya 2048 caracteres (`Reply.result`) y la nota llega entera al encargo de `FIX`. Solo cambia la indicación.
7. **Tamaño del almacén.** `GROWTH_STEP = 1 << 30`. `finish` descarta el umbral total si `p["growth_total"]` es un entero válido y el total no lo supera en más de `GROWTH_STEP`. Al avisar guarda el total en `p["growth_total"]`. `growth_note(growth, kinds)` omite el aumento si `delta` no está entre los motivos. `growth_warned` conserva su formato.
8. **Pausa.** `save_turn` guarda la señal de `stopper(p)` en una variable y omite la nota si la medición es `None` y la señal está activa.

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

- `core/office.py`: todo el cambio.
- `tests/test_review_first.py`: pruebas nuevas. `tests/test_qa_copies.py`: avisos.
- `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/development/validation.md`.

## Dependencias

SPEC-025, verificada. Sin dependencias externas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Revisar siempre antes de comprobar | Con una comprobación corta, el fallo se detecta antes y más barato sin gastar una sesión de QA |
| Ejecutar la comprobación y la revisión a la vez | Es la contención que se midió: ralentiza el modelo y produce fallos por tiempo agotado |
| Pedir al usuario que declare qué comandos son largos | Exige configuración nueva. La duración ya se mide |
| Aceptar como evidencia la suite que ejecuta el agente | Los agentes no pueden crear evidencia (SPEC-025) |
| Cortar las suites completas que lance el agente | Requiere reconocer comandos arbitrarios. Un corte erróneo perdería trabajo |
| Guardar la duración en la tarea | La primera entrega de cada tarea volvería a esperar la suite |

## Estrategia de implementación

T001 cambia el orden, T002 los encargos, que usan funciones de T001, y T003 los avisos. Las tres tocan `core/office.py`, así que se hacen en serie.

## Estrategia de pruebas

`tests/test_review_first.py` usa la clase `Turns` de `tests/test_long_checks.py`, con Git real, agentes simulados y duraciones inyectadas. Un recorrido usa `sandbox.check` real en Bubblewrap. Cada prueba de comportamiento se ejecuta contra el código anterior para ver que falla.

## Seguridad

La superficie no cambia. El comando se guarda como huella, no como texto.

## Privacidad

Sin datos nuevos del usuario.

## Rendimiento

Evita una comprobación larga por cada rechazo de QA. En el peor caso, una comprobación que falla tras el dictamen cuesta una revisión más que antes, y solo la primera vez, por FR-003.

## Concurrencia

`finish` escribe los campos nuevos con el cerrojo de la oficina. `execute` los lee de la instantánea del turno.

## Persistencia

Tres campos opcionales en `projects.json`, con la escritura atómica existente.

## Recuperación

Si Custodia se detiene después del checkpoint y antes de `finish`, la recuperación existente repite la entrega. Con la tarea ya en QA, la falta de `checked` obliga a comprobar. Repetir un turno no duplica entradas, porque la clave es la misma.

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
