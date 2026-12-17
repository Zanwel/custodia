# Revisión · SPEC-009

## Ronda 1 · 2026-12-17

- Especificación: SPEC-009
- Alcance: T001, SPEC-009-FR-001, SPEC-009-FR-002, SPEC-009-AC-001 y SPEC-009-AC-002.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto del implementador.
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/index.md`, `specs/qa-policy.md`, `specs/009-capturas/{spec,plan,tasks,analysis,research,quickstart}.md`, `specs/009-capturas/contracts/capturas.md`, `specs/009-capturas/reviews/spec-review.md`, `docs/README.md`, `docs/development/{setup,testing}.md`, `docs/architecture/sandbox-and-security.md` y `docs/reference/agent-environment.md`.
- Commit revisado: 7efcd4d1e736

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log`, `git diff` y `git diff --check d495023..7efcd4d` | Se examinó el commit solicitado con árbol limpio y sin errores de formato. Se comprobó que la variable se fija bajo el tmpfs de cada ejecución, después de preparar las opciones del agente. El diff conserva los montajes, el perfil de permisos, la reparación de recibos, la detección de cambios de QA y los adjuntos. |
| `./custodia test` con raíz y datos temporales | 255 pruebas superadas. |
| `python3 -m unittest discover -s tests -p test_transport.py -k capture` con raíz y datos temporales | Dos pruebas superadas. El modelo simulado recibe el PNG y las ejecuciones separadas no comparten la ruta temporal. |
| Matriz independiente de `brief` y `nudge`, y lectura de la plantilla SDD | 24 combinaciones de DEV, FIX, vigilancia, QA ordinaria y auditoría, con y sin pantalla y visión. Todas conservan la pauta de diagnóstico y las referencias exigidas. El encargo reserva la copia auxiliar a QA visual o auditoría con pantalla y visión. La plantilla incluye una alternativa temporal fuera de Custodia. |
| Tres sesiones de OpenCode y tres comprobaciones en Bubblewrap con Xvfb temporal y modelo simulado en loopback | Cada sesión comprobó la pantalla con `xdpyinfo`, escribió el mismo nombre en el destino efímero y leyó los bytes por shell. La primera revisión y la auditoría recibieron el PNG exacto mediante `read` en la copia auxiliar. El acceso directo por `read` al temporal devolvió la denegación de `external_directory`. En el tercer caso, una lectura auxiliar de una ruta ausente hizo que el modelo simulado devolviera `FAIL` por falta de evidencia, conforme al encargo. |
| `copy_repository`, `changed_review_files`, comparación del índice, `git status --porcelain`, `checkpoint` y `git rev-list --objects --all` tras cada sesión | La copia auxiliar quedó solo en la revisión y se detectaron cero cambios en archivos seguidos. Cada gate empezó sin la imagen y pudo escribir y leer su propio contenido con el mismo nombre. El original y el gate quedaron sin PNG. El índice original, el HEAD y los objetos alcanzables se conservaron en cada vuelta. |

### Hallazgos

Sin hallazgos.

### Limitaciones

Se usó un PNG sintético en una pantalla Xvfb activa y respuestas programadas, sin ejecutar un producto ni inferencia real. La aceptación comprueba el transporte, las instrucciones y el aislamiento con el modelo simulado previsto. Estas limitaciones no impiden aprobar T001.

- Veredicto: APPROVED
