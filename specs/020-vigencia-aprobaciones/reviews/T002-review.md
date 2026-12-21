# Revisión · SPEC-020 · T002

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: T002, integrar la comprobación en el flujo (SPEC-020-FR-005, SPEC-020-AC-005)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/workflow.md`, `specs/qa-policy.md`, `docs/development/testing.md`, `specs/roadmap.md`, `specs/020-vigencia-aprobaciones/tasks.md`, `tests/vigencia.py`
- Commit revisado: c72f0ef43e5e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es c72f0ef43e5e, árbol limpio |
| `./custodia test` | 502 pruebas, OK, 1 omitida |
| `python3 tests/vigencia.py` | Código 1 por candidatos de SPEC-016. SPEC-020 T001 y spec-review vigentes. La orden existe y su salida coincide con lo descrito |
| Lectura de `tests/vigencia.py` | Confirma las afirmaciones del flujo: «ambos README», carpeta solo con `/` final, comparación con `HEAD`, código 2 prevalece, error por commit ajeno |
| Diff de f2ad5a9 | Cinco archivos, solo documentación y estado de T002 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `specs/workflow.md:335` | SPEC-020-FR-005 | La descripción de la orden no menciona que en la auditoría final los ajustes de versionado se informan como candidatos y se descartan en las revisiones de tarea y de especificación. Un coordinador puede sorprenderse ante esos candidatos | Añadir una frase o enlace a la política de invalidación sobre ese caso. No bloquea |

### Limitaciones

No se evaluó la calidad de la orden (revisada en T001). Los candidatos de SPEC-016 que muestra la orden son ajenos a T002.

- Veredicto: APPROVED
