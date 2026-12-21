# Desarrollar Custodia con OpenCode

Esta guía explica cómo aplicar el [flujo de trabajo](../../specs/workflow.md) de Custodia con OpenCode, sobre todo con modelos locales. Las reglas comunes están en [AGENTS.md](../../AGENTS.md) y en [specs/](../../specs/README.md). Esta guía no las sustituye: solo explica cómo cumplirlas con esta herramienta.

Se consultó la documentación oficial el 2026-12-14 con OpenCode 2.5.1: [instrucciones](https://opencode.ai/docs/instructions), [agentes](https://opencode.ai/docs/agents), [permisos](https://opencode.ai/docs/permissions), [modelos](https://opencode.ai/docs/models) y [CLI](https://opencode.ai/docs/cli). Las opciones cambian con frecuencia. Antes de usar una opción concreta, comprueba la documentación de tu versión con `opencode --version`.

## Entrada por AGENTS.md

OpenCode lee el `AGENTS.md` global y los del directorio de trabajo y sus superiores. Se detiene en el directorio personal o, fuera de él, en la raíz del proyecto.

- En cada directorio, `AGENTS.md` prevalece sobre `CLAUDE.md`. En la raíz de Custodia existen los dos, así que OpenCode lee `AGENTS.md` y no duplica las reglas.
- Los enlaces de `AGENTS.md` no se cargan solos. El agente lee cada documento cuando el orden de lectura lo indica.
- Tus instrucciones personales van en la configuración global de OpenCode, fuera del repositorio. No añadas un `opencode.json` ni un `opencode.jsonc` al repositorio: los perfiles de agentes no se versionan, según [SPEC-023](../../specs/023-gobierno-repositorio/spec.md#aclaraciones), y `.opencode/` está excluido por `.gitignore`.

## Cuándo conviene un modelo local

Un modelo local no consume cuota de un servicio en la nube y mantiene el contexto en la máquina. Suele tener menos capacidad que los modelos de mayor nivel de otros proveedores.

| Trabajo | Modelo local |
| --- | --- |
| Inventarios, búsquedas y comprobaciones sencillas | Adecuado |
| Borradores de documentación derivada del código, revisados después | Adecuado si su contexto basta para los archivos de origen |
| Implementación moderada con pruebas que la validen | Según su capacidad comprobada en tareas parecidas |
| Arquitectura, seguridad crítica y auditoría final | No recomendado salvo capacidad comprobada |

- La asignación es orientativa. Elige según la capacidad, el contexto disponible, el coste y el riesgo, como indica el [anexo de SPEC-005](../../specs/005-sdd-foundation/criteria.md#guías-de-proveedores).
- Para las comprobaciones mecánicas, usa órdenes deterministas, como `./custodia test` o las comprobaciones de `quickstart.md`, en lugar de pedirlas al modelo.
- El motor local puede ser el mismo que usa el servicio de Custodia para sus proyectos gestionados. Úsalo para desarrollar solo cuando esté libre, igual que las pruebas con inferencia real de [AGENTS.md](../../AGENTS.md).
- La documentación consultada detecta los modelos de Ollama en `http://127.0.0.1:11434` y admite otros extremos compatibles con OpenAI mediante la configuración del proveedor. Configúralo en tu perfil global.
- Custodia lee ese mismo perfil, `~/.config/opencode/opencode.json`, para detectar los modelos locales de los proyectos gestionados ([`core/providers.py`](../../core/providers.py)). Un cambio en el perfil para desarrollar cambia también lo que detecta el servicio.

## Revisión independiente

La [política de QA](../../specs/qa-policy.md#independencia) exige un revisor que no herede la conversación del implementador.

- Según la documentación consultada, los subagentes de OpenCode trabajan con contexto nuevo en una sesión hija. Un subagente con un encargo completo sirve como revisor.
- Los permisos de un subagente son los suyos, no un subconjunto de los del agente principal. Define los del revisor de forma explícita: debe poder leer, ejecutar las pruebas y escribir su informe, y nada más.
- Otra opción es abrir una sesión nueva en la raíz del repositorio o usar `opencode run` con el encargo. En los dos casos, pasa el [encargo de revisión](../../specs/qa-policy.md#encargo-de-revisión) con los marcadores sustituidos y el commit que debe examinar.
- Se prefiere un revisor de otro modelo cuando está disponible y es adecuado. Un modelo local pequeño puede pasar por alto defectos sutiles: para las revisiones de mayor riesgo, usa un revisor de más capacidad.
- El revisor solo escribe su informe. El coordinador registra el resultado en un commit aparte.

## Coordinación

El coordinador aplica las reglas del [trabajo en paralelo](../../specs/workflow.md#trabajo-en-paralelo): alcance cerrado, archivos sin solapamiento, entradas mínimas y criterio de entrega. Solo el coordinador edita `spec.md`, `tasks.md`, `specs/index.md` y los índices de documentación. Al integrar, repite las validaciones.

## Permisos y publicación

- OpenCode actúa dentro de sus permisos efectivos. Las reglas de un agente se añaden a las globales. La opción que aprueba automáticamente los permisos no denegados amplía lo que el agente puede hacer sin preguntar: no la uses para trabajar en este repositorio.
- Aprobar una herramienta no autoriza a publicar. Cada `git push` requiere la autorización expresa del responsable del proyecto para ese envío, como establece la [constitución](../../specs/constitution.md#xi-git-y-publicación).
- Consulta también el [entorno de desarrollo](setup.md).

## Límites

- Lo descrito depende de la versión consultada. La carga de instrucciones, los subagentes y los permisos se han comprobado en la documentación, no en una sesión de desarrollo de Custodia.
- La capacidad de un modelo local varía mucho según el modelo, la cuantización y el contexto configurado. Comprueba su resultado con las pruebas y con una revisión independiente.
- Ante el fin de una sesión, aplica el [relevo entre agentes y proveedores](../../specs/workflow.md#relevo-entre-agentes-y-proveedores). Al retomar, aplica la [reanudación](../../specs/workflow.md#reanudación).
