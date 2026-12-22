# Desarrollo de Custodia

Custodia es un supervisor local que encarga tareas a agentes de programación, comprueba cada entrega en un entorno aislado con Bubblewrap, guarda el avance en Git y pide una revisión independiente. Se controla desde un panel en loopback. Este archivo es el punto de entrada común para cualquier agente que desarrolle Custodia. Las reglas viven en los documentos enlazados: aquí solo se resumen.

## Ámbito

- Este repositorio contiene el supervisor genérico: `custodia`, `core/`, `web/`, `tests/`, `docs/` y `specs/`.
- No edites las aplicaciones gestionadas, los datos privados de `.local/` ni los supervisores anteriores al desarrollar Custodia.
- No leas, muevas ni enlaces los archivos que excluye `.gitignore`, como los informes privados `docs/auditoria-*.md`.

## Lectura obligatoria y orden

Lee, en este orden, lo que necesite tu tarea:

1. Este archivo.
2. La [constitución](specs/constitution.md), que prevalece sobre cualquier otro documento.
3. El [flujo de trabajo](specs/workflow.md).
4. El [índice de especificaciones](specs/index.md).
5. El `spec.md` de la especificación activa.
6. Su `plan.md`.
7. Su `tasks.md`.
8. Las revisiones relevantes de su carpeta `reviews/`: la última ronda de cada revisión pendiente o rechazada.
9. La documentación técnica necesaria, a partir del [índice de docs/](docs/README.md).
10. El código y las pruebas afectados.

Si no hay una especificación aplicable, empieza la fase que corresponda sin cargar todas las propuestas históricas. Para revisar, lee también la [política de QA](specs/qa-policy.md).

## Especificación activa

- La rama de trabajo se llama `NNN-nombre`, como su carpeta `specs/NNN-nombre/`.
- En [specs/index.md](specs/index.md), una especificación está activa si su estado es `DRAFT`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `IN_PROGRESS`, `IN_FINAL_REVIEW` o `BLOCKED`.
- El estado de cada tarea solo está en su `tasks.md`. Una casilla `[x]` significa `VERIFIED` con una revisión `APPROVED`.

## Cuándo iniciar SDD

- Clasifica cada petición como **editorial menor** o **significativa** según el [flujo de trabajo](specs/workflow.md#cuándo-se-necesita-una-especificación). Ante la duda, es significativa.
- Un cambio editorial menor sigue el [procedimiento editorial](specs/workflow.md#procedimiento-editorial), sin especificación.
- Ante una petición significativa, inicia SDD por tu cuenta: no preguntes si debes hacerlo. Si la petición cabe en el alcance de una especificación activa, continúa esa especificación. Si no, crea una nueva con la [numeración](specs/workflow.md#numeración) y las [plantillas](specs/templates/).
- No implementes un cambio significativo hasta que su especificación esté en `READY` y se cumpla la [Definition of Ready](specs/definition-of-ready.md).

## Garantías del supervisor

- Mantén el panel en loopback. Valida el origen, el objeto y el destino de cada acción. Excluye los secretos del HTML y escapa cualquier texto dinámico, incluidas las respuestas del modelo.
- Ejecuta los comandos de proyectos gestionados únicamente en Bubblewrap. Conserva el turno único de inferencia por pasarela, el bloqueo del repositorio, la comprobación independiente y el tratamiento de interrupciones.
- No publiques credenciales, tokens, rutas personales, identificadores de sesión o de cuenta ni datos de `.local/`. Usa datos sintéticos en ejemplos y pruebas.
- Conserva la pausa inicial de los proyectos nuevos: Custodia no empieza su implementación hasta que el usuario la autoriza. La documentación de esos proyectos tiene su propia cola y autorización, y puede ejecutarse durante la pausa, como establece el principio [X.3](specs/constitution.md#x-autonomía-controlada).
- Los detalles están en los principios III y IV de la [constitución](specs/constitution.md#iii-seguridad-y-privacidad) y en [Sandbox y seguridad](docs/architecture/sandbox-and-security.md).

## Convenciones

- Python con la biblioteca estándar, sin dependencias externas. Panel en `web/` sin paso de compilación. Consulta las [convenciones de código](docs/development/coding-standards.md).
- El español es el idioma de la documentación, los mensajes y los commits. `README.en.md` se mantiene sincronizado con `README.md`.
- Cada documento de `docs/` tiene una única responsabilidad: enlaza en lugar de copiar.
- Los commits siguen Conventional Commits en español, como indica [Commits e integración](specs/workflow.md#commits-e-integración). La coautoría solo se declara con `Co-Authored-By`.
- Cada especificación declara su incremento y recibe una versión en la primera convergencia. Las que aún no se han publicado comparten versión y sección del registro, según [Versionado](specs/workflow.md#versionado).

## Validación

- `./custodia test` debe pasar antes de cerrar un cambio. Usa repositorios y datos temporales (`CUSTODIA_DATA`, `CUSTODIA_ROOT`), como explica el [entorno de desarrollo](docs/development/setup.md).
- La suite incluye `tests/test_docs.py`, que comprueba enlaces, índices, README y artefactos SDD.
- Las pruebas con inferencia real son optativas y requieren el motor libre. Consulta [Pruebas](docs/development/testing.md) y el [registro de validación](docs/development/validation.md).
- Si modificas `web/`, comprueba los flujos afectados en navegador, incluido un ancho móvil. Registra los resultados y los límites de lo verificado.
- Ejecuta las validaciones propias de cada tarea, indicadas en su `tasks.md`.

## Git y autorizaciones

- Puedes hacer commits locales sin pedir permiso, también checkpoints y en ramas o worktrees. Antes de cada commit revisa `git status`, el diff y los archivos preparados.
- Cada `git push` requiere la autorización expresa del responsable para ese envío. También la requieren el force push, la reescritura de historial compartido y las demás operaciones de la [regla XI](specs/constitution.md#xi-git-y-publicación).
- No pidas de nuevo lo que ya está autorizado. Dentro de una especificación en `READY` o `IN_PROGRESS`, implementa, prueba, haz commits y pide QA sin preguntar. Pide autorización solo para lo que la constitución reserva al responsable o para salir del alcance aprobado.
- Conserva las modificaciones del usuario y de otros agentes. No descartes cambios que no son tuyos.

## QA independiente

- Ninguna tarea pasa a `VERIFIED` sin una revisión `APPROVED` de un revisor con contexto nuevo, según la [política de QA](specs/qa-policy.md#independencia).
- Lanza al revisor con el [encargo de revisión](specs/qa-policy.md#encargo-de-revisión), sin resúmenes ni valoraciones tuyas. Nunca uses una conversación bifurcada como revisor.
- El revisor solo escribe su informe. El coordinador registra el resultado en un commit aparte.
- Las guías de [Claude Code](docs/development/claude-code.md), [Codex](docs/development/codex.md) y [OpenCode](docs/development/opencode.md) explican cómo hacerlo con cada herramienta.

## Bloqueos y discrepancias

- Si algo impide avanzar, registra el bloqueo según [Bloqueos](specs/workflow.md#bloqueos) y continúa con el trabajo que no dependa de él.
- Si el código, la documentación y la especificación no coinciden, sigue [Discrepancias](specs/workflow.md#discrepancias). No elijas en silencio una versión.
- Ante un error de una herramienta o de la red, insiste con alternativas razonables antes de declarar un bloqueo.

## Recuperación del trabajo

- Al empezar una sesión, tras una compactación o al cambiar de agente, aplica la [reanudación](specs/workflow.md#reanudación): `git status`, `git log`, especificación activa, últimas revisiones y cambios sin verificar.
- Antes de detenerte por fin de sesión o de cuota, aplica el [relevo](specs/workflow.md#relevo-entre-agentes-y-proveedores): checkpoint, estados de `tasks.md` y siguiente paso en el cuerpo del commit.
- La conversación no es una fuente de verdad. Lo que no esté en Git o en los artefactos debe comprobarse.

## Mantenimiento de los artefactos SDD

- Actualiza los estados de `spec.md`, `tasks.md` y [specs/index.md](specs/index.md) en el mismo commit que la transición, como indica el [flujo de trabajo](specs/workflow.md#estados-de-una-especificación).
- Registra las decisiones nuevas en las aclaraciones de `spec.md` o en `plan.md`, nunca solo en la conversación.
- Un cambio sustancial en un requisito, un criterio, el plan o las tareas aprobadas devuelve la especificación a revisión, según la [gestión de cambios](specs/workflow.md#gestión-de-cambios).
- Si cambias el comportamiento, actualiza la documentación de `docs/` que lo describe en el mismo cambio.
