# Plan · SPEC-006

## Resumen técnico

Cuatro cambios acotados en `core/office.py`, con sus pruebas:

1. `changed_review_files` devuelve todas las diferencias de la copia de QA con su clase (seguimiento o producto), y `execute` solo descarta el dictamen si alguna es de producto o pruebas.
2. El encargo de QA prohíbe expresamente cambiar archivos versionados y, tras un descarte, nombra las rutas.
3. Un contador `dirty` por tarea y entrega bloquea la tarea al tercer descarte consecutivo, sin pasar por las esperas de recuperación.
4. Las copias de revisión y de comprobación reciben un `.git` superficial cuando el almacén supera 1 GiB, con retroceso a la copia completa, y un aviso informa del crecimiento del repositorio.

Ningún cambio toca `web/`, la API, la CLI ni el sandbox.

## Contexto arquitectónico

- `Office.execute` (`core/office.py:1514`) prepara el encargo, copia el árbol a un temporal (`:1559`), lanza la sesión con `sandbox.invoke`, compara con `changed_review_file` (`:1587`) y, si el dictamen es `OK` o `DONE`, llama a `check_delivery` (`:1419`) que copia de nuevo el original (`:1435`).
- `Office.finish` aplica el resultado. `QA_DIRTY` entra en la rama de reintento (`:1786`) y, con los límites de `LIMITS`, en `escalate` (`:1814`).
- `brief` (`:321`) compone el encargo. El bloque `memo` (`:372`) contiene la única advertencia sobre la copia.
- Las acciones **Reanudar** (`:1141`) y **Desbloquear** (`:1180`) reinician los contadores de la tarea.
- `checkpoint` (`:251`) guarda el trabajo con `git add -A`.
- Detalles de la recuperación: [recuperación](../../docs/architecture/recovery.md). Ciclo de una tarea: [orquestación](../../docs/architecture/orchestration.md).

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | La especificación se revisa antes de implementar. Las tareas citan requisitos y criterios |
| II. Simplicidad arquitectónica | Biblioteca estándar, sin dependencias ni configuración nueva. Dos constantes (extensiones y umbral) concentradas junto a `LIMITS` |
| III. Seguridad y privacidad | No cambia montajes, red ni permisos (III.7). La comparación sigue sin seguir enlaces ni ejecutar filtros de Git. La investigación usa solo medidas agregadas (III.5) |
| IV. Aislamiento de proyectos | El revisor sigue en Bubblewrap sobre una copia que se descarta. Las pruebas usan repositorios temporales y datos sintéticos |
| V. Resiliencia e integridad | El contador se persiste con reemplazo atómico y sobrevive a reinicios. Ver [Recuperación](#recuperación) |
| VI. Verificación independiente | Aprobar sigue exigiendo un `OK` y la comprobación sobre una copia limpia del original. Un cambio de producto o pruebas nunca aprueba |
| VII. Compatibilidad | Sin cambios de contratos. Campo opcional nuevo en el estado |
| VIII. Calidad y pruebas | Una prueba de regresión por defecto. `./custodia test` antes de cerrar |
| IX. Trazabilidad | Requisitos, criterios y tareas enlazados. `tests/test_docs.py` los comprueba |
| X. Autonomía controlada | Sin decisiones reservadas al responsable. No se publica nada |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización expresa |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/office.py` | `changed_review_files`, `Change`, `dirty_event`, `dirty_hint`, `dirty_halt` y `dirty_count`. `execute` y `finish` tratan los cambios de seguimiento y los descartes. `brief` y `memo` endurecen el encargo. Contador `dirty`. Copia ligera de `.git`. Aviso de crecimiento |
| `tests/test_session_integrity.py` | Casos de clasificación, conservación del dictamen y descarte con detalle |
| `tests/test_qa_recovery.py` | Contador, bloqueo y reinicio |
| `tests/test_qa_copies.py` (nuevo) | Copia ligera, retroceso y aviso de crecimiento |
| `docs/architecture/recovery.md`, `docs/architecture/orchestration.md`, `docs/architecture/sandbox-and-security.md`, `docs/development/validation.md`, `CHANGELOG.md`, `specs/roadmap.md` | Describen el comportamiento y registran la validación |

## Diseño propuesto

### 1. Clasificación (FR-001 a FR-005, NFR-002)

`changed_review_file` (`:210`) pasa a `changed_review_files(work, review, tolerate)`. Recorre el mismo índice con los mismos controles de ruta y de enlaces, pero acumula en lugar de devolver la primera diferencia. Devuelve una lista de `Change(path, kind)`, una `namedtuple` con `kind` igual a `"seguimiento"` o `"producto"`. Reglas:

- Las comprobaciones de ruta absoluta, `..`, enlaces en carpetas y tipos distintos se conservan. Cada una produce una diferencia de clase `producto`, salvo la ruta inválida, que sigue lanzando `Halt`.
- Con `tolerate` verdadero, una diferencia de contenido entre dos archivos regulares con el mismo permiso de ejecución es de clase `seguimiento` si `Path(ruta).suffix.lower()` está en `TRACKING = {".md", ".markdown", ".rst", ".adoc", ".png", ".jpg", ".jpeg", ".gif", ".webp"}`. En otro caso es `producto`. `.txt` queda fuera porque incluye manifiestos.
- `tolerate` es verdadero solo si la entrega tiene comando de comprobación (`t.get("check") or p.get("check")`). Sin comando, toda diferencia es `producto`, como hoy.
- Cambio de tipo, de enlace, de permiso de ejecución, archivo ausente, directorio inesperado o submódulo distinto: `producto`.
- El recorrido no se interrumpe en la primera diferencia, así que el coste sin diferencias es el actual y con diferencias se lee el resto del árbol una vez. La lista guardada se limita a 200 elementos y se cuenta el total.

`execute` sustituye el bloque de `:1587` por:

```python
changes = changed_review_files(work, target, tolerate=bool(command))
product = [c for c in changes if c.kind == "producto"]
if product:
    out.update(result="STOP" if stopped else "QA_DIRTY", note=dirty_hint(changes), session=None, qa_dirty=True,
               qa_changes=changes, qa_verdict=out["result"])
elif changes:
    out["qa_tracking"] = len(changes)   # el dictamen se conserva
```

Dos funciones puras componen los textos y se prueban por separado (FR-005 y FR-007):

- `dirty_event(verdict, changes)`: el texto del evento. Indica el dictamen descartado, el total y hasta cinco rutas con las de producto primero. Cada ruta se recorta por la izquierda a 50 caracteres (`…` + final) para que el evento entero quepa en los 420 caracteres de `record`.
- `dirty_hint(changes)`: la nota que llega al encargo siguiente (`Continuidad o defecto anterior`). Contiene las mismas cinco rutas y la frase «No los modifiques». No incluye el dictamen, para conservar la independencia de la revisión nueva.

En `finish`, el evento de un `QA_DIRTY` usa `dirty_event(out["qa_verdict"], out["qa_changes"])` en lugar de la nota, y `t["note"]` conserva `dirty_hint`. Cuando `qa_tracking` está presente y el resultado no es un descarte, `finish` registra un evento `qa`: «<tarea> · La revisión modificó N archivos de seguimiento en su copia. Se descartan». La copia se elimina al salir del bloque `with`, así que ningún cambio llega al original. `check_delivery` ya corre sobre una copia nueva del original (`:1435`), de modo que la comprobación que condiciona la aprobación no ve esos cambios.

### 2. Encargo (FR-006, FR-007)

`memo` de QA (`:372`) sustituye la frase actual por un párrafo en el cuerpo del encargo, antes de «Respeta las instrucciones locales»:

> En esta revisión no modifiques ningún archivo versionado de la copia. Esto incluye los relevos, decisiones, evidencias, informes y notas que las instrucciones del proyecto te pidan actualizar durante el desarrollo: esa obligación es del desarrollador y de Custodia, y aquí prevalece esta orden. Si ejecutas pruebas que regeneran capturas, no las edites. Escribe sondas en /tmp. Entrega tus hallazgos solo en el recibo.

Aplica a `phase == "QA"` en todas sus variantes, incluida la auditoría. Las rutas del descarte anterior llegan por `dirty_hint`.

### 3. Contador y bloqueo (FR-008)

El contador guarda `{"count": N, "identity": delivery_identity(p, t)}`. `dirty_count(t, identity)` devuelve `count` solo si el campo tiene la forma esperada y su `identity` es igual a la actual, y cero en otro caso. Así, un HEAD nuevo, una edición del criterio o un cambio de comando reinician la cuenta sin código adicional.

En `finish`, antes de la rama de reintento:

```python
identity = self.delivery_identity(p, t)
if result == "QA_DIRTY":
    count = dirty_count(t, identity) + 1
    t["dirty"] = {"count": count, "identity": identity}
    if count >= DIRTY_LIMIT:                       # DIRTY_LIMIT = 3
        result, note = "HALT", dirty_halt(out["qa_changes"], count)
elif result in ("OK", "DONE", "FAIL", "GATE", "QA_GATE"):
    t.pop("dirty", None)                           # dictamen utilizable
```

Una sesión con cambios de producto o pruebas llega a `finish` como `QA_DIRTY` y suma aunque no tuviera recibo. Los resultados sin dictamen y sin esos cambios (`SILENT`, `RETRY`, `QA_LIMIT`, `STOP`, `REFOCUS`) no tocan el contador: un fallo técnico intercalado no oculta un bucle. `HALT` reutiliza la rama existente (`:1763`): la tarea queda `blocked`, la sesión se reinicia y el historial registra «Requiere revisión · …». Antes de convertirlo, `finish` registra con `dirty_event` el dictamen perdido, el total y las rutas, como en los dos primeros descartes. `dirty_halt` compone el motivo del bloqueo con la causa, el número de descartes y las tres últimas rutas recortadas. `settle` decide si el proyecto sigue con otras tareas. El tercer `QA_DIRTY` no pasa por `LIMITS` ni por `escalate`, así que no se programa espera.

**Desbloquear** (`:1180`) hace `t.pop("dirty", None)`. **Reanudar** (`:1141`) lo hace dentro del mismo bucle que reactiva las tareas bloqueadas. Una tarea pendiente de un proyecto pausado conserva su contador, porque su entrega sigue siendo la misma.

Los dos primeros descartes siguen la rama de reintento actual (sesión nueva, un reintento técnico), de modo que no cambian las esperas de `RETRY`.

### 4. Copia ligera (FR-009, NFR-003)

`copy_repository(work, dest, ignore)` sustituye a los dos `shutil.copytree`:

1. Mide el almacén: suma los tamaños de `.git/objects` con `os.scandir`. Si es menor o igual que `LIGHT_LIMIT` (1 GiB), usa `shutil.copytree` como hasta ahora.
2. Si no, y si `.git` es una carpeta sin `objects/info/alternates`, sin `shallow`, sin `modules` y sin entradas `160000` en el índice, copia el árbol con `ignore` ampliado a `.git`. Construye el `.git` ligero una vez por ejecución con `git clone --depth 2 --no-local --no-checkout <uri> <temporal>`, donde `<uri>` es `Path(original).as_uri()`, que codifica los espacios y los caracteres reservados, y se queda con su `.git`. Después sustituye en él el `config` por el del original y elimina `refs/remotes` y las líneas de `refs/remotes/` de `packed-refs`. Así la copia conserva `core.fileMode`, `autocrlf` y el resto de la configuración, como la copia completa, y no añade un remoto con la ruta del original. Reutiliza ese `.git` (objetos, `shallow`, `config` y referencias) para las demás copias de la ejecución, pero copia el `index` y `info/exclude` del original en el momento de cada copia, para que las de comprobación vean el índice actual.
3. Si cualquier paso falla, borra lo parcial y usa `shutil.copytree`. Registra un evento técnico con el motivo.

El clon ligero no ejecuta ganchos ni filtros del original (`--no-local` más `file://` lee solo objetos) y solo se invoca sobre un repositorio que Custodia ya gestiona. Las órdenes usan `git` de `core/common.py` (`:272`), que ya fija un entorno sin credenciales ni configuración global, `core.hooksPath=/dev/null` y `GIT_ALLOW_PROTOCOL=file`. El clon necesita un plazo mayor que los 90 s por defecto.

### 5. Aviso de crecimiento (FR-010)

`execute` mide el almacén (`store_bytes`, con `count-objects -v`) antes y después del `checkpoint` con el que termina cada turno de desarrollo o corrección, y lo añade a `out["growth"]`. No mide el relevo por cambio de enfoque ni los checkpoints de punto de partida, documentación y supervisor. `checkpoint` conserva su firma. `finish` registra un evento `git` si el aumento supera `GROWTH_LIMIT` (128 MiB) o el total supera 2 GiB, y guarda en `t["growth_warned"]` los umbrales avisados (`"delta"` y `"total"`) para no repetirlos en la tarea. Evalúa los dos umbrales por separado: si coinciden, un solo evento marca ambos. Un fallo de Git al medir no impide el checkpoint: la tarea sigue sin aviso. La lista se vacía cuando la tarea se aprueba.

## Flujo de datos

```mermaid
sequenceDiagram
    participant E as Office.execute
    participant R as Revisor (Bubblewrap)
    participant C as changed_review_files
    participant F as Office.finish
    E->>E: copy_repository(work, review)
    E->>R: encargo con orden de no modificar
    R-->>E: dictamen y copia modificada
    E->>C: compara copia y original
    C-->>E: lista (ruta, clase)
    alt solo seguimiento
        E->>E: conserva el dictamen y check_delivery
    else algún cambio de producto o pruebas
        E->>F: QA_DIRTY con lista y dictamen
        F->>F: dirty += 1 y, al tercero, HALT
    end
```

## Interfaces y contratos

- Eventos del historial con texto nuevo (`error`, `qa` y `git`). No cambia el esquema de eventos.
- `projects.json`: campos opcionales `dirty` y `growth_warned` por tarea ([modelo de datos](data-model.md)).
- Sin cambios en la CLI, la API ni la configuración.

## Archivos relevantes

- `core/office.py`: comparación, encargo, `finish`, copias y `checkpoint`.
- `core/common.py`: funciones `git` y `save` que se reutilizan.
- `tests/test_session_integrity.py`, `tests/test_qa_recovery.py`, `tests/test_qa_copies.py`.
- `docs/architecture/recovery.md`, `docs/architecture/orchestration.md`, `docs/architecture/sandbox-and-security.md`.

## Dependencias

Ninguna externa. Depende de SPEC-003 (legada): se corrige su aplicación de RF-001 y se conserva DEC-001 salvo la parte del presupuesto de recuperación, que FR-008 modifica. SPEC-002 y SPEC-004 son relacionadas: SPEC-004 afecta al razonamiento del revisor, no a su integridad.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Restaurar los archivos y conservar siempre el dictamen | Reabre el hueco de SPEC-003: aprobaría una entrega que el revisor modificó |
| Documentos de solo lectura en la copia | El revisor puede cambiar los permisos y se rompen las pruebas que escriben documentos |
| Montar el original en solo lectura o usar `alternates` | Amplía los montajes del sandbox (III.7) y exige una especificación de Seguridad |
| Solo reforzar el encargo | Ya falló 21 veces. No es una garantía |
| Configuración por proyecto de las rutas toleradas | Configuración nueva (II.3) y trabajo del usuario |
| Copia sin `.git` | Rompe `git diff`, `git status` y comprobaciones que usan Git |
| Subir el límite de `/tmp` | No elimina la causa y la copia sigue tardando |
| Trasladar el diff del revisor a corrección | Contradice DEC-001 de SPEC-003 |

## Estrategia de implementación

Orden: T001, T002, T003 y T004 en cadena porque comparten `execute` y `finish`. T005 y T006 son independientes del resto y entre sí, pero comparten `execute` con T002, así que se implementan después para evitar conflictos. T007 cierra con la documentación. Sin paralelismo dentro de `core/office.py` salvo con ramas separadas.

Se reutilizan `git`, `save`, `record` y la rama `HALT` de `finish`.

## Estrategia de pruebas

- `tests/test_session_integrity.py`: clasificación (AC-001, AC-002, AC-014), conservación con `OK` y `FAIL` (AC-003, AC-004), descarte y original intacto (AC-005), entrega sin comando (AC-015), detalle del evento, con rutas largas, y del encargo sin dictamen (AC-006, AC-007).
- `tests/test_qa_recovery.py`: tres descartes bloquean sin ronda, otra tarea sigue, reinicios y no reinicios del contador (dictamen, edición del criterio, sesión sin dictamen, y sesión sin recibo con cambios de producto, que suma), **Reanudar**, **Desbloquear** y reinicio del servicio (AC-008, AC-009, AC-013).
- `tests/test_qa_copies.py`: umbral reducido con `patch`, historial de 5 y 25 commits de contenido aleatorio y tamaño fijo con tolerancia del 5 %, original con `core.fileMode=false`, retroceso con un submódulo y con un fallo simulado, aviso de crecimiento (AC-010 a AC-012).
- La prueba de integridad existente se conserva sin cambios.
- Los datos son sintéticos y los repositorios temporales (`CUSTODIA_DATA`, `CUSTODIA_ROOT`).
- No cambia `web/`: no hay comprobación en navegador. Se registra la exención en la revisión.
- Las pruebas con inferencia real son optativas y no se ejecutan.

## Seguridad

Superficie: lectura de archivos de una copia no confiable y lanzamiento de `git` sobre el original. Se conserva la comparación sin seguir enlaces ni ejecutar filtros. La orden `git clone` se lanza con el helper `git`, que no usa configuración global ni ganchos, sobre una ruta que Custodia ya validó con `safe_folder`. Las rutas mostradas en eventos se pasan por `stream.clean`. No hay acciones nuevas en el panel.

## Privacidad

Los eventos incluyen rutas relativas del proyecto gestionado, igual que hoy. No se guardan contenidos. La investigación y las pruebas usan datos sintéticos.

## Rendimiento

La clasificación no añade lecturas: sustituye a la comparación existente, que ya lee ambos archivos completos cuando no hay diferencias. En un repositorio con más de 1 GiB de almacén, cada copia deja de duplicar el historial: la copia de la noche observada pasaría de unos 5,1 GiB a unos 1,4 GiB. Se mide con la prueba de AC-010 y con la observación de `/tmp` en un ensayo real.

## Concurrencia

Se conserva el bloqueo del repositorio y el turno único de inferencia por pasarela. `dirty` se modifica dentro de `_finishing`, que mantiene `self.mu`, como el resto de `finish`. La copia ligera se crea dentro del directorio temporal de cada ejecución, sin compartir estado entre proyectos.

## Persistencia

Dos campos opcionales por tarea, escritos con `save` (reemplazo atómico y `fsync`). Ver el [modelo de datos](data-model.md).

## Recuperación

- Reinicio entre dos descartes: el contador está en `projects.json`.
- Corte durante la revisión: la copia temporal se elimina y no se cuenta como descarte, porque `finish` recibe `STOP` y no `QA_DIRTY`.
- Corte durante la copia ligera: queda un temporal que se borra al reiniciar el servicio o por el sistema, y la siguiente ejecución parte de cero.
- Un `finish` repetido o tardío no suma dos descartes: `_finishing` (`core/office.py:1345`) solo cierra el turno de la sesión vigente e ignora el resto.

## Compatibilidad

Contratos conservados. El único cambio de comportamiento observable es el tratamiento de los dictámenes con cambios solo de seguimiento y el bloqueo al tercer descarte. Se explica en `docs/architecture/recovery.md`.

## Migraciones

No hay.

## Rollback

Revertir el commit restablece el descarte por cualquier archivo. Los campos `dirty` y `growth_warned` quedan en el estado y se ignoran. Ningún dato se pierde.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Un documento versionado es entrada de una prueba y el revisor lo cambia | El dictamen se conserva, pero la comprobación independiente corre sobre el original limpio, así que no puede aprobar lo que falla. Sin comando de comprobación no se tolera ningún cambio. Medida de descartes por entrega |
| La comprobación del proyecto necesita más de dos commits de historial | Solo con almacén mayor de 1 GiB. Retroceso a copia completa ante error. Documentado |
| El clon superficial tarda más que la copia completa | Se hace una vez por ejecución. Se mide en T005 y, si empeora, el umbral sube |
| El bloqueo al tercer descarte oculta un fallo transitorio | Los descartes por cambio de producto o pruebas son deterministas. **Desbloquear** reinicia el contador |
| El revisor ignora el encargo reforzado | El contador acota el coste a tres sesiones |
| El aviso de crecimiento se interpreta como un error de Custodia | El texto indica que lo causan los binarios que regeneran las pruebas del proyecto |
