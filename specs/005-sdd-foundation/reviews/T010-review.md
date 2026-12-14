# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T010, commit `e3bd3a4e16d0` (arquitectura e integraciones en `docs/architecture/` e `docs/integrations/`, e índice `docs/README.md`), revisado sobre `6d8471abaa1b`. FR-024 y AC-024; FR-041 y AC-052; FR-042 y AC-053; FR-043 y AC-054; NFR-011 y AC-043.
- Fecha: 2026-12-14
- Revisor: subagente de OpenCode con contexto nuevo, sin participación en la implementación
- Modelo: Qwen4 con OpenCode
- Documentos evaluados: `docs/architecture/overview.md`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/frontend.md`, `docs/architecture/sandbox-and-security.md`, `docs/integrations/coding-agents.md`, `docs/integrations/inference-engines.md`, `docs/README.md`, `specs/005-sdd-foundation/{tasks,quickstart}.md` y `specs/templates/review-template.md` — todos en la versión del commit revisado. Fuentes de contraste: `custodia`, `core/{common,httpd,office,sandbox,agents,providers,telemetry,net,bridge,stream,spec,legacy,update,artifacts}.py` y `web/{app.js,index.html,style.css}`.
- Commit revisado: 6d8471abaa1b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `6d8471abaa1b`; el commit de T010 es `e3bd3a4e16d0`. Árbol e índice limpios; solo hay tres borradores sin seguimiento en `borradores/`, ajenos al alcance |
| `git show --stat e3bd3a4e16d0` | Crea los siete documentos de arquitectura e integraciones (553 líneas), añade 9 filas al índice de `docs/README.md` y marca T010 en `tasks.md`. Sin cambios de código |
| `./custodia test` | 202 pruebas en 32,267 s, OK, sin omisiones (línea base 171 más las 31 de `tests/test_docs.py` desde T008) |
| `node --check web/app.js` | Sintaxis OK |
| Tabla de módulos de `overview.md` | Cubre los 14 módulos de `core/` y `custodia`; la fila de `common.py` es exacta: importa `providers` solo dentro de `detected()` (`common.py:135-140`) y `bridge.py` se ejecuta como subproceso dentro de Bubblewrap, sin importarlo el núcleo (`sandbox.py:548-554`) |
| Diagrama de secuencia de `orchestration.md` | Cada participante y mensaje existe: `Office.claim` (`office.py:1227`), `Office.execute` (`office.py:1514`), `Office.finish` (`office.py:1623`), `sandbox.invoke` con `opencode run --standalone --format json --title "Custodia <clave>"` (`sandbox.py:833,843`), `check_delivery` → `sandbox.check` (`office.py:1419,1436`; `sandbox.py:898`), `verify_qa_base` (`office.py:1398`) y `changed_review_file` (`office.py:210`); carriles locales ×4 más uno de nube (`office.py:576`); etiquetas de checkpoint «Custodia · T · fase · resultado» (`office.py:1619`, «Custodia · punto de partida» en `office.py:933`) |
| Compresión y relevo de sesión | `COMPACTIONS = 4` (`sandbox.py:30`); regla `size < size · 0.6` con `size > 4096` entre pasos (`sandbox.py:663`); al alcanzar las cuatro compactaciones, Rotate (`sandbox.py:665`); relevo al 90 % de la ventana (`common.py:120`); `SESSION_CAP = 2 · 3600` (`sandbox.py:32`) |
| Watchdog y estados de sesión | Estados generando, prefill, herramienta, esperando y sin actividad (`sandbox.py:725-768`); `tool_cap=3600` y `prefill_cap=1800` (`sandbox.py:734`); `idle=900` y `stagnant=2400` por defecto (`sandbox.py:772`); en la nube `idle=900` y `stagnant=3600` (`sandbox.py:904`); racha ≥ 8 marca texto fresco (`sandbox.py:655-658`); «generando» llega tokens del servidor (`sandbox.py:755`) |
| `frontend.md` contra `web/` | `index.html`: `aside#side` (:12), `#veil` (:13), `dialog#modal` (:18), `#toast` (:19), `#offline` (:20). `app.js`: diccionario `EN` (:14), `t()` (:167), diff por `_html` (:373-375), un solo manejador de clics (:1185), el menú alterna `navopen` (:1191) y el velo lo cierra (:1372), `action()` → `refresh(true)` (:1180-1182), cabecera `X-Custodia` (:300), `refresh` omite el renderizado con campo `input`/`textarea`/`select` enfocado o con «gear + settings» (:307-323), sondeos de 3500/1000/1100 ms (:1376-1384) y `live()` vía `session?id=` (:1153). `style.css`: breakpoint `@media (max-width: 960px)` (:1116) con más cortes en 745 y 390 px |
| `sandbox-and-security.md` contra el código | Bwrap: `--die-with-parent`, `--unshare-pid/ipc/uts/net`, `--new-session`, `--clearenv`, `--ro-bind /usr`, `--tmpfs /tmp`, `--bind` del proyecto a `/work` (`sandbox.py:477-515`); `nice -n 10` (:776-777) y `killpg SIGKILL` (:828); permisos del perfil: `read/edit/write/glob/grep/shell` permiten, `question/subagent/websearch/external_directory/execute` niegan, `webfetch` y `context7_*` solo con internet, `automations=False`, `update="disable"`, `subagent_depth=0` (`sandbox.py:314-360`); `agent_mounts` monta binarios y carpetas y descarta `githubRepoPaths` (`sandbox.py:384-458`, pop en :439); Gateway: `/v1/models` (:109), `/v1/chat/completions` con 403 si hay `Transfer-Encoding` (:114), tope de 64 MiB o 413 (:118-119), `timings_per_token` (:125-127) y `reasoning_effort` forzado (:129); Túnel de 900 s con interrupción (:56, :95, :309); `net.py`: `PORTS = {80, 443}` (:28), semáforo de 48 ranuras (:92, :117) y Context7 solo en `/mcp` (:30, :186); `bridge.py`: `ROUTES` 18531/18532/18533 (:16); artefactos: 32 MiB, 16 archivos y `trace.zip` + `error-context.md` (`artifacts.py:10-12`) |
| `coding-agents.md` contra `core/agents.py` y `core/sandbox.py` | `claude -p --output-format stream-json --verbose --dangerously-skip-permissions` con `--resume` (`agents.py:126-128`); `codex exec --json --skip-git-repo-check -s workspace-write` con `--enable image_generation` (`agents.py:131-133`); eventos de Claude: `session_id`, `assistant`, `result` y `rate_limit_event` con `resetsAt` (`agents.py:61-80`); de Codex: `thread.started`, `item.started`, `item.completed` de `agent_message` e `image_generation`, `turn.completed`, `turn.failed`/`error` con «usage limit», «rate limit» o «quota» y la hora «try again at …» (`agents.py:83-111`); resultados de la nube OK, RETRY, LIMIT o STOP (`agents.py:140-167`); recibo `CUS\|clave\|(OK\|FAIL\|YIELD)\|resumen` (`sandbox.py:682`), `DONE` en vigilancia (:688) y SILENT cuando el recibo OK no ejecuta comandos (:861-862); aviso de 900 caracteres (:695) |
| `inference-engines.md` contra el código | Predeterminados `ninfer/qwen4-35b-a3b` en `http://127.0.0.1:18080/v1`, ventana 262144 y salida 32768 (`common.py:120,130-132`); sondeo de puertos 18080/8080/11434/1234/8000 (`providers.py:19`); salud con espera de 1,8 s y «Sin conexión con el motor local» (`common.py:223-256`); relevo al 90 % (`common.py:120`); `timings_per_token` para ninfer y flujos (`sandbox.py:125-127`); telemetría con ventana de 2,5 s, 600 muestras, 50 peticiones e historial de 900 (`telemetry.py:61-75`); `eta_ms` cuando hay al menos dos tareas hechas (`office.py:637-638`) |
| `recovery.md` contra el código | Registros de «rotate» por interrupción de repetición, documentación y escalado (`office.py:511-535`); retroceso de reintento `min(300, 10 · 2^min(5, reintentos))` (`office.py:1794`) y de documentación `min(600, 30 · 2^intentos)` (`office.py:1943`); monitor de salud cada 12 s en buen estado o `min(120, 3 · 2^offline)` con `offline` hasta 6 (`office.py:2025-2026`); `Watcher` que relee el perfil cada 60 s o si cambia la marca (`providers.py:191-194`; `office.py:2051-2053`); `discover` descarta resultados obsoletos por entrada (`office.py:1011-1024`) |
| Índice de `docs/README.md` | Las 9 filas nuevas describen cada documento de arquitectura e integraciones y enlazan rutas existentes |
| Enlaces del §3 de `quickstart.md` | 97 archivos Markdown versionados, 0 enlaces rotos |
| `uvx ruff check core tests` | All checks passed (Ruff 0.12.23) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/architecture/frontend.md:32` | SPEC-005-AC-024 | La fila de 3,5 s dice que `GET /api/state` «No se aplica mientras hay un diálogo abierto o un campo de formulario con el foco». En el código hay dos comportamientos distintos: con un campo enfocado la petición se hace cada 3,5 s y solo se pospone el renderizado (`web/app.js:312-318`); con un diálogo abierto se pausa todo el sondeo (`web/app.js:1376-1378`). La frase funde ambos casos. | Añadir una nota que distinga «petición pausada» de «renderizado posponido» en una ronda futura. No bloquea: el estado aplicado descrito es correcto. |

### Limitaciones

- Los diagramas Mermaid no se renderizan localmente: se verificaron estructuralmente (participantes, mensajes y secuencias) contra el código, no visualmente. No bloquea.
- Los flujos del panel no se probaron en navegador con pantalla: el contraste es estático contra `web/{app.js,index.html,style.css}` y `./custodia test` cubre el transporte. No bloquea.
- El tiempo de la suite varía entre ejecuciones (32,267 s en esta revisión frente a 34,163 s en otra del mismo commit); el resultado OK se mantiene. No bloquea.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`specs/qa-policy.md`). No bloquea.

- Veredicto: APPROVED
