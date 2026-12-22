# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T003, controlar el proyecto y leer los medidores
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` (spec, plan, tasks, research), diff del commit, `web/app.js`, `web/style.css`, `core/office.py`, `core/telemetry.py`, `core/legacy.py`, pruebas y documentación afectada
- Commit revisado: 8c26cb425516043d7fe96bb6b3cd0bbcd4dfb76a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | 1d4f903, que solo registra la solicitud; árbol limpio antes de escribir este informe |
| Suite completa, todos los `tests/test_*.py` en procesos simultáneos con datos temporales (equivale a `./custodia test`) | Falla una prueba, `test_docs.test_specs`, por el campo «Commit revisado» de la ronda 1 de `T002-review.md`. El resto pasa, 1 omitida |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, 320, 360, 390 y 1280 px en `es` y `en` | Las 24 combinaciones terminan con código 0 |
| Sonda en navegador: acción de control que responde 400, con el foco en el botón | El aviso muestra el motivo y el foco acaba en `body` (R1-03) |
| Sonda en navegador: pico de 2000 tok/s y después cambio de modelo con la acción `configure` | El tope de Decode sigue en 3000 sin ninguna lectura del modelo nuevo (R1-02) |
| Sonda en navegador: fase `prefill` con una medida anterior no viva de 4200 tok/s | Cifra atenuada con «Leyendo» y sin antigüedad en medidor, fila y nombre accesible (R1-01) |
| Sonda en navegador: proyecto con estado `blocked` en fase de documentación | Ningún aviso (R1-04) |
| Sonda en navegador: media ponderada y media antigua en `projectReport` | 2500 y 50, como piden AC-010 y FR-010 |
| Capturas de Resumen a 1280, 390 y 320 px, en claro y oscuro, con aviso y lecturas pasadas | Sin desbordes ni errores de consola; lectura legible sobre la tarjeta |

### Criterios

| Criterio | Resultado |
| --- | --- |
| AC-004 | Cumplido para los estados probados; matiz en supervisores externos completados (R1-05) |
| AC-005 | Cumplido |
| AC-006 | Cumplido en el escenario del criterio; queda el caso de R1-04 |
| AC-010 | Cumplido, comprobado con una sonda: el recorrido no cubre la media en el panel |
| AC-012 | Cumplido en su escenario; FR-012 no se cumple durante una fase con una medida anterior (R1-01) |
| AC-013 (parte visible) | Cumplido |
| AC-014 | Cumplido; la conservación y el reinicio de la escala de FR-014 fallan por la ruta real (R1-02) |
| AC-020 (NFR-001) | Cumplido. La comprobación de contraste, foco y nombres (NFR-002) corresponde a T004 y no se ha evaluado |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `web/app.js:912` (`moment`), `:957`, `:1005` | SPEC-029-FR-012 | Cuando la fase en curso coincide con el medidor, `moment()` devuelve «Leyendo» o «Escribiendo» aunque la cifra sea una medida anterior no viva. Se muestra atenuada y sin antigüedad en el medidor, en la fila del proyecto, en la tabla de sesiones y en el nombre accesible. Ocurre al empezar cada fase antes de su primera lectura y, con un servidor sin progreso, durante toda la lectura de la entrada. | Si la cifra no es viva, mostrar también su antigüedad además de la fase, y cubrir el caso en el recorrido. |
| R1-02 | MEDIUM | `web/app.js:895` (`fitScales`); `tests/panel_overview.cjs` (`reset`) | SPEC-029-FR-014 | Al cambiar de servidor o de modelo, `fitScales` vacía los picos al ver la configuración nueva, pero los vuelve a sembrar con la `T` anterior, que conserva el pico del motor viejo hasta la siguiente consulta, y en Configuración no se consulta. La escala del motor viejo queda fijada para el nuevo hasta recargar. La prueba no lo detecta porque fuerza `peaksFor` a mano en lugar de cambiar el motor. | Descartar `T` al cambiar de motor, o identificar en la telemetría el período que se mide, y probarlo cambiando la configuración. |
| R1-03 | MEDIUM | `web/app.js:1715`, `:1739` | SPEC-029, escenarios de error | Si la acción de control falla, el botón se rehabilita con `b.disabled = false` y no recupera el foco: queda en `body`. Afecta a Pausar, Reanudar, Poner en cola, Reintentar, Detener y lanzar o detener un supervisor. La especificación pide que el botón recupere el foco. | Usar `release(b)`, como en las demás ramas, y añadir una prueba con una acción rechazada. |
| R1-04 | LOW | `web/app.js:532` (`alerts`); `core/office.py` (`extend`) | SPEC-029-FR-006 | Ampliar un proyecto bloqueado conserva `status = blocked` con `stage = docs`, y `alerts()` excluye toda la fase de documentación: ese proyecto bloqueado no tiene aviso. Se clasifica LOW porque el panel lo presenta como en documentación hasta que se importa o se cancela la ampliación. | Avisar también en ese caso, o registrar en las aclaraciones que no cuenta como bloqueado. |
| R1-05 | LOW | `web/app.js:489` | SPEC-029-FR-004 | Un supervisor externo con estado `done` muestra **Lanzar supervisor** en Resumen, aunque FR-004 dice que un proyecto completado no muestra acción. El plan conserva el comportamiento anterior de la ficha, pero Resumen antes no ofrecía acción a los externos. | Ocultarla si está completado, o precisar la excepción en las aclaraciones. |
| R1-06 | LOW | `web/app.js:974` (`speedLabel`), `:1022` | SPEC-029-FR-012 | Una lectura viva de otra aplicación, sin fase, se etiqueta «Última medición · hace 1 s» en **Telemetría**, como si hubiera terminado. | Distinguir la lectura viva de la última medida cuando `fresh` es cierto. |
| R1-07 | LOW | `docs/architecture/frontend.md:36`; `docs/architecture/reasoning.md:3` | SPEC-029-FR-004 | La tabla dice que un completado con tareas nuevas ofrece **Poner en cola**, pero `append` lo pasa a pausa sin retirar `begun`, así que ofrece **Reanudar**. `reasoning.md` sigue indicando **Poner en cola** para continuar tras pausar. | Corregir ambos textos. |

### Limitaciones

- No se ha probado con un motor real: la telemetría del panel se simula. No bloquea.
- Los módulos de la suite se ejecutaron por separado y en paralelo, no con la orden `./custodia test`.
- El fallo de `test_docs.test_specs` procede del informe de T002 y es ajeno a los archivos de T003. Debe resolverse antes de cerrar la tarea (VIII.2).

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-029
- Alcance: T003, controlar el proyecto y leer los medidores
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code, el mismo de la ronda 1
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/029-panel-y-telemetria/` (spec, plan, tasks), diff de la corrección, `web/app.js`, `web/style.css`, `core/telemetry.py`, pruebas y documentación afectada, junto con 8c26cb425516
- Commit revisado: 05ebb11db59ded8f2e77c57d1c74c00ca47e4016

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | e2ab45d, que solo registra la solicitud; árbol limpio antes de añadir esta ronda |
| Suite completa, todos los `tests/test_*.py` en procesos simultáneos con datos temporales (equivale a `./custodia test`) | 718 pruebas, 1 omitida, 0 fallos, incluida `test_docs` |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation`, 320, 360, 390 y 1280 px en `es` y `en` | Las 24 combinaciones terminan con código 0 |
| Sondas de la ronda 1 en navegador, repetidas | El foco vuelve al botón rechazado; el tope de Decode vuelve a 600 al cambiar de modelo; la medida anterior muestra fase y antigüedad; la lectura de otra aplicación figura como «Midiendo ahora»; el proyecto bloqueado en ampliación tiene aviso |
| Sonda de solapes en los medidores con antigüedad de 23 h 59 min y topes de cinco cifras, a 1280 y 320 px | Solape leve en los medidores pequeños (R2-01); ninguno en los grandes |

### Estado de los hallazgos anteriores

| Id | Estado | Evidencia |
| --- | --- | --- |
| R1-01 | Corregido | La fase y la antigüedad se muestran aparte en el medidor, la fila y el nombre accesible; cubierto por el recorrido |
| R1-02 | Corregido | La escala se asocia a `target` de la telemetría; comprobado con la acción `configure` real y con el recorrido |
| R1-03 | Corregido | Las tres ramas usan `release(b)`; prueba con una acción rechazada |
| R1-04 | Corregido | `alerts()` ya no excluye la fase de documentación; cubierto por el recorrido |
| R1-05 | Corregido | Resumen no ofrece acción a un externo terminado; la ficha permite relanzarlo |
| R1-06 | Corregido | Etiqueta «Midiendo ahora» para una lectura viva sin fase |
| R1-07 | Corregido | `frontend.md` y `reasoning.md` describen el comportamiento |

### Criterios

| Criterio | Resultado |
| --- | --- |
| AC-004, AC-005, AC-006, AC-010, AC-012, AC-013 (parte visible), AC-014 | Cumplidos |
| AC-020 (NFR-001) | Cumplido. La comprobación de contraste, foco y nombres (NFR-002) corresponde a T004 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `web/app.js:944`; `web/style.css:1673` | SPEC-029-FR-012 | En los medidores pequeños, una antigüedad larga («hace 23 h 59 min», «23 h 59 min ago») se solapa unos píxeles con un tope de cinco cifras. Caso extremo, aceptable como deuda o a resolver en T004. | Acortar la antigüedad en el medidor pequeño o dejarle más espacio. |
| R2-02 | LOW | `core/telemetry.py:458`; `specs/029-panel-y-telemetria/plan.md:87` | Convenciones de código, trazabilidad | La línea nueva mide 148 caracteres, por encima de los 108 de las convenciones. El campo `target` está documentado en `telemetry.md`, pero no en las interfaces del plan. | Partir la línea y anotar el campo, sin que bloquee la aprobación. |

### Limitaciones

- No se ha probado con un motor real: la telemetría del panel se simula. No bloquea.
- Los módulos de la suite se ejecutaron por separado y en paralelo, no con la orden `./custodia test`.

- Veredicto: APPROVED
