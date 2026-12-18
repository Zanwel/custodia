# Revisión · SPEC-012

## Ronda 1 · 2026-12-18

- Especificación: SPEC-012
- Alcance: fases 1 a 6 y Definition of Ready
- Fecha: 2026-12-18
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `specs/012-disponibilidad-motor/` (`spec.md`, `plan.md`, `research.md`, `tasks.md`, `checklists/requirements.md` y `analysis.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/definition-of-ready.md`, `specs/008-revision-eficiente/contracts/ensayo.md`, `docs/development/testing.md`, `docs/development/setup.md` y `docs/integrations/inference-engines.md`
- Commit revisado: fe31ce582966

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log --oneline -15` y `git diff --check 44d0d85 HEAD` | Commit solicitado, árbol limpio al comenzar y sin errores de formato. El cambio se limita a la especificación y el índice. |
| Definition of Ready y trazabilidad | Objetivos y exclusiones explícitos. Los cinco MUST tienen criterios observables y los cinco criterios recaen en T001. SPEC-008 está verificada. El plan contempla los once principios, los fallos de lectura y la carrera con otros clientes. La aclaración del 18 de diciembre resuelve la ausencia de métricas mediante cierre preventivo. No cambia el servicio ni se amplían permisos. |
| FR-001, FR-002 y FR-004, AC-001 a AC-003 | Reproduje el defecto con un servidor efímero de loopback, catálogo compatible y una petición activa en métricas. El banco devolvió disponibilidad y libertad verdaderas y terminó con código 1 por falta de ejecutor. Con el bloqueo de servidor ocupado detectó el conflicto. En ambas pruebas ejecutables un doble interrumpió la creación de Office tras un único GET al catálogo. Ninguna entrada solicitó métricas. El plan separa las tres comprobaciones y define qué hacer con ceros, colas, datos inválidos y fallos de transporte. |
| FR-003 y NFR-001, AC-004 y AC-005 | Contrasté `core/common.py`, `core/providers.py`, `core/telemetry.py`, `core/office.py` y los tres scripts. Cada reserva y reanudación local pasa por `claim`. La señal al bucle principal prevista en el plan evita depender de excepciones que el trabajador captura. Tras interrumpir las dos pruebas pude readquirir ambos bloqueos. |
| `python3 tests/live_review.py --simulate` | Código 0 y salida con el mismo SHA-256 que en `44d0d85`. Repetí la simulación con la creación de sockets prohibida, con idéntico resultado. |
| `python3 -m unittest discover -s tests -p test_docs.py` y selección de `test_review_cost.py` | Pasaron 47 y 45 pruebas respectivamente. |
| `./custodia test` con hogar, raíz y datos temporales | Pasaron las 359 pruebas. |

### Hallazgos

Sin hallazgos.

### Limitaciones

La selección de `test_live_engine.py` encontró cero pruebas. T001 creará ese archivo y deberá acreditar las nuevas condiciones de rechazo, la conservación de informes y la exclusión durante los turnos. Esta revisión evalúa la viabilidad del diseño. Solo se usaron dobles y datos temporales, sin consultar el motor del responsable. Estas limitaciones no bloquean la fase 7.

- Veredicto: APPROVED
