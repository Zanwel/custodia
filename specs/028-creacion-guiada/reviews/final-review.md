# Revisión · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: auditoría final de la especificación completa, con el código integrado desde 3bb8d3c
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/028-creacion-guiada/` (spec, plan, tasks, data-model, analysis y revisiones de tarea), el diff `3bb8d3c..5c676262ef0a` de `core/`, `web/`, `CHANGELOG.md` y las especificaciones, y `tests/test_extend.py` en parte
- Commit revisado: 5c676262ef0a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | HEAD es el commit revisado y el árbol estaba limpio antes de este informe. `main` es antecesor |
| `./custodia test` en secuencia, con datos temporales | 687 pruebas, 1 omitida y 0 fallos |
| Los 24 módulos de `tests/` en procesos simultáneos | Todos correctos |
| `node --check web/app.js` | Correcto |
| `panel_creation.check` en Chromium, `es` y `en` a 320, 360, 390 y 1280 px | Las ocho combinaciones pasan |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` | Pasa |
| `python3 tests/vigencia.py` | Código 1 con candidatos en T001, T003, T004 y la revisión de especificación. El mensaje de `5c67626` explica cada uno y las explicaciones concuerdan con los archivos candidatos |
| Diff de `core/net.py`, `core/sandbox.py` y `core/agents.py` | Sin cambios. `core/authoring.py` solo importa la biblioteca estándar (NFR-006, AC-025) |
| Diff de `core/spec.py` | `validate`, `fingerprints` y `SCHEMA` no cambian (NFR-001, AC-020) |
| Versión | Incremento MINOR de 3.0.0 a 3.1.0, igual en la cabecera, el registro, `VERSION` y Configuración |
| Sonda: dos ampliaciones seguidas de un plan manual con T001 y T002 completadas | Falla la segunda. Ver R1-01 |
| Sonda: FIFO llamado `package.json` en un proyecto gestionado y `inspect` por `id` | La acción no vuelve y el bloqueo global queda tomado. Ver R1-02 |

Requisitos: FR-001 a FR-019, FR-021, FR-022 y NFR-001 a NFR-006 quedan satisfechos en lo comprobado, con la observación R1-03 sobre FR-018. FR-020 se cumple en la primera ampliación de un plan manual y se incumple en las siguientes (R1-01).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/office.py:1519`, `core/authoring.py:376`, `core/authoring.py:491` | SPEC-028-FR-020 | Los identificadores de un plan manual solo se reservan durante la ampliación que lo sustituye. Después pasan a `p["history"]`, que ni `extend`, ni `kept`, ni `free` consultan. Sonda: plan manual con T001 y T002 completadas, primera ampliación importada con T003 y segunda ampliación que añade una tarea T001. Custodia la valida sin problemas, la importa como pendiente y el historial conserva otra T001. El encargo de la segunda no menciona los identificadores del historial. El requisito dice que no se reutilizan | Reservar en toda ampliación posterior los identificadores de `p["history"]`: rechazarlos en `kept` y tenerlos en cuenta al calcular el primer libre del encargo. Añadir la prueba con dos ampliaciones |
| R1-02 | MEDIUM | `core/authoring.py:169`, `core/spec.py:45-55` | Principios III.4 y V.1 | `survey` abre `package.json` con `safe_read`, que no usa `O_NONBLOCK`: si es un FIFO, `open` espera sin plazo. Git no muestra los FIFO, así que el árbol parece limpio. `inspect` llama a `survey` con el bloqueo global tomado, de modo que el panel y el planificador quedan detenidos hasta reiniciar. `create` y `document` llaman a la misma función. Un agente del proyecto gestionado puede crear ese FIFO, porque su contenido no es de confianza. Es una lectura que añade esta especificación | Abrir con `O_NONBLOCK` en `safe_read` (la comprobación de archivo regular ya rechaza el FIFO) y añadir una prueba con un `package.json` que sea un FIFO |
| R1-03 | LOW | `web/app.js:1346`, `web/app.js:1358`, `core/office.py:1342` | SPEC-028-FR-018 | Con una carpeta vacía y sin Git, el asistente exige marcar **Inicializar Git en la carpeta**, aunque `prepare` no la necesita en una carpeta vacía. Solo se ha comprobado leyendo el código | Pedir la casilla solo si la carpeta tiene contenido, o aceptar la deuda |

Sin hallazgos CRITICAL. R1-01 impide aprobar porque incumple un requisito MUST.

### Limitaciones

- No se usaron agentes reales ni inferencia, así que no se midió la eficacia del encargo ni del repaso. No bloquea.
- Solo se probó Chromium. El trabajo de CI no se ejecutó. No bloquea.
- La documentación se contrastó sobre todo mediante la revisión de T004 y el diff posterior `59b3db2`. No se releyó entera. No bloquea.
- Las huellas siguen cortando una sección en una almohadilla dentro de un bloque de código, y el ejemplo de tarea del encargo contiene una. Es una limitación declarada en el alcance y en el roadmap. No bloquea.
- No existe `quickstart.md`. No bloquea.

- Veredicto: CHANGES_REQUESTED
