# Revisión · SPEC-015

## Ronda 1 · 2026-12-18

- Especificación: SPEC-015
- Alcance: fases 1 a 6 (`spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`) y Definition of Ready
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/015-validacion-versiones/spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `specs/definition-of-ready.md`
- Commit revisado: cd7b22749215

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD cd7b22749215, árbol limpio |
| `./custodia test` con `HOME`, `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 371 pruebas, OK |
| `check_versions` sobre el repositorio íntegro, lectura sustituida en memoria | Lista vacía |
| Mutación: encabezado `  ## 2.6.0 · 2026-12-18` solo (sin metadatos) antes de la última sección | Lista vacía: defecto reproducido |
| Mutación: encabezado con tabulación tras `##` | Lista vacía: defecto reproducido |
| Mutación: retirar SPEC-003 de la línea de 2.2.0 | Lista vacía: defecto reproducido |
| Mutación: sección completa sangrada, con `Incremento` y `Especificaciones` | Ya falla, pero con diagnósticos engañosos (líneas duplicadas atribuidas a la sección anterior) |
| Regex del plan (`^ {1,3}##(?!#)\s*\S`, `^##\t`) sobre `document_text` del registro real | Sin falsos positivos. Ignora cercas, comentarios y código en línea. No detecta 4 espacios ni tabulación inicial |
| Regex del plan sobre cadenas sintéticas | Casos válidos detectados. También marca `  ##x` y `  ##` seguido de texto en la línea siguiente |
| Lectura de `tests/test_docs.py` (`parse_changelog`, `check_release_specs`, fixtures `FILES`, `CHANGELOG`) | La tabla histórica es viable con `names` y `FOLDER`. El plan no concreta la fixture (R1-01) |
| Contraste con `CHANGELOG.md` y SPEC-011-FR-016 | 2.1.0 solo SPEC-001, 2.2.0 solo SPEC-002 y SPEC-003. Coincide |
| Definition of Ready, 13 criterios | Cumplidos salvo el 12, que depende de esta revisión. El criterio 6 queda afectado por R1-01 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `plan.md:34-35`, `analysis.md:26` | SPEC-015-AC-002, SPEC-015-AC-003, SPEC-015-NFR-001 | El paso 4 propone una «fixture sintética ampliada con las tres carpetas legadas». La fixture actual (`tests/test_docs.py`, `FILES` y `CHANGELOG`) tiene `001-ejemplo` con cabecera y `002-legado`, y el registro cita SPEC-002 en 2.1.0. Ampliarla sin más haría exigir la tabla y rompería las pruebas existentes de versiones, o no la activaría porque SPEC-001 tiene cabecera. Tampoco define qué significa «sin cabecera numerada» ni cómo se prueba cada caso de AC-002 y AC-003 | Indicar que las regresiones usan una fixture o copia derivada aparte, con carpetas `001-*`, `002-*` y `003-*` sin `spec.md` y un registro con las asignaciones reales, y que la fixture existente no cambia. Definir con precisión la condición de activación |
| R1-02 | LOW | `plan.md:30` | SPEC-015-FR-001, SPEC-015-AC-004 | La expresión `^ {1,3}##(?!#)\s*\S` admite cero espacios y `\s` cruza saltos de línea. Marca `  ##x`, que no es un encabezado, y `  ##` con texto en la línea siguiente. Contradice «falsos positivos» de AC-004 | Usar `[ \t]` en lugar de `\s` y decidir si se exige separación (`[ \t]+\S`) o fin de línea, y añadir esos casos a las regresiones |
| R1-03 | LOW | `spec.md:20-22`, `spec.md:68` | SPEC-015-AC-001 | La mutación original es solo el encabezado sangrado. Una sección completa sangrada ya falla hoy por líneas duplicadas, con un diagnóstico que no nombra el encabezado. AC-001 dice «la sección 2.6.0 sangrada» sin precisar cuál | Precisar en AC-001 que se prueba el encabezado y, aparte, la sección completa, y qué diagnóstico se exige en cada caso |
| R1-04 | LOW | `plan.md:28`, `spec.md:77` | SPEC-015-FR-002 | La tabla se activa solo si existen las tres carpetas. Borrar una carpeta legada desactiva en silencio la comprobación de las otras. El riesgo está acotado porque una referencia sin carpeta ya produce «especificación desconocida» | Registrar el límite en las aclaraciones o en la documentación, o exigir cada identificador de forma independiente cuando su carpeta exista |
| R1-05 | LOW | `plan.md:45`, `tasks.md:11` | SPEC-015-FR-003 | `docs/development/testing.md` no tiene una sección sobre la validación de versiones. El plan y la tarea no dicen dónde se documenta la cobertura y sus límites | Indicar la sección que se crea o amplía en `testing.md` |

### Limitaciones

Solo se evaluó el diseño. No existe implementación que ejecutar, de modo que la viabilidad se contrastó leyendo el código y con mutaciones en memoria. Ninguna limitación bloquea la aceptación una vez resueltos los hallazgos.

- Veredicto: CHANGES_REQUESTED
