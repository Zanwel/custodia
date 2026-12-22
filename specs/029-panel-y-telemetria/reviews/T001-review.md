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

## Ronda 2 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T001, tras las correcciones de la ronda 1
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de la ronda 1
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` y los diffs de 005a4aab3a43 y del commit revisado
- Commit revisado: 988810e932c9

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD solo registra la solicitud, posterior al revisado. Árbol limpio antes de escribir esta ronda |
| `git diff 005a4aab 988810e` y lectura de la gestión de cambios | Base del estado de cada hallazgo |
| Los 25 módulos `tests/test_*.py`, en procesos simultáneos con datos y raíz temporales | 699 pruebas, 1 omitida, 0 fallos |
| `tests/test_tools.py` actual frente a `core/common.py` de 005a4aab3a43, en una copia temporal | Fallan la prueba de versión enlazada y la de permisos: detectan los defectos corregidos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, en los cuatro anchos y los dos idiomas | 24 ejecuciones correctas |
| Los tres recorridos a 390 px sin OpenCode ni otros agentes en el `PATH` ni en el hogar | Correctos |
| Sondas propias con hogares temporales sobre `common.tool` | Reproducen R2-01 y R2-02. La carpeta superior en modo 0777 de R1-04 ya se rechaza |
| `PATH` de la unidad antigua sobre el equipo, solo lectura | Encuentra `claude`, `node`, `codex` y `opencode`; Claude Code y Codex disponibles |
| `python3 tests/vigencia.py` | Señala `spec.md`, `plan.md` y `tasks.md` como candidatos frente a la revisión de especificación. Ver R2-03 |

### Estado de los hallazgos anteriores

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | `places` descarta las versiones enlazadas. La prueba cubre los enlaces a `~/.local` y al hogar |
| R1-02 | Corregido | La escritura de grupo exige `st_gid == os.getgid()`, con prueba para el grupo 0 |
| R1-03 | Corregido | `private` usa `lstat` en cada enlace de la cadena, con prueba de enlace ajeno |
| R1-04 | Corregido | Se revisan las carpetas superiores. La excepción que se añade para el bit adhesivo origina R2-01 |
| R1-05 | Corregido | La tarjeta de OpenCode se deshabilita y dice «No instalado»; el recorrido lo comprueba |
| R1-06 | Corregido | Las pruebas nuevas fallan con el código anterior |
| R1-07 | Corregido | FR-001 dice «Fuera del `PATH`». El procedimiento seguido se trata en R2-03 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `core/common.py:366` | SPEC-029-AC-001, FR-001 | La excepción del bit adhesivo vale para cualquier carpeta de la ruta, también la que contiene el enlace o el ejecutable. `~/.local/bin` en modo 1777, o 1775 con un grupo ajeno, se acepta, y lo mismo la carpeta del destino. AC-001 no admite una carpeta que otros o un grupo ajeno puedan modificar. El código de 005a4aab3a43 sí la rechazaba. El riesgo práctico es bajo, porque el bit adhesivo impide sustituir lo ajeno | Aplicar la excepción solo a las carpetas situadas por encima de la que contiene cada enlace o el ejecutable, y probar ambos modos en la carpeta inmediata |
| R2-02 | LOW | `core/common.py:382` | SPEC-029-FR-001 | Si una carpeta de la ruta es un enlace, no se revisan las carpetas físicas superiores a su destino. Con `~/.local/bin` enlazado a `abierta/bin`, `abierta` en modo 0777 y un enlace al ejecutable dentro, el agente se acepta, aunque la documentación dice «todas sus carpetas» | Comprobar también la carpeta resuelta de cada enlace, con su prueba |
| R2-03 | MEDIUM | `specs/029-panel-y-telemetria/plan.md:47`, `docs/integrations/coding-agents.md:23` | SPEC-029-FR-001 | La excepción del bit adhesivo relaja la regla de FR-001 y solo consta en `plan.md`: no está en las aclaraciones de `spec.md` y la documentación afirma que nadie más puede modificar las carpetas. El plan y FR-001 han cambiado sin que la especificación vuelva a `IN_SPEC_REVIEW` ni conste una decisión sobre la vigencia de su aprobación, como pide la gestión de cambios | Registrar la excepción con su motivo en las aclaraciones, reflejarla en FR-001 y en la documentación, y aplicar la gestión de cambios o registrar por qué no invalida la aprobación |

No se han encontrado otras regresiones. El ajuste de `panel_creation.py` fija OpenCode como instalado en los datos de prueba y no rebaja ninguna comprobación.

### Limitaciones

- No se ha ejecutado `claude --version` dentro del aislamiento ni ninguna sesión de agente. No bloquea.
- Los propietarios y grupos ajenos se han simulado: no se crearon usuarios ni grupos.
- No se ha ejecutado `./custodia test` como una sola orden, sino todos sus módulos en paralelo.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T001, tras las correcciones de la ronda 2
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, el mismo de las rondas anteriores
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` y los diffs de 005a4aab3a43, 988810e932c9 y el commit revisado
- Commit revisado: bfadedfedf71

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD solo registra la solicitud, posterior al revisado. Árbol limpio antes de escribir esta ronda |
| `git diff 988810e bfadedf` y lectura del recorrido de `private` | Comprueba cada tramo, sigue enlaces de archivos y carpetas, resuelve `..` sobre la carpeta física y limita los enlaces encadenados |
| Los 25 módulos `tests/test_*.py`, en procesos simultáneos con datos y raíz temporales | 699 pruebas, 1 omitida, 0 fallos |
| `tests/test_tools.py` actual frente a `core/common.py` de 988810e932c9, en una copia temporal | Falla la prueba de permisos: detecta los defectos corregidos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, en los cuatro anchos y los dos idiomas | 24 ejecuciones correctas |
| Sondas propias con hogares temporales: carpeta inmediata y de destino en 1777, enlace de carpeta que atraviesa una en 0777, enlace relativo con `..`, enlace intermedio en una carpeta adhesiva, bucle y carpeta superior adhesiva | Se rechazan los casos inseguros y se aceptan el enlace relativo y la carpeta superior adhesiva |
| `PATH` de la unidad antigua sobre el equipo, solo lectura | Encuentra `claude`, `node`, `codex` y `opencode`; Claude Code y Codex disponibles |
| `python3 tests/vigencia.py` | Señala los artefactos como candidatos. La decisión y su motivo constan en las aclaraciones de `spec.md` |

FR-001, FR-002, FR-003 y NFR-003 se cumplen, y con ellos AC-001, AC-002, AC-003 y AC-021, con la interpretación de «otros pueden modificarlos» registrada en las aclaraciones. Se está de acuerdo en conservar la aprobación de la especificación: los cambios son los que pidió esa revisión o precisan la comprobación sin alterar el alcance ni las tareas, y la excepción del bit adhesivo no permite que otros sustituyan ningún tramo de la ruta.

### Estado de los hallazgos anteriores

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 a R1-07 | Corregidos | Sin cambios desde la ronda 2 que los reabran; sus pruebas pasan |
| R2-01 | Corregido | La carpeta que contiene el ejecutable o un enlace de archivo ya no admite la excepción, con prueba en 1777 y 1775 |
| R2-02 | Corregido | El recorrido pasa por las carpetas superiores al destino de un enlace de carpeta, con prueba |
| R2-03 | Corregido | La excepción y la decisión de vigencia constan en las aclaraciones y la documentación describe la excepción |

### Hallazgos

Ninguno nuevo.

### Limitaciones

- No se ha ejecutado `claude --version` dentro del aislamiento ni ninguna sesión de agente. No bloquea.
- Los propietarios y grupos ajenos se han simulado: no se crearon usuarios ni grupos.
- No se ha ejecutado `./custodia test` como una sola orden, sino todos sus módulos en paralelo.
- El campo `Commit` de T001 todavía no incluye bfadedfedf71: debe añadirse al registrar este resultado.

- Veredicto: APPROVED
