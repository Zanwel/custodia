# Revisión · SPEC-035 · T004

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T004, con FR-010, FR-011, FR-012, NFR-001, AC-008, AC-009 y AC-010 en la parte que corresponde a la tarea. Commit de la tarea: 445c578c5369
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/035-fallos-completos/` (`spec.md`, `plan.md` y `tasks.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/office.py`, `web/app.js`, `web/style.css`, `tests/test_qa_copies.py`, `tests/test_productivity.py`, `tests/panel_overview.py`, `tests/panel_overview.cjs`, `docs/architecture/orchestration.md`, `docs/architecture/frontend.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/guides/troubleshooting.md` y `docs/development/validation.md`
- Commit revisado: 38432452c394

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `38432452c394` y árbol limpio. Desde 445c578c5369 solo cambian campos administrativos de `tasks.md`. Los recorridos y las variantes se ejecutaron en un worktree temporal del commit |
| `./custodia test` | 814 pruebas, 0 fallos |
| AC-008 y FR-010. Nueve secuencias propias de mediciones simuladas | Con una referencia de 12 GiB, el almacén baja a 1 GiB, no avisa con 2048 MiB y avisa con 2049. Tras bajar de 3000 a 2100 MiB y volver a 3000, no se repite. También son correctas una bajada a 0, a 1,5 GiB y en varias fases, una medición igual a la referencia y un proyecto sin referencia. La referencia nueva se conserva al recargar el estado |
| FR-010 con un almacén real, umbrales reducidos y `git gc` entre dos turnos | El almacén pasa de 656 a 152 KiB. El turno siguiente mide 312, baja la referencia a ese valor sin avisar, y el aviso vuelve al crecer otro escalón |
| AC-009. Historial | Tras 1001 eventos quedan los 1000 más recientes, en orden |
| AC-009. `tests/panel_overview.py` en Chromium, a 320, 360, 390 y 1280 px y en los dos idiomas | Correcto en los ocho casos |
| AC-009. Recorrido propio a 390 y 1280 px, en los dos idiomas, con dos proyectos de 1000 eventos | Muestra 200 y añade 200 en cada pulsación hasta los 2000, en orden. Con 399 errores, la segunda página añade 199 y el botón desaparece. Al activarlo con el teclado, el foco pasa al primer evento añadido, que ocupa el lugar del botón, sin mover la página. Un evento nuevo, el sondeo automático y el cambio de idioma conservan los mostrados. Sin errores de consola ni desbordamiento |
| Capturas del final de la lista a 390 px en tema claro y a 1280 px en oscuro | El botón ocupa el ancho de la tarjeta, con el foco visible |
| `tests/panel_reasoning.py` y `tests/panel_creation.py` en Chromium | Correctos en los ocho casos de cada uno |
| 16 variantes defectuosas del código de la tarea: ocho de `core/office.py` y ocho de `web/app.js` | Las pruebas detectan 15. La otra es equivalente: calcular el aviso con la referencia ya rebajada no cambia el resultado |
| Seguridad. Eventos con etiquetas HTML | Se muestran como texto. El botón solo cambia la vista y no envía ninguna acción |
| Rendimiento | Un proyecto con 1000 eventos ocupa 200 kB con textos de 150 caracteres y 470 kB con el máximo de 420. Guardar dos proyectos completos tarda 5 ms, copiar el estado de 20, 13 ms, y pintar 2000 eventos, unos 120 ms |
| AC-010 y NFR-001. Diff de la tarea y usos de `events` | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración. Los demás usos de `events` admiten 1000 elementos |
| FR-012. Documentación | Cinco documentos describen los comportamientos nuevos, y los resultados del registro de validación coinciden con los obtenidos. Una definición quedó sin actualizar (R1-01) |
| `python3 tests/vigencia.py` | Los candidatos son los que explica 38432452c394. El diff de 445c578c5369 no toca el comportamiento que cubren T001, T002 y T003 |
| Privacidad del diff y de los mensajes de los commits | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `docs/architecture/state-and-persistence.md:27` | SPEC-035-FR-012 | La tabla de campos define `growth_total` como los bytes del almacén «en el último aviso de tamaño total». Desde esta tarea también puede ser una medición posterior y menor, sin aviso. `orchestration.md` lo explica bien, así que los dos documentos no coinciden. No impide aprobar porque el comportamiento sí está documentado | Añadir a esa fila que el valor baja si una medición posterior es menor |
| R1-02 | LOW | `core/office.py:72` | Calidad del código | `EVENTS` está entre `GROWTH_TOTAL` y `GROWTH_STEP` y separa las constantes del aviso de tamaño | Colocarla antes o después de ese grupo |
| R1-03 | LOW | `web/app.js:1760` | SPEC-035-FR-011 | Pulsar el filtro que ya está activo recoge la lista ampliada a 200, aunque el punto 21 de `plan.md` solo lo prevé al cambiar de filtro. El comentario «Pulsar el filtro activo no cambia el HTML» deja de ser cierto en Actividad | Restablecer `depth` solo si el filtro cambia, o aceptarlo y corregir el comentario |

### Limitaciones

- Los tamaños de 1 a 12 GiB se probaron con mediciones simuladas, y el almacén real, con umbrales reducidos. No bloquea la aceptación, porque la decisión solo depende del número medido.
- Los recorridos usan Chromium. No se probaron otros navegadores. No bloquea la aceptación.
- Una búsqueda de texto en `docs/` mostró dos líneas de un informe que Git ignora. La búsqueda leyó el archivo, pero su contenido no se usó en la revisión.

- Veredicto: APPROVED
