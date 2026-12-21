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
