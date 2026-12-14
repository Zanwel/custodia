# Revisión · SPEC-005

## Ronda 1 · 2026-12-15

- Especificación: SPEC-005
- Alcance: T012 — Completar el índice de docs/, los ADR, los archivos de comunidad y los README (commit de tarea f72a99c6a2f3)
- Fecha: 2026-12-15
- Revisor: subagente de OpenCode con contexto nuevo, revisor QA independiente (no participó en el trabajo revisado)
- Modelo: nemotron-3.5-super-vl-free
- Documentos evaluados: docs/README.md, docs/adr/README.md, docs/adr/0000-template.md, CONTRIBUTING.md, CHANGELOG.md, SECURITY.md, CODE_OF_CONDUCT.md, README.md, README.en.md y specs/005-sdd-foundation/tasks.md, en la versión del commit revisado
- Commit revisado: 3d7b4594136c

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | 3d7b4594136c, rama 005-sdd-foundation, árbol de trabajo limpio |
| `./custodia test` | 202 pruebas OK en ~31 s, incluidas las de tests/test_docs.py (enlaces, anclas, rutas retiradas, índice de docs/, ADR, sincronía de README, formatos, trazabilidad y evidencia de commits) |
| `git log --format='%h %ad %s' --date=short` | los 7 SHA citados en CHANGELOG.md (1509bca, b15dae7, 6041679, 05f96f1, e9d24eb, 065e121, 4ad0447) existen y sus asuntos coinciden con el historial |
| Lectura de docs/ vs índice | cada Markdown de docs/ (excepto los privados excluidos) está enlazado desde docs/README.md; docs/adr/README.md enlaza la plantilla 0000 y declara que no hay ADR |
| ADR: plantilla, campos, apartados, estados | docs/adr/0000-template.md tiene Identificador, Fecha, Estado, Especificaciones relacionadas y los apartados Contexto, Decisión, Alternativas, Justificación, Consecuencias, Riesgos; docs/adr/README.md enumera PROPOSED, ACCEPTED, SUPERSEDED y DEPRECATED con conservación y sucesor |
| SECURITY.md frente a la realidad del repositorio | declara que no hay canal privado ni aviso privado de GitHub, explica cómo solicitar uno sin detalles públicos; corroborado por specs/roadmap.md (canal de vulnerabilidades y de conducta como decisiones pendientes del responsable) |
| Datos privados | ningún archivo de la tarea publica credenciales, tokens, correos, rutas personales, identificadores de sesión ni datos de .local/ |
| Cambios fuera de alcance | solo Markdown, README, archivos de comunidad y tasks.md; core/, web/, custodia, pyproject.toml y .gitignore intactos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos en esta ronda. | — |

### Limitaciones

- La afirmación de SECURITY.md sobre el aviso privado de GitHub desactivado no se puede verificar desde el repositorio; specs/roadmap.md la registra como el estado real y la decisión está en manos del responsable, por lo que se toma como la evidencia disponible. No bloquea.
- No se comprobó en navegador (principio VIII.3 de la constitución): la tarea no modifica web/.
- No se leyeron .local/ ni archivos ignorados por Git; no se consumieron cuotas externas.

- Veredicto: APPROVED
