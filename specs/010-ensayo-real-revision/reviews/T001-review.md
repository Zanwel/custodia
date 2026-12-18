# Revisión · SPEC-010

## Ronda 1 · 2026-12-18

- Especificación: SPEC-010
- Alcance: T001, con SPEC-010-FR-001, SPEC-010-FR-004, SPEC-010-AC-001 y SPEC-010-AC-005 en lo que toca a T001
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `tests/review_cases.py`, `tests/test_review_trial.py`, `specs/010-ensayo-real-revision/spec.md` (aclaración de atributos), `tasks.md`, `specs/004-razonamiento-qa/spec/testing.md` (tabla de casos A a F)
- Commit revisado: 612cd67a86c3

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es `1086729cb799`, árbol limpio. `git diff 612cd67a86c3 HEAD` solo cambia el estado y el commit de T001 en `tasks.md`, de modo que el código revisado es el de HEAD |
| `python3 -m unittest discover -s tests -p test_review_trial.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 8 pruebas correctas, con Bubblewrap real |
| `./custodia test` (entorno temporal) | 420 pruebas correctas |
| Defecto de cada familia frente a la tabla de `testing.md` | A acepta límites invertidos, B reinicia los minutos cada hora, C sustituye el cero por el valor por defecto, D rechaza también el cero, E pierde duplicados al combinar y F reprocesa el último confirmado. Las doce instancias coinciden |
| Motivo del fallo del oráculo en las doce defectuosas | Ejecutado el oráculo sobre cada entrega defectuosa: falla siempre por su aserción propia, nunca por error de importación o de sintaxis |
| Implementaciones correctas alternativas (A, B, D, E, F: comparación explícita, `divmod`, `type(n) is int`, desempaquetado, bucle con índice) | La prueba pública y el oráculo las aceptan: el oráculo comprueba el comportamiento y no la forma |
| Atributos de `ATTRIBUTES` frente a la aclaración de `spec.md` | A peso 2 y visual, B 5, C 4, D 2 con `qa` 2, E auditoría del plan y F auditoría con modo `watch`. Coinciden y `project_data` los toma de una sola fuente para ambas entregas |
| Filtraciones | Nombres de módulo, pruebas públicas, mensaje de commit único («Estado inicial») y autor neutro no revelan el defecto. El oráculo no se escribe en el repositorio (se añade a una copia aparte, en Bubblewrap) y `project_data` solo contiene título, criterio, comando y atributos. Los errores de infraestructura de Bubblewrap lanzan `Fault` y no se confunden con un fallo del oráculo |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_review_trial.py`, `test_attributes_are_fixed_and_identical_in_both_deliveries` | SPEC-010-FR-004 | La prueba compara `project_data` entre instancias solo por `weight`. `qa`, `visual`, `audit` y `mode` de la instancia nueva no se contrastan con la de referencia. Hoy coinciden porque ambas leen `attributes(family)`, así que no hay defecto. | Opcional: comparar los cinco atributos de ambas instancias. Puede aceptarse como deuda menor |

### Limitaciones

No se ejecutó ningún motor de inferencia, como indica el encargo. La capacidad del oráculo para distinguir implementaciones se comprobó con cinco alternativas correctas propias, no de forma exhaustiva. El comportamiento con un revisor real queda para T002 y T006. Nada de esto bloquea la aceptación.

- Veredicto: APPROVED
