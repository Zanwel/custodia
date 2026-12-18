# Revisión · SPEC-015

## Ronda 1 · 2026-12-18

- Especificación: SPEC-015
- Alcance: T001 (detección de encabezados no canónicos y asignaciones históricas perdidas)
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `tests/test_docs.py`, `docs/development/testing.md`, `specs/015-validacion-versiones/spec.md`, `specs/015-validacion-versiones/tasks.md`
- Commit revisado: cef93d09dce6

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff cef93d09dce6 HEAD` | HEAD es 2e5324299205, árbol limpio. El único cambio posterior es `tasks.md` (estado y commit de T001), sin efecto sobre lo revisado |
| `git show cef93d09dce6` | Solo toca `tests/test_docs.py` y `docs/development/testing.md`, los archivos declarados en T001. Sin cambios fuera de alcance |
| `python3 -m unittest discover -s tests -p test_docs.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 55 pruebas, OK |
| `./custodia test` (mismo entorno temporal) | 379 pruebas, OK |
| Mutaciones sobre una copia temporal de `git archive` del commit (el repositorio no se tocó): `## 2.6.0 · 2026-12-18` precedido por 1, 2 y 3 espacios antes de 2.5.1 | `check_versions` falla con `encabezado de versión no canónico` y el encabezado afectado, nombrando `CHANGELOG.md` y 2.6.0 |
| Misma mutación con `##` seguido de tabulación | Falla con el diagnóstico esperado |
| Misma mutación con la sección completa sangrada (encabezado, Incremento y Especificaciones) | El diagnóstico sigue presente |
| Tabulación inicial (equivale a bloque de código sangrado) | No se considera encabezado, como fija la aclaración de diseño |
| Retirar SPEC-001, SPEC-002 o SPEC-003 de su línea `- Especificaciones:` en el registro real, con la mención narrativa intacta | Falla con `SPEC-00N: asignación histórica esperada en X, encontrada en ninguna versión` |
| Registro real sin modificar | `check_versions` devuelve lista vacía |
| Lectura de `parse_changelog` y `check_release_specs` | La tabla `HISTORY` se comprueba siempre y es independiente de las carpetas presentes. La comparación `found != [expected]` cubre ausencia, desplazamiento y duplicación entre secciones. La duplicación dentro de una misma sección ya la diagnostica `parse_changelog` |
| Lectura de las pruebas nuevas | `VersionHistory` cubre AC-001 (prefijos, posiciones, tabulación, sección sangrada), AC-002, AC-003 y AC-004 (cercas, comentarios, base sin metadatos, borrador sin versión, bytes sin cambios). `Detection` sustituye `HISTORY` en memoria, sin dependencias externas ni ejecutar el módulo inspeccionado |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_docs.py` (`test_indented_or_tabbed_headings_are_rejected`) | SPEC-015-AC-001 | La repetición «posterior a la base» solo se prueba con encabezados entre 2.1.0 y 2.0.0 y antes de la primera sección. No hay un caso con el encabezado sangrado después de la sección 2.0.0. El código lo detectaría, porque el análisis recorre todo el texto sin depender de la posición, pero no hay regresión que lo fije | Añadir un caso que anexe el encabezado sangrado al final del registro. No bloquea la aprobación |

### Limitaciones

No se ejecutaron pruebas con inferencia real ni se inspeccionó el panel: la tarea solo afecta a validación documental. Las mutaciones se ensayaron en una copia temporal, no sobre el repositorio.

- Veredicto: APPROVED
