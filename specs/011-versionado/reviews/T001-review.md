# Revisión · SPEC-011

## Ronda 1 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T001 — Escribir la regla de versionado en el flujo y la documentación. Commit de implementación `c09196ed8407`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/roadmap.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md}`, `docs/development/{release-process.md,setup.md,validation.md}` y `CHANGELOG.md`.
- Commit revisado: 474731b2259c4bfb4393555df7a93fa15e40ef66

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor c09196ed8407 HEAD`, `git diff --check c09196ed8407^ HEAD` y lectura del diff | HEAD coincide y el árbol estaba limpio. El commit contiene los nueve documentos de T001 y las transiciones de estado correspondientes. La solicitud de QA registra el SHA y el estado. El diff pasa la comprobación de espacios y queda acotado a Markdown. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 342 pruebas pasan. |
| `python3 -m unittest discover -s tests -p test_docs.py` con raíz y datos temporales | 31 pruebas pasan, incluidas las comprobaciones de enlaces del alcance. |
| Lectura comparada de Versionado, la fase 10 y el criterio 13 frente a FR-006 y AC-005 | La primera transición a `IN_FINAL_REVIEW` sincroniza los cuatro artefactos en un commit. La auditoría comprueba ese diff y el de recálculo por cambio de incremento. La redacción de la comparación presenta la ambigüedad de R1-03. |
| Cálculo independiente de los ejemplos frente a FR-007, FR-013, AC-006, AC-012 y AC-018 | Los ejemplos son aritméticamente correctos. Retirar `2.5.2` recupera `2.5.1`. Retirar `2.5.1` y reaplicar el `PATCH` posterior sobre `2.5.0` renumera la sección restante a `2.5.1`. Reaplicar `PATCH` sobre `2.6.0` da `2.6.1`. La reapertura conserva `2.5.1` con `PATCH` y produce `3.0.0` y `3.0.1` al cambiar a `MAJOR`. Un caso con tres secciones posteriores confirma que el orden y la base de reaplicación importan en la cancelación (R1-01). El flujo exige registrar la correspondencia y conservar fechas, descripciones e informes. |
| Contraste del flujo, la plantilla, las instrucciones, la guía y la política de QA frente a FR-004, FR-005, FR-014, FR-015, FR-019 y AC-013 | Coinciden los mínimos por tipo y `MAJOR` para cambios incompatibles. El flujo identifica las dos revisiones de compatibilidad. La plantilla omite quién contrasta el contrato (R1-02). La política acota el ajuste administrativo a los metadatos de asignaciones que conservan el incremento, la migración de cabeceras y la retirada por cancelación. La primera asignación y el nuevo incremento de una especificación reabierta se auditan. |
| Inspección de los cambios en el índice, el roadmap, el registro de validación y la guía de publicación. Lectura de `core/update.py` | La decisión sale del listado pendiente, el índice registra la revisión aprobada de SPEC-004 y el registro conserva el recuento histórico con una nota fechada. El actualizador mantiene `origin/main` y muestra diez caracteres del commit. El diff carece de cambios en código o permisos, datos privados y cambios ajenos al alcance. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/workflow.md:156` | SPEC-011-FR-007, SPEC-011-FR-013, SPEC-011-AC-006 | La cancelación ilustra la reaplicación de un solo `PATCH` posterior. El procedimiento general omite la obligación de reaplicar todos los incrementos posteriores del más antiguo al más reciente sobre el predecesor de la sección retirada, aun cuando el párrafo final especifica cómo registrar un recálculo. | Escribir la regla general en el párrafo de cancelación y exigir que el mismo commit sincronice el registro, las cabeceras afectadas y el valor resultante en `VERSION` y Configuración. Conservar ambos ejemplos. |
| R1-02 | HIGH | `specs/templates/spec-template.md:89` | SPEC-011-FR-005, SPEC-011-AC-013 | La plantilla pide el motivo y el contrato afectado, pero omite quién contrasta la declaración con el contrato. La remisión genérica a Versionado en otro comentario deja sin cubrir la indicación que AC-013 pide en la plantilla. | Indicar en Compatibilidad que el revisor de la especificación y el auditor final comprueban la declaración y su correspondencia con el contrato y el cambio. |
| R1-03 | MEDIUM | `specs/definition-of-done.md:19` | SPEC-011-FR-015, SPEC-011-AC-018 | «Coincidencia entre cabecera, registro, constante y Configuración» puede leerse como igualdad de los cuatro valores. En la reapertura del ejemplo la primera cabecera corresponde a `3.0.0` y la constante y Configuración corresponden a `3.0.1`, la sección más reciente. | Expresar las dos comprobaciones del auditor: la versión de la cabecera coincide con su sección y la constante y Configuración coinciden con la última versión del registro. |

### Limitaciones

La tarea verifica el procedimiento escrito y la suite vigente. La migración, las nuevas comprobaciones de coherencia y el diff de convergencia corresponden a T002, T003 y la auditoría final. El alcance es documental y se comprobó con datos temporales, sin navegador ni inferencia real.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-17

- Especificación: SPEC-011
- Alcance: T001 — Escribir la regla de versionado en el flujo y la documentación. Commits de implementación `c09196ed8407` y `29ed68fb1f3e`.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/roadmap.md`, `specs/definition-of-done.md`, `specs/templates/{spec-template.md,review-template.md}`, `specs/011-versionado/{spec.md,plan.md,tasks.md,analysis.md,checklists/requirements.md,reviews/spec-review.md,reviews/T001-review.md}`, `docs/development/{release-process.md,setup.md,validation.md}` y `CHANGELOG.md`.
- Commit revisado: c71aac39ba92afb439399c4d3a333f85fa1c07ed

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git merge-base --is-ancestor` para ambos commits y `git diff --check c09196ed8407^ HEAD` | HEAD coincide y el árbol estaba limpio. El commit revisado contiene ambas entregas. El diff se limita a los documentos de la tarea, sus estados y su informe. No hay cambios en código, pruebas, permisos ni contratos del supervisor. |
| `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales | 342 pruebas pasan. |
| `python3 -m unittest discover -s tests -p test_docs.py` con raíz y datos temporales | 31 pruebas pasan, incluidas las comprobaciones de enlaces. |
| Lectura comparada de Versionado, fase 10 y criterio 13 frente a FR-006, FR-015 y AC-005 | La primera convergencia sincroniza los cuatro artefactos en el mismo commit. El auditor revisa ese diff y el de un recálculo por cambio de incremento. La comparación de la versión asignada con su sección es compatible con que la constante y la configuración reflejen una asignación posterior. |
| Contraste y cálculo de la cancelación, la integración y la reapertura frente a FR-007, FR-013, AC-006, AC-012 y AC-018 | Los ejemplos del flujo dan los resultados previstos. En un caso adicional sobre `2.5.3`, retirar `2.6.0` deja dos secciones con incrementos `PATCH` y `MINOR`. Al reaplicarlos en orden, `2.6.1` pasa a `2.5.4` y `2.7.0` pasa a `2.6.0`. El mismo commit sincroniza el resultado. Los tres recálculos conservan las fechas, el texto y los informes, y exigen dejar la correspondencia en el mensaje del commit. |
| Contraste del flujo, la plantilla, la guía, las instrucciones y la política de QA frente a FR-004, FR-005, FR-014, FR-019 y AC-013 | Los mínimos por tipo y `MAJOR` para incompatibilidades figuran en el flujo y la plantilla. Ambos identifican al revisor de la especificación y al auditor final. La guía y las instrucciones remiten a la regla. La política preserva el alcance de las revisiones y limita la excepción administrativa a los ajustes de FR-019. |
| Inspección del índice, el roadmap, el registro de validación y los artefactos de SPEC-011 | La nota de SPEC-004 concuerda con su estado y dependencia, el roadmap ya no incluye el versionado como pendiente y el registro conserva el recuento histórico junto a la nota fechada. Los requisitos y criterios aprobados conservan su contenido. |

### Hallazgos

| Hallazgo anterior | Estado en esta ronda |
| --- | --- |
| R1-01 | Corregido. `specs/workflow.md:156` exige reaplicar todos los incrementos posteriores en orden sobre el predecesor y sincronizar el registro, las cabeceras, `VERSION` y Configuración en el mismo commit de cancelación. |
| R1-02 | Corregido. `specs/templates/spec-template.md:92` encomienda al revisor de la especificación y al auditor final el contraste de la justificación y la incompatibilidad con el contrato y el cambio. |
| R1-03 | Corregido. `specs/definition-of-done.md:19` exige comprobar la cabecera con su sección y la constante y Configuración con la sección más reciente. |

Sin hallazgos nuevos.

### Limitaciones

El alcance es documental. La migración, las nuevas comprobaciones de versión y el diff de convergencia corresponden a T002, T003 y la auditoría final. Las pruebas se ejecutaron con datos temporales, sin navegador ni inferencia real.

- Veredicto: APPROVED
