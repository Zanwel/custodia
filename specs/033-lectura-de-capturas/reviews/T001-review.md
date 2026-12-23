# Revisión · SPEC-033

## Ronda 1 · 2026-12-23

- Especificación: SPEC-033
- Alcance: T001, con FR-001 a FR-005, NFR-001 y AC-001 a AC-004. Commit de la tarea: 7dd524833b87
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/033-lectura-de-capturas/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/sandbox.py`, `core/office.py`, `tests/test_transport.py`, `tests/test_core.py`, `tests/test_review_first.py`, `docs/architecture/sandbox-and-security.md`, `docs/architecture/orchestration.md`, `docs/reference/agent-environment.md` y `docs/development/testing.md`
- Commit revisado: 00cce61ac8b2

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `00cce61ac8b2` y árbol limpio. Desde el commit de la tarea solo cambia `tasks.md` |
| Suite completa, repartida por módulos en procesos paralelos | 28 módulos, 770 pruebas, 0 fallos |
| AC-001. Sesión propia de OpenCode 2.6.7 en Bubblewrap con modelo simulado | `read` de dos imágenes (carpeta y subcarpeta de segundo nivel), un texto y los directorios, `glob` y `grep`: todas completadas. Las dos imágenes llegan al modelo. Con el código de `main`, las mismas llamadas se deniegan |
| AC-002. La misma sesión, escritura en la carpeta: `edit` y `write` sobre un archivo existente, y `write` nuevo por ruta relativa y con `..` | Denegadas con `Permission denied: edit`. El archivo no cambia y no aparece ninguno nuevo |
| AC-002. Rutas vecinas: `read`, `write`, `edit`, `glob` y `grep` en `/tmp`, salida de la carpeta con `..`, directorio personal y `/etc/passwd` | Denegadas con `Permission denied: external_directory`. `glob` con el patrón `../*.txt` no devuelve nada. `write` y `edit` en `/work` funcionan |
| La misma sesión con un identificador de modelo que recibe `patch` en lugar de `write` y `edit` | Añadir y modificar en la carpeta se deniega |
| Cuatro variantes defectuosas del perfil en worktrees temporales: sin las reglas nuevas, sin las denegaciones de escritura, con el patrón sin `/` y con las reglas al principio | La prueba con OpenCode real falla en las cuatro. Confirma la aceptación de `tasks.md` |
| Casos límite: enlaces simbólicos y directorio de trabajo de `shell`, con el código de la rama y el de `main` | Coinciden con `spec.md`. Los enlaces de `/work` se siguen con ambos perfiles. `shell` puede usar la carpeta como directorio de trabajo solo con el nuevo, y `/tmp` sigue denegado |
| AC-003. `brief` y todos los tipos de `nudge` en 432 combinaciones de fase, auditoría, tarea visual, pantalla, visión, modo y red | 0 incorrectas: alcance en todos los encargos, examen solo con visión y con su límite, ninguna copia en `/work`, y obligación de FR-004 solo en QA visual o auditoría con pantalla y visión |
| Lectura de `Office.execute` | Pasa `conf["vision"]` al encargo y a la continuación |
| AC-004. `git diff main..HEAD` | En `core/sandbox.py` solo cambian la constante, `profile` y su uso en `isolated`, con el mismo valor. Sin cambios en `core/net.py`, `core/bridge.py` ni `core/agents.py` |
| Afirmaciones de la documentación | El directorio personal de la sesión de OpenCode solo contiene los datos que crea Custodia, sin credenciales del usuario. El permiso y su límite están descritos, con las precisiones de R1-01 y R1-02 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/reference/agent-environment.md:28` | SPEC-033-FR-005 | La fila de `/tmp` conserva «En OpenCode solo se alcanza con `shell`: sus herramientas de archivos se limitan a `/work`». La fila siguiente y el párrafo del perfil dicen que `read`, `glob` y `grep` leen la carpeta de capturas, que está en `/tmp` | Añadir la excepción de la carpeta de capturas a esa fila |
| R1-02 | LOW | `docs/architecture/sandbox-and-security.md:113` | SPEC-033-FR-005 | El texto niega sin matices la escritura en la carpeta y el acceso al resto de las rutas externas. Un enlace simbólico dentro de `/work` permite ambas cosas, como declara `spec.md` en los casos límite. La lista de enlaces solo menciona los creados en la carpeta. No supera lo que permite `shell` y ya ocurría | Mencionar los enlaces de `/work` junto a los de la carpeta |
| R1-03 | LOW | `core/office.py:2857` | SPEC-033-FR-003 | Las sesiones de documentación con el modelo local usan el mismo perfil, pero su encargo no describe el alcance ni el examen de las capturas. AC-003 no las enumera y tampoco lo hacían antes | Aclarar en `spec.md` que FR-003 cubre los encargos de AC-003, o registrar la ampliación como propuesta |
| R1-04 | LOW | `tests/test_transport.py:112` | — | `VERIFY` ocupa 142 caracteres y `tests/test_review_first.py:370`, 121. La convención es 108. Hay excesos anteriores | Partir las dos líneas |

Ningún hallazgo incumple un criterio de aceptación.

### Limitaciones

- No se usó inferencia real: el modelo es simulado, así que no se midió si un modelo con visión sigue la indicación de examinar solo las capturas necesarias. No bloquea.
- Se comprobó la versión instalada de OpenCode, 2.6.7. La ronda de especificación usó la 2.6.6.
- La autorización de III.7 se comprobó como registro en `spec.md`.
- Una búsqueda de texto en `docs/` mostró por error una línea de un informe privado que excluye `.gitignore`. No se abrió el archivo ni se usó su contenido, y las búsquedas de texto posteriores se limitaron a archivos versionados o concretos.

- Veredicto: APPROVED
