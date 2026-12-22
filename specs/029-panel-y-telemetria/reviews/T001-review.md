# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T001 — Encontrar los agentes instalados (SPEC-029-FR-001, FR-002, FR-003 y NFR-003; AC-001, AC-002, AC-003 y AC-021)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` y el diff del commit revisado
- Commit revisado: 005a4aab3a43

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit que solo registra la solicitud, posterior al revisado. Árbol limpio antes de escribir este informe |
| Lectura del diff y de `core/common.py`, `core/agents.py`, `core/sandbox.py`, `core/office.py`, `custodia` y `web/app.js` | Base de los hallazgos. Todos los lectores de los tres agentes y de Node usados por el aislamiento pasan por `tool`. `core/net.py`, `core/httpd.py`, `environment()`, la unidad y el `PATH` del agente no cambian |
| Los 25 módulos `tests/test_*.py`, en procesos simultáneos con datos y raíz temporales | 698 pruebas, 1 omitida, 0 fallos. Incluye `test_tools.py` y `test_docs.py` |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, en 320, 360, 390 y 1280 px, en español e inglés | 24 ejecuciones correctas |
| Sondas propias con hogares temporales sobre `common.tool` y `sandbox.isolated` | Reproducen R1-01, R1-02, R1-03 y R1-04 |
| `PATH` de la unidad antigua sobre el equipo, solo lectura | `shutil.which` no encuentra `claude`; `tool` lo encuentra en `~/.local/bin` y `agents.available` lo marca disponible |
| `python3 tests/vigencia.py` | Señala `spec.md` y `tasks.md` del commit como candidatos frente a la revisión de especificación. Ver R1-07 |

AC-001, AC-002, AC-003 y AC-021 se cumplen en los casos que enumeran. FR-002 se cumple: `Office` busca al arrancar y en `refresh`, `agent_mounts` e `isolated` en cada sesión y `doctor` usa la misma función.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/common.py:380` | SPEC-029-NFR-003 | Si la carpeta de una versión de `~/.nvm` es un enlace, la comprobación compara dos rutas resueltas y la acepta. Con `v24.0.0` enlazada a `~/.local` la orden de aislamiento monta `~/.local` entero en `/node`, y enlazada al hogar monta el hogar entero. El requisito dice que la búsqueda ampliada nunca lo hace. Requiere un enlace creado en la cuenta del usuario, pero expone al agente credenciales y datos ajenos | Aceptar Node solo si la versión resuelta sigue siendo una carpeta de versión dentro de `~/.nvm/versions/node` resuelta (o rechazar versiones enlazadas), y probar los dos enlaces |
| R1-02 | HIGH | `core/common.py:364` | SPEC-029-FR-001 | La escritura de grupo se admite también para el grupo 0 (`st_gid not in (0, os.getgid())`). Un `claude` con modo 0775 y grupo 0 se acepta con grupo principal 1000. FR-001 y el plan solo la admiten para el grupo principal del usuario | Exigir `info.st_gid == os.getgid()` cuando haya escritura de grupo, y añadir el caso a la prueba |
| R1-03 | HIGH | `core/common.py:360` | SPEC-029-FR-001 | Solo se usa `stat()` sobre el destino y las dos carpetas. No se comprueba el propietario del propio enlace hallado, y FR-001 descarta un ejecutable si «él, su destino o sus directorios» pertenecen a otro usuario | Comprobar con `lstat()` que el enlace pertenece al usuario o a `root`, con su prueba |
| R1-04 | LOW | `core/common.py:360` | SPEC-029-FR-001 | Solo se miran las carpetas inmediatas. Con `~/.local` en modo 0777 el agente se sigue aceptando. El riesgo es pequeño porque el archivo y su carpeta deben ser además del usuario o de `root` | Comprobar las carpetas superiores hasta el hogar o registrar que solo cuentan las inmediatas |
| R1-05 | MEDIUM | `web/app.js:1295` | SPEC-029-FR-003 | En el asistente, OpenCode aparece siempre habilitado, aunque `S.deps.opencode` sea falso, y no dice «No instalado». Puede ser además la opción preseleccionada. Es anterior a este commit, pero FR-003 incluye el asistente | Aplicar `agentState('opencode')` a su tarjeta y deshabilitarla si falta, o acotar FR-003 a los agentes de nube con su registro |
| R1-06 | LOW | `tests/test_tools.py:77` | SPEC-029-AC-001 | La prueba de permisos no distingue el grupo 0 ni el propietario del enlace, y no hay caso de versión de `~/.nvm` enlazada, por lo que R1-01 a R1-03 pasan la suite | Cubrirlos al corregir esos hallazgos |
| R1-07 | LOW | `specs/029-panel-y-telemetria/spec.md:69` y `:164` | SPEC-029-FR-001 | La aclaración limita propietario y permisos a lo hallado fuera del `PATH`, pero el texto de FR-001 no lo refleja, aunque R2-02 de la revisión de especificación pedía acotarlo en ese caso | Acotar FR-001 siguiendo la gestión de cambios |

No se han encontrado otras regresiones ni cambios fuera de alcance. Los textos nuevos pasan por la traducción y el estado dinámico por `esc()`. Ningún otro uso de `choice` queda sin traducir.

### Limitaciones

- No se ha ejecutado `claude --version` dentro del aislamiento ni ninguna sesión de agente: la afirmación del mensaje del commit no se ha verificado. No bloquea, porque los criterios se refieren a la detección y a los montajes.
- El grupo y el propietario ajenos se han simulado sustituyendo `stat` o `lstat`: no se crearon usuarios ni grupos.
- No se ha ejecutado `./custodia test` como una sola orden, sino todos sus módulos en paralelo.

- Veredicto: CHANGES_REQUESTED
