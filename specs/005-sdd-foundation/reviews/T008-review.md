# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T008, commit `d44f5fc1e580` (prueba documental `tests/test_docs.py`), revisado sobre `a6d93031f4a4`. FR-004, FR-015, FR-016, FR-025, FR-031, FR-032, FR-046, FR-047 y FR-048, con NFR-003, NFR-005, NFR-008 y NFR-010. AC-004, AC-015, AC-016, AC-025, AC-031, AC-032, AC-035, AC-037, AC-040, AC-042, AC-057, AC-058 y AC-059.
- Fecha: 2026-12-14
- Revisor: subagente de OpenCode con contexto nuevo, sin participación en la implementación
- Modelo: Qwen4 con OpenCode
- Documentos evaluados: `tests/test_docs.py`, `tests/test_core.py`, `specs/005-sdd-foundation/{plan,tasks,quickstart}.md`, `specs/{workflow,qa-policy}.md`, las nueve plantillas de `specs/templates/`, `docs/README.md` y `specs/index.md` — todos en la versión del commit revisado.
- Commit revisado: a6d93031f4a4

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `a6d93031f4a4`; el commit de T008 es `d44f5fc1e580` (+1135/−1). Solo hay tres borradores del usuario sin seguimiento en `borradores/`, ajenos al alcance |
| `git show --stat d44f5fc1e580` | Solo modifica `tests/test_docs.py` (1134 líneas) y `specs/005-sdd-foundation/tasks.md` |
| `python3 -m unittest -v tests.test_docs` | 31 pruebas superadas en 0,191 s, sin omisiones: `Repository` (10) y `Detection` (21). El tiempo añadido es inferior a 5 s («Rendimiento» de `plan.md`) |
| `./custodia test` | 202 pruebas en 32,227 s, OK, sin omisiones: línea base 171 más las 31 (AC-035, NFR-003) |
| `uvx ruff check tests/test_docs.py tests/test_core.py` | All checks passed (§9 de `quickstart.md`) |
| Importaciones | Solo biblioteca estándar: `posixpath`, `re`, `shutil`, `subprocess`, `tempfile`, `unicodedata`, `unittest`, `pathlib` y `urllib.parse`. `pyproject.toml` sin diferencias (AC-037, NFR-005) |
| Estructura de las comprobaciones | Diez funciones que devuelven incidencias: `check_links`, `check_private`, `check_retired`, `check_content`, `check_docs_index`, `check_adr`, `check_readmes`, `check_specs`, `check_evidence` y `check_templates`. Cada una tiene prueba positiva sobre el repositorio y negativa sobre árboles sintéticos |
| Lógica de omisión | `Repository.setUpClass` omite sin índice de Git (`versioned` devuelve `None`); `test_evidence` omite en clon superficial. Verificado con clones reales: sin `.git` se omiten las del repositorio y pasan las 21 de `Detection` en 0,076 s; con `--depth 1` vía `file://`, `Repository.test_evidence` se omite y `test_links_and_anchors` pasa |
| `check_retired` | `RETIRED_FILES`: la constitución de raíz más las cuatro guías antiguas. `RETIRED_TEXT` detecta `docs/propuestas` y los nombres `operacion`, `entorno`, `validacion` y `sdd` con `.md`; `ROOT_CONSTITUTION` detecta menciones de `constitution.md`. Excepciones: `CHANGELOG.md`, `specs/005-sdd-foundation/` y `borradores/` (línea 47). En el repositorio no hay constitución de raíz y da 0 incidencias; los negativos detectan menciones y archivos que debieron retirarse |
| `check_evidence` | Los commits citados existen y pertenecen a HEAD (`cat-file -e`, `merge-base --is-ancestor`): `065e121`, `e9d24eb`, `6041679`, `b15dae7`, `1509bca`, `4ad04470ea01`, `48aae396f616` y `d44f5fc1e580`. T001 a T006 están en `VERIFIED` y sus commits son ancestros del commit revisado |
| Negativos de `Detection` | Verificados por comprobación: archivo ausente, ancla rota, salida del árbol, archivo sin versionar, rutas privadas reportadas sin leer (`CLAUDE.local.md`, `docs/auditoria-*`), rutas retiradas, documento vacío e importación de `CLAUDE.md`, entrada de índice omitida, defectos de ADR (identificador, estado, fecha, apartado, DEPRECATED, nombre), desincronía de los README (1 frente a 2 secciones y enlace único), número repetido y nombre de carpeta no válido, cabecera, estados y aprobaciones, rondas, evidencias frente al historial y plantillas. Cada defecto se afirma por separado con `assertDetects` |
| `quickstart.md` §2 y §3 | 64 requisitos, 64 criterios, 14 tareas / Sin incidencias; 81 archivos, 0 enlaces rotos. Desde T008 la suite incluye estas comprobaciones (`test_specs` y `test_links_and_anchors`) |
| Índice de `docs/` y plantillas | `docs/README.md` enlaza los 16 Markdown de `docs/` y los tres recursos; `specs/templates/` contiene las nueve plantillas con sus apartados; `check_templates` instancia una especificación de muestra desde ellas y la valida |
| README bilingüe | 9 H2 en cada uno; `check_readmes` compara el número de secciones y los destinos enlazados (AC-031) |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_docs.py:47` | SPEC-005-FR-048 | `RETIRED_ALLOWED` añade `borradores/` como excepción además de lo que dice la fila «Rutas retiradas» del plan («salvo en SPEC-005 y CHANGELOG»). La excepción es útil, porque los borradores de `borradores/` mencionan rutas antiguas, pero `plan.md` no la refleja | Extender la excepción del plan o justificarla en el registro del lote; no requiere cambio de código |
| R1-02 | LOW | `tests/test_docs.py:898` | SPEC-005-AC-032 | La redacción de T008 pide árboles temporales «con un defecto cada uno», y varias pruebas de `Detection` combinan varios defectos en un mismo árbol (`test_broken_link_anchor_escape_and_unversioned`: 5; `test_adr_defects` (:947): seis ediciones más un borrado; `test_index_and_folders` (:970): ocho aserciones). Cada defecto se afirma por separado con `assertDetects`, de modo que la detección queda demostrada defecto a defecto | Separar un caso por defecto o alinear la redacción en `tasks.md`; la cobertura actual basta y no bloquea |

### Limitaciones

- Los diagramas Mermaid no se renderizaron (no hay renderizador local); se comprobaron estructuralmente. No bloquea.
- El tiempo de la suite varía entre ejecuciones (32,227 s en esta revisión frente a 31,696 s citados en el commit); el límite de 5 s del añadido se mantiene (0,191 s). No bloquea.
- Las pruebas con inferencia real no se ejecutaron: son optativas y requieren el motor libre; `test_docs` no depende de ellas. No bloquea.
- La prueba de reanudación del §8 (agente nuevo) corresponde a T013; no se ejecutó aquí. No bloquea.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md`).

- Veredicto: APPROVED
