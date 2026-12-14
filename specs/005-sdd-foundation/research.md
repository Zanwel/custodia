# Investigación · SPEC-005

[Especificación](spec.md) · [Plan](plan.md)

Fecha de consulta: 2026-12-14. Versiones instaladas en el equipo de desarrollo: Claude Code 2.1.346, Codex CLI 0.177.4 y OpenCode 2.5.1.

## Preguntas investigadas

1. ¿Cómo cargan sus instrucciones Claude Code, Codex y OpenCode, y qué mecanismo comparte una única fuente entre ellos?
2. ¿Qué mecanismos de delegación y revisión ofrece cada herramienta para lanzar un revisor con contexto independiente?
3. ¿Qué afirmaciones de la documentación actual se contradicen con el código o con el historial?
4. ¿Qué partes del repositorio dependen de la ubicación de la documentación?

## Instrucciones de los agentes

| Herramienta | Evidencia | Fuente |
| --- | --- | --- |
| Claude Code | Desde la versión 2.1.277 lee `AGENTS.md` si no hay ningún `CLAUDE.md` en el directorio de trabajo ni en los superiores. Si existe un `CLAUDE.md`, lee solo los `CLAUDE.md`. Un `CLAUDE.md` con la importación `@AGENTS.md` incluye `AGENTS.md`. Las importaciones `@ruta` también se expanden dentro de `AGENTS.md`. Algunos subagentes arrancan sin las instrucciones del proyecto | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
| Codex CLI | Busca la raíz del proyecto subiendo hasta el marcador `.git` y concatena cada `AGENTS.md` desde la raíz hasta el directorio de trabajo. No sube más allá de la raíz | [`agents_md.rs`](https://github.com/openai/codex/blob/main/codex-rs/core/src/agents_md.rs) |
| OpenCode | Lee el `AGENTS.md` global y los del directorio de trabajo y sus superiores hasta el directorio personal. Fuera de él, se detiene en la raíz del proyecto. En cada directorio, `AGENTS.md` prevalece sobre `CLAUDE.md`, que solo se usa si falta el primero | [Instrucciones de OpenCode](https://opencode.ai/docs/instructions) |

**Decisión.** `AGENTS.md` contiene las reglas comunes y `CLAUDE.md` solo lo importa. El encargo exige `CLAUDE.md`, y su presencia desactiva la lectura directa de `AGENTS.md` en Claude Code, así que la importación es imprescindible. `AGENTS.md` no debe contener texto con la forma `@ruta`, porque Claude Code lo expandiría como importación.

## Delegación y revisión

| Herramienta | Mecanismo | Fuente |
| --- | --- | --- |
| Claude Code | Subagentes con contexto propio, definibles en `.claude/agents/*.md` con `tools`, `disallowedTools`, `model` y `effort`. Un subagente bifurcado hereda la conversación y no sirve como revisor independiente | [Subagentes](https://code.claude.com/docs/en/sub-agents) |
| Codex CLI | `spawn_agent` acepta `agent_type`, `model`, `reasoning_effort` y `fork_turns`. `fork_turns` vale `all` por defecto y `none` arranca sin el historial del agente padre. Los roles se declaran en la sección `[agents]` de `config.toml`. `/review` revisa los cambios actuales | [`multi_agents_spec.rs`](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/handlers/multi_agents_spec.rs), [`config_toml.rs`](https://github.com/openai/codex/blob/main/codex-rs/config/src/config_toml.rs), [`tooltips.txt`](https://github.com/openai/codex/blob/main/codex-rs/tui/assets/tooltips.txt) |
| OpenCode | Agentes en Markdown en `.opencode/agents/<nombre>.md` con `mode: subagent` y permisos que pueden denegar la edición y la shell | [Agentes de OpenCode](https://opencode.ai/docs/agents) |

**Decisión.** La política de QA exige independencia de contexto, no un mecanismo concreto. Cada guía de proveedor explica su forma de lanzar un revisor sin el historial del implementador. Los perfiles versionados quedan aplazados: el responsable decidió no modificar `.gitignore`, que excluye `.claude/`, `.codex/` y `.opencode/` para proteger credenciales.

## Hallazgos de la auditoría

| Id | Hallazgo | Evidencia | Tratamiento |
| --- | --- | --- | --- |
| H1 | «Pasaron las 154 pruebas» en el registro de validación no es un error. La suite tenía 117, 142, 154 y 171 pruebas en `065e121`, `e9d24eb`, `6041679` y `b15dae7` | `git grep -h -E '^\s+def test_' <commit> -- 'tests/test_*.py' \| wc -l` en cada commit | Reescritura R4: la introducción del registro relaciona cada recuento con su commit |
| H2 | Las cifras documentadas de recuperación, vigilancia, compactación y artefactos coinciden con el código | `core/office.py:63-65`, `core/sandbox.py:30`, `core/sandbox.py:32`, `core/sandbox.py:734`, `core/sandbox.py:772`, `core/artifacts.py:10-11` | Sin cambios |
| H3 | La tabla de módulos de la guía de operación omite `core/common.py` y `core/artifacts.py` | `git ls-files core` | T010 añade sus filas a `docs/architecture/overview.md` |
| H4 | La guía del contrato prescribía el formato de proyectos gestionados para las propuestas del supervisor | Párrafo de `docs/sdd.md` en `1509bca` | Reescritura R2 |
| H5 | La suite depende de `docs/sdd.md` y de los ejemplos de los README | `tests/test_core.py:714`, `tests/test_core.py:735` | T007 cambia una línea de `test_core.py` |
| H6 | `core/legacy.py` solo lee `specs/*/tasks.md` en repositorios con `supervision/runner.py` | `core/legacy.py:35`, `core/legacy.py:158` | Sin interferencia con `specs/` de Custodia |
| H7 | `custodia update` exige la rama `main` y avanza con `--ff-only`. Integrar en `main` y publicar equivale a distribuir | `core/update.py:42-43`, `core/update.py:115` | `release-process.md` lo explica |
| H8 | El repositorio es público y no tiene licencia, integración continua ni etiquetas. El aviso privado de vulnerabilidades está desactivado. El escaneo de secretos y la protección de push están activados | `gh api repos/Zanwel/custodia` y `gh api repos/Zanwel/custodia/private-vulnerability-reporting`, de solo lectura. `git tag` vacío. Sin `.github/` | `SECURITY.md` lo declara. Licencia y canal privado pasan al roadmap como decisiones del responsable |
| H9 | `VERSION` sigue en `2.0.0` tras tres commits con funciones nuevas | `core/common.py:21` e historial | `CHANGELOG.md` registra los cambios sin inventar versiones. La política de versiones pasa al roadmap |
| H10 | Ruff está configurado en `pyproject.toml`, pero no instalado. `uvx` está disponible | `pyproject.toml`, `command -v ruff` | Se intenta `uvx ruff` y, si no es posible, se registra la limitación |
| H11 | El servicio de usuario se ejecuta desde este clon | `systemctl --user is-active custodia-local.service` | Sin cambios de código. La rama impide `custodia update` |
| H12 | Los informes privados de auditoría que excluye `.gitignore` (`/docs/auditoria-*.md`) existen en el árbol de trabajo | `git status --ignored` | Fuera de alcance. No se leen, mueven ni enlazan |

## Riesgos pendientes

- Las herramientas cambian con frecuencia. Las guías de proveedor indican la versión consultada y piden verificar la documentación oficial antes de usar opciones concretas.
- La independencia de las revisiones de esta especificación es de contexto, no de proveedor. Lo registra el apartado de [limitaciones del arranque](spec.md#limitaciones-del-arranque).
