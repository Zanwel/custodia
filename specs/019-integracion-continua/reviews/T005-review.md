# Revisión · SPEC-019

## Ronda 1 · 2026-12-21

- Especificación: SPEC-019
- Alcance: T005 (commit de implementación 5c846ea64490)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `.github/workflows/suite.yml`, `specs/019-integracion-continua/plan.md`, `spec.md` y `tasks.md`
- Commit revisado: 151944786c0a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | 151944786c0a; árbol limpio |
| Diff de 5c846ea | Solo `suite.yml` (concurrencia y ajuste de AppArmor en ambos trabajos), `plan.md` y artefactos SDD |
| Lectura de `concurrency` | `github.workflow`-`ref` si el evento es `pull_request`; `github.run_id` en `push` y `workflow_dispatch`. `github.ref` es siempre no vacío, así que la expresión `&&`/`||` resuelve bien. `cancel-in-progress` solo en `pull_request` |
| Análisis YAML del flujo | Válido; el grupo y `cancel-in-progress` son los esperados |
| Ajuste de AppArmor | Protegido por `[ -e "$key" ]` en los dos trabajos; la comprobación de `bwrap` con su mensaje de error sigue en el trabajo `suite` |
| `plan.md` | Diseño y sección Concurrencia coinciden con el flujo; FR-001 («las ejecuciones de `main` no se cancelan entre sí») queda cubierto |
| `./custodia test` | 527 pruebas OK, 1 omitida |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `.github/workflows/suite.yml:18` | SPEC-019-AC-001 | La primera parte de la aceptación (ejecución de `main` en verde tras publicar) no puede comprobarse hasta el push autorizado; la tarea ya lo declara así. | Registrar el enlace a la ejecución en `validation.md` tras publicar. |

### Limitaciones

No se comprobó el comportamiento real de la cola de concurrencia en GitHub, que requiere un push autorizado. La lectura de la sintaxis y la semántica del grupo se hizo sobre el flujo. No bloquea la aceptación.

- Veredicto: APPROVED
