# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T011, commit `af2a50a3793d` (documentación de desarrollo en `docs/development/` e índice `docs/README.md`), revisado sobre `6d8471abaa1b`. FR-026 y AC-026; FR-027 y AC-027; FR-028 y AC-028; FR-029 y AC-029; NFR-006 y AC-038.
- Fecha: 2026-12-14
- Revisor: subagente de OpenCode con contexto nuevo, sin participación en la implementación
- Modelo: Qwen4 con OpenCode
- Documentos evaluados: `docs/development/setup.md`, `docs/development/coding-standards.md`, `docs/development/release-process.md`, `docs/development/claude-code.md`, `docs/development/codex.md`, `docs/development/opencode.md`, `docs/README.md`, `specs/005-sdd-foundation/{tasks,quickstart,criteria}.md` y `specs/templates/review-template.md` — todos en la versión del commit revisado. Fuentes de contraste: `.gitignore`, `pyproject.toml`, `specs/{definition-of-done,roadmap}.md`, `custodia`, `core/common.py`, `core/agents.py`, `core/sandbox.py` y las CLI instaladas (`opencode`, `claude`, `codex`).
- Commit revisado: 6d8471abaa1b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `6d8471abaa1b`; el commit de T011 es `af2a50a3793d`. Árbol e índice limpios; solo hay tres borradores sin seguimiento en `borradores/`, ajenos al alcance |
| `git show --stat af2a50a3793d` | Crea los seis documentos de desarrollo (391 líneas), añade 6 filas al índice de `docs/README.md` y marca T011 en `tasks.md`. Sin cambios de código |
| `./custodia test` | 202 pruebas en 32,267 s, OK, sin omisiones (línea base 171 más las 31 de `tests/test_docs.py` desde T008) |
| Versiones locales frente a las citadas | `opencode --version` → v2.5.1 (cita `opencode.md:5`); `claude --version` → 2.1.347 (cita `claude-code.md:5`); `codex --version` → codex-cli 0.177.4 (citan `codex.md:5,11`). Las tres guías fechan la consulta el 2026-12-14, igual que esta revisión |
| Entorno de ejecución | Python 3.14.4, git 2.53.0, bubblewrap 0.11.1 y node v24.19.0: compatibles con `setup.md:10-14` (Python 3.11 o posterior, Ruff apunta a `py311`, Node solo para `node --check web/app.js` y pruebas de navegador) |
| `setup.md` contra el repositorio | El clone citado en `setup.md:22` es `https://github.com/Zanwel/custodia.git`, que coincide con el remote del repositorio; `setup.md:72` lista `.local/`, `.private/`, `.custodia/` y `docs/auditoria-*.md` como excluidos por `.gitignore`, exacto |
| `.gitignore` frente a las guías | Exclusiones verificadas línea a línea: `.local/` (:2), `.private/` (:3), `.custodia/` (:4), `.watch/` (:5), `/docs/auditoria-*.md` (:6), `.claude/` (:14), `.claude.json` (:15), `.codex/` (:16), `.opencode/` (:17), `.npmrc` (:22), `auth.json` (:23). `CLAUDE.local.md` no está excluido: `claude-code.md:14` lo dice con exactitud y remite al roadmap; `.opencode/` sí lo está, como indica `opencode.md:11`; `.codex/` y `auth.json` sí, como indica `codex.md` |
| `pyproject.toml` frente a `coding-standards.md` | `line-length = 108` (:2), `target-version = "py311"` (:3), select `E4`, `E7`, `E9`, `F`, `I` (:5), ignore `E701` y `E702` (:6) y per-file-ignores `E402` para `tests/live*.py` (:7-8): la documentación de convenciones reproduce la configuración real |
| Archivos citados y ausentes | `specs/definition-of-done.md` y `specs/roadmap.md` existen; `CHANGELOG.md` no existe, y `release-process.md:29` lo afirma («El archivo `CHANGELOG.md` aún no existe») |
| `codex --help`, `codex exec --help`, `codex review --help` | `-a, --ask-for-approval` con `on-request` y `never` (ayuda principal); `-s` con `read-only`, `workspace-write` y `danger-full-access`, más `--json`, `--skip-git-repo-check`, `-m`, `--enable`, `--worktree` y `-C` (exec); `--commit`, `--base`, `--uncommitted` y `--title` (review). Coincide con `codex.md:57` y con la base de `agents.command` (`agents.py:131`) |
| `codex debug models --bundled` | Muestra la familia `gpt-6.3-astra` con los niveles Astra, Sol, Terra y Luna: coincide con la tabla de `codex.md:29-32` y con la de `criteria.md:125-128` |
| `opencode --help` y `opencode run --help` | `--standalone`, `--auto`, `--session` y `--prompt` (run); `--format json`, `--title`, `--model`, `--agent`, `--fork` y `--worktree`: coincide con `opencode.md` y con la invocación real (`sandbox.py:843`) |
| `claude --help` y código | `-p/--print` para salida no interactiva; `claude -p --output-format stream-json --verbose --dangerously-skip-permissions` con `--resume` (`agents.py:126-128`) coincide con lo que describe `claude-code.md`; los niveles Opus, Sonnet, Sonnet y Haiku de `claude-code.md:23-26` replican la tabla del anexo (`criteria.md:125-128`) |
| Documentación oficial consultada el 2026-12-14 | Claude Code: memoria e instrucciones, subagentes y modelos (code.claude.com/docs/en/{memory,sub-agents,model-config}); Codex: `AGENTS.md` y subagentes (learn.chatgpt.com) y código de la etiqueta `rust-v0.177.4` (github.com/openai/codex), con `fork_turns` por defecto «all»; OpenCode: instrucciones, agentes, permisos, modelos y CLI (opencode.ai/docs/*). Las afirmaciones de las guías son coherentes con esas fuentes y con las CLI instaladas |
| Aceptación de las guías de proveedor | Cada guía enlaza las reglas comunes sin redefinirlas (`claude-code.md:3`, `codex.md:3`, `opencode.md:3` apuntan a `AGENTS.md` y `specs/`), presenta los modelos como orientativos (`opencode.md:17`: «Suele tener menos capacidad…»; tablas por tipo de trabajo) e indica la versión consultada (línea 5 de cada guía) |
| Índice de `docs/README.md` | Las 6 filas nuevas describen cada documento de desarrollo y enlazan rutas existentes |
| Enlaces del §3 de `quickstart.md` | 97 archivos Markdown versionados, 0 enlaces rotos |
| `uvx ruff check core tests` | All checks passed (Ruff 0.12.23) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/claude-code.md:9` y `docs/development/opencode.md:11` | SPEC-005-AC-027 | En el commit revisado no existe `CLAUDE.md` en la raíz del repositorio (`git ls-files` muestra solo `AGENTS.md`), pero `claude-code.md:9` afirma «`CLAUDE.md` contiene una sola línea, `@AGENTS.md`» y `opencode.md:11` afirma «En la raíz de Custodia existen los dos». La tarea T013 (PENDING, `tasks.md:200-202`) crea el archivo. Las guías describen el estado objetivo sin marcarlo como futuro. | Al ejecutar T013, confirmar que `CLAUDE.md` se crea con la única línea `@AGENTS.md`; opcional: añadir «(a partir de T013)» en las guías. No bloquea: T011 solo depende de T002, T003 y T007. |

### Limitaciones

- La documentación oficial es externa y versionada: se contrastó el 2026-12-14 contra las CLI instaladas y las fuentes citadas en cada guía, pero los sitios pueden cambiar. No bloquea.
- Las afirmaciones sobre la aplicación de escritorio de Codex (`codex.md:12,43`) se verificaron solo desde la documentación citada, sin instalarla; la propia guía declara ese límite. No bloquea.
- El tiempo de la suite varía entre ejecuciones (32,267 s en esta revisión frente a 34,163 s en otra del mismo commit); el resultado OK se mantiene. No bloquea.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`specs/qa-policy.md`). No bloquea.

- Veredicto: APPROVED
