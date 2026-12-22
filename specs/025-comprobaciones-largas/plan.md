# Plan · SPEC-025

## Resumen técnico

Tres cambios independientes, sin dependencias ni configuración nuevas:

1. `core/sandbox.py`: el vigilante descuenta el trabajo de las herramientas, reconoce la espera en segundo plano y separa los límites de una comprobación.
2. `core/office.py`: la comprobación superada en desarrollo o corrección deja una evidencia ligada al commit, que una revisión ordinaria puede reutilizar.
3. `core/office.py`: el encargo explica qué herramienta usar para `/tmp` y sus nombres, y avisa al revisor de la evidencia.

## Contexto arquitectónico

- `run` (`core/sandbox.py:796`) mantiene dos marcas: `last`, la última salida, y `mark`, la última acción nueva, que solo avanza con `reply.progress()`. `Watchdog.check` (`:767`) clasifica el estado y aplica sus límites.
- `check` (`core/sandbox.py:924`) llama a `run` sin `reply` ni `activity`. Por eso `mark` no avanza nunca.
- `Reply.feed` (`core/sandbox.py:637`) procesa cada evento. Hoy `background_wait` no tiene efecto.
- `core/agents.py:151` llama a `run` con `reply` y sin `activity`. No debe cambiar.
- `Office.execute` llama a `check_delivery` (`core/office.py:1912`) antes de `checkpoint` (`:542`) en DEV y FIX, y tras el dictamen en QA. `Office.finish` aplica el resultado y persiste.

Unas sondas con OpenCode 2.6.6 y un modelo simulado confirmaron el comportamiento. Una orden lanzada en segundo plano produce `background_wait` con la lista `jobs`, el proceso sigue vivo y, al acabar el trabajo, OpenCode abre otro paso. La CPU se midió cada 10 s:

| Trabajo en segundo plano | Resultado con la medida actual |
| --- | --- |
| Dormido durante 18 min, dos ejecuciones | 14 y 13 muestras superan el umbral de 5 tics. El hueco máximo entre ellas es de 231 s, así que el corte de 15 min no llega. Todos los picos son del proceso `opencode`. El resto suma como máximo 2 tics por muestra |
| 280 procesos cortos sucesivos, 5 min | Una sola muestra supera el umbral, también por `opencode`. `cpu_ticks` no cuenta los hijos ya terminados y el trabajo parece inactivo |

Un prototipo del apartado 1 del diseño repitió las sondas. Los dos trabajos dormidos se cortaron a los 901 s por falta de actividad, pese a 8 y 6 picos de `opencode` por encima del umbral. El de procesos cortos contó como «herramienta» en todas las muestras y terminó con un recibo `OK`. Las pruebas actuales del ciclo de trabajo y de transporte pasaron con el prototipo.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Se revisa antes de implementar. Cada tarea cita requisitos y criterios |
| II. Simplicidad arquitectónica | Biblioteca estándar. Los límites nuevos son constantes junto a las existentes, sin configuración |
| III. Seguridad y privacidad | No cambian permisos, montajes ni red (III.7). La evidencia no contiene salidas ni rutas personales. Las medidas citadas son agregadas |
| IV. Aislamiento de proyectos | Toda comprobación que se ejecuta sigue en Bubblewrap sobre una copia |
| V. Resiliencia e integridad | La evidencia se persiste con reemplazo atómico. Ver [Recuperación](#recuperación). No cambia el turno de inferencia |
| VI. Verificación independiente | La revisión independiente sigue siendo obligatoria (VI.4). Solo se evita que Custodia repita su propia comprobación del mismo contenido |
| VII. Compatibilidad | Campo opcional nuevo, sin migración |
| VIII. Calidad y pruebas | Pruebas por criterio y `./custodia test` antes de cerrar cada tarea |
| IX. Trazabilidad | Requisitos, criterios y tareas enlazados. El historial cita la comprobación original |
| X. Autonomía controlada | La reutilización está autorizada en las [aclaraciones](spec.md#aclaraciones) |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización expresa |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/sandbox.py` | `Reply`, `Watchdog`, `run` y `check`. Constantes `WAIT_CAP`, `CHECK_SILENCE` y `CHECK_CAP` |
| `core/office.py` | `valid_checked`, `reusable_check`, `check_delivery`, `execute`, `finish`, la acción `edit`, `brief`, `nudge`, `QA_ORDER` y `TOOLS_ORDER` |
| `tests/test_core.py`, `tests/test_transport.py`, `tests/test_audit.py`, `tests/test_qa_recovery.py`, `tests/test_qa_copies.py`, `tests/test_long_checks.py` (nuevo) | Pruebas de cada criterio |
| `docs/architecture/recovery.md`, `docs/architecture/orchestration.md`, `docs/integrations/coding-agents.md`, `docs/reference/agent-environment.md`, `docs/reference/glossary.md`, `docs/development/testing.md`, `docs/development/validation.md` | Límites, reutilización, herramientas y registro de la validación |

## Diseño propuesto

### 1. Vigilancia de la sesión (FR-001 a FR-004)

- `Reply` añade `waiting = None`. En `feed`, un evento `background_wait` cuyo `jobs` es una lista no vacía asigna `waiting = time.monotonic()` si era `None`. Cualquier otro evento reconocido cierra la espera: suma su duración a `started`, para que no cuente en `SESSION_CAP`, y vuelve a `None`. Un `background_wait` con otra forma se ignora y no abre ni cierra nada.
- `Watchdog` añade los atributos `waiting = False` y `resumed = 0`, y el parámetro `wait_cap=WAIT_CAP`, con `WAIT_CAP = 4 * 3600`.
- En `run`, tras procesar las líneas de cada bloque, `dog.follow(reply)` copia el estado. Si la espera acaba de cerrarse, asigna `resumed = time.monotonic()`. `follow` tolera lectores sin `waiting`, como el de los agentes de nube.
- En el estado «herramienta», el tiempo se mide desde `max(a.last_request, self.resumed)`. Durante la espera el límite es `wait_cap` y el motivo «Un trabajo en segundo plano lleva más de 4 h sin terminar.». Fuera de ella se conservan `tool_cap` y su texto. `resumed` evita un corte falso entre el final de una espera larga y la siguiente petición.
- `Watchdog.check` devuelve `True` solo en el estado «herramienta». `run` guarda el instante de la vuelta anterior y, si `check` devuelve `True`, suma a `mark` el tiempo transcurrido, sin superar el instante actual. Los demás estados siguen contando.
- `cpu_ticks` omite el consumo de los procesos cuyo nombre empieza por `opencode`, pero sigue recorriendo sus hijos. En los demás suma también el tiempo de los hijos ya recogidos, `cutime` y `cstime` de `/proc/<pid>/stat`. El umbral de 5 tics cada 10 s no cambia. La medida nueva sirve para todas las sesiones y comprobaciones. En las de nube y en las comprobaciones, que no ejecutan OpenCode, solo añade los hijos terminados.
- El límite `idle` no cambia: sin CPU durante 30 s el estado pasa a «esperando» y se cuentan los 15 minutos.
- Si al llegar `background_wait` la sesión ya cerró un paso con una línea `CUS|`, `Reply` marca `delivered` en lugar de abrir la espera. Con esa marca, `Watchdog.check` no devuelve `True` y siguen vigentes los límites de 40 y 60 minutos. El evento siguiente la retira.

### 2. Límites de la comprobación (FR-005)

- `run` añade el parámetro `total=None`. Sin `reply`, cada bloque de salida hace avanzar `mark`. Con `reply` nada cambia.
- Si `total` no es `None` y se supera desde el inicio, lanza `Fault("La comprobación supera el límite de 4 h.")`. Si no hay `reply` y se supera `stagnant`, lanza `Fault("La comprobación lleva 60 min sin salida nueva.")`. Los textos calculan las cifras a partir de los parámetros. El motivo con `reply` también usa `stagnant`, de modo que la nube deja de anunciar 40 minutos cuando su límite es 60.
- `check` pasa `stagnant=CHECK_SILENCE` (3600) y `total=CHECK_CAP` (`4 * 3600`), leídos al llamar para que las pruebas puedan reducirlos. Conserva `idle=900`.

### 3. Evidencia (FR-006, NFR-002, NFR-003)

- En `execute`, una entrega DEV o FIX con recibo `OK` o `DONE` y comando mide `before = store_bytes(work)` y guarda el `checkpoint` antes de llamar a `check_delivery`, con la etiqueta actual y el resultado del recibo. El identificador queda en `self.busy[p["id"]]["delivered"]`, el registro en memoria del turno.
- `finish` toma el HEAD de `out["head"]`, después de `delivered` y, por último, de `p["head"]`. Así, cualquier excepción posterior al primer checkpoint, que `cycle` convierte en `RETRY`, `STOP` o `HALT` sin `head`, conserva el commit. La tarea queda con `wip` verdadero y el turno siguiente puede entregar sin cambios nuevos.
- El `checkpoint` del final de `execute` se conserva. Si nadie cambió nada durante la comprobación, no crea otro commit y devuelve el mismo HEAD. Si hubo cambios, los guarda como hoy. La medida `before` no se repite, de modo que el aviso de crecimiento incluye todo lo que añadió la entrega. El aviso de imágenes compara `p["head"]` con el HEAD final y no cambia.
- `check_delivery` mide `sandbox.check` con `time.monotonic()`. Si se supera en DEV o FIX en modo `plan` o `spec`, asigna `out["checked"]` con los campos de [data-model.md](data-model.md), salvo `head`. `execute` añade `head` si `delivered` es igual a `out["head"]`. En otro caso elimina `out["checked"]`.
- En `finish`, todo turno DEV o FIX elimina primero `t["checked"]`. Si el resultado final es `OK` y `out["checked"]` es válido, lo guarda. Al aprobar la tarea se elimina. La acción `edit` también lo elimina.

Un prototipo de este orden superó las pruebas del ciclo de trabajo, de las copias y de transporte. Solo falló `test_lock_during_independent_check_qa_and_checkpoint`, de `tests/test_audit.py`, que fija el orden anterior. T003 la actualiza. Con el prototipo, un fallo del segundo checkpoint, una excepción y una interrupción durante la comprobación dejaron el HEAD registrado al día, y el turno siguiente llevó la tarea a QA.

### 4. Reutilización (FR-007 a FR-009)

- `reusable_check(p, t)` devuelve la evidencia o `None`. Comprueba `ordinary_review(p, t)`, `valid_checked`, `head == p["head"]`, el comando `t.get("check") or p.get("check")`, `bool(p.get("display"))`, `version == VERSION`, `ms >= REUSE_MIN` (10 minutos) y `0 <= now() - at <= REUSE_AGE` (24 horas).
- En `execute`, en la rama de resultado `OK` o `DONE` con comando, se evalúa tras el dictamen. Si hay evidencia asigna `out["reused"]` y no llama a `check_delivery`. En los dos casos se ejecuta después `verify_qa_base`, como ahora.
- En `finish`, si el resultado sigue siendo favorable y existe `out["reused"]`, registra un evento `qa`: «T001 · Comprobación reutilizada · `<registro>` · 43 min · mismo commit».

### 5. Encargo (FR-010 a FR-012)

- `TOOLS_ORDER`, incluido en todos los encargos de `brief`: «Las herramientas de archivos (read, write, edit, grep y glob) solo alcanzan /work. Para leer o escribir en /tmp usa shell. Llama a cada herramienta por su nombre exacto, tal como la sesión la anuncia.».
- `QA_ORDER` cambia «Escribe sondas en /tmp.» por «Escribe las sondas en /tmp con shell.».
- `reuse_order(p, t)` devuelve una cadena vacía o el aviso: «Custodia ya superó el comando de comprobación completo sobre este mismo commit (43 min). No lo repitas entero, salvo que el criterio exija una evidencia que esa ejecución no cubre. Donde se te pida ejecutar la comprobación, usa pruebas focalizadas del criterio y de las regresiones probables.». `brief` y `nudge` lo incluyen. El recibo `OK` sin comandos ejecutados se sigue rechazando.

## Flujo de datos

```mermaid
sequenceDiagram
    participant E as Office.execute
    participant C as check_delivery
    participant F as Office.finish
    E->>E: DEV o FIX con OK: checkpoint
    E->>C: comprobación
    C->>C: copia y sandbox.check
    C-->>E: out.checked
    E->>E: checkpoint final y comparación del HEAD
    E->>F: out.checked con el commit
    F->>F: guarda t.checked
    Note over E,F: Turno de QA
    E->>E: dictamen OK y reusable_check
    alt evidencia reutilizable
        E->>F: out.reused
    else
        E->>C: comprobación en una copia, con repetición tras un fallo
    end
```

## Interfaces y contratos

Sin cambios de CLI, configuración ni `custodia-sdd/1`. `/api/state` añade el campo opcional de [data-model.md](data-model.md) en cada tarea.

## Archivos relevantes

- `core/sandbox.py`: vigilante, lector de eventos y comprobación.
- `core/office.py`: ciclo de la tarea y encargos.
- `tests/test_transport.py`: modelo simulado con OpenCode instalado.

## Dependencias

Ninguna externa ni de otras especificaciones. `background_wait` procede de OpenCode. Si una versión no lo emite, se aplican los límites actuales de una herramienta.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Subir `stagnant` de 40 minutos a varias horas | Dejaría de detectar a un modelo que genera sin actuar |
| Contar `background_wait` como una acción nueva | Solo aplaza el corte 40 minutos |
| Medir la CPU en una ventana de varios minutos | Un trabajo dormido suma unos 3 tics cada 10 s por el consumo de OpenCode y uno ligero unos 3,5: no se distinguen |
| Hacer configurables los límites | Añade superficie en el panel, la CLI y la API sin una necesidad demostrada |
| Reutilizar siempre, sin duración mínima | Quita la segunda ejecución de las suites cortas, que detecta pruebas inestables y cuesta poco |
| Calcular el árbol con un índice temporal y conservar el orden actual | Más código. Escribe los objetos antes de medir el crecimiento y oculta el aviso de SPEC-006. La comprobación de desarrollo seguiría viendo un estado de Git distinto del de QA |
| Comparar `git status` antes y después de comprobar | No detecta un segundo cambio en un archivo ya modificado |
| Cerrar la sesión en cuanto hay recibo y un trabajo pendiente | El resultado de ese trabajo puede cambiar el dictamen |
| Permitir `external_directory` para `/tmp` | Amplía permisos (III.7). `shell` ya cubre la necesidad |
| Corregir `read.read` en la pasarela | Alteraría las respuestas del modelo y ocultaría sus errores |

## Estrategia de implementación

T001 y T002 cambian `core/sandbox.py`. T003, T004 y T005 forman una cadena en `core/office.py`. T006 es independiente, pero comparte ese archivo. T007 cierra con la validación conjunta. Se implementan en orden numérico.

## Estrategia de pruebas

- Unitarias con reloj simulado o límites reducidos para el vigilante, `Reply` y `check`. Ninguna espera tiempos reales largos.
- Ciclo completo con `sandbox.invoke` y `sandbox.check` simulados para guardar, reutilizar y descartar la evidencia, con un caso por condición.
- Orden de los puntos de control con repositorios temporales: HEAD y árbol limpio de la copia comprobada, cambio durante la comprobación, avisos de crecimiento y de imágenes con una entrega `OK` y corte antes de `finish`.
- Transporte con OpenCode instalado y el modelo simulado: un trabajo breve en segundo plano y la lista de herramientas anunciadas.
- Sin inferencia real ni cambios en `web/`, por lo que no hay prueba de navegador.

## Seguridad

No cambian `profile`, `isolated` ni `core/net.py`. Los agentes no alcanzan `projects.json`. `jobs` solo se usa para saber si hay trabajos: su contenido no se guarda ni se muestra. El evento del historial pasa por `record`, que limpia el texto, y el panel ya lo escapa.

## Privacidad

La evidencia guarda el comando, que ya está en el estado, y un nombre de registro local.

## Rendimiento

El checkpoint final sin cambios cuesta un `git add` sobre un índice actualizado. A cambio se evita una ejecución completa por revisión aprobada cuando la suite dura 10 minutos o más.

## Concurrencia

El turno conserva el bloqueo del repositorio durante la comprobación y el checkpoint. `reusable_check` lee la instantánea del turno y `verify_qa_base` detecta cambios del HEAD o del árbol. No cambia el turno de inferencia.

## Persistencia

`checked` se guarda en `projects.json` con el resto de la tarea, mediante reemplazo atómico.

## Recuperación

- Un corte durante la comprobación deja el checkpoint guardado. `recover` lo adopta por su etiqueta y su padre, y la entrega vuelve a verificarse. Si el usuario cambió archivos a la vez y ya había un segundo checkpoint, el HEAD no se adopta y se aplica el bloqueo actual por cambios externos.
- Las medidas de crecimiento y de imágenes se guardan en el registro del turno junto al primer checkpoint, y `finish` las usa si falla un paso posterior. Un corte abrupto durante la comprobación pierde esos avisos, que son informativos, pero no el trabajo.
- Un reinicio durante QA conserva la evidencia y la revisión se repite.
- Evaluar `reusable_check` varias veces no tiene efectos. Si caduca durante la revisión, la comprobación se ejecuta.
- Un fallo del primer checkpoint tiene el mismo tratamiento que hoy el del único.
- Un fallo posterior dentro del mismo proceso, como el del segundo checkpoint o una excepción durante la comprobación, conserva `delivered` como HEAD del proyecto y la tarea se reintenta. Sin esa regla, el turno siguiente se bloquearía por un cambio externo del HEAD.

## Compatibilidad

Los estados anteriores se cargan sin cambios. Los agentes de nube conservan sus límites. Solo cambia la cifra de su mensaje de falta de acciones, que era incorrecta.

## Migraciones

No aplica: el campo es opcional.

## Rollback

Revertir los commits. Un `checked` que quede en el estado se ignora.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Una prueba inestable pasa una vez y ya no se repite en QA | El umbral de 10 minutos, las pruebas focalizadas del revisor, la auditoría final completa y la caducidad de 24 horas |
| La comprobación dependía de archivos ignorados que después cambian | Aceptado en las suposiciones, con la caducidad y la auditoría final como límite |
| Un trabajo colgado que consume CPU ocupa el turno hasta 4 horas | Límite finito, y el responsable puede pausar o abortar |
| OpenCode cambia el nombre de su proceso y su consumo vuelve a contar | El límite de 4 horas acota la espera y una prueba de transporte comprueba el nombre con la versión instalada |
| Una herramienta útil sin CPU, como una descarga muy lenta, se corta a los 15 minutos | Es el límite ya documentado. La sesión se reanuda tras el corte |
| El revisor confía en la evidencia y prueba menos | El aviso exige pruebas focalizadas y un `OK` sin comandos se rechaza |
| Las instrucciones nuevas no reducen los nombres inexistentes | FR-012 es SHOULD. Se medirá con los registros antes de proponer otra medida |
