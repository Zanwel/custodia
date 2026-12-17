# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: T001 — Medir intervalos y uso por turno
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md` y, bajo `specs/007-productividad/`, `spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md`, `analysis.md`, `data-model.md`, `contracts/state.md`, `quickstart.md` y las listas de comprobación. Contraste con `docs/architecture/telemetry.md`, `docs/integrations/inference-engines.md`, `docs/development/setup.md`, `docs/development/testing.md` y `docs/development/coding-standards.md`.
- Commit revisado: 727b1ebf1a3d

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline` y `git diff --check d735d921000e^..HEAD` | El árbol estaba limpio y el commit coincide con el encargo. El intervalo contiene el cambio de T001 y su solicitud de QA. El diff pasa la comprobación de formato. |
| `./custodia test` con raíz y datos temporales | 267 pruebas superadas. Se reprodujeron los 100 s del turno de AC-001, con 10 s de copia, 60 s de agente, 15 s de comprobación, 5 s de repetición, 10 s de resto y dos intentos. AC-002 da 12, 33 y 15 s para eventos de una línea. También pasan los casos de uso repetido, cero explícito, falta de primer delta, solape, petición fuera de intervalo, excepción y petición tardía. |
| Ensayo independiente de `Stream` y `Activity` con reloj simulado | Se obtienen 12, 33 y 15 s si la red reparte una sola línea `data:` entre paquetes. Para el mismo primer delta repartido entre dos líneas `data:` del mismo evento, se registra `split_turns=0`. |
| Ensayo independiente de `gateway` con un servidor HTTP sintético en loopback | La pasarela entrega ambos eventos y registra una petición y 12 tokens de salida en cada variante. El desglose temporal solo se registra en la variante cuya información cabe en una línea `data:`. |
| Lectura del diff, `Office.claim`, `Office.execute`, `Office.check_delivery`, `Office._finishing`, `Office.finish`, `Activity` y `Stream` | Los intervalos externos usan el reloj monotónico y se registran en la reserva vigente. Las excepciones cierran los bloques medidos. Los bloqueos de repositorio y pasarela, el aislamiento de las copias y la persistencia existente conservan sus rutas. T001 guarda cifras efímeras y carece de nuevos campos de API. La medición adicional de fragmentos conserva el reloj de las velocidades previas. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/telemetry.py:323`, `core/telemetry.py:343` | SPEC-007-FR-002, SPEC-007-AC-002 | El primer delta útil se pierde cuando su JSON abarca varias líneas `data:` del mismo evento SSE. `Stream.feed` intenta analizar cada línea por separado y descarta las partes. Con el reloj de AC-002 y un delta útil a los 12 s de la petición, el turno queda sin desglose y pierde los 12, 33 y 15 s esperados. | Medir el primer delta a partir de las líneas `data:` reunidas por evento SSE, preservando la detección previa de velocidades. Añadir una regresión con metadatos y un delta útil que ocupe varias líneas del mismo evento. |

### Limitaciones

Las mediciones emplearon datos sintéticos y un motor simulado. La comprobación de API y navegador corresponde a T002 y T003. Estas limitaciones permiten evaluar T001.

- Veredicto: CHANGES_REQUESTED
