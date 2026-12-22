# Revisión · SPEC-028 · T002

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T002
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, data-model, tasks y la revisión de T001), core/office.py, core/authoring.py, core/spec.py, tests/test_extend.py, tests/test_authoring.py, tests/test_audit.py y tests/test_core.py
- Commit revisado: 8241e3147c6b

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | HEAD es 9e1c890, que sobre el commit revisado solo cambia tasks.md. Árbol limpio antes de escribir este informe |
| Todos los módulos de `tests/` en procesos simultáneos, con datos temporales | 24 módulos correctos: 683 pruebas, 1 omitida y 0 fallos |
| `git show 8241e31` sobre `core/` y `tests/` | Leído completo. `core/net.py`, `core/sandbox.py`, `core/agents.py` y las huellas no cambian |
| Lectura de `extend`, `discard`, `import_docs`, `document`, `finish_docs`, `claim` y `project_action` | El ciclo de dos pasadas coincide con la tabla del apartado 5 del plan. `/work/.git` se monta en solo lectura, así que el agente no puede crear commits que `discard` confunda con ajenos |
| Sonda: ampliar un proyecto de vigilancia cuyo repositorio tiene un manifiesto válido con T001 marcada como hecha | Falla. Ver R1-01 |
| Sonda: `extend` en un proyecto SDD bloqueado, terminado, en pausa, en cola y en ejecución, e importación desde bloqueado | Se acepta y se rechaza como indica AC-003. El proyecto bloqueado queda en pausa |
| Sonda: documentación ya validada y sin los campos nuevos, recargada, releída y reanudada | Sin errores (AC-024) |
| Observaciones R2-01, R2-02 y R2-03 de T001 | Resueltas: `spec.lines` no repite búsquedas de cierre inútiles, `OPEN` trata las frases citadas y la aclaración figura en `spec.md` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:1512-1519` (`Office.extend`) | SPEC-028-FR-010, SPEC-028-FR-012, AC-010, AC-012 y caso límite del manifiesto de otra instalación | `extend` calcula el plan previo solo si el modo es `spec`. Un proyecto de vigilancia cuyo repositorio tiene un manifiesto válido queda sin `base`: el encargo no incluye `PLAN EXISTENTE` ni los identificadores libres, las reglas de huecos se aplican a todas las tareas antiguas (13 problemas en la sonda, uno o más por cada una), y `"done": true` ya presente se rechaza con la orden de retirarlo. Si el agente obedece, el trabajo hecho vuelve como pendiente al importar. `create` con agente sobre la misma carpeta sí conserva el plan previo y adopta las marcas. La aclaración que permite ignorar el manifiesto se limita al plan manual | En el modo de vigilancia, calcular `base = authoring.baseline(work)` y, si existe, adoptar sus marcas al importar (`adopt`). Añadir una prueba de ampliación de un proyecto de vigilancia con manifiesto válido y una tarea marcada |
| R1-02 | LOW | `core/office.py:1295-1313` (`Office.inspect`) | SPEC-028-FR-018, principio V | `inspect` por `id` admite proyectos con una sesión en curso y ejecuta `git status`, que puede tomar `index.lock` para refrescar el índice. Si coincide con el `git add` de un punto de control, este fallaría. No se ha reproducido: la ventana es muy corta | Usar `git --no-optional-locks status` en `inspect`, o rechazar los proyectos ocupados |
| R1-03 | LOW | `tests/test_extend.py` | SPEC-028-AC-003, AC-024, principio VIII | Los estados aceptados de `extend` solo se prueban con un plan manual, la documentación antigua ya validada no se prueba y tampoco el paso de bloqueado a pausa. Las sondas confirman que el código cumple | Añadir esos casos a las pruebas |

No hay hallazgos CRITICAL ni MEDIUM. R1-01 impide aprobar: incumple un requisito MUST en una de las entradas que admite `extend`. El resto de los criterios del alcance se cumple en lo que corresponde a `core/`.

### Limitaciones

- La parte de panel de AC-016, AC-017 y AC-018 corresponde a T003. Aquí solo se han comprobado los datos que entrega el servidor. No bloquea.
- No se usaron agentes reales ni inferencia. No bloquea.
- Ruff no está disponible en este entorno. No bloquea.
- No se repitieron las mutaciones que menciona el mensaje del commit. No bloquea.

- Veredicto: CHANGES_REQUESTED
