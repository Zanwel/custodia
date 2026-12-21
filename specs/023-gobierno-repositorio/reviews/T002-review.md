# Revisión · SPEC-023

## Ronda 1 · 2026-12-21

- Especificación: SPEC-023
- Alcance: T002, activación del aviso privado de vulnerabilidades y `SECURITY.md` (commit de implementación 2ba0dbbf9917)
- Fecha: 2026-12-21
- Revisor: Claude Code, revisor QA independiente de tarea
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `SECURITY.md`, `specs/023-gobierno-repositorio/spec.md` (FR-002, NFR-001, AC-002), `plan.md`, `tasks.md`, `docs/operations/service-management.md`
- Commit revisado: a569df760ce1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en a569df760ce1; árbol limpio |
| `gh api repos/Zanwel/custodia/private-vulnerability-reporting` (lectura) | `{"enabled":true}` |
| `./custodia test` | 582 pruebas, OK (1 omitida), incluye `tests/test_docs.py` |
| Diff de 2ba0dbbf9917 sobre `SECURITY.md` | Solo sustituye las secciones de versiones e informe; sin otros cambios |
| Búsqueda de «decisión pendiente», «canal privado» y «no publica versiones» fuera de la especificación y de `borradores/` | Sin restos en `SECURITY.md`; la única coincidencia de «canal privado» es el procedimiento de conducta de T003 |
| Búsqueda de correos y rutas personales en `SECURITY.md` | Sin resultados |
| Releases del repositorio (`gh api .../releases`, solo lectura) | Existen releases, así que el enlace y la política «release nueva» son coherentes |
| `docs/operations/service-management.md` | Confirma que `custodia update` actualiza desde `main` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| Sin hallazgos | | | | | |

Verificación por criterio:

- SPEC-023-AC-002: la API devuelve `{"enabled":true}`. `SECURITY.md` explica cómo informar (pestaña Security, «Report a vulnerability», solo el responsable ve el aviso, qué no publicar), declara las versiones con soporte (la más reciente; correcciones en `main` y en una release nueva; `custodia update` desde `main`; sin corregir releases anteriores) y no remite a decisiones pendientes.
- SPEC-023-FR-002 y NFR-001: sin datos personales, correos ni rutas; sin cambios de producto ni dependencias.
- Observación sin acción: los campos de tasks.md siguen en estado de solicitud de revisión; el coordinador registra el resultado en un commit aparte.

### Limitaciones

No se probó el envío real de un aviso desde la interfaz de GitHub, para no generar actividad externa. Se comprobó solo el estado de la configuración por la API en modo lectura. No bloquea la aceptación.

- Veredicto: APPROVED
