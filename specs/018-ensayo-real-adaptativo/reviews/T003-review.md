# Revisión · SPEC-018

## Ronda 1 · 2026-12-21

- Especificación: SPEC-018
- Alcance: T003 (ejecutar el ensayo real y registrar el resultado)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/spec.md`, `tasks.md`, `docs/development/validation.md`, `tests/adaptive_trial.py`
- Commit revisado: b2d39ac4760c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es b2d39ac4760c y el árbol está limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| Lectura del diff de `eccc02191fb1` | Solo añade la sección "Ensayo real del adaptativo (SPEC-018)" a `validation.md` y cambia el estado de T003. Sin rutas, sesiones, recibos ni código. La autorización consta en las aclaraciones de `spec.md` |
| Lectura de `compare` y recálculo con las tablas publicadas | La recomendación frente a Muy alto (dos escenarios favorables, ninguno desfavorable, sin regresión) y el "sin ventaja" frente a Bajo (desfavorable en los tres escenarios) son coherentes con la regla de FR-004. Los tríos y medianas citados coinciden con las tablas |
| Recálculo de tokens de las tablas | Tokens generados totales: Adaptativo 384370 frente a Muy alto 460223 (16 % menos). Por escenario: sencillo -14 %, auditoría -5 %, exigente -22 %. Tokens por unidad medianos: sencillo -31 %, exigente -36 %, auditoría +1,6 % |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `docs/development/validation.md` (párrafo "Resultado según SPEC-018-FR-004", viñeta de Muy alto) | SPEC-018-AC-004 | La frase "Usa alrededor de un 30 % menos de tokens" no se sostiene con los agregados publicados: el total es un 16 % menor, la auditoría no muestra diferencia (+1,6 % por unidad) y solo sencillo y exigente rondan o superan el 30 % por unidad. El registro debe contener agregados y su interpretación fiel | Sustituir por la cifra por escenario o por el total (por ejemplo, un 16 % menos de tokens generados en total, entre un 31 % y un 36 % menos por unidad en sencillo y exigente y sin diferencia en auditoría) |
| R1-02 | LOW | `docs/development/validation.md:41` | SPEC-018-AC-004 | La sección "Razonamiento adaptativo" sigue diciendo "Rendimiento pendiente de medición" y no enlaza al nuevo ensayo, que ya mide Adaptativo frente a Bajo y Muy alto fijos (no frente a Predeterminado, que SPEC-018 excluyó) | Añadir una referencia a la sección del ensayo de SPEC-018 y precisar que la comparación con Predeterminado del motor sigue sin medir |

### Limitaciones

No se repitió el ensayo real: requiere el motor y la autorización ya consumida. Se verificó la coherencia de la regla y de las cifras publicadas, no la reproducibilidad de los tiempos. El registro no menciona que en exigente todas las variantes alcanzan solo 6 de 10 de peso correcto, lo que limita la lectura de calidad. Es una observación, no un hallazgo.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-21

- Especificación: SPEC-018
- Alcance: T003 (commits `eccc02191fb1` y `cc380df3ba7c`)
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/018-ensayo-real-adaptativo/spec.md`, `tasks.md`, `docs/development/validation.md`
- Commit revisado: 5a54404633c7

### Estado de los hallazgos anteriores

| Id | Estado | Justificación |
| --- | --- | --- |
| R1-01 | Corregido | La frase pasa a "un 16 % menos de tokens en total (384.370 frente a 460.223); por unidad, un 31 % menos en sencillo, un 36 % menos en exigente y un 2 % más en auditoría". Recalculado: 1 - 384370/460223 = 16,48 %, coherente con 16 % y con los agregados publicados |
| R1-02 | Corregido | La sección del adaptativo enlaza a `#ensayo-real-del-adaptativo-spec-018` (el encabezado existe) y aclara que Predeterminado del motor sigue sin medir |

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 5a54404633c7 y el árbol está limpio |
| `./custodia test` | 582 pruebas, OK (1 omitida) |
| Diff `b2d39ac4760c..5a54404633c7` | Solo cambia dos párrafos de `validation.md`, el campo Commit de T003 y el informe. Sin rutas, sesiones ni código |

### Hallazgos

Sin hallazgos nuevos.

### Limitaciones

No se repitió el ensayo real (requiere el motor y la autorización ya consumida). La observación de la ronda 1 sobre el peso correcto en exigente sigue siendo solo informativa.

- Veredicto: APPROVED
