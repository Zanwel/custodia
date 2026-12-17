# Revisión · SPEC-008

## Ronda 1 · 2026-12-17

- Especificación: SPEC-008
- Alcance: artefactos de las fases 1 a 6
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `specs/008-revision-eficiente/` con `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, `checklists/riesgos.md`, `research.md`, `contracts/ensayo.md` y `quickstart.md`. Contraste con `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/index.md`, `specs/004-razonamiento-qa/spec/testing.md`, `specs/007-productividad/{spec,plan,data-model}.md`, `docs/README.md`, `docs/architecture/{orchestration,reasoning}.md` y `docs/development/{setup,testing}.md`.
- Commit revisado: 960e74b0a718

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15` y `git diff --check 1d15f1d..960e74b0a718 -- specs/008-revision-eficiente` | Commit solicitado, árbol limpio al inicio y sin errores de formato. El informe concurrente de SPEC-007 es ajeno al alcance. |
| `./custodia test` con datos y raíz temporales | 253 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_docs.py`, recuentos de `analysis.md` y cruce manual con tareas y criterios | 31 pruebas superadas. Siete FR y un NFR, ocho criterios y cuatro tareas enlazadas sin ciclos. SPEC-007 sigue pendiente de verificación antes de implementar. |
| AC-001 a AC-004. Lectura de `brief`, `nudge`, `Office.execute`, `spec.context` y pruebas de integridad. Sonda con dos referencias iguales de más de 4500 caracteres y otra distinta | En la base aparece dos veces la primera y queda fuera la distinta. Una marca sintética de FIX entra en el encargo de QA por la nota. El plan identifica ambos puntos de intervención y distingue la reparación del recibo. |
| AC-005 y AC-008. Lectura de `Office.check_delivery`, `Office.finish`, `changed_review_files` y pruebas de copias, recuperación e integridad | Las diferencias se materializan antes del siguiente control y los adjuntos se preservan antes de repetir. La liberación propuesta es viable sin cambiar la validación del original ni la persistencia del reintento. |
| AC-006 y AC-007. Sondas sintéticas de `reasoning.decide` y `common.configured`, lectura de `core/providers.py`, `core/sandbox.py`, pruebas de razonamiento y contraste con la puntuación de SPEC-004 | Confirmados Bajo ordinario, Alto en auditoría compatible y delegación ante rechazo o ausencia de Bajo. Con perfil externo simulado vacío, el nivel fue automático aunque la configuración temporal declarase Bajo y Alto. Quedan los problemas de verificación indicados abajo. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `research.md:13`, `contracts/ensayo.md:5`, `tasks.md:58` | SPEC-008-FR-007, SPEC-008-AC-007 | En el caso B, tanto un FAIL que reproduce el reinicio al llegar a una hora como un FAIL por una preferencia estética dan el mismo dictamen sobre la misma entrega defectuosa. La referencia oculta clasifica la entrega. Para clasificar la reproducción, SPEC-004 exige contrastarla a ciegas. El recibo solo aporta el dictamen y texto libre (`core/sandbox.py:679`). Falta definir cómo recibe el banco esa verificación independiente antes de emitir su recomendación. Contar ambos como detecciones puede hacer ganar a la variante con rechazos sin fundamento. | Especificar quién o qué valida la reproducción sin conocer la variante, cómo se introduce el resultado verificado y qué ocurre cuando falta. Añadir a T004 una simulación de ambos FAIL sobre el mismo defecto que distinga detección y rechazo sin fundamento y compruebe el efecto en la recomendación. |
| R1-02 | MEDIUM | `contracts/ensayo.md:3`, `quickstart.md:5` | SPEC-008-FR-006, SPEC-008-FR-007 | La preparación remite a la configuración ordinaria bajo CUSTODIA_DATA. En modo explícito `core/common.py:179` obtiene los niveles del perfil de OpenCode en el entorno personal (`core/providers.py:16` y `:131`). Con solo el archivo temporal, las tres variantes pueden delegar en el motor y perder la comparación. | Precisar cómo se proporciona y valida el perfil temporal compatible, sin depender de un perfil personal implícito. Simular perfiles ausente e incompatible y comprobar que el banco evita recomendar variantes sin niveles comparables. |
| R1-03 | LOW | `research.md:5`, `plan.md:40` y `:48` | SPEC-008-FR-004, SPEC-008-FR-006 | La señal `qa` cuenta vueltas de la ronda actual. `Office.escalate` la reinicia al cuarto rechazo o al alcanzar otros límites (`core/office.py:2054-2060`). Una QA tras el siguiente FIX puede llevar cero y recibir la misma indicación y nivel que una revisión inicial. | Aclarar si se pretende medir la ronda o el ciclo completo y fijar un ejemplo tras recuperación para la pauta y la decisión experimental. |

### Limitaciones

La revisión evalúa la viabilidad y verificabilidad del diseño. `tests/live_review.py` se creará en T004, por lo que la simulación de la guía queda pendiente de implementación. No se usó inferencia real. Estas limitaciones propias de la fase 7 no impiden revisar los artefactos. R1-01 impide aprobar el diseño de la comparación.

- Veredicto: CHANGES_REQUESTED
