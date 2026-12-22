# Revisión · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T005, hallazgos R1-01, R1-02 y R1-03 de la auditoría final
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/028-creacion-guiada/` (spec, tasks, data-model y auditoría final) y el diff de 16753f1: `core/`, `web/app.js`, `tests/` y `docs/`
- Commit revisado: 16753f1efb67

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | HEAD es 744fb5d, que sobre el commit revisado solo cambia `tasks.md`. Árbol limpio antes de este informe |
| Los 24 módulos `tests/test_*.py` en procesos simultáneos, con datos temporales distintos (equivale a `./custodia test`) | 690 pruebas, 1 omitida y 0 fallos |
| `node --check web/app.js` | Correcto |
| `panel_creation.check` en Chromium, `es` y `en` a 320, 360, 390 y 1280 px | Las ocho combinaciones pasan, incluida la carpeta vacía |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` | Las ocho combinaciones pasan |
| Mutaciones en una copia temporal: quitar la comprobación de los identificadores retirados, su copia a `doc`, su guardado, el guardado de los pendientes, su retirada tras una importación fallida y su cuenta en el primer libre | Las pruebas fallan en los seis casos |
| Mutaciones: quitar `O_NONBLOCK`, fijar `empty` en falso y quitar `!seen.empty` del panel | Las pruebas, o el recorrido del panel, fallan en los tres casos |
| Sonda: `authoring.survey` con un FIFO llamado `package.json` | Vuelve sin bloquearse |
| Sonda: `authoring.survey` con una carpeta llamada `package.json` | `IsADirectoryError`. Ver R1-02 |
| `python3 tests/vigencia.py` | Código 1: candidatos en T001 a T004 y en la revisión de especificación, y auditoría final sin aprobación vigente |

Criterios: AC-026 y FR-020 quedan satisfechos, también en la segunda ampliación y las siguientes. AC-018 y FR-018 quedan satisfechos: solo se pide inicializar Git si la carpeta tiene contenido, con la misma condición que aplica `prepare`. NFR-003 no se ve afectado: los identificadores retirados que llegan al encargo están limitados por `TASK_ID`. Los tres hallazgos de la auditoría final están corregidos.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/architecture/state-and-persistence.md:18` | SPEC-028-FR-019 | El cambio deja la frase «guarda los hitos del plan importado `history`, las tareas completadas…»: se perdió la conjunción y no hay coma, así que `history` parece formar parte del plan importado | Escribir «importado, `history`, …» |
| R1-02 | LOW | `core/spec.py:45-52`, `core/authoring.py:169` | Principio III.4 | `safe_read` lanza `IsADirectoryError` ante una carpeta, porque `os.fdopen` falla antes de la comprobación de archivo regular. `survey` no captura ese error, así que un repositorio con una carpeta llamada `package.json` hace fallar su examen. No bloquea ni compromete datos, el caso es muy improbable y `safe_read` ya se comportaba así antes de T005 | Comprobar el tipo con `os.fstat` antes de `os.fdopen`, o capturar `OSError`, y añadir la prueba. Puede quedar como deuda |

Sin hallazgos CRITICAL, HIGH ni MEDIUM.

### Limitaciones

- No se usaron agentes reales ni inferencia. No bloquea.
- Solo se probó Chromium. No bloquea.
- Un FIFO llamado `.gitignore` sigue reteniendo las órdenes de Git hasta su plazo de 90 segundos. `inspect` ya ejecutaba `git status` antes de esta especificación, así que no se atribuye a T005. No bloquea.
- Las candidaturas de vigencia que provoca 16753f1 en T001 a T004 y en la revisión de especificación (por `data-model.md`) las debe explicar el coordinador en la nueva auditoría final. Lo revisado aquí de esos cambios no altera requisitos ni criterios. No bloquea.

- Veredicto: APPROVED
