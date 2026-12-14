# Investigación · SPEC-005

[Especificación](spec.md) · [Plan](plan.md)

La auditoría del 2026-12-14 registró Claude Code 2.1.346, Codex CLI 0.177.4 y OpenCode 2.5.1 en el equipo de desarrollo. Al revisar SR-17 se contrastó el binario de Codex con su etiqueta `rust-v0.177.4`. Las guías web de los tres proveedores se consultaron en su edición vigente ese día. Context7 no ofreció copias específicas de esas versiones.

## Preguntas investigadas

1. ¿Cómo cargan sus instrucciones Claude Code, Codex y OpenCode, y qué mecanismo comparte una única fuente entre ellos?
2. ¿Qué mecanismos de delegación y revisión ofrece cada herramienta para lanzar un revisor con contexto independiente?
3. ¿Qué afirmaciones de la documentación actual se contradicen con el código o con el historial?
4. ¿Qué partes del repositorio dependen de la ubicación de la documentación?

## Instrucciones de los agentes

| Herramienta | Evidencia | Fuente |
| --- | --- | --- |
| Claude Code | Con los valores por defecto, la presencia de `CLAUDE.md` o `CLAUDE.local.md` en el directorio de trabajo o sus superiores da prioridad a las instrucciones de Claude. La línea `@AGENTS.md` de `CLAUDE.md` incluye las instrucciones comunes. Una política administrada puede excluir las instrucciones del proyecto | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
| Codex CLI | Tras las instrucciones globales, recorre desde la raíz del proyecto (normalmente Git) hasta el directorio de trabajo. En cada nivel prefiere `AGENTS.override.md` a `AGENTS.md`. Puede truncar la carga según el límite configurado | [Guía de instrucciones](https://learn.chatgpt.com/docs/agent-configuration/agents-md) y [`agents_md.rs`](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/agents_md.rs) |
| OpenCode | Lee el `AGENTS.md` global y los del directorio de trabajo y sus superiores hasta el directorio personal. Fuera de él, se detiene en la raíz del proyecto. En cada directorio, `AGENTS.md` prevalece sobre `CLAUDE.md`, que solo se usa si falta el primero | [Instrucciones de OpenCode](https://opencode.ai/docs/instructions) |

**Decisión.** `AGENTS.md` contiene las reglas comunes y `CLAUDE.md` solo lo importa. Así evitamos mantener dos copias y dependencias de enlaces simbólicos. Para evitar importaciones accidentales, los enlaces de `AGENTS.md` usan Markdown. Al delegar se indica expresamente qué leer.

## Delegación y revisión

| Herramienta | Mecanismo | Fuente |
| --- | --- | --- |
| Claude Code | Subagentes con contexto propio, definibles en `.claude/agents/*.md` con `tools`, `disallowedTools`, `model` y `effort`. Un subagente bifurcado hereda la conversación y no sirve como revisor independiente | [Subagentes](https://code.claude.com/docs/en/sub-agents) |
| Codex CLI | Cuando está disponible la herramienta interna `spawn_agent` con el esquema v2, `fork_turns` vale `all` por defecto. El valor `none` inicia el trabajo sin el historial del agente principal. El cliente puede ocultar la elección de modelo o esfuerzo. La orden interactiva `/review` permite revisar cambios | [Esquema de delegación](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L693-L735) y [ayuda interactiva](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/tui/assets/tooltips.txt#L8) |
| Codex Desktop | La documentación de Codex en la aplicación de escritorio de ChatGPT describe la delegación solicitada en un chat y el trabajo en árboles Git separados. El aislamiento de archivos y la independencia del contexto se comprueban por separado | [Subagentes de Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) y [árboles de trabajo](https://learn.chatgpt.com/docs/environments/git-worktrees) |
| OpenCode | Los subagentes tienen contexto nuevo en una sesión hija. Sus permisos pueden limitar tanto las ediciones como la ejecución de pruebas | [Agentes de OpenCode](https://opencode.ai/docs/agents) |

**Decisión.** La política de QA exige un revisor con contexto nuevo. Si el cliente no permite comprobar el aislamiento de la conversación, se abre otra sesión en la raíz y se le pide leer `AGENTS.md` y revisar el commit indicado. El responsable aplazó los perfiles versionados para conservar las exclusiones de `.claude/`, `.codex/` y `.opencode/` en `.gitignore`.

**Límite de escritorio.** La comprobación de Codex Desktop fue documental. Quedan sin comprobar en la interfaz la carga efectiva de las instrucciones, las opciones de delegación y el catálogo disponible. La alternativa de sesión nueva permite trabajar sin asumir que la aplicación expone los parámetros internos de la CLI.

## Modelos y disponibilidad

- En Codex CLI 0.177.4, `codex debug models --bundled` permitió comprobar las denominaciones Astra, Sol, Terra y Luna en los campos `display_name` del [catálogo distribuido](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/models-manager/models.json). La [implementación de la orden](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/cli/src/main.rs#L2248-L2253) utiliza el catálogo incluido en el binario con esa opción. La consulta no certifica el acceso de una cuenta a un modelo ni su disponibilidad en otro cliente.
- La [guía de modelos de Claude Code](https://code.claude.com/docs/en/model-config) documenta Opus, Sonnet y Haiku. Las asignaciones de tareas a cada familia en las guías de desarrollo son orientaciones de Custodia. Cada sesión debe elegir según las capacidades y permisos disponibles.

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
- Tras el relevo de Claude Code a Codex, cada revisión debe identificar al revisor y sus límites. Cambiar de proveedor por sí solo no garantiza un contexto independiente. Véanse las [limitaciones del arranque](spec.md#limitaciones-del-arranque).
