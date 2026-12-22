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

Una prueba con OpenCode 2.6.6 y un modelo simulado confirmó el comportamiento. Una orden lanzada en segundo plano produce `background_wait` con la lista `jobs`, el proceso sigue vivo y, al acabar el trabajo, OpenCode abre otro paso. Con un trabajo activo se midieron unos 1.000 tics de CPU cada 10 s. Con uno dormido la medida bajó a entre 1 y 4 tras unos 40 s, por debajo del umbral de 5 del vigilante.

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
| `core/common.py` | `tree_id`, que identifica el contenido versionable con un índice temporal |
| `core/office.py` | `valid_checked`, `reusable_check`, `check_delivery`, `execute`, `finish`, la acción `edit`, `brief`, `nudge`, `QA_ORDER` y `TOOLS_ORDER` |
| `tests/test_core.py`, `tests/test_transport.py`, `tests/test_qa_recovery.py`, `tests/test_long_checks.py` (nuevo) | Pruebas de cada criterio |
| `docs/architecture/recovery.md`, `docs/architecture/orchestration.md`, `docs/integrations/coding-agents.md`, `docs/reference/agent-environment.md`, `docs/development/testing.md`, `docs/development/validation.md` | Límites, reutilización, herramientas y registro de la validación |

## Diseño propuesto

### 1. Vigilancia de la sesión (FR-001 a FR-004)

- `Reply` añade `waiting = None`. En `feed`, un evento `background_wait` cuyo `jobs` es una lista no vacía asigna `waiting = time.monotonic()` si era `None`. Cualquier otro evento reconocido cierra la espera: suma su duración a `started`, para que no cuente en `SESSION_CAP`, y vuelve a `None`. Un `background_wait` con otra forma se ignora y no abre ni cierra nada.
- `Watchdog` añade los atributos `waiting = False` y `resumed = 0`, y el parámetro `wait_cap=WAIT_CAP`, con `WAIT_CAP = 4 * 3600`.
- En `run`, tras procesar las líneas de cada bloque, `dog.follow(reply)` copia el estado. Si la espera acaba de cerrarse, asigna `resumed = time.monotonic()`. `follow` tolera lectores sin `waiting`, como el de los agentes de nube.
- En el estado «herramienta», el tiempo se mide desde `max(a.last_request, self.resumed)`. Durante la espera el límite es `wait_cap` y el motivo «Un trabajo en segundo plano lleva más de 4 h sin terminar.». Fuera de ella se conservan `tool_cap` y su texto. `resumed` evita un corte falso entre el final de una espera larga y la siguiente petición.
- `Watchdog.check` devuelve `True` solo en el estado «herramienta». `run` guarda el instante de la vuelta anterior y, si `check` devuelve `True`, suma a `mark` el tiempo transcurrido, sin superar el instante actual. Los demás estados siguen contando.
- El límite de 15 minutos no cambia: sin CPU durante 30 s el estado pasa a «esperando» y se aplica `idle`.

### 2. Límites de la comprobación (FR-005)

- `run` añade el parámetro `total=None`. Sin `reply`, cada bloque de salida hace avanzar `mark`. Con `reply` nada cambia.
- Si `total` no es `None` y se supera desde el inicio, lanza `Fault("La comprobación supera el límite de 4 h.")`. Si no hay `reply` y se supera `stagnant`, lanza `Fault("La comprobación lleva 60 min sin salida nueva.")`. Los textos calculan las cifras a partir de los parámetros. El motivo con `reply` también usa `stagnant`, de modo que la nube deja de anunciar 40 minutos cuando su límite es 60.
- `check` pasa `stagnant=CHECK_SILENCE` (3600) y `total=CHECK_CAP` (`4 * 3600`), leídos al llamar para que las pruebas puedan reducirlos. Conserva `idle=900`.

### 3. Evidencia (FR-006, NFR-002, NFR-003)

- `common.tree_id(folder, temp)` copia el índice de Git a un archivo temporal, ejecuta `git add -A -- .` y `git write-tree` con `GIT_INDEX_FILE` apuntando a esa copia y devuelve el identificador del árbol. Usa `_git_command` y no modifica el índice real. Los objetos que añade son los mismos que guardaría el checkpoint.
- En `check_delivery`, solo si la fase es DEV o FIX, el modo es `plan` o `spec` y el resultado es `OK`, calcula el árbol justo antes de copiar. Un `OSError`, `Fault` o `subprocess.SubprocessError` deja el árbol en `None`.
- Mide `sandbox.check` con `time.monotonic()`. Si se supera y hay árbol, asigna `out["checked"]` con los campos de [data-model.md](data-model.md) y, en lugar de `head`, el árbol en `tree`.
- En `execute`, después del `checkpoint`, compara `tree` con `git rev-parse <head>^{tree}`. Si coinciden, sustituye `tree` por `head`. Si no, o si Git falla, elimina `out["checked"]`.
- En `finish`, todo turno DEV o FIX elimina primero `t["checked"]`. Si el resultado final es `OK` y `out["checked"]` es válido, lo guarda. Al aprobar la tarea se elimina. La acción `edit` también lo elimina.

### 4. Reutilización (FR-007 a FR-009)

- `reusable_check(p, t)` devuelve la evidencia o `None`. Comprueba `ordinary_review(p, t)`, `valid_checked`, `head == p["head"]`, el comando `t.get("check") or p.get("check")`, `bool(p.get("display"))`, `version == VERSION`, `ms >= REUSE_MIN` (10 minutos) y `0 <= now() - at <= REUSE_AGE` (24 horas).
- En `execute`, en la rama de resultado `OK` o `DONE` con comando, se evalúa tras el dictamen. Si hay evidencia asigna `out["reused"]` y no llama a `check_delivery`. En los dos casos se ejecuta después `verify_qa_base`, como ahora.
- En `finish`, si el resultado sigue siendo favorable y existe `out["reused"]`, registra un evento `qa`: «T001 · Comprobación reutilizada · `<registro>` · 43 min · mismo commit».

### 5. Encargo (FR-010 a FR-012)

- `TOOLS_ORDER`, incluido en todos los encargos de `brief`: «Las herramientas de archivos (read, write, edit, grep y glob) solo alcanzan /work. Para leer o escribir en /tmp usa shell. Llama a cada herramienta por su nombre exacto, sin prefijos ni sufijos.».
- `QA_ORDER` cambia «Escribe sondas en /tmp.» por «Escribe las sondas en /tmp con shell.».
- `reuse_order(p, t)` devuelve una cadena vacía o el aviso: «Custodia ya superó el comando de comprobación completo sobre este mismo commit (43 min). No lo repitas entero, salvo que el criterio exija una evidencia que esa ejecución no cubre. Donde se te pida ejecutar la comprobación, usa pruebas focalizadas del criterio y de las regresiones probables.». `brief` y `nudge` lo incluyen. El recibo `OK` sin comandos ejecutados se sigue rechazando.

## Flujo de datos

```mermaid
sequenceDiagram
    participant E as Office.execute
    participant C as check_delivery
    participant F as Office.finish
    E->>C: DEV o FIX con OK
    C->>C: tree_id, copia y sandbox.check
    C-->>E: out.checked con el árbol
    E->>E: checkpoint y comparación del árbol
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

Sin cambios de CLI, API, configuración ni `custodia-sdd/1`. El campo de estado está en [data-model.md](data-model.md).

## Archivos relevantes

- `core/sandbox.py`: vigilante, lector de eventos y comprobación.
- `core/office.py`: ciclo de la tarea y encargos.
- `core/common.py`: órdenes de Git con entorno limpio.
- `tests/test_transport.py`: modelo simulado con OpenCode instalado.

## Dependencias

Ninguna externa ni de otras especificaciones. `background_wait` procede de OpenCode. Si una versión no lo emite, se aplican los límites actuales de una herramienta.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Subir `stagnant` de 40 minutos a varias horas | Dejaría de detectar a un modelo que genera sin actuar |
| Contar `background_wait` como una acción nueva | Solo aplaza el corte 40 minutos |
| Hacer configurables los límites | Añade superficie en el panel, la CLI y la API sin una necesidad demostrada |
| Reutilizar siempre, sin duración mínima | Quita la segunda ejecución de las suites cortas, que detecta pruebas inestables y cuesta poco |
| Preparar el índice real antes de comprobar | Si la comprobación falla, el agente dejaría de ver sus cambios con `git diff` |
| Comprobar después del checkpoint | Cambia el orden de los puntos de control y guardaría como entregas las que no superan la comprobación |
| Permitir `external_directory` para `/tmp` | Amplía permisos (III.7). `shell` ya cubre la necesidad |
| Corregir `read.read` en la pasarela | Alteraría las respuestas del modelo y ocultaría sus errores |

## Estrategia de implementación

T001 y T002 cambian `core/sandbox.py`. T003, T004 y T005 forman una cadena en `core/office.py`. T006 es independiente, pero comparte ese archivo. T007 cierra con la validación conjunta. Se implementan en orden numérico.

## Estrategia de pruebas

- Unitarias con reloj simulado o límites reducidos para el vigilante, `Reply` y `check`. Ninguna espera tiempos reales largos.
- Ciclo completo con `sandbox.invoke` y `sandbox.check` simulados para guardar, reutilizar y descartar la evidencia, con un caso por condición.
- `tree_id` con repositorios temporales: archivo nuevo, modificado, borrado e ignorado, índice real intacto y fallo de Git.
- Transporte con OpenCode instalado y el modelo simulado: un trabajo breve en segundo plano y la lista de herramientas anunciadas.
- Sin inferencia real ni cambios en `web/`, por lo que no hay prueba de navegador.

## Seguridad

No cambian `profile`, `isolated` ni `core/net.py`. Los agentes no alcanzan `projects.json`. `jobs` solo se usa para saber si hay trabajos: su contenido no se guarda ni se muestra. El evento del historial pasa por `record`, que limpia el texto, y el panel ya lo escapa.

## Privacidad

La evidencia guarda el comando, que ya está en el estado, y un nombre de registro local.

## Rendimiento

`tree_id` reutiliza la información del índice y solo lee los archivos cambiados, que el checkpoint leería después. A cambio se evita una ejecución completa por revisión aprobada cuando la suite dura 10 minutos o más.

## Concurrencia

El turno conserva el bloqueo del repositorio durante la comprobación y el checkpoint. `reusable_check` lee la instantánea del turno y `verify_qa_base` detecta cambios del HEAD o del árbol. No cambia el turno de inferencia.

## Persistencia

`checked` se guarda en `projects.json` con el resto de la tarea, mediante reemplazo atómico.

## Recuperación

- Un corte antes de `finish` pierde la evidencia candidata. `recover` puede adoptar el checkpoint, que vuelve a verificarse.
- Un reinicio durante QA conserva la evidencia y la revisión se repite.
- Evaluar `reusable_check` varias veces no tiene efectos. Si caduca durante la revisión, la comprobación se ejecuta.
- Tras un fallo al identificar el contenido, el turno sigue sin evidencia.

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
| El consumo de fondo de OpenCode supera el umbral de CPU y oculta un trabajo dormido | La medida previa quedó por debajo. Aun así, el límite de 4 horas acota la espera |
| El revisor confía en la evidencia y prueba menos | El aviso exige pruebas focalizadas y un `OK` sin comandos se rechaza |
| Las instrucciones nuevas no reducen los nombres inexistentes | FR-012 es SHOULD. Se medirá con los registros antes de proponer otra medida |
