# Revisión · SPEC-029

## Ronda 1 · 2026-12-22

- Especificación: SPEC-029
- Alcance: la especificación completa, tareas T001 a T004 y versión 3.2.0; diff `c6f07a48ec71..8a159a057678`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: constitución, flujo de trabajo, política de QA, Definition of Done, `spec.md`, `plan.md`, `tasks.md`, `research.md`, `analysis.md`, la lista de requisitos, las cinco revisiones anteriores, el código, las pruebas y la documentación del diff
- Commit revisado: 8a159a057678760d7ecbf415eb4592c9ad74f0fc

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | El commit indicado, sin cambios antes de escribir este informe |
| Suite completa, los 26 módulos de `tests/test_*.py` en procesos simultáneos con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales y distintos | 719 pruebas, 1 omitida, sin fallos. Equivale a `./custodia test` repartido por módulos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_reasoning` y `panel_creation` en Chromium, a 320, 360, 390 y 1280 px, en español e inglés | Las 24 ejecuciones pasan |
| Capturas propias con datos sintéticos de Resumen, ficha, Telemetría, Cola, Configuración y Actividad, a 1280 px en claro y a 390 px en oscuro, sin errores de consola | Revisadas las de Resumen, ficha a 390 px, Telemetría a 1280 px, Configuración a 390 px y Cola a 1280 px: coherentes con los requisitos y con la auditoría. `docs/panel.png` usa datos sintéticos |
| Nombre accesible de los selectores de la cabecera a 390 px | «En pantalla» y «Proyecto» se conservan con la etiqueta oculta |
| `dependencies()` desde el worktree con el `PATH` reducido al del sistema | Encuentra `claude`, `codex`, `node` y `opencode` instalados en la cuenta, sin ejecutarlos |
| Sonda de `Stream.stats` sin tiempos del servidor y de `Meter` con una sola petición diminuta | Confirman R1-01 y R1-02 |
| `python3 tests/vigencia.py` | T004 vigente. En T001 a T003 los candidatos son archivos compartidos y cambios revisados en las tareas siguientes. En la especificación, ver R1-04. Se comparte la conclusión de que las aprobaciones se conservan |
| Búsqueda de rutas personales, correos, claves e identificadores de sesión en el diff y en los mensajes de commit | Sin coincidencias |

### Requisitos MUST

| Requisito | Resultado y base |
| --- | --- |
| FR-001 | Cumplido. `common.tool`, `places`, `private`; `tests/test_tools.py` |
| FR-002 | Cumplido. `Office` al arrancar y en `refresh`, `agent_mounts` e `isolated` en cada sesión, `doctor` con `dependencies()` |
| FR-003 | Cumplido. `agentState` en Configuración, asistente y **Documentar**; recorrido |
| FR-004 | Cumplido. `mainAction`, `begun` en `resume` e `import_docs`; las sesiones de documentación no suman `stats.sessions`; recorrido y `tests/test_extend.py` |
| FR-005 | Cumplido. `onScreen` y selector en la cabecera; recorrido |
| FR-006 | Cumplido. `alerts` y `needsEngine`; recorrido |
| FR-007 | Cumplido. `Speed` y `Meter._live`; `tests/test_speed.py` |
| FR-008 | Cumplido. `Gateway.answer` y `Tunnel.plain`; la interrupción se comprueba al registrar el segundo socket |
| FR-009 | Cumplido en las lecturas del servidor y de `/metrics`. Desviación de un token en el límite sin tiempos (R1-01), que no afecta a AC-009 |
| FR-010 | Cumplido. `Meter._average`, `Activity.count` y `projectReport` |
| FR-011 | Cumplido. `Stream.stats` y `useful_delta` |
| FR-012 | Cumplido. `fresh`, `age`, `phase` y su presentación; recorrido y capturas |
| FR-013 | Cumplido. `Meter.sample` y `snapshot`, gráfica con huecos |
| FR-015 a FR-018 | Cumplidos. `taskGroups`, `sift`, `swap`, `projectReport` y `timeline`; recorrido |
| FR-019 | Cumplido. A-01 a A-12 resueltos según el código, el recorrido y las capturas |
| NFR-001, NFR-002 | Cumplidos. Recorridos en los cuatro anchos y dos idiomas, con medición de contraste en los dos temas |
| NFR-003 | Cumplido. Sin cambios en `core/httpd.py` ni `core/net.py`; el `PATH` de `isolated` y el turno único no cambian; la búsqueda no añade montajes generales |
| NFR-004 | Cumplido. Los campos de estado solo se añaden y los acumulados antiguos se leen. Ver R1-03 sobre valores nulos en la telemetría |

FR-014 (SHOULD) está cumplido: `fitScales` y AC-014 en el recorrido.

### Definition of Done

| # | Resultado |
| --- | --- |
| 1 | Cumplido, según la tabla anterior |
| 2 | Cumplido. T001 a T004 en `[x]` con última ronda `APPROVED` |
| 3 y 4 | Cumplidos. Suite y recorridos sin fallos; revisado el diff completo de `core/` y `web/` |
| 5 | Cumplido. Ningún CRITICAL ni HIGH abierto |
| 6 | Cumplido. Principios III y IV: loopback y validaciones sin cambios, datos dinámicos nuevos con `esc()`, montajes sin ampliar |
| 7 | Cumplido. Cambios aditivos; ver R1-03 |
| 8 | Cumplido. `docs/`, ambos README y `CHANGELOG.md` describen el comportamiento |
| 9 | Este informe |
| 10 y 11 | Cumplidos. Órdenes reproducidas y commits citados presentes |
| 12 | Cumplido. Límites en el registro de validación y abajo |
| 13 | Cumplido. MINOR, 3.2.0 en la cabecera, `VERSION`, Configuración y `CHANGELOG.md` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/telemetry.py:672` | SPEC-029-FR-009, FR-011 | Sin tiempos del servidor, el mínimo de 16 se aplica a los `completion - 1` tokens posteriores al primero: una respuesta de 16 tokens no da lectura de Decode, aunque FR-009 dice «al menos 16 de salida». Con 17 sí la da. El efecto es de un token en el límite | Aplicar el mínimo al total generado o precisar en FR-009 que sin tiempos cuentan los posteriores. Se puede aceptar como deuda |
| R1-02 | LOW | `core/telemetry.py:473`, `web/app.js:1136` | SPEC-029-FR-009, FR-012 | Si todas las peticiones del período son menores que los mínimos y no hay `/metrics`, `source` queda nulo y **Telemetría** dice que el servidor no publica tiempos por petición, aunque sí los envía. Los recuentos de tokens de esas peticiones tampoco se muestran en los contadores del motor. Es poco frecuente, porque la primera petición de una sesión suele superar los 256 tokens | Distinguir «sin lecturas representativas todavía» de «el servidor no da tiempos», por ejemplo con `request_count` |
| R1-03 | LOW | `core/telemetry.py:493`, `specs/029-panel-y-telemetria/spec.md:149` | SPEC-029-NFR-004, VII.1 | Con `/metrics`, `now` y `peak` pueden ser nulos donde antes eran 0, y `history` admite nulos. Compatibilidad dice que `now` conserva su significado y no menciona estos nulos ni el campo `target`; solo el plan recoge `history` y `target`. El único consumidor encontrado es el panel, que los trata | Anotarlo en Compatibilidad y en `docs/architecture/telemetry.md` |
| R1-04 | LOW | Mensaje del commit `8a159a0` | IX.1, IX.3 | La explicación de vigencia dice «No cambian requisitos ni criterios», pero el texto de FR-001 ganó «Fuera del `PATH`» después de aprobar la especificación. `spec.md` sí lo registra y justifica, y la propia revisión aprobada ofreció ese ajuste (R2-02), así que la conservación de la aprobación es correcta | Indicar el cambio de FR-001 en el commit que registre este resultado, sin reescribir el historial |

Los cuatro hallazgos pueden quedar como deuda: ninguno incumple un criterio de aceptación ni compromete una garantía. Las revisiones anteriores no dejan hallazgos pendientes.

### Limitaciones

- No se ha probado con NInfer ni llama.cpp reales, ni con sesiones de Claude Code, Codex u OpenCode: no se ha consumido inferencia ni cuota. Los eventos del servidor se simulan según lo descrito en `research.md`, sin contrastar de nuevo con el código de llama.cpp. No bloquea: es optativo (VIII.5) y la repetición sin campos cubre el rechazo.
- No se han repetido las órdenes `--version` de los agentes dentro del aislamiento que cita el registro de validación, ni la medición de coste por fragmento.
- El criterio de éxito sobre la instalación del responsable solo se ha comprobado en la búsqueda de ejecutables, sin actualizar ni reiniciar el servicio.
- La suite se ejecutó por módulos y no con la orden única. Antes de enlazar este informe en `specs/index.md`, `tests/test_docs.py` puede señalarlo.

- Veredicto: APPROVED
