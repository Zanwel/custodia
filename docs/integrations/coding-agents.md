# Agentes de programación

Custodia supervisa tres agentes: OpenCode, Claude Code y Codex. Este documento describe cómo los lanza, qué eventos lee y cómo reacciona a sus fallos y límites de uso. Se deriva de `core/agents.py`, `core/sandbox.py`, `core/stream.py` y `core/office.py`. Qué ve cada agente dentro de Bubblewrap y qué credenciales usa está en el [entorno de los agentes](../reference/agent-environment.md).

| Agente | Papel en Custodia | Inferencia | Función de lanzamiento |
| --- | --- | --- | --- |
| OpenCode | Desarrollo, corrección, QA y documentación | Motor local, por la pasarela. Consulta [motores de inferencia](inference-engines.md) | `sandbox.invoke` |
| Claude Code | Documentación y supervisor de escalado | Servicio de la cuenta del equipo, por el proxy | `agents.run` |
| Codex | Documentación y supervisor de escalado | Servicio de la cuenta del equipo, por el proxy | `agents.run` |

Los agentes de nube (`agents.CLOUD`) no implementan tareas. El código del proyecto lo escribe OpenCode. Mantener la implementación en el modelo local es una [garantía del supervisor](../../AGENTS.md#garantías-del-supervisor).

## Disponibilidad

`agents.available` marca como disponible a Claude Code o Codex si encuentra su ejecutable y existe su carpeta de sesión (`~/.claude` o `~/.codex`). OpenCode se detecta con `common.dependencies`. Custodia guarda ambos resultados al arrancar y al pulsar **Comprobar**.

`common.tool` busca cada ejecutable en este orden:

1. El `PATH` del proceso.
2. Para Claude Code, Codex y OpenCode, `~/.local/bin`, `~/.opencode/bin` y `~/.npm-global/bin`.
3. Para los tres agentes y Node, las versiones de `~/.nvm`, de la más reciente a la más antigua.

Fuera del `PATH` solo se acepta un ejecutable si él, los enlaces que llevan hasta él y todas sus carpetas pertenecen al usuario o a `root` y nadie más puede modificarlos. La escritura del grupo se admite solo para el grupo principal del usuario. Una carpeta compartida con el bit adhesivo, como `/tmp`, solo se admite por encima de la que contiene el ejecutable o un enlace hacia él. El `PATH` del proceso no cambia y el resto de ejecutables se busca únicamente en él. No se buscan lanzadores como los de Volta, asdf, mise o Bun, porque apuntan a rutas que no existen en el aislamiento.

El panel muestra **Disponible**, **Sin sesión iniciada** si falta la carpeta de sesión o **No instalado**. Una sesión caducada no se detecta hasta que el agente falla.

## Órdenes

Custodia ejecuta cada orden dentro de `sandbox.isolated`. Los argumentos salen de `sandbox.invoke` y `agents.command`.

| Agente | Orden | Notas |
| --- | --- | --- |
| OpenCode | `opencode run --standalone --format json --title "Custodia <tarea>" [--session <id>] --model <modelo> <encargo>` | Perfil generado por `sandbox.profile`. Salida JSON por eventos |
| Claude Code | `claude -p --output-format stream-json --verbose --dangerously-skip-permissions [--resume <id>] <encargo>` | Los permisos los limita Bubblewrap |
| Codex | `codex exec --json --skip-git-repo-check -s workspace-write [--enable image_generation] [resume <id>] <encargo>` | Imágenes solo cuando se pide documentación con Codex |

Para reanudar, Custodia guarda el identificador que cada agente informa en sus eventos y lo pasa en el siguiente intento. Sin identificador abre una sesión nueva con las notas y el contexto disponibles.

## Eventos que se leen

Custodia procesa el flujo línea a línea. Un evento mayor de 48 MiB se trata como fallo.

| Agente | Lector | Eventos que usa |
| --- | --- | --- |
| OpenCode | `sandbox.Reply.feed` con `stream.parse` | `text`, `tool_use`, `step_start`, `step_finish`, `background_wait` y `error`. De ellos salen el recibo, los comandos ejecutados, las ediciones, el tamaño del contexto, el identificador de sesión y las esperas en segundo plano |
| Claude Code | `agents.CloudReply.feed` | `assistant` (herramientas y texto), `result` (éxito, texto y uso de tokens), `rate_limit_event` y `session_id` |
| Codex | `agents.CloudReply.feed` | `thread.started`, `item.started`, `item.completed` (`agent_message` e `image_generation`), `turn.completed`, `turn.failed` y `error` |

Una acción nueva distinta de la anterior cuenta como progreso. OpenCode corta la sesión tras ocho llamadas idénticas seguidas. Los agentes de nube cuentan igual las acciones distintas, pero no tienen el corte por repetición.

### Recibo de OpenCode

La sesión termina con una línea `CUS|<tarea>|<resultado>|<evidencia>`. `Reply.result` la valida. Si falta o tiene un formato incorrecto, devuelve `SILENT` y Custodia pide el recibo corregido, sin repetir el trabajo. Un `OK` sin comandos ejecutados se rechaza. Consulta el [ciclo de una tarea](../architecture/orchestration.md) para el uso posterior.

## Vigilancia

`sandbox.run` lanza el proceso con prioridad baja, lee su salida y consulta a `sandbox.Watchdog`. Los umbrales de OpenCode están en la tabla de [Vigilancia y recuperación](../architecture/recovery.md#vigilante-de-sesión). En las sesiones de nube no hay pasarela de inferencia, así que solo cuentan los eventos y la CPU.

| Agente | Sin eventos | Sin acción nueva |
| --- | --- | --- |
| OpenCode | 15 min (`idle=900`), con las excepciones del vigilante | 40 min (`stagnant=2400`), sin contar el trabajo de las herramientas |
| Claude Code y Codex | 25 min (`idle=1500`) | 60 min (`stagnant=3600`) |

El supervisor puede parar cualquier sesión. `sandbox.Stop` convierte una pausa en el resultado `STOP`, que no cuenta como fallo.

## Límites de uso y errores

| Situación | Detección | Reacción |
| --- | --- | --- |
| Cuota de Claude Code | Evento `rate_limit_event` con estado `rejected`. Toma `resetsAt` como hora de reinicio | Resultado `LIMIT` |
| Cuota de Codex | Mensaje de error con «usage limit», «rate limit» o «quota». `agents.reset_time` lee la hora de «try again at …» | Resultado `LIMIT` |
| Fallo técnico | Código de salida distinto de cero, sin resultado final o `Fault` | Resultado `RETRY` |
| Pausa | `stop` activado | Resultado `STOP` |

Con `LIMIT`, `quota_retry` espera hasta un minuto después del reinicio indicado, o 30 minutos si se desconoce. Si el aviso es de la documentación, la tarea vuelve a la cola sin consumir un intento y puede continuar con otro agente. Si es del escalado, el siguiente intento local lo espera. Los detalles y la espera de 10 minutos tras un fallo técnico están en [Vigilancia y recuperación](../architecture/recovery.md#recuperación). El formato de los avisos depende de cada agente. Si cambia, Custodia lo tratará como un fallo técnico.

## Documentación

`Office.document` abre una sesión del agente elegido con el encargo de `authoring.authoring_prompt`. El encargo reúne la petición y sus indicaciones, los límites reales del modelo que implementará, el plan previo y, en una ampliación, el mapa del repositorio de `authoring.survey`. Si supera 100.000 bytes, `authoring.deliver` lo deja en `.custodia/encargo.md`, fuera de Git, porque Linux limita el tamaño de un argumento.

Tras cada sesión, `authoring.problems` comprueba tres cosas: el contrato [`custodia-sdd/1`](../reference/managed-sdd-contract.md) con `spec.validate`, que solo hayan cambiado archivos de documentación y recursos nuevos, y que las tareas nuevas no dejen huecos de decisión. Si hay errores, la siguiente sesión recibe la lista y continúa con el identificador anterior. La primera vez que no los hay, `authoring.review_prompt` pide un repaso en la misma sesión. El plan se importa y el commit se guarda cuando el repaso termina con `OK` y la documentación sigue siendo válida. Un límite de cuota durante el repaso lo repite sin consumir un intento. El límite es de ocho intentos (`DOC_ATTEMPTS`). La [guía de SDD](../guides/spec-driven-development.md) describe el uso desde el panel.

## Supervisor de escalado

Es opcional y viene desactivado. `Office.escalate` lo encola al entrar en recuperación, una vez por tarea. `Office.assist` lo ejecuta en el carril de nube y comprueba antes que no hayan cambiado el HEAD ni el árbol de trabajo. `agents.escalation_prompt` le pide diagnosticar sin implementar, y escribir `## Guía del supervisor` en las notas de la tarea. Después, `finish_assist` registra la guía, y para SDD vuelve a validar la especificación. La consulta consume cuota de la cuenta.

## Límites

- Custodia no verifica la versión de cada agente. Los formatos de salida son los que reconoce el código.
- La detección de disponibilidad no comprueba que la sesión de cuenta siga activa.
- El consumo de tokens de los agentes de nube es informativo. Custodia lee los totales de los eventos y no conoce la cuota restante.
- El detalle de los eventos de cada proveedor es el de sus versiones actuales. Para cambios, el código de `agents.py` es la fuente.
