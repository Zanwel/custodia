# Revisión · SPEC-036

## Ronda 1 · 2026-12-24

- Especificación: SPEC-036
- Alcance: auditoría final. La especificación completa y el diff `origin/main..b207c462d02b`, con `origin/main` en f58c38f453b9, incluida la asignación de la versión 3.3.3
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/036-sin-instantaneas/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/roadmap.md`, `core/sandbox.py`, `core/common.py`, `core/office.py`, `core/agents.py`, `tests/test_transport.py`, `docs/architecture/sandbox-and-security.md`, `docs/architecture/state-and-persistence.md`, `docs/development/testing.md`, `docs/guides/troubleshooting.md`, `docs/reference/configuration.md`, `docs/reference/agent-environment.md` y `CHANGELOG.md`
- Commit revisado: b207c462d02b

### Comprobaciones ejecutadas

Las sondas propias usan `sandbox.invoke` con Bubblewrap, repositorios temporales y el modelo simulado de la suite, que escribe un archivo y ejecuta `shell`. Salvo donde se indica, se ejecutaron con OpenCode 2.6.7, el instalado, y con 2.6.3, el de la integración continua, con el mismo resultado.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado y árbol limpio, antes y después de las pruebas |
| `./custodia test` con datos y raíz temporales, con OpenCode 2.6.7 | 815 pruebas, `OK`, ninguna omitida. Incluye `tests/test_docs.py` |
| La misma suite en un clon temporal, con Python 3.11 y OpenCode 2.6.3, como en la integración continua | 815 pruebas, `OK`, dos omitidas |
| AC-001, FR-001: proyecto que activa las instantáneas en `opencode.json`, `opencode.jsonc` y sus equivalentes de `.opencode/`. Turnos completos de `Office` con desarrollo, continuación, corrección y QA sobre una copia recortada | Con la opción no existe la carpeta `snapshot` en ningún HOME. Sin ella hay un almacén en el de desarrollo y otro en el de QA. Los archivos del proyecto no cambian |
| FR-001 con otras configuraciones: ninguna, clave antigua `snapshot`, `config.json`, una subcarpeta y opción por agente | Con la opción, el archivo se escribe y no hay almacén. Sin ella, siempre lo hay |
| Opción solo en el perfil del HOME, con 2.6.7 | El proyecto la anula con `snapshots` y con la clave antigua. Confirma que hace falta la variable |
| FR-001: lectura de las llamadas a `sandbox.invoke` y `sandbox.isolated` | Las dos llamadas de `core/office.py`, implementación con QA y documentación local, pasan por la rama que fija la variable. Ningún otro código lanza OpenCode |
| Caso límite del repositorio grande: tres copias recortadas de entregas distintas (`LIGHT_LIMIT` a 0) con el mismo HOME | Tres primeros commits distintos. Con la opción, ningún almacén. Sin ella, tres |
| AC-002, FR-002: sesión empezada sin la opción que continúa con ella y vuelve a escribir archivos, con el almacén y tras borrarlo | Mismo identificador y `OK`. Las 43 entradas conservan tamaño, fecha e inodo, y tras el borrado la carpeta no reaparece |
| AC-003, NFR-001: diff de `core/`, `web/` y `custodia` | Solo cinco líneas de `core/sandbox.py` y la constante `VERSION` |
| AC-003, NFR-001: orden de Bubblewrap con la opción y con `FORCED` vacío | Solo cambia el valor de `OPENCODE_CONFIG_CONTENT`. Las comprobaciones no reciben la variable |
| FR-003: montajes de una sesión de OpenCode | Del HOME del usuario solo aparecen ejecutables, en solo lectura. Con escritura, solo el HOME aislado, la caché y `/work` |
| AC-004, FR-004: lectura de los documentos y contraste con los HOME creados por las sondas y con la [documentación de OpenCode](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/snapshots.mdx) | Dicen que las instantáneas están desactivadas. La ruta, la condición para borrarla y lo que se pierde son correctos. No quedan textos desactualizados |
| Seis alteraciones de `core/sandbox.py` en una copia: opción activada, clave desconocida, sin la variable, opción solo en el perfil, solo en sesiones nuevas y clave antigua | La prueba nueva detecta las cinco primeras. La sexta pasa porque OpenCode 2.6.7 aún admite esa clave y el efecto es el mismo |
| Clave desconocida en la variable | Las sesiones terminan bien. Confirma la invariante |
| Versión | La sección más reciente de `origin/main`, comprobado en el remoto, es la 3.3.2, con su etiqueta, así que procede abrir una nueva. `PATCH` corresponde a una corrección. `VERSION`, Configuración, la cabecera y la sección del registro coinciden en 3.3.3 |
| `python3 tests/vigencia.py` y diff de 785b874 | T001 está vigente. Los tres candidatos de la revisión de especificación aplican R2-01 a R2-03 sin cambiar requisitos, criterios, diseño ni tareas, así que no la invalidan |
| `ruff check` de los tres archivos de Python modificados y `git diff --check` | Sin avisos |
| Privacidad y alcance del diff y de los mensajes de los commits | Sin rutas personales, correos reales, tokens ni identificadores de sesión. Sin cambios ajenos a la especificación |

Requisitos MUST: FR-001 a FR-004 y NFR-001 se cumplen, igual que AC-001 a AC-004.

Definition of Done: se cumplen los criterios 1 a 8 y 10 a 13. El 9 lo acredita este veredicto. Sobre el 6, no cambian los permisos, los montajes, la red ni la escucha del panel.

Hallazgos de revisiones anteriores: los seis de la especificación están corregidos y T001 no tuvo ninguno. La prevalencia de la configuración del proyecto sobre los permisos del perfil es anterior a este cambio y figura en el [roadmap](../../roadmap.md).

### Hallazgos

Ninguno.

### Limitaciones

- No se comprobaron las cifras del proyecto real, porque están en datos privados. El mecanismo que las explica sí se reprodujo. No bloquea la aceptación.
- La documentación con el modelo local se comprobó leyendo el código, sin ejecutar un turno: usa la misma función que las demás fases. No bloquea la aceptación.
- FR-003 se comprobó con los montajes y el diff, sin leer la configuración ni los datos de OpenCode del usuario. No bloquea la aceptación.
- El efecto de la opción solo está comprobado en OpenCode 2.6.3 y 2.6.7. La prueba nueva detectaría que otra versión dejase de aplicarla. No bloquea la aceptación.
- Las autorizaciones que citan las aclaraciones no se pueden contrastar con el repositorio. Este veredicto no autoriza la publicación, que sigue sujeta a XI.2.

- Veredicto: APPROVED
