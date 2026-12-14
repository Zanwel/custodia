# Revisión · SPEC-005

<!--
Nombre del archivo: T014-review.md.
Añade cada ronda al final sin modificar las anteriores. Formato: specs/qa-policy.md.
Sin rutas personales, correos, tokens ni identificadores de sesión. Elimina este comentario.
- Documentos evaluados: indica la versión de un documento cuando no sea la del commit revisado.
- Rondas siguientes: antes de la tabla de hallazgos nuevos, indica el estado de cada hallazgo anterior
  (corregido, pendiente o aceptado como deuda, con su justificación). Los identificadores nuevos usan el
  número de la ronda: R2-01, R2-02.
- Si el coordinador transcribe un resultado estructurado del revisor, lo indica en Limitaciones sin
  alterar hallazgos ni veredicto.
-->

## Ronda 1 · 2026-12-15

- Especificación: SPEC-005
- Alcance: T014 — Validar la adopción y registrar el resultado
- Fecha: 2026-12-15
- Revisor: subagente de OpenCode con contexto nuevo
- Modelo: nemotron-3.5-super-vl-free
- Documentos evaluados: specs/005-sdd-foundation/tasks.md, spec.md, quickstart.md, plan.md y criteria.md en la versión del commit revisado (criteria.md no tiene cambios tras 1509bca); docs/development/validation.md con el contenido del commit de tarea 48ba30627cf4, sin cambios en d25c5a2; specs/constitution.md, specs/workflow.md, specs/qa-policy.md, AGENTS.md y tests/test_docs.py.
- Commit revisado: d25c5a277965

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es d25c5a27796557332161f101f0046eda097be230 en la rama `005-sdd-foundation`; árbol limpio, sin cambios que afecten a la revisión |
| `./custodia test` | `Ran 202 tests in 31.334s ... OK`, sin omisiones (línea base 171 + 31 de `tests/test_docs.py`) |
| quickstart §2 Cobertura | `64 requisitos, 64 criterios, 14 tareas; Sin incidencias` |
| quickstart §3 Enlaces y anclas | `110 archivos, 0 enlaces rotos` |
| quickstart §4 Conservación del contenido | `0 bloques sin trasladar` de los cuatro documentos antiguos |
| quickstart §5 Privacidad | `26 coincidencias que revisar`: 5 archivos con `/home/x` (datos sintéticos de `tests/test_core.py` citados en revisiones y en las aclaraciones de SPEC-005) y 21 coincidencias en mensajes de commit (19× `noreply@qwen.ai`, coautoría autorizada, y 2× `/home/x` en cuerpos de commit antiguos); ninguna coincide con datos privados |
| quickstart §6 No regresión y contrato | `git diff --stat 1509bca -- core web custodia pyproject.toml .gitignore` sin salida; `tests/` solo `test_core.py` (1 línea) y `test_docs.py`; `docs/panel.png`, `docs/panel.en.png`, `docs/plan-ejemplo.json` sin diferencias; bloque JSON del manifiesto documentado idéntico al de `1509bca` |
| quickstart §7 Suite | `./custodia test`: 202 pruebas OK, sin omisiones (registro: 31,5 s) |
| quickstart §9 Estilo | `uvx ruff check tests/test_docs.py tests/test_core.py`: `All checks passed!` |
| Registro validation.md | Tabla de resultados §1 a §9 coincide con las órdenes, salvo el número de §5 (ver hallazgo R1-01); 13 respuestas de reanudación con cita de archivo y sección (4 lecturas para localizar SPEC-005, 9 en total, dentro del límite de 10); ninguna respuesta incorrecta ni incompleta; 3 limitaciones registradas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/validation.md`, tabla §5 | SPEC-005-NFR-004 / SPEC-005-AC-036 | El registro indica «23 coincidencias que revisar» en §5 privacidad, mientras la orden documentada de quickstart §5 devuelve 26 en HEAD (5 archivos con `/home/x` sintético + 21 coincidencias en mensajes de commit). Además, el §5 espera «0 coincidencias que revisar». Ninguna coincidencia es dato privado: son el dato sintético `/home/x` y la dirección de coautoría autorizada `noreply@qwen.ai`, ya documentadas como justificadas; se cumple NFR-004/AC-036 (sin datos privados) | Alinear el número de §5 en `validation.md` con la salida actual del comando (26), con su composición y el motivo del delta (commit `d25c5a2` posterior al registro); mantener la justificación de que no hay datos privados |

### Limitaciones

- La comprobación de privacidad de quickstart §5 es orientativa y se ejecuta sobre el índice versionado; no sustituye la revisión de cada diff y de las evidencias antes de publicar.
- Las pruebas con inferencia real (`./custodia live`) no se ejecutaron: son optativas y requieren el motor libre (registrado como limitación en validation.md).
- Los diagramas Mermaid se comprobaron estructuralmente, no renderizados localmente (registrado como limitación en validation.md).
- No se volvió a ejecutar la prueba de reanudación con un agente nuevo; se contratan las 13 respuestas registradas contra su cita y el contenido del repositorio.

- Veredicto: APPROVED
