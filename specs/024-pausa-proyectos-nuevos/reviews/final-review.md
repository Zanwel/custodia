# Revisión · SPEC-024

## Ronda 1 · 2026-12-21

- Especificación: SPEC-024
- Alcance: auditoría final de la especificación completa: sus artefactos, la tarea T001 (commit 8a8af6941d68) y la asignación de versión del commit 9990d1fc8740
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/templates/review-template.md`, `specs/024-pausa-proyectos-nuevos/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `reviews/spec-review.md`, `reviews/T001-review.md`
- Commit revisado: 9990d1fc8740

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `9990d1fc8740…`, árbol limpio |
| `git log --oneline main..HEAD` y `git merge-base main HEAD` | Ocho commits de SPEC-024 sobre `main` (0b260ad0337f), que es la base de la rama |
| `git diff main HEAD --stat` | Cambian `AGENTS.md` (una línea eliminada y una añadida), `CHANGELOG.md`, `core/common.py`, `docs/reference/configuration.md`, `specs/index.md` y los artefactos de `specs/024-pausa-proyectos-nuevos/`. No cambian `CLAUDE.md`, `borradores/` ni la constitución |
| `git show 8a8af69` | Cambia `AGENTS.md`, `plan.md:5` y `tasks.md`. En `AGENTS.md` se retira la línea de «Ámbito» y se añade una línea en «Garantías del supervisor», antes de la que remite a III y IV. Idéntica al bloque del diseño de `plan.md:37-39`. Las demás reglas conservan su texto |
| SPEC-024-FR-001 / AC-001: lectura de `AGENTS.md:41-47` y contraste con X.3 (`specs/constitution.md:93`) | Cumple. `AGENTS.md:46` está en imperativo («Conserva la pausa inicial…»), como las demás garantías; dice que Custodia no empieza la implementación de un proyecto nuevo hasta que el usuario la autoriza, que la documentación de esos proyectos tiene su propia cola y autorización y puede ejecutarse durante la pausa, y enlaza `specs/constitution.md#x-autonomía-controlada`. Significado equivalente a X.3 |
| SPEC-024-FR-002 / AC-002: `grep -n "pausa" AGENTS.md` | Cumple. Una sola línea, la 46, dentro de «Garantías del supervisor». «Ámbito» (`AGENTS.md:5-9`) solo contiene reglas sobre qué puede tocar el agente, lo que satisface también el criterio de éxito de `spec.md` |
| SPEC-024-NFR-001 / AC-003: `git show --stat 8a8af69` y la suite | Cumple. Solo `AGENTS.md` y artefactos de `specs/024-pausa-proyectos-nuevos/` |
| `CUSTODIA_DATA="$(mktemp -d)" ./custodia test` | 582 pruebas, OK. Incluye `tests/test_docs.py`: enlaces y anclas de `AGENTS.md`, importación única de `CLAUDE.md`, trazabilidad, casillas, revisiones y coherencia de versiones |
| Invariantes de `spec.md` | `CLAUDE.md` solo contiene `@AGENTS.md`; `git diff main HEAD -- borradores CLAUDE.md` vacío; las demás reglas de `AGENTS.md` no cambian |
| Contraste del comportamiento descrito con el código y la documentación | `core/office.py:1314` crea el proyecto con `status="paused"` y `core/office.py:1397` registra «Proyecto añadido en pausa». `README.md:66`, `README.en.md:66` y `docs/guides/managed-projects.md:7` y `:14` describen la pausa y la cola propia de la documentación. Sin cambios de comportamiento, así que no hay documentación de `docs/` que actualizar |
| Enlaces entrantes a `AGENTS.md#garantías-del-supervisor` | `docs/architecture/sandbox-and-security.md:111` y `docs/integrations/coding-agents.md:11` siguen resolviendo: el encabezado no cambia |
| `python3 tests/vigencia.py` | Código 1. `SPEC-024 T001: vigente`. `SPEC-024 spec-review: candidatos: 8a8af69 specs/024-pausa-proyectos-nuevos/plan.md` |
| Valoración del candidato de vigencia | El cambio de `plan.md:5` en 8a8af69 solo reescribe el resumen técnico para alinearlo con el diseño aprobado (`plan.md:37-39`) y con FR-001, en respuesta a R3-01 de la revisión de especificación. No cambia requisitos, criterios, diseño ni tareas: no es sustancial y no invalida la aprobación. La decisión consta en los cuerpos de 0b86ee4 y 9990d1f, como piden el [flujo de trabajo](../../workflow.md#trazabilidad) y R1-01 de la revisión de T001 |
| Asignación de versión, `git show 9990d1f` | `main` está en `2.9.2`. Tipo `Documentación`, incremento `PATCH` (el mínimo, sin justificación necesaria). `VERSION = "2.9.3"` en `core/common.py:22`, `2.9.3` en `docs/reference/configuration.md:80`, `- Versión: 2.9.3` en la cabecera y sección `## 2.9.3 · 2026-12-21` en `CHANGELOG.md`, la más reciente y en orden descendente, con `- Incremento: PATCH` y `- Especificaciones: SPEC-024`. El mismo commit pasa el estado a `IN_FINAL_REVIEW` en `spec.md` y en `specs/index.md:30`, como pide [Asignación y registro](../../workflow.md#asignación-y-registro) |
| Estados y trazabilidad | FR-001 → AC-001, FR-002 → AC-002, NFR-001 → AC-003; T001 cubre los tres. T001 `[x]` `VERIFIED`, `- Commit: 8a8af6941d68`, revisión `APPROVED` sobre aeac61884938. Revisión de especificación `APPROVED` en la ronda 3 sobre b23fae8bc513. Transiciones `IN_PROGRESS → IN_FINAL_REVIEW` conformes |
| Mensajes de los commits `main..HEAD` | Conventional Commits en español, coautoría solo con `Co-Authored-By`, sin identificadores de sesión |
| Definition of Done | 1: requisitos MUST satisfechos (filas anteriores). 2: T001 verificada. 3 y 4: la suite pasa y el diff completo no introduce regresiones. 5: sin hallazgos CRITICAL ni HIGH abiertos en ninguna revisión. 6: sin cambios en seguridad ni aislamiento; la garantía nueva refuerza X.3. 7: sin contratos afectados. 8: `AGENTS.md` y `CHANGELOG.md` actualizados; no cambia el comportamiento descrito en `docs/` ni en los README. 9: depende de este veredicto. 10: órdenes de validación de T001 reproducidas. 11: árbol limpio y commits citados existentes. 12: limitaciones abajo. 13: versión coherente con el registro |

### Hallazgos

Sin hallazgos.

### Limitaciones

- No existe `quickstart.md` en la especificación; las validaciones reproducidas son las de T001 y sus criterios. No bloquea.
- La auditoría citada en `spec.md:18` está excluida por `.gitignore` y no se leyó. Una búsqueda recursiva de referencias a `AGENTS.md` en `docs/` devolvió por accidente una línea de un informe ignorado; no se abrió el archivo ni se usó como evidencia. No bloquea.
- Observación fuera de alcance, ya señalada en la revisión de especificación: `docs/integrations/coding-agents.md:11` llama «garantía del supervisor» a mantener la implementación en el modelo local y enlaza `AGENTS.md#garantías-del-supervisor`, pero esa sección no lo menciona. Es anterior a SPEC-024 y no afecta a esta aceptación; el coordinador puede tratarlo como cambio editorial o registrarlo en el roadmap.
- La equivalencia de significado entre `AGENTS.md:46` y X.3 es una valoración del revisor sobre texto en lenguaje natural; X.3 dice además que la documentación «debe poder encolarse», que la línea cubre al decir que tiene su propia cola. No bloquea.

- Veredicto: APPROVED
