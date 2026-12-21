# Revisión · SPEC-024

## Ronda 1 · 2026-12-21

- Especificación: SPEC-024
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`) y su fila en `specs/index.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/024-pausa-proyectos-nuevos/spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`, `specs/index.md`, `AGENTS.md`, `CLAUDE.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 096ab91ec307

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `096ab91ec307…`, árbol limpio |
| `git show --stat 096ab91` | Solo añade los cinco artefactos de `specs/024-pausa-proyectos-nuevos/` y la fila de `specs/index.md` |
| `CUSTODIA_DATA="$(mktemp -d)" ./custodia test` | 582 pruebas, OK |
| Lectura de `AGENTS.md:5-10` y `:41-46` | La línea 10 está en «Ámbito» con el texto citado en `spec.md:18`. Las líneas de «Garantías del supervisor» son imperativos al agente («Mantén…», «Ejecuta…», «Conserva…») |
| Contraste de la suposición con X.3 (`specs/constitution.md:93`) | Confirmada: X.3 dice «Custodia debe mantener…». `core/office.py:1314` crea el proyecto con `status="paused"`, `core/office.py:1397` registra «Proyecto añadido en pausa», y `core/office.py:1380-1387` crea la documentación con estado y cola propios (`p["doc"]`, `queue_docs`). Lo describen igual `README.md:66`, `docs/guides/managed-projects.md:14` y `docs/reference/cli.md:62`. La restricción sobre el agente que desarrolla Custodia ya la cubren IV.3 y `AGENTS.md:8`, así que retirar la línea de «Ámbito» no elimina ninguna restricción de trabajo |
| `grep -rn "en pausa" --include=*.md .` (sin `.local/`) | En `AGENTS.md` solo aparece en la línea 10. Ningún otro documento copia la regla de «Ámbito»; `borradores/AGENTS.md:10` la conserva, fuera de alcance por SPEC-023 (`specs/023-gobierno-repositorio/spec.md:44`) |
| Simulación del diseño de `plan.md:34-39` sobre una copia de `AGENTS.md` fuera del repositorio | `grep -n "en pausa"` devuelve una única coincidencia, en «Garantías del supervisor» (AC-002 verificable). El ancla `#x-autonomía-controlada` ya la usa `specs/workflow.md:369` y la suite pasa |
| `grep -n "documentación" AGENTS.md` | Las líneas 24, 52, 82 y 96 usan «la documentación» para la documentación de Custodia |
| `tests/test_docs.py:290-296` | Comprueba que `CLAUDE.md` solo contiene `@AGENTS.md`; no hay pruebas que dependan del texto de la línea 10 |
| Cabecera, tipo e incremento | `Documentación` con `PATCH`, el mínimo de `specs/workflow.md` para ese tipo; fila del índice coherente con la cabecera |
| Definition of Ready, criterios 1-11 y 13 | Evidencias presentes: objetivos, alcance, requisitos con criterio, aclaraciones, plan completo, tarea con todos sus campos, dependencias, riesgos, comprobación de la constitución, análisis sin CRITICAL ni HIGH, y constancia de que no se necesitan autorizaciones |
| `specs/workflow.md:148-150` (asignación de versión) | La convergencia obliga a cambiar `core/common.py`, `CHANGELOG.md` y `docs/reference/configuration.md`, además de la fila de `specs/index.md` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `specs/024-pausa-proyectos-nuevos/plan.md:38`, `spec.md:50`, `spec.md:73` | SPEC-024-FR-001, SPEC-024-AC-001 | La línea propuesta dice «La documentación tiene su propia cola y autorización» sin decir de qué. La línea actual dice «su documentación», referida a los proyectos nuevos. En `AGENTS.md`, «la documentación» designa siempre la documentación de Custodia (líneas 24, 52, 82 y 96), así que un agente que lea al pie de la letra puede entender que la documentación del repositorio tiene cola y autorización propias. La especificación existe para quitar una ambigüedad de esta línea (O1, HU1) y el diseño introduce otra | Nombrar el referente en el diseño, en FR-001 y en AC-001, por ejemplo «La documentación de esos proyectos tiene su propia cola y autorización…» |
| R1-02 | MEDIUM | `specs/024-pausa-proyectos-nuevos/spec.md:55`, `spec.md:31`, `plan.md:51` | SPEC-024-NFR-001 | NFR-001 (MUST) dice que «el cambio solo afecta a `AGENTS.md` y a los artefactos de esta especificación», y el plan llama a `AGENTS.md` «único archivo que cambia». El flujo obliga a cambiar también `specs/index.md` en cada transición y, en la primera convergencia, `core/common.py`, `CHANGELOG.md` y `docs/reference/configuration.md` (`specs/workflow.md:150`). AC-003 limita la comprobación al commit de la tarea y sí es verificable, pero el requisito, tal como está escrito, no podrá cumplirse en la auditoría final | Limitar NFR-001 al commit de T001, como ya hace AC-003, o excluir de forma expresa la fila del índice y los ajustes de versionado que exige el flujo |
| R1-03 | LOW | `specs/024-pausa-proyectos-nuevos/plan.md:38`, `spec.md:65` | SPEC-024-FR-001 | El caso límite dice que la garantía «le indica [al agente] qué comportamiento debe conservar», pero la línea propuesta es descriptiva («Custodia mantiene…»). Las demás líneas de «Garantías del supervisor» son imperativos de conservación («Conserva el turno único…»). La redacción descriptiva informa del comportamiento, pero no dice al agente que no lo altere sin especificación | Valorar una redacción coherente con la sección, por ejemplo «Conserva la pausa inicial de la implementación de los proyectos nuevos hasta que el usuario la autorice…», sin volver a la forma ambigua de «Ámbito» |

### Limitaciones

- No se leyó la auditoría de instrucciones citada en `spec.md:18`, porque los informes `docs/auditoria-*.md` están excluidos por `.gitignore`. La justificación del problema se contrastó directamente con `AGENTS.md`, la constitución y el código. No bloquea.
- El diseño se simuló en una copia de `AGENTS.md` fuera del repositorio. No se ejecutó la suite sobre esa copia; la validez del ancla se dedujo de su uso actual en `specs/workflow.md:369` con la suite en verde. No bloquea.
- El criterio 12 de la Definition of Ready depende de este veredicto.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-024
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`) y su fila en `specs/index.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/024-pausa-proyectos-nuevos/spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md` (ronda 1), `specs/index.md`, `AGENTS.md`, `CLAUDE.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 853d5c7beea3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `853d5c7beea3…`, árbol limpio |
| `git show 853d5c7` | Añade la ronda 1 al informe y corrige `spec.md`, `plan.md` y `analysis.md`. No toca archivos fuera de `specs/024-pausa-proyectos-nuevos/`. Mantiene `IN_SPEC_REVIEW` en la cabecera y en el índice, con el mismo patrón que SPEC-023 (`8560cea`) |
| `CUSTODIA_DATA="$(mktemp -d)" ./custodia test` | 582 pruebas, OK |
| `python3 tests/vigencia.py` | `SPEC-024 spec-review: sin aprobación vigente (CHANGES_REQUESTED)`, código 0 |
| Contraste de FR-001, AC-001 y `plan.md:38` con X.3 (`specs/constitution.md:93`) | La línea propuesta conserva los elementos de X.3: pausa de la implementación hasta la autorización del usuario y documentación con cola y autorización propias que puede ejecutarse durante la pausa. Nombra «la documentación de esos proyectos» y usa el imperativo «Conserva…», como las demás garantías |
| Contraste con el código | `core/office.py:1314` crea el proyecto con `status="paused"`; `core/office.py:1381-1387` crea `p["doc"]` y lo encola con `queue_docs` si se pide; `core/office.py:1397` registra «Proyecto añadido en pausa». `README.md:66` y `docs/guides/managed-projects.md:7` y `:14` lo describen igual. La suposición de `spec.md:90` se confirma |
| Simulación del diseño de `plan.md:35-39` sobre una copia de `AGENTS.md` extraída con `git archive` fuera del repositorio | La línea queda en «Garantías del supervisor», antes de la que remite a III y IV. `grep -n "en pausa" AGENTS.md` no devuelve ninguna coincidencia (código 1); `grep -n "pausa"` devuelve solo esa línea |
| Ancla `#x-autonomía-controlada` | `slug("X. Autonomía controlada")` de `tests/test_docs.py:165` devuelve `x-autonomía-controlada` |
| `git grep -n "proyectos nuevos" -- '*.md'` | Fuera de esta especificación, la regla solo aparece en `AGENTS.md:10` y en `borradores/AGENTS.md:10`, fuera de alcance por SPEC-023 (`specs/023-gobierno-repositorio/spec.md:44`) |
| Enlaces entrantes a `AGENTS.md#garantías-del-supervisor` | `docs/architecture/sandbox-and-security.md:111` y `docs/integrations/coding-agents.md:11`. Añadir una línea a la sección no rompe ninguno |
| Cabecera, tipo, incremento y fila del índice | `Documentación`, `PATCH`, `Versión: pendiente`; `specs/index.md:30` coincide con la cabecera |
| Definition of Ready, criterios 1-11 y 13 | Evidencias presentes salvo la verificabilidad de AC-002 con el diseño actual (criterio 4), según R2-01 |

Estado de los hallazgos de la ronda 1:

- R1-01: corregido. `plan.md:38`, `spec.md:51` y `spec.md:74` nombran «la documentación de esos proyectos».
- R1-02: corregido. `spec.md:56` limita NFR-001 al commit de T001 y excluye los ajustes administrativos; `spec.md:32` y `plan.md:51` los incluyen en el alcance.
- R1-03: corregido. La línea usa el imperativo «Conserva la pausa inicial…». La nueva redacción origina R2-01.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `specs/024-pausa-proyectos-nuevos/spec.md:75`, `plan.md:38`, `tasks.md:18`, `analysis.md:15` | SPEC-024-AC-002, SPEC-024-FR-002 | La corrección de R1-03 cambió la línea propuesta de «Custodia mantiene en pausa…» a «Conserva la pausa inicial… durante la pausa», que ya no contiene la cadena «en pausa». AC-002 exige que `grep -n "en pausa" AGENTS.md` devuelva una única coincidencia en «Garantías del supervisor», pero aplicado el diseño de `plan.md` la búsqueda no devuelve ninguna (comprobado en una copia). T001 no puede cumplir a la vez el plan y AC-002: el criterio no es verificable con el diseño aprobado. El análisis de la ronda 1 no repitió la simulación y sigue declarando 0 criterios no verificables | Alinear el criterio y el diseño. Por ejemplo, cambiar AC-002 y la validación de `tasks.md:18` a `grep -n "pausa" AGENTS.md`, que con el diseño actual devuelve solo la línea de «Garantías del supervisor», o redactar la línea para que contenga «en pausa». Repetir el análisis comprobando la búsqueda sobre el texto propuesto |

### Limitaciones

- La simulación del diseño se hizo en una copia extraída con `git archive` fuera del repositorio y se borró después. La suite no se ejecutó sobre esa copia; la validez del ancla se comprobó con la función `slug` de `tests/test_docs.py`. No bloquea.
- Fuera de alcance: `docs/integrations/coding-agents.md:11` llama «garantía del supervisor» a mantener la implementación en el modelo local y enlaza `AGENTS.md#garantías-del-supervisor`, pero esa sección no lo menciona. Es anterior a SPEC-024 y no afecta a su aceptación; el coordinador puede valorarlo como cambio editorial o registrarlo en el roadmap.
- El criterio 12 de la Definition of Ready depende de este veredicto.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-21

- Especificación: SPEC-024
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`) y su fila en `specs/index.md`
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/024-pausa-proyectos-nuevos/spec.md`, `plan.md`, `checklists/requirements.md`, `tasks.md`, `analysis.md`, `reviews/spec-review.md` (rondas 1 y 2), `specs/index.md`, `AGENTS.md`, `CLAUDE.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: b23fae8bc513

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `b23fae8bc513…`, árbol limpio |
| `git show --stat b23fae8` y `git diff 853d5c7 b23fae8` | Solo cambia archivos de `specs/024-pausa-proyectos-nuevos/`: añade la ronda 2, cambia AC-002 (`spec.md:75`) y la validación de T001 (`tasks.md:18`) a `grep -n "pausa"`, y añade aclaración (`spec.md:88`) y nota de análisis (`analysis.md:5`, `:34`). La cabecera y `specs/index.md:30` siguen en `IN_SPEC_REVIEW` |
| `CUSTODIA_DATA="$(mktemp -d)" ./custodia test` | 582 pruebas, OK |
| `python3 tests/vigencia.py` | `SPEC-024 spec-review: sin aprobación vigente (CHANGES_REQUESTED)`, código 0 |
| Simulación del diseño de `plan.md:35-39` sobre una copia de `b23fae8` extraída con `git archive` en un directorio temporal | `diff` contra `AGENTS.md` original: solo se elimina la línea 10 y se añade la nueva línea antes de la que remite a III y IV. Las demás reglas conservan su texto (invariante de `spec.md:60`) |
| `grep -n "pausa" AGENTS.md` sobre la copia | Una sola línea (46), dentro de «Garantías del supervisor». AC-002 es verificable con el diseño. En el `AGENTS.md` actual la única coincidencia es la línea 10, en «Ámbito» |
| `python3 -m unittest tests.test_docs` sobre la copia | Solo falla `test_evidence`, porque la copia carece del historial y no encuentra los commits citados en las revisiones. Las pruebas de enlaces y anclas pasan con la línea nueva y su enlace `specs/constitution.md#x-autonomía-controlada` |
| Contraste de FR-001, AC-001 y `plan.md:38` con X.3 (`specs/constitution.md:93`) | La línea conserva la pausa de la implementación hasta la autorización del usuario y la cola y autorización propias de la documentación de los proyectos, que puede ejecutarse durante la pausa. Está en imperativo («Conserva…») como las demás garantías y nombra «la documentación de esos proyectos» |
| Contraste de la suposición de `spec.md:92` con el código | `core/office.py:1314` crea el proyecto con `status="paused"`; `core/office.py:1380-1387` crea `p["doc"]` y lo encola con `queue_docs` si se pide; `core/office.py:1397` registra «Proyecto añadido en pausa». `README.md:66` y `docs/guides/managed-projects.md:7` y `:14` lo describen igual. Confirmada |
| `CLAUDE.md` y `borradores/` | `CLAUDE.md` solo contiene `@AGENTS.md`; `borradores/` no cambia en el commit revisado |
| Cabecera, tipo, incremento y fila del índice | `Documentación`, `PATCH` (mínimo del tipo), `Versión: pendiente`; `specs/index.md:30` coincide con la cabecera |
| Trazabilidad | FR-001 → AC-001, FR-002 → AC-002, NFR-001 → AC-003; T001 cubre los tres requisitos y los tres criterios; sin dependencias |
| Definition of Ready, criterios 1-11 y 13 | Evidencias presentes: objetivos observables, alcance y fuera de alcance, requisitos MUST con criterio Given/When/Then verificable, aclaraciones sin preguntas abiertas y con constancia de que no se necesitan autorizaciones, plan completo con comprobación de la constitución y riesgos, tarea con todos sus campos, análisis sin CRITICAL ni HIGH |

Estado de los hallazgos anteriores:

- R1-01, R1-02 y R1-03: siguen corregidos.
- R2-01: corregido. `spec.md:75` y `tasks.md:18` usan `grep -n "pausa" AGENTS.md`; con el diseño aplicado devuelve una sola línea, en «Garantías del supervisor». `analysis.md:5` registra la simulación.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `specs/024-pausa-proyectos-nuevos/plan.md:5` | SPEC-024-FR-001 | El resumen técnico dice que la línea nueva se redacta «como comportamiento de Custodia», pero tras R1-03 el diseño de `plan.md:38` y FR-001 la formulan en imperativo al agente, con una descripción del comportamiento. No afecta a la implementación, que sigue el diseño literal | Opcional: ajustar el resumen, por ejemplo «redactada en imperativo, como las demás garantías, y con enlace a X.3» |

### Limitaciones

- La simulación del diseño se hizo en una copia temporal fuera del repositorio, ya borrada. `test_evidence` falla en ella solo por la falta de historial; la suite completa pasa sobre el commit revisado. No bloquea.
- No se leyó la auditoría citada en `spec.md:18`, excluida por `.gitignore`. El problema se contrastó con `AGENTS.md`, la constitución y el código. No bloquea.
- Sigue fuera de alcance la observación de la ronda 2 sobre `docs/integrations/coding-agents.md:11`. No afecta a esta aceptación.
- El criterio 12 de la Definition of Ready depende de este veredicto.

- Veredicto: APPROVED
