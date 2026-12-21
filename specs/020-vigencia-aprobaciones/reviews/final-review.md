# Revisión · SPEC-020

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: auditoría final de la especificación completa: T001 y T002, asignación de la versión 2.7.1 y Definition of Done
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/020-vigencia-aprobaciones/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `reviews/spec-review.md`, `reviews/T001-review.md`, `reviews/T002-review.md`, `tests/vigencia.py`, `tests/test_vigencia.py`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/roadmap.md`, `specs/index.md`, `docs/development/testing.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md` y el diff completo `main..c396e5e1729c`
- Commit revisado: c396e5e1729c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `c396e5e1729c…`, árbol limpio |
| `./custodia test` | 502 pruebas, OK, 1 omitida, 83 s |
| `python3 -m unittest discover -s tests -p test_vigencia.py` | 11 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_docs.py` | 56 pruebas, OK |
| `python3 tests/vigencia.py` sobre el repositorio | Código 1. SPEC-020 T001, T002 y spec-review `vigente`. SPEC-016 T001 a T004 con candidatos y spec-review `vigente`. 0,15 s de reloj. `git status` sin cambios antes y después |
| `python3 tests/vigencia.py --root` con una ruta inexistente | `error: la raíz no es un repositorio de Git`, código 2 |
| Contraste manual de la vigencia de SPEC-020: `git diff 1b5aac5 HEAD` de la carpeta sin `reviews/`, `git diff 5f89882 HEAD` de los archivos de T001 y `git diff c72f0ef HEAD --stat` | Solo cambian casillas, `Estado`, `Commit`, `QA`, `- Estado:` y `- Versión:` de `spec.md`, la fila del índice, el informe de T002 y los archivos de versionado. Coincide con la salida de la orden |
| Lectura de `tests/vigencia.py` contra FR-001 a FR-006 y el diseño del plan | Alcance por tipo de revisión, última ronda, errores, normalización de `tasks.md`, `spec.md`, índice y versionado según el tipo, commits editoriales, borrados y renombrados con la ruta original y fusiones contra el primer padre: conformes |
| `git log --first-parent -m --name-status` sobre una fusión sintética, también con `log.diffMerges=separate` | Solo muestra el diff contra el primer padre |
| Casos sintéticos propios con los repositorios de `test_vigencia.py`: ruta con tilde, ruta con espacio modificada y añadida, carpeta sin barra, patrón glob, fusión con cambios en ambos lados, título de tarea cambiado en un registro, líneas administrativas | Ver R1-01 y R1-02. Los demás casos dan el resultado documentado: la fusión y el título son candidatos, las líneas administrativas no, y la carpeta sin barra y el glob no cubren, como documenta la trazabilidad del flujo |
| Versionado: `git diff main..HEAD` de `CHANGELOG.md`, `core/common.py` y `docs/reference/configuration.md`; `main` en 2.7.0 | Tipo Proceso, incremento `PATCH`, 2.7.0 → 2.7.1. Cabecera, sección `## 2.7.1 · 2026-12-21` con `- Incremento: PATCH` y `- Especificaciones: SPEC-020`, constante y Configuración coinciden |
| Numeración: ramas locales y remotas | 018, 019 y 021 en otras ramas; 020 sin colisión |
| Documentación: flujo, política de QA, guía de pruebas, roadmap, README y guías de `docs/development/` | El flujo, la política y la guía citan la orden y sus códigos. La propuesta sale del roadmap. No queda el procedimiento manual con `git diff "$REVISION"` en `docs/`. Los README no describen órdenes de desarrollo de `specs/` y no necesitan cambios |
| Cuerpos de los commits que piden revisión (`dfb25b7`, `5f89882`, `c72f0ef`, `c396e5e`) | Ver R1-03 |

Requisitos y criterios:

| Elemento | Resultado |
| --- | --- |
| FR-001 | Cumple. `reviews()` toma la última ronda, informa `sin aprobación vigente` y construye el alcance por tipo |
| FR-002 | Cumple en todas las rutas del repositorio actual. Falla con rutas no ASCII (R1-01) |
| FR-003 | Cumple. Normalización por archivo y por tipo de revisión; versionado candidato solo en la auditoría final |
| FR-004 | Cumple. Una línea por revisión y códigos 0 y 1 |
| FR-005 | Cumple. Trazabilidad y convergencia del flujo |
| FR-006 | Cumple en los casos enumerados. Una ruta con espacio detiene la orden con una excepción (R1-02) |
| NFR-001 | Cumple. Biblioteca estándar y Git local, 0,15 s, sin cambios en el árbol ni en el índice |
| AC-001 a AC-007 | Cumplen: cada uno tiene una prueba en `tests/test_vigencia.py` que he ejecutado y leído, y AC-005 se comprueba en `specs/workflow.md:181` y `:335-337` |

Definition of Done: 1, 3, 4, 6, 7, 8, 10, 11, 12 y 13 se cumplen. 2: T001 y T002 están `[x]` con revisión `APPROVED`. 5: las revisiones de tarea no dejan CRITICAL ni HIGH. 9 depende de este veredicto.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/vigencia.py:183` | SPEC-020-FR-002 | `git log --name-status` se ejecuta sin `-z` y sin `-c core.quotePath=false`, así que Git escribe las rutas no ASCII entre comillas y con escapes octales. `covered()` no las reconoce y la orden informa `vigente` con código 0 aunque el archivo del alcance haya cambiado. Reproducido con `docs/guía.md` en `Archivos` y un commit posterior que lo modifica. Hoy no hay rutas no ASCII versionadas, pero solo las carpetas de `specs/` están obligadas a ir sin tildes. Es el peor fallo posible de la orden: una aprobación caducada que parece vigente | Pasar `-c core.quotePath=false` a Git o, mejor, usar `-z` y separar por `\0`. Añadir a `tests/test_vigencia.py` un caso con una ruta con tilde que deba ser candidata |
| R1-02 | MEDIUM | `tests/vigencia.py:56-59` | SPEC-020-FR-006 | `Repo.blob()` interpreta como tamaño el tercer campo de la cabecera de `git cat-file --batch`. Si el objeto no existe y la ruta contiene un espacio, la cabecera `<sha>:<ruta con espacio> missing` tiene tres campos e `int("missing")` lanza `ValueError`. Reproducido con un archivo del alcance añadido después del commit revisado: la orden se detiene sin informar las demás revisiones y termina con código 1, el mismo que «candidatos», en lugar de 2 | Reconocer `missing` y `ambiguous` por el último campo, por ejemplo con `header[-1] in ("missing", "ambiguous")`, antes de leer el tamaño. Añadir una prueba con una ruta con espacio añadida tras la revisión y otra revisión posterior que deba seguir informándose |
| R1-03 | LOW | Cuerpo del commit `c72f0ef` | SPEC-020-FR-005 | El cuerpo afirma que los candidatos de SPEC-016 son «anteriores y ajenos a esta especificación», pero `f2ad5a9`, el commit de T002, es candidato de SPEC-016 T004 por `docs/development/testing.md`. La decisión de que no invalida es correcta, porque añade una sección nueva sin tocar lo que documentó T004, pero su justificación es inexacta y `c396e5e` no la recoge. El flujo pide explicar la decisión sobre cada candidato en el commit que solicita la revisión | En el commit que pida la siguiente ronda, registrar que `f2ad5a9` no invalida SPEC-016 T004 y por qué |

### Limitaciones

- Ruff no está instalado y `uvx` necesitaría red, así que no se ejecutó `uvx ruff check`. Revisé a mano las importaciones y la sintaxis, sin problemas.
- Las pruebas de `tests/test_vigencia.py` aíslan la configuración global de Git al crear los repositorios, pero la orden usa la configuración del usuario. No probé configuraciones como `color.ui=always` o `log.showSignature`. No bloquea.
- Las rutas con tildes y espacios de R1-01 y R1-02 no existen hoy en el repositorio, así que la salida real de la orden es correcta. Los hallazgos se reproducen en repositorios sintéticos.
- Los candidatos de SPEC-016 son anteriores a esta especificación, salvo el de R1-03. Su decisión corresponde al coordinador de SPEC-016 y queda fuera del alcance de esta auditoría.

- Veredicto: CHANGES_REQUESTED
