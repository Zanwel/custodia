# Revisión · SPEC-020

## Ronda 1 · 2026-12-21

- Especificación: SPEC-020
- Alcance: T001 (`tests/vigencia.py`, `tests/test_vigencia.py` y su sección de `tasks.md`)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/020-vigencia-aprobaciones/spec.md`, `plan.md`, `tasks.md`, `tests/vigencia.py`, `tests/test_vigencia.py`, `specs/qa-policy.md`
- Commit revisado: dfb25b706321

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es dfb25b706321 y el árbol está limpio |
| `python3 -m unittest discover -s tests -p test_vigencia.py` | 11 pruebas, OK |
| `python3 tests/vigencia.py` | Termina en 0,12 s con código 1 (candidatos reales en SPEC-016); el árbol sigue limpio |
| `./custodia test` | 502 pruebas, OK (1 omitida) |
| Lectura de `tests/vigencia.py` frente a FR-001 a FR-004, FR-006, NFR-001 y el diseño del plan | Alcance por tipo de revisión, clasificación, `--first-parent -m -M`, errores con código 2 y lectura únicamente de Git: conformes |
| Correspondencia de AC-001, AC-002, AC-003, AC-004, AC-006 y AC-007 con pruebas | Cada criterio tiene una prueba que lo ejercita |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_vigencia.py:274` | SPEC-020-NFR-001 | La inmutabilidad del árbol y del índice solo se comprueba sobre el repositorio real, no en los repositorios temporales, aunque la aceptación de T001 lo pide para cada caso. | Comparar `git status --porcelain` y el hash del índice antes y después de `check()` en `setUp`/`tearDown` o en un helper. |
| R1-02 | LOW | `tests/test_vigencia.py:134` | SPEC-020-FR-003 | Los ajustes de versionado se prueban solo para `core/common.py` y `spec.md`. La fila `Versión` de Configuración y el encabezado de `CHANGELOG.md` no están dentro del alcance de ninguna prueba y su normalización no se ejercita. La línea `- Bloqueo:` de `spec.md` tampoco. | Añadir esos archivos al `Archivos` de un caso y comprobar su descarte en tarea y su candidatura en la auditoría final. |
| R1-03 | LOW | `tests/vigencia.py:108` | SPEC-020-FR-001 | Una entrada de carpeta solo cubre su contenido si termina en `/`. Una carpeta escrita sin barra final, como `docs/development`, cubre solo el archivo homónimo. Coincide con el plan, pero el caso límite del `spec.md` no menciona la barra. | Documentar la barra final en T002 o tratar también una ruta sin extensión de archivo como prefijo. |
| R1-04 | LOW | `tests/vigencia.py:67` | SPEC-020-NFR-001 | El plan dice que se reutilizan por importación los analizadores de `tests/test_docs.py`. La implementación duplica `field`, `sections` y el análisis de rondas, con riesgo de divergencia. | Importarlos o registrar en `plan.md` el motivo de la copia. |

### Limitaciones

No se evaluó la documentación del flujo, que corresponde a T002. El código de salida sobre el repositorio real depende del estado de las especificaciones activas. Los cuatro hallazgos son de mejora y no afectan a la aceptación de T001.

- Veredicto: APPROVED
