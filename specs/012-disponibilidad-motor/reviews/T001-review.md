# Revisión · SPEC-012

## Ronda 1 · 2026-12-18

- Especificación: SPEC-012
- Alcance: T001, implementación `6a56a6f09026`, los cinco requisitos y AC-001 a AC-005
- Fecha: 2026-12-18
- Revisor: subagente de Codex con contexto nuevo
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/index.md`, `specs/012-disponibilidad-motor/` (especificación, plan, tareas, investigación, análisis, lista y revisión de diseño), `specs/008-revision-eficiente/contracts/ensayo.md`, `docs/development/setup.md`, `docs/development/testing.md`, `docs/development/validation.md`, `docs/development/coding-standards.md`, `README.md` y `README.en.md`
- Commit revisado: 9be2edb68da8

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -15 --oneline`, `git diff --check 44d0d85 HEAD` y lectura del diff | Commit solicitado, árbol limpio al comenzar y sin errores de formato. Los cambios de implementación se limitan a T001. |
| `python3 -m unittest discover -s tests -p test_live_engine.py` y `python3 -m unittest discover -s tests -p test_review_cost.py` | Pasaron 9 y 45 pruebas. Las tres entradas rechazan actividad y cola con respuestas válidas. AC-003 distingue bloqueos, modelo ausente y ejecutor pendiente. |
| Servidor de loopback con retraso de 1,05 s en métricas | Las tres entradas salieron con código 1 por ocupación desconocida. Solo hubo GET al catálogo y a métricas. Ambos informes conservaron sus bytes. |
| Servidor de loopback con dos longitudes distintas para la respuesta de métricas | Reproduje R1-01. En `live` se llamó una vez al doble de `Office.execute` tras dos consultas al catálogo y dos a métricas. En `LiveOffice` se alcanzó el doble de `Office.claim` al reanudar. El banco anunció condiciones correctas y salió por falta de ejecutor. |
| AC-004 y AC-005, lectura de los tres scripts y de los bloqueos, reserva y cierre de `Office` | Con respuestas válidas, la transición de libre a ocupado impidió iniciar los turnos. Las pruebas comprobaron el bloqueo durante un turno simulado y la liberación al salir y tras una excepción. La consulta de métricas usa loopback fijo y no sigue redirecciones. |
| `python3 tests/live_review.py --simulate`, repetición con eventos de socket prohibidos y comparación con `git show 44d0d85:tests/live_review.py` ejecutado con `--simulate` | Código 0 e idéntico SHA-256 de la salida en las tres ejecuciones. |
| `./custodia test` | Pasaron las 368 pruebas. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `tests/live_engine.py:76-82` | SPEC-012-FR-002, SPEC-012-AC-001 y SPEC-012-AC-002 | Con dos cabeceras `Content-Length` de 31 y 60 y el cuerpo `llamacpp:requests_processing 0\nllamacpp:requests_deferred 1\n`, la biblioteca lee solo los 31 primeros bytes y deja `response.length` en cero. La sonda declara libre el motor sin leer la cola y permite el turno pese a que la respuesta es ambigua. | Comprobar la validez y coherencia de las cabeceras que delimitan el cuerpo antes de aceptar un cero. Ante longitudes contradictorias devolver ocupación desconocida. Añadir una regresión con el servidor simulado que compruebe el cierre sin reserva ni sustitución del informe. |

### Limitaciones

Usé únicamente datos, hogar y raíz temporales, dobles y servicios simulados. No consulté el motor del operador ni ejecuté inferencia real. Esta restricción es compatible con T001. El hallazgo R1-01 bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED
