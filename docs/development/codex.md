# Desarrollar Custodia con Codex

Esta guía explica cómo aplicar el [flujo de trabajo](../../specs/workflow.md) de Custodia con Codex CLI y con Codex en la aplicación de escritorio. Las reglas comunes están en [AGENTS.md](../../AGENTS.md) y en [specs/](../../specs/README.md). Esta guía no las sustituye: solo explica cómo cumplirlas con esta herramienta.

Se consultó el 2026-12-14 con Codex CLI 0.177.4: la ayuda de `codex --help`, `codex exec --help` y `codex review --help`, el catálogo de `codex debug models --bundled`, la [guía de instrucciones](https://learn.chatgpt.com/docs/agent-configuration/agents-md), la de [subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents) y el código de la etiqueta [`rust-v0.177.4`](https://github.com/openai/codex/tree/rust-v0.177.4). Las opciones cambian con frecuencia. Antes de usar una opción concreta, comprueba la ayuda de tu versión con `codex --version`.

## Qué se ha comprobado

| Entorno | Comprobado | Límite |
| --- | --- | --- |
| Codex CLI 0.177.4 | Opciones de la ayuda, catálogo de modelos incluido en el binario y carga de `AGENTS.md` en el código de la versión | El catálogo no garantiza que una cuenta tenga acceso a un modelo |
| Codex en la aplicación de escritorio | Solo la documentación: instrucciones, delegación en un chat y árboles Git separados | Sin comprobar en la interfaz la carga efectiva de las instrucciones, las opciones de delegación ni el catálogo disponible |

## Entrada por AGENTS.md

Codex lee `AGENTS.md` directamente. Tras las instrucciones globales, recorre los directorios desde la raíz del proyecto, normalmente la de Git, hasta el directorio de trabajo, y en cada uno añade su `AGENTS.md`.

- En cada directorio, `AGENTS.override.md` tiene prioridad sobre `AGENTS.md`. No crees ese archivo en el repositorio: sustituiría las reglas comunes en ese directorio.
- La carga puede truncarse según el límite configurado. Si la sesión no muestra las reglas de `AGENTS.md`, pide al agente que lo lea antes de trabajar.
- Los enlaces de `AGENTS.md` no se cargan solos. El agente lee cada documento cuando el orden de lectura lo indica.
- Tus instrucciones personales van en la configuración global de Codex, fuera del repositorio.

## Distribución orientativa de modelos

La tabla del [anexo de SPEC-005](../../specs/005-sdd-foundation/criteria.md#guías-de-proveedores) orienta la elección. Los nombres son las denominaciones que muestra el catálogo de la versión consultada, no identificadores que el proyecto exija. Elige según la disponibilidad, la capacidad, el coste y el riesgo de cada sesión.

| Trabajo | Familia orientativa |
| --- | --- |
| Arquitectura, planificación compleja, seguridad crítica y auditoría final | Astra |
| Implementación compleja, refactorización, integración y revisiones avanzadas | Sol |
| Implementación moderada, pruebas, mantenimiento, documentación y QA ordinaria | Terra |
| Inventarios, comprobaciones sencillas y exploración | Modelos ligeros disponibles, como Luna |

- Para ver los modelos del catálogo incluido en tu binario, usa `codex debug models --bundled`. Para elegir uno, usa el selector de la sesión o `-m` en `codex exec`.
- Ajusta el esfuerzo de razonamiento al riesgo. Para las comprobaciones mecánicas, usa órdenes deterministas, como `./custodia test` o las comprobaciones de `quickstart.md`.
- Si un modelo local basta para la tarea, considera [OpenCode](opencode.md).

## Subagentes y coordinación

El coordinador aplica las reglas del [trabajo en paralelo](../../specs/workflow.md#trabajo-en-paralelo): alcance cerrado, archivos sin solapamiento, entradas mínimas y criterio de entrega. Solo el coordinador edita `spec.md`, `tasks.md`, `specs/index.md` y los índices de documentación.

- En la CLI consultada, la herramienta interna de delegación hereda por defecto todo el historial del agente principal. Puede iniciar el subagente sin ese historial, pero el cliente no siempre muestra esa opción ni la elección de modelo o esfuerzo.
- La aplicación de escritorio permite delegar desde un chat y trabajar en árboles Git separados. Comprueba por separado el aislamiento de los archivos y del contexto.
- Explora en solo lectura antes de editar. Evita la delegación recursiva innecesaria. Al integrar, repite las validaciones y revisa cada resultado antes del commit.
- No trabajes con dos sesiones sobre los mismos archivos a la vez.

## Revisión independiente

La [política de QA](../../specs/qa-policy.md#independencia) exige un revisor que no herede la conversación del implementador.

- Si no puedes comprobar que el subagente empieza sin el historial, abre otra sesión de Codex en la raíz del repositorio. Pásale el [encargo de revisión](../../specs/qa-policy.md#encargo-de-revisión) con los marcadores sustituidos y el commit que debe examinar.
- La revisión de código de Codex (`/review` en la sesión interactiva, o `codex review` con `--commit`, `--base` o `--uncommitted`) ayuda a encontrar defectos, pero no sustituye a la revisión SDD. Esta contrasta cada requisito y criterio, ejecuta las validaciones y deja un informe con el formato de la [plantilla](../../specs/templates/review-template.md).
- El revisor solo escribe su informe. El coordinador registra el resultado en un commit aparte.

## Permisos y sandbox

- Codex actúa dentro de su sandbox y de su política de aprobaciones. La versión consultada ofrece `--sandbox` con `read-only`, `workspace-write` y `danger-full-access`, y `--ask-for-approval` con `on-request` y `never`.
- `read-only` sirve para explorar. Para implementar y para revisar, usa `workspace-write`: el revisor necesita ejecutar las pruebas y escribir su informe, y la [política de QA](../../specs/qa-policy.md#modo-de-revisión) le prohíbe modificar nada más. No uses la opción que omite las aprobaciones y el sandbox.
- El sandbox de Codex protege la máquina de desarrollo. No sustituye al aislamiento con Bubblewrap que Custodia aplica a los proyectos gestionados.
- Aprobar automáticamente una orden no autoriza a publicar. Cada `git push` requiere la autorización expresa del responsable del proyecto para ese envío, como establece la [constitución](../../specs/constitution.md#xi-git-y-publicación).
- Los perfiles personales (`.codex/`, `auth.json`) están excluidos por `.gitignore` y no se publican. Los perfiles de agentes no se versionan, según [SPEC-023](../../specs/023-gobierno-repositorio/spec.md#aclaraciones). Consulta también el [entorno de desarrollo](setup.md).

## Persistencia y límites de cuota

La conversación no es una fuente de verdad. El estado vive en Git y en los artefactos de la especificación activa.

- Antes de que se agote la cuota, aplica el [relevo entre agentes y proveedores](../../specs/workflow.md#relevo-entre-agentes-y-proveedores): checkpoint, estados de `tasks.md` y siguiente paso en el cuerpo del commit.
- Al retomar en otra sesión o con otro proveedor, aplica la [reanudación](../../specs/workflow.md#reanudación).
- Cambiar de proveedor conserva las revisiones vigentes si lo revisado no ha cambiado. Cambiar de proveedor no garantiza por sí solo un contexto independiente.
