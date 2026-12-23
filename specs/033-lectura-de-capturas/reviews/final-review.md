# Revisión · SPEC-033

## Ronda 1 · 2026-12-23

- Especificación: SPEC-033
- Alcance: auditoría final de la especificación completa: FR-001 a FR-005, NFR-001, AC-001 a AC-004, T001 y el diff main..cf2f1c3, con main en 1ca05d88f674, incluida la incorporación a la versión 3.3.0
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/033-lectura-de-capturas/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `CHANGELOG.md`, `core/sandbox.py`, `core/office.py`, `core/authoring.py`, `tests/test_transport.py`, `tests/test_core.py`, `tests/test_review_first.py`, `docs/architecture/sandbox-and-security.md`, `docs/architecture/orchestration.md`, `docs/reference/agent-environment.md`, `docs/development/testing.md` y `docs/development/validation.md`
- Commit revisado: cf2f1c3c31b5

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `cf2f1c3c31b5` y árbol limpio, al empezar y al terminar la suite |
| `./custodia test` | 770 pruebas en 167 s, 0 fallos |
| FR-001 y AC-001. Sesión propia de OpenCode 2.6.7 en Bubblewrap con modelo simulado, 33 llamadas | `read` de dos imágenes (carpeta y subcarpeta de segundo nivel), de un texto por ruta relativa y del directorio, `glob` y `grep`: completadas. Las dos imágenes llegan al modelo. Con el código de `main`, las mismas llamadas se deniegan |
| FR-002 y AC-002. La misma sesión, escritura en la carpeta | `write` sobre un archivo existente y nuevo, en una subcarpeta, por ruta relativa y por ruta sin normalizar, y `edit`: seis denegaciones con `Permission denied: edit`. `shell` confirma que el archivo no cambia y que no aparece ninguno nuevo |
| FR-002 y AC-002. La misma sesión, resto de rutas externas | `read`, `write`, `edit`, `glob` y `grep` en `/tmp`, dos salidas con `..`, una carpeta con el mismo prefijo, el directorio personal y `/etc/passwd`: 13 denegaciones con `Permission denied: external_directory`. `write` y `edit` en `/work` funcionan |
| Casos límite | `read` sigue un enlace creado dentro de la carpeta y `shell` puede usarla como directorio de trabajo, como declara `spec.md`. Con el código de `main` se deniegan ambas cosas |
| Perfil con Internet y sin él | Las tres reglas nuevas quedan al final en los dos casos |
| Cuatro variantes defectuosas en un worktree temporal: sin las denegaciones de escritura, con el patrón sin `/`, con las reglas al principio y sin pasar la visión a `nudge` | Una prueba falla en cada una. Sin cambios, pasan |
| FR-003, FR-004 y AC-003. `brief` y todos los tipos de `nudge` en 432 combinaciones de fase, auditoría, tarea visual, pantalla, visión, modo y red | 0 incorrectas: alcance en todos los encargos, examen solo con visión y con su límite, ninguna copia en `/work` y obligación de FR-004 solo en QA visual o auditoría con pantalla y visión |
| Lectura de `Office.execute` y de la creación de documentación | El turno pasa la visión configurada al encargo y a la continuación. La documentación con el modelo local no recibe texto sobre capturas, como recoge la aclaración de `spec.md` |
| FR-005. Lectura de la documentación | Describe el permiso, su límite, los enlaces simbólicos y el uso de la carpeta por `shell`, y coincide con lo observado. No quedan menciones vigentes de la copia auxiliar fuera de los artefactos históricos de SPEC-009 |
| NFR-001 y AC-004. `git diff main..HEAD` | En `core/sandbox.py` solo cambian la constante, `profile` y su uso en `isolated`, con el mismo valor. Sin cambios en `core/net.py`, `core/bridge.py`, `core/agents.py`, `web/`, la CLI ni los README |
| Invariantes y lista de seguridad | La carpeta está en el `tmpfs` de cada ejecución. Las sesiones de OpenCode no montan credenciales del usuario. La autorización de III.7 consta con fecha y límite. Se conservan los principios III y IV |
| Cambios posteriores a la revisión de T001 y `python3 tests/vigencia.py` | Los candidatos son la aplicación de R1-01 a R1-04 de T001, la precisión de R2-01 de la especificación y la lista de archivos de T001. No cambian `core/`, requisitos ni criterios. Los cubre esta auditoría y coinciden con la justificación de los commits |
| Hallazgos de las revisiones anteriores | R1-01 a R1-05 y R2-01 de la especificación, y R1-01 a R1-04 de T001, corregidos |
| Versión | `git ls-remote` sitúa `origin/main` en `fa35741280db`, cuyo registro termina en 3.2.2. La 3.3.0 no está publicada y corresponde incorporarse a ella. `PATCH` es correcto para Seguridad y la sección conserva `MINOR`. Coinciden `VERSION`, la cabecera, el registro y Configuración. `7dd5248` existe y el texto lo describe bien |
| Commits y privacidad | Los ocho commits siguen la convención y solo declaran `Co-Authored-By`. El diff no contiene rutas personales, credenciales ni identificadores de sesión |

La especificación no tiene `quickstart.md`. Los requisitos MUST, FR-001 a FR-005 y NFR-001, están satisfechos. Se cumplen los criterios de la Definition of Done que corresponden a esta fase.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/architecture/orchestration.md:141` | SPEC-033-FR-005 | «donde un modelo con visión puede examinarlas» no tiene antecedente: la frase habla de generadores y de un directorio, no de capturas. El enlace permite entenderlo | Escribir «puede examinar las capturas». Basta con el procedimiento editorial. Se acepta como deuda si no se corrige |

### Limitaciones

- No se usó inferencia real, así que no se midió si un modelo con visión examina solo las capturas necesarias ni si las interpreta bien. Está registrado en `docs/development/validation.md`. No bloquea.
- La sesión propia se ejecutó sin Internet para no usar servicios externos. Con Internet se comprobó el orden de las reglas del perfil generado, no una sesión.
- Se comprobó solo la versión instalada de OpenCode, 2.6.7.
- No se contrastaron las 17 lecturas denegadas que cita `spec.md`, porque proceden de datos privados. La denegación se reprodujo con el código de `main`.
- La autorización de III.7 se comprobó como registro en `spec.md`.

- Veredicto: APPROVED
