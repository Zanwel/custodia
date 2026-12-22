# Revisión · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T003, asistente de alta, ficha del proyecto, ayuda del panel y sus recorridos en navegador
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/028-creacion-guiada/spec.md`, `plan.md`, `tasks.md`, `data-model.md`; `web/app.js`, `web/style.css`, `tests/panel_creation.py`, `tests/panel_creation.cjs`, `.github/workflows/suite.yml`
- Commit revisado: b288fdc248b9

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git diff --stat b288fdc HEAD` | HEAD es `cb10ad56ea41`, árbol limpio. Solo cambia `tasks.md` respecto al commit revisado |
| Los 24 módulos `tests/test_*.py`, en procesos simultáneos con datos temporales propios (equivale al descubrimiento de `./custodia test`) | 687 pruebas, 1 omitida, 0 fallos |
| `node --check web/app.js` | Correcto |
| `panel_creation.check` en Chromium, `es` y `en` a 320, 360, 390 y 1280 px | Las ocho combinaciones pasan |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` | Pasa en los dos idiomas y los cuatro anchos |
| Lectura del diff de `b288fdc` y de `inspect`, `create`, `extend`, `discard`, `prepare` y `progress` en `core/office.py` | Los campos que envía el panel coinciden con la API. Los textos dinámicos nuevos se escapan o se asignan con `textContent` |
| Sondeo propio en Chromium con datos sintéticos: examinar una ruta con enlace simbólico | El error solo aparece en `#toast`, tapado por el diálogo modal. `.err` y `#inspection` quedan vacíos (R1-01) |
| Sondeo propio: cancelar una ampliación con un commit ajeno posterior | El rechazo solo aparece en `#toast`. El diálogo de confirmación sigue abierto sin ningún mensaje (R1-01) |
| Sondeo propio: carpeta con cambios pendientes y casilla sin marcar; cambio de ruta tras examinar | No avanza. Al cambiar la ruta desaparecen el examen y las casillas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `web/app.js:1546` (botón Examinar), `web/app.js:1583` (confirmación de la cancelación), `web/style.css:1054` | SPEC-028-FR-018, SPEC-028-FR-006, constitución VIII.3 | Regresión: antes, un error de **Examinar** se escribía en `#inspection`. Ahora llega al `catch` general, que lo muestra con `toast`. El diálogo abierto con `showModal` está en la capa superior, así que el aviso queda detrás del fondo difuminado y no se lee: pulsar **Examinar** con una ruta no admitida (enlace, carpeta oculta, carpeta ya gestionada) no produce respuesta visible. Lo mismo ocurre en la acción nueva **Cancelar ampliación** cuando Custodia la rechaza, por ejemplo por commits ajenos: el usuario no sabe por qué no pasa nada. Con **Siguiente** el error del examen sí se muestra | Mostrar ambos errores dentro del diálogo (en `.err` o `#inspection`) y cubrir los dos casos en `tests/panel_creation.cjs` |
| R1-02 | LOW | `web/app.js:578-579` | SPEC-028-FR-016 | En `taskGroups`, toda tarea sin hito aparece bajo el título **Cierre**. `custodia-sdd/1` admite tareas sin `milestone` en especificaciones importadas o en el plan previo, de modo que trabajo pendiente normal se presenta como cierre | Reservar **Cierre** para la auditoría y dar al resto un título neutro, como «Sin hito» |
| R1-03 | LOW | `web/app.js:1294-1295`, `web/app.js:1350` | SPEC-028-FR-002 | Una carpeta existente que solo tiene notas o recursos se documenta como proyecto nuevo, pero el único camino con agente para elegirla es **Ampliar un proyecto** y **Otra carpeta…**. El asistente pregunta «¿Qué quieres añadir?» y ofrece **Documentar la ampliación**, aunque el examen ya indica que no hay código y la ficha dirá **Proyecto nuevo** | Adaptar los textos cuando `survey.code` es 0, o avisar de que se tratará como proyecto nuevo |
| R1-04 | LOW | `web/app.js:1546-1553` | SPEC-028-NFR-004 | El botón **Examinar** se desactiva mientras consulta y el foco pasa a `body`. Quien usa el teclado pierde la posición dentro del diálogo | Devolver el foco al botón o al campo de la ruta al terminar |

Criterios del alcance: SPEC-028-AC-001, AC-016, AC-017, AC-018, AC-022, AC-023 y AC-026 se cumplen en lo comprobado. De SPEC-028-AC-019 se ha comprobado la ayuda del panel en los dos idiomas. La guía, la referencia y los README corresponden a T004.

### Limitaciones

- No se ha ejecutado `./custodia test` en secuencia, sino todos sus módulos en paralelo. No bloquea.
- El trabajo de CI modificado no se ha ejecutado: solo se ha leído. No bloquea.
- Los agentes fueron simulados. No se hizo inferencia real ni se consumieron cuotas externas.
- Solo se ha probado Chromium. No se han repetido las mutaciones del panel que declara el mensaje del commit.
- Los mensajes de error del servidor aparecen en español también con el panel en inglés. Es un comportamiento anterior a T003.
- Fuera del alcance de T003: una carpeta que es un worktree de Git (`.git` es un archivo) se anuncia como «sin Git» y el alta falla al escribir en `.git/info`. Procede de `inspect`, `prepare` y `exclude`, no del asistente. Conviene anotarlo en el roadmap.

- Veredicto: CHANGES_REQUESTED
