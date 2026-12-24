# Revisión · SPEC-036

## Ronda 1 · 2026-12-24

- Especificación: SPEC-036
- Alcance: T001, commit 631cc28
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `core/sandbox.py`, `tests/test_transport.py`, `docs/architecture/sandbox-and-security.md`, `docs/architecture/state-and-persistence.md`, `docs/development/testing.md`, `docs/guides/troubleshooting.md`, `specs/roadmap.md`, `specs/index.md` y, en `specs/036-sin-instantaneas/`, `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `reviews/spec-review.md`
- Commit revisado: 93fe4811e3ea

### Comprobaciones ejecutadas

Las sesiones usan `sandbox.invoke` con Bubblewrap, repositorios temporales y un modelo simulado que escribe un archivo y ejecuta `shell`. Las sondas propias se repitieron con OpenCode 2.6.7, el instalado, y con 2.6.3, el de la integración continua, con el mismo resultado.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio |
| `./custodia test` con datos y raíz temporales | 815 pruebas, `OK`, sin omisiones, con OpenCode 2.6.7 |
| `tests.test_transport` en un clon temporal, con OpenCode 2.6.3 | 14 pruebas, `OK` |
| Seis alteraciones de `core/sandbox.py` en el clon: sin la variable, opción solo en el perfil, opción activada, opción solo en sesiones nuevas, solo en reanudadas y con otro nombre | La prueba nueva detecta las seis. Con el nombre desconocido las sesiones terminan bien y solo falla la comparación de almacenes, como pide la invariante |
| AC-001: proyecto que activa las instantáneas en `opencode.json` y en `.opencode/opencode.json` | Con la opción, los archivos existen y no hay almacén. Sin ella, lo hay |
| FR-001 con otras configuraciones: ninguna, `opencode.jsonc`, `.opencode/opencode.jsonc`, la clave antigua `snapshot` en `opencode.json` y en `.opencode/opencode.json`, `config.json`, y un `.env` sin versionar que redefine la variable | Sin almacén con la opción y con almacén sin ella, en todos los casos. Los archivos del proyecto no cambian |
| AC-002: una sesión empezada sin la opción continúa con ella | Mismo identificador y `OK`. Las 43 entradas del almacén son las mismas y sus archivos conservan tamaño y fecha. Tras borrarlo no reaparece, tampoco si la sesión vuelve a escribir archivos |
| Tres copias de QA recortadas (`LIGHT_LIMIT` a 0) de entregas distintas | El primer commit cambia en cada una. Con la opción no hay almacenes. Sin ella aparecen tres |
| Vuelta atrás, sin la opción y con el almacén borrado | OpenCode crea otro almacén |
| Orden de Bubblewrap con la opción y con `FORCED` vacío | Solo cambia el valor de `OPENCODE_CONFIG_CONTENT`. El perfil generado es idéntico. Las comprobaciones, Claude Code y Codex no reciben la variable |
| FR-003: montajes del HOME del usuario en una sesión de OpenCode | Solo ejecutables y el puente de Custodia, en solo lectura. Ni su configuración ni sus datos de OpenCode son accesibles, y el diff no escribe en ellos |
| NFR-001: herramientas anunciadas y lectura fuera de `/work`, con la opción y sin ella | Mismas herramientas y misma denegación |
| Orden de carga de la configuración en los dos ejecutables | El contenido de la variable se aplica después de la configuración del HOME y del proyecto |
| Lectura de las llamadas a `sandbox.invoke` en `core/office.py` | Desarrollo, corrección, QA y documentación local pasan por `isolated` y reciben la opción |
| AC-003: `git diff` de `core/`, `web/` y `custodia` en la rama | Cinco líneas en `core/sandbox.py`. La versión se asigna en la convergencia |
| AC-004: lectura de los cuatro documentos y contraste con los HOME creados por las sondas | Dicen que las instantáneas están desactivadas, y la ruta de `snapshot`, la condición para borrarla y lo que se pierde son correctos |
| Propuesta del roadmap: proyecto que permite `external_directory` en `opencode.json` | La lectura externa pasa a permitirse, con la opción y sin ella. La propuesta describe un comportamiento real y anterior a este cambio |
| `uvx --offline ruff check core tests`, frente al commit anterior | Los mismos 14 avisos, ninguno en los archivos modificados |
| `python3 tests/vigencia.py` y diff de 785b874 | Los tres candidatos aplican los hallazgos LOW de la segunda ronda, sin cambiar requisitos, criterios, diseño ni tareas |
| Datos privados en los diffs de 631cc28 y 93fe481 | Ninguno |

### Hallazgos

Ninguno. Se cumplen SPEC-036-FR-001 a FR-004, SPEC-036-NFR-001 y los criterios AC-001 a AC-004.

### Limitaciones

- No se comprobaron las cifras del proyecto real, porque están en datos privados. El mecanismo que las explica sí se reprodujo. No bloquea la aceptación.
- FR-003 se comprobó con los montajes y el diff, sin leer la configuración ni los datos de OpenCode del usuario. No bloquea la aceptación.
- El efecto de la opción solo está comprobado en OpenCode 2.6.3 y 2.6.7. La prueba nueva detectaría un cambio en otra versión. No bloquea la aceptación.

- Veredicto: APPROVED
