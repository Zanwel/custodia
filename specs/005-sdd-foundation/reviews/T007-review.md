# Revisión · SPEC-005

## Ronda 1 · 2026-12-14

- Especificación: SPEC-005
- Alcance: SPEC-005-T007, commit `48aae396f616` (traslado de `docs/` y reescritura de enlaces), revisado sobre `a6d93031f4a4`. FR-021, FR-022, FR-025, FR-026, FR-031, NFR-001, NFR-002, NFR-010 y NFR-012. AC-021, AC-022, AC-025, AC-026, AC-031, AC-033, AC-034, AC-042 y AC-064.
- Fecha: 2026-12-14
- Revisor: subagente de OpenCode con contexto nuevo, sin participación en la implementación
- Modelo: Qwen4 con OpenCode
- Documentos evaluados: `docs/README.md` y los dieciséis documentos de `docs/architecture/`, `docs/guides/`, `docs/reference/`, `docs/operations/` y `docs/development/`; `README.md`, `README.en.md`, `AGENTS.md`; `specs/README.md`, `specs/index.md`, `specs/workflow.md`, `specs/definition-of-done.md`; el Markdown de `specs/001` a `specs/004`; `tests/test_core.py`; `borradores/move_docs.py`, `borradores/qs.py` y `borradores/qs5_patch.py`; `specs/005-sdd-foundation/{spec,plan,tasks,quickstart}.md` — todos en la versión del commit revisado.
- Commit revisado: a6d93031f4a4

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `a6d93031f4a4`. Los archivos rastreados están limpios; solo hay tres borradores del usuario sin seguimiento en `borradores/`, ajenos al alcance. Cadena de la tarea: T007 `48aae396f616` → T008 `d44f5fc1e580` → envío `a6d93031f4a4` |
| `git show --stat 48aae396f616` | 43 archivos, +855/−420. Crea 17 archivos en `docs/`, borra `docs/operacion.md` (245 líneas) y `docs/validacion.md` (93), renombra `docs/entorno.md` y `docs/sdd.md` a `reference/` y reescribe enlaces en los README, `AGENTS.md`, `specs/001` a `specs/004` y `tests/test_core.py` |
| Tabla de traslados frente a `plan.md` | Los 16 destinos coinciden con la tabla: siete en `architecture/`, tres en `guides/`, dos en `reference/`, dos en `operations/`, dos en `development/`, más `docs/README.md`. Los H1 y las secciones coinciden: «Arquitectura», «Cola», «Ciclo de una tarea», «Vigilancia y recuperación» con «Contexto» e «Interrupciones y reinicios» como `###`, «Razonamiento del modelo local» con «Generación prolongada» como `##`, «Telemetría», «Datos», «Copias de seguridad y traslado», «Diagnóstico», «Gestión del servicio», «Proyectos gestionados», «SDD en proyectos gestionados», «Pruebas» y «Registro de validación» |
| Reescrituras justificadas R1 a R5 | R1: los H1 de la tabla sustituyen «Operación» y «Validación de Custodia 2.0». R2: el párrafo de `managed-sdd-contract.md` remite a `specs/workflow.md` y al formato legado de 001 a 004. R3: nombra y enlaza `specs/constitution.md` (`managed-sdd-contract.md:25`). R4: `validation.md:3` relaciona los recuentos con los commits `065e121`, `e9d24eb`, `6041679` y `b15dae7`. R5: la introducción de la guía indica el ámbito de proyectos gestionados y enlaza `specs/workflow.md` |
| `quickstart.md` §2 (cobertura) | 64 requisitos, 64 criterios, 14 tareas / Sin incidencias |
| `quickstart.md` §3 (enlaces y anclas) | 81 archivos, 0 enlaces rotos. Cubre enlaces en línea, imágenes, atributos `href`/`src` y anclas fuera de bloques de código |
| `quickstart.md` §4 (conservación) | 0 bloques sin trasladar, excluidas R1 a R3 |
| `quickstart.md` §6 (no regresión y contrato) | Sin dif en `core/`, `web/`, `custodia`, `pyproject.toml` y `.gitignore`; en `tests/` solo `test_core.py` (1 línea) y `test_docs.py`; los recursos `panel.png`, `panel.en.png` y `plan-ejemplo.json` sin diferencias; «Manifiesto documentado idéntico» |
| `tests/test_core.py:714` | Lee `docs/reference/managed-sdd-contract.md`. La prueba `test_documented_manifest_matches_agent_and_imports` pasa dentro de la suite |
| `docs/README.md` | 53 líneas: Arquitectura (7), Guías (3), Referencia (2), Operación (2), Desarrollo (2) y Recursos (3). Enlaza los 16 Markdown de `docs/` |
| `README.md` y `README.en.md` | 9 H2 en cada uno; las secciones «Pruebas y contribuciones» y «Documentación» son equivalentes y enlazan las rutas nuevas (`docs/README.md`, `operations/backup-and-restore.md`, `reference/managed-sdd-contract.md`, `reference/agent-environment.md`, `development/validation.md`) |
| Commits citados en la documentación | `065e121`, `e9d24eb`, `6041679`, `b15dae7`, `1509bca`, `4ad04470ea01`, `48aae396f616` y `d44f5fc1e580` existen (`git cat-file -e`) |
| `quickstart.md` §5 (privacidad) | «12 coincidencias que revisar», salida 1: tres archivos (revisiones de T002 y T005 y `tests/test_core.py`, con el dato sintético `/home/x`) y nueve en mensajes (7× la dirección de coautoría autorizada `noreply@qwen.ai` y 2× `/home/x`). Todas justificadas; ver R1-01 |
| `./custodia test` | 202 pruebas superadas en 32,227 s, sin omisiones: línea base 171 más las 31 de T008 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/005-sdd-foundation/quickstart.md:186` | SPEC-005-NFR-004 | El registro del lote (commit `a6d93031f4a4`) informa «privacidad con 7 coincidencias sintéticas», pero la comprobación documentada devuelve «12 coincidencias que revisar» y el §5 espera «0 coincidencias que revisar». Las 12 son el dato sintético `/home/x` de `tests/test_core.py` y de las revisiones de T002 y T005, más la dirección de coautoría autorizada. El borrador `borradores/qs5_patch.py` ajusta el §5 para contar solo las coincidencias nuevas respecto de la base y aún no se aplica | Aplicar `qs5_patch.py` en la convergencia o alinear la expectativa del §5 con el registro; documentar la justificación de las 12 coincidencias |
| R1-02 | LOW | `specs/005-sdd-foundation/plan.md:189` | SPEC-005-FR-021 | El plan afirma que los scripts de traslado y reescritura «No se versionan», pero T007 versiona tres scripts en `borradores/` (`move_docs.py`, `qs.py`, `qs5_patch.py`) e incluye los borradores `CHANGELOG.md` y `CODE_OF_CONDUCT.md`. El commit de checkpoint `e352a84` ya referencia `borradores/move_docs.py` | Actualizar `plan.md` para reflejar que los scripts de un solo uso viven en `borradores/`, o retirarlos del commit |
| R1-03 | LOW | `specs/005-sdd-foundation/tasks.md:122` | SPEC-005-FR-021 | El campo «Archivos» de T007 omite archivos que el commit toca de verdad: los cinco de `borradores/`, `specs/README.md`, `specs/index.md`, `specs/workflow.md`, `specs/definition-of-done.md` (reescrituras de enlaces) y `tasks.md` mismo | Completar el campo o anotar en «Implementación» que la reescritura de enlaces también afecta a los documentos compartidos de `specs/` |

### Limitaciones

- Los diagramas Mermaid (ciclo de `plan.md` y flujo de `workflow.md`) no se renderizaron: no hay renderizador local. Se comprobaron estructuralmente (vallas, sintaxis de nodos y aristas). No bloquea.
- AC-026 y FR-026 quedan parcialmente entregados: `docs/development/` solo tiene `testing.md` y `validation.md`; `setup.md`, `coding-standards.md` y `release-process.md` corresponden a T011, que depende de T007. El preámbulo de `tasks.md` evalúa los criterios compartidos por la parte entregada y en conjunto al converger. No bloquea a T007; verificarlos íntegramente en T011 y en la auditoría final.
- La prueba de reanudación del §8 (agente nuevo, NFR-007) no se ejeculó: corresponde a T013. No bloquea.
- Las pruebas con inferencia real no se ejecutaron: son optativas y requieren el motor libre. No hay cambios en `core/`. No bloquea.
- Recorrido en navegador no aplicable: sin cambios en `web/`; `plan.md` indica que no se requiere.
- El escaneo del §5 solo usa archivos versionados; no se contrastaron archivos ignorados ni `.local/`, fuera de alcance por diseño. No bloquea.
- El revisor usa la misma familia de modelos que la coautoría declarada en los commits. La independencia es de sesión, contexto y responsabilidad (`qa-policy.md`).

- Veredicto: APPROVED
