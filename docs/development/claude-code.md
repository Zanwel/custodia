# Desarrollar Custodia con Claude Code

Esta guía explica cómo aplicar el [flujo de trabajo](../../specs/workflow.md) de Custodia con Claude Code. Las reglas comunes están en [AGENTS.md](../../AGENTS.md) y en [specs/](../../specs/README.md). Esta guía no las sustituye: solo explica cómo cumplirlas con esta herramienta.

Se consultó la documentación oficial el 2026-12-14 con Claude Code 2.1.347: [memoria e instrucciones](https://code.claude.com/docs/en/memory), [subagentes](https://code.claude.com/docs/en/sub-agents) y [modelos](https://code.claude.com/docs/en/model-config). Las opciones cambian con frecuencia. Antes de usar una opción concreta, comprueba la documentación de tu versión con `claude --version`.

## Entrada por CLAUDE.md

`CLAUDE.md` contiene una sola línea, `@AGENTS.md`. Claude Code expande esa importación y carga las reglas comunes de `AGENTS.md`.

- Con la configuración por defecto, si hay un `CLAUDE.md` o un `CLAUDE.local.md` en el directorio de trabajo o en uno superior, Claude Code lee esos archivos y no busca `AGENTS.md` por su cuenta. La importación garantiza que lo lea igualmente.
- No añadas reglas a `CLAUDE.md`. Las reglas que valen para cualquier agente van en `AGENTS.md` o en `specs/`, según la [jerarquía](../../specs/constitution.md#jerarquía).
- Los enlaces de `AGENTS.md` son enlaces Markdown, no importaciones. Claude Code no carga esos documentos al empezar, así que los lee cuando el orden de lectura lo indica.
- Tus instrucciones personales pueden ir en `CLAUDE.local.md` o en `~/.claude/CLAUDE.md`, pero nunca en Git. La exclusión de `CLAUDE.local.md` en `.gitignore` es una decisión pendiente del [roadmap](../../specs/roadmap.md). Mientras tanto, compruébalo con `git status` antes de cada commit.
- Para saber qué instrucciones se han cargado, usa `/memory` en la sesión. Una política administrada puede limitar las instrucciones del proyecto. Si una sesión no muestra las reglas de `AGENTS.md`, pide al agente que lo lea antes de trabajar.

## Distribución orientativa de modelos

La tabla del [anexo de SPEC-005](../../specs/005-sdd-foundation/criteria.md#guías-de-proveedores) orienta la elección. No es un parámetro de configuración del proyecto. Elige según la disponibilidad, la capacidad, el coste y el riesgo de cada sesión.

| Trabajo | Familia orientativa |
| --- | --- |
| Arquitectura, planificación compleja, seguridad crítica y auditoría final | Opus |
| Implementación compleja, refactorización, integración y revisiones avanzadas | Sonnet |
| Implementación moderada, pruebas, mantenimiento, documentación y QA ordinaria | Sonnet |
| Inventarios, comprobaciones sencillas y exploración | Haiku |

- Ajusta el esfuerzo de razonamiento al riesgo. La versión consultada acepta `effort` en la sesión y en la definición de un subagente. Los niveles disponibles dependen del modelo.
- Para las comprobaciones mecánicas, usa órdenes deterministas, como `./custodia test` o las comprobaciones de `quickstart.md`, en lugar de pedir una revisión al modelo.
- Si un modelo local basta para la tarea, considera [OpenCode](opencode.md).

## Coordinación y subagentes

Claude Code puede delegar trabajo en subagentes. El coordinador aplica las reglas del [trabajo en paralelo](../../specs/workflow.md#trabajo-en-paralelo).

- Da a cada subagente un alcance cerrado, los archivos que puede tocar, las entradas mínimas y el criterio de entrega. No compartas archivos entre subagentes que trabajan a la vez.
- Solo el coordinador edita `spec.md`, `tasks.md`, `specs/index.md` y los índices de documentación.
- Explora en solo lectura antes de editar. Evita que un subagente delegue a su vez si no es necesario.
- Al integrar el trabajo de varios subagentes, repite las validaciones. Revisa tú mismo cada resultado antes de hacer el commit.
- Contexto mínimo: indica a cada subagente qué documentos debe leer y en qué orden. Un subagente con contexto nuevo no conoce la conversación del coordinador.

## Revisor con contexto nuevo

La [política de QA](../../specs/qa-policy.md#independencia) exige un revisor que no herede la conversación del implementador.

- Usa un subagente normal, no una bifurcación. Según la documentación consultada, un subagente bifurcado («fork») hereda toda la conversación, así que no es independiente. Un subagente normal empieza con el contexto nuevo que le pasas en el encargo.
- Envía el [encargo de revisión](../../specs/qa-policy.md#encargo-de-revisión) con los marcadores sustituidos, sin resúmenes ni valoraciones del implementador.
- El revisor examina un commit concreto. La versión consultada crea los árboles de trabajo aislados de un subagente (`isolation: worktree`) a partir de la rama por defecto, no del `HEAD` de la sesión. Por eso el encargo indica el commit y, si hace falta, el revisor crea su propio worktree con `git worktree add --detach`.
- Si no puedes comprobar que el contexto es nuevo, abre otra sesión de Claude Code en la raíz del repositorio y pásale el encargo.
- El revisor solo escribe su informe. El coordinador registra el resultado en un commit aparte.

## Ediciones simultáneas

- No trabajes con dos sesiones ni con dos subagentes sobre los mismos archivos a la vez. Si necesitas trabajo paralelo con archivos compartidos, usa ramas o worktrees separados y coordina la integración.
- Mientras un revisor examina un commit, no cambies el árbol de trabajo que usa. Prepara el trabajo siguiente en otra copia o en un worktree.
- Antes de continuar tras una pausa, ejecuta `git status`: puede haber cambios del usuario o de otro agente que debes conservar.

## Permisos y publicación

- Claude Code actúa dentro de sus permisos efectivos: el modo de permisos de la sesión, las reglas de permisos y las del subagente. Ninguna regla del proyecto amplía esos permisos.
- Aprobar automáticamente una herramienta no autoriza a publicar. Cada `git push` requiere la autorización expresa del responsable del proyecto para ese envío, como establece la [constitución](../../specs/constitution.md#xi-git-y-publicación).
- Los perfiles personales (`.claude/`, `.claude.json`) están excluidos por `.gitignore` y no se publican. Los perfiles versionados de agentes son una decisión pendiente del [roadmap](../../specs/roadmap.md).
- Durante el desarrollo, no ejecutes los comandos de los proyectos gestionados fuera de Bubblewrap ni toques `.local/`. Consulta el [entorno de desarrollo](setup.md).

## Persistencia y límites de cuota

La memoria de Claude Code y la conversación no son fuentes de verdad. El estado vive en Git y en los artefactos de la especificación activa.

- Antes de que se agote la cuota o el contexto, aplica el [relevo entre agentes y proveedores](../../specs/workflow.md#relevo-entre-agentes-y-proveedores): checkpoint, estados de `tasks.md` y siguiente paso en el cuerpo del commit.
- Tras una compactación o en una sesión nueva, aplica la [reanudación](../../specs/workflow.md#reanudación). Lo que solo recuerda la conversación debe comprobarse con Git y con los artefactos.
- Cambiar de modelo o de proveedor conserva las revisiones vigentes si lo revisado no ha cambiado. La independencia de cada revisión se sigue exigiendo.
