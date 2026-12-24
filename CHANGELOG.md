# Registro de cambios

Este registro resume el historial de Git de Custodia y solo recoge commits existentes. Para ver el detalle, ejecuta `git log --format='%h %ad %s' --date=short`.

La versión del producto sigue la [regla de versionado](specs/workflow.md#versionado). Las secciones retroactivas recogen las entregas ya integradas desde la publicación de `2.0.0`. `custodia update` distribuye el contenido de `origin/main`. Cada versión se publica también como [release de GitHub](https://github.com/Zanwel/custodia/releases) con su sección como notas, según la [guía de publicación](docs/development/release-process.md#releases-en-github).

## 3.3.3 · 2026-12-24

- Incremento: PATCH
- Especificaciones: SPEC-036

- [SPEC-036](specs/036-sin-instantaneas/spec.md) evita que `.local/agents` crezca sin límite. `631cc28` desactiva las instantáneas de archivos en las sesiones de OpenCode que lanza Custodia, aunque el proyecto las active. Custodia no las usa, y en los repositorios de más de 1 GiB cada revisión dejaba un almacén nuevo: 98,7 GB en un proyecto real. El OpenCode del usuario no cambia. El [diagnóstico](docs/guides/troubleshooting.md) explica cómo liberar el espacio de las sesiones anteriores.

## 3.3.2 · 2026-12-24

- Incremento: PATCH
- Especificaciones: SPEC-035

- [SPEC-035](specs/035-fallos-completos/spec.md) evita correcciones y suites largas repetidas. `cfab5fe` y `546c631` enumeran en el resumen de una comprobación fallida todas las pruebas de Playwright, Vitest o `unittest` que fallaron, sin contar las inestables, y conservan la lista tras relevos, pausas y reinicios. `8e278e3` deja de repetir tras la revisión una suite de 10 minutos o más con 5 fallos o más. Una comprobación cortada por 60 minutos sin salida o por la duración total pasa a corrección, y el límite total sube de 4 a 8 horas. `830edfa`, `df0bd79` y `838fa6b` aclaran en los encargos que Custodia solo ejecuta el comando de comprobación, y piden no entregar con una prueba rota por el cambio. `445c578` y `b44cf29` recuperan el aviso de tamaño tras compactar el repositorio y amplían el historial de 200 a 1000 eventos, con **Mostrar más** en Actividad. En un ensayo sintético con un modelo real, las sesiones correctas pasan de 4 de 5 a 25 de 25 al corregir una suite larga, y de 1 de 5 a 25 de 25 al cambiar un formato que rompe otra suite.

## 3.3.1 · 2026-12-23

- Incremento: PATCH
- Especificaciones: SPEC-034

- [SPEC-034](specs/034-entrega-con-suite-pendiente/spec.md) corrige un atasco de la 3.3.0: con una comprobación larga o de duración desconocida, un modelo podía terminar el trabajo y no entregarlo nunca. `b8f7043` aclara en el recibo que la ejecución pendiente de Custodia no impide entregar. `c2c18d5` cuenta como relevo sin avance el que solo retoca documentos o imágenes ya versionados, de modo que el tercero seguido abre una ronda de recuperación, y avisa de ello a la sesión siguiente. En un ensayo sintético con un modelo real, las sesiones que entregan pasan de 2 de 7 a 10 de 10.

## 3.3.0 · 2026-12-23

- Incremento: MINOR
- Especificaciones: SPEC-032, SPEC-033

- [SPEC-032](specs/032-revision-antes-de-comprobar/spec.md) reduce las esperas de los proyectos con suites largas. `5523b41` y `447bfa5` envían la entrega a QA sin esperar una comprobación que la última vez duró 10 minutos o más, y la ejecutan tras el dictamen favorable. Si falla, las entregas siguientes se comprueban antes. Un comando que se cuelga o no encuentra un programa pasa a corrección en lugar de repetir la revisión. `df15552` y `9ce57ca` explican en los encargos que Custodia ejecuta la suite completa, piden no trabajar mientras corre una suite larga y exigen que QA revise todo el criterio y cite todos los defectos. `abfd0af` deja de repetir en cada tarea el aviso de tamaño del repositorio y de anunciar al pausar una medición incompleta. `531a955` describe el orden nuevo en los README. El ahorro con un modelo real está por medir.
- [SPEC-033](specs/033-lectura-de-capturas/spec.md) permite al modelo local examinar sus capturas de diagnóstico. `7dd5248` deja que `read`, `glob` y `grep` de OpenCode lean `/tmp/custodia-capturas`, sin escribir en ella ni abrir otras rutas, y retira del encargo la copia en el proyecto.

## 3.2.2 · 2026-12-22

- Incremento: PATCH
- Especificaciones: SPEC-031

- [SPEC-031](specs/031-auditoria-general/spec.md) corrige los fallos hallados en una auditoría general. `5b00f91` muestra todas las tareas al pulsar **Todas** en la ficha, retira las acciones que el servidor rechaza y ajusta el contador de **Cola de trabajo** a su vista. `9a55842` permite que **Reintentar** continúe desde un commit hecho fuera de Custodia, retira las consultas de escalado en cola al desactivar el supervisor y pausa también los proyectos en ejecución cuando la política ante bloqueos es pausar los demás. `8a7701f` admite modelos con varias barras, como los de vLLM y LM Studio, y explica qué hito no tiene título en lugar de interrumpir la importación. `9dd13d2` y `fb25d37` atienden las revisiones.

## 3.2.1 · 2026-12-22

- Incremento: PATCH
- Especificaciones: SPEC-030

- [SPEC-030](specs/030-versiones-agrupadas/spec.md) agrupa en una versión las especificaciones que aún no se han publicado. `e5f3394` define cuándo comparten versión, sección del registro y release, y la suite acepta incrementos distintos en una sección si declara el mayor. `2c37c10` cambia el nombre de la copia histórica de las instrucciones de agentes en `borradores/`, para que ninguna herramienta la cargue como vigente, y actualiza las de SPEC-001. No cambia el comportamiento del supervisor ni del panel.

## 3.2.0 · 2026-12-22

- Incremento: MINOR
- Especificaciones: SPEC-029

- [SPEC-029](specs/029-panel-y-telemetria/spec.md) mejora el panel, las velocidades y la detección de agentes. `005a4aa` encuentra Claude Code, Codex, OpenCode y Node en sus carpetas de instalación habituales aunque el servicio arranque con un `PATH` antiguo, y distingue un agente ausente de uno sin sesión iniciada. `988810e` y `bfadedf` rechazan los ejecutables que otros usuarios puedan modificar. `a2bd077` mide Prefill y Decode en los últimos 2 segundos de cómputo con los tiempos que envía el servidor, y descarta las peticiones diminutas. `8c26cb4` permite pausar y reanudar el proyecto en pantalla desde **Resumen**, elegirlo y ver lo que está bloqueado. `dd315b0` ordena la ficha por lo pendiente y le añade un buscador, conserva el foco y los desplegables al refrescar, resume Telemetría en una fila por proyecto, agrupa Actividad por días y mejora el contraste. `ea12378`, `05ebb11`, `1ed3bee` y `03f396e` corrigen los fallos hallados en las revisiones. El comportamiento con NInfer y llama.cpp reales está por comprobar.

## 3.1.0 · 2026-12-22

- Incremento: MINOR
- Especificaciones: SPEC-028

- [SPEC-028](specs/028-creacion-guiada/spec.md) rediseña el alta de proyectos y la documentación que generan los agentes. `577e4d8` da al agente los límites del modelo local que implementará, un mapa del repositorio y el plan previo, y rechaza la documentación con huecos de decisión. `8241e31` permite ampliar un proyecto que ya existe sin perder las tareas aprobadas, cancelar la ampliación, repasar la documentación antes de importarla y medir el avance por hitos. `b288fdc` cambia el alta por un asistente con dos puntos de partida, **Proyecto nuevo** y **Ampliar un proyecto**, y muestra en la ficha lo que el agente ha supuesto. `16753f1` retira para siempre los identificadores de un plan manual sustituido y evita que un archivo especial del proyecto detenga el examen. El repaso añade una sesión del agente por documentación, que con Claude Code o Codex consume cuota.

## 3.0.0 · 2026-12-22

- Incremento: MAJOR
- Especificaciones: SPEC-027

- [SPEC-027](specs/027-internet-permanente/spec.md) mantiene siempre el acceso a Internet del modelo local. `a6eeffe` retira la opción **Internet y Context7 para OpenCode** del panel, de `motor.json` y de la acción `configure`, e indica la red en el encargo de documentación con OpenCode y al continuar una sesión. Es incompatible para quien la tuviera desactivada: sus sesiones locales vuelven a salir por el proxy, que solo alcanza sitios públicos. Las comprobaciones independientes siguen sin red.

## 2.10.1 · 2026-12-22

- Incremento: PATCH
- Especificaciones: SPEC-026

- [SPEC-026](specs/026-reloj-reciente/spec.md) corrige una prueba que fallaba en equipos recién arrancados, como los de la integración continua. `e440086` hace que el vigilante distinga la ausencia de esperas en segundo plano de cualquier instante del reloj. Los límites de una sesión en uso no cambian.

## 2.10.0 · 2026-12-22

- Incremento: MINOR
- Especificaciones: SPEC-025

- [SPEC-025](specs/025-comprobaciones-largas/spec.md) adapta Custodia a los proyectos con comprobaciones largas. `ca13674` deja de cortar una sesión mientras espera una herramienta que trabaja, con un máximo de 4 horas en segundo plano, y corta a los 15 minutos las que no consumen CPU. `bcb14c0` permite comprobaciones de hasta 4 horas si no pasan 60 minutos sin salida. `e6db69b` guarda el checkpoint antes de comprobar y conserva la evidencia de la comprobación superada. `ffd499b` evita repetir en una revisión ordinaria una comprobación de 10 minutos o más ya superada sobre el mismo commit en las últimas 24 horas, y `09f265f` avisa de ello al revisor. `9059053` precisa en el encargo qué herramientas alcanzan `/tmp` y pide usar sus nombres exactos.

## 2.9.3 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-024

- [SPEC-024](specs/024-pausa-proyectos-nuevos/spec.md) aclara en `AGENTS.md` la regla de pausa de los proyectos nuevos sin cambiar el producto. `8a8af69` la retira de «Ámbito», donde podía leerse como una restricción del trabajo de los agentes, y la añade a «Garantías del supervisor» con el significado del principio X.3 de la constitución.

## 2.9.2 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-023

- [SPEC-023](specs/023-gobierno-repositorio/spec.md) cierra las cinco decisiones de gobierno pendientes del roadmap sin cambiar el producto. `f8c7be2` declara la licencia MIT. `2ba0dbb` activa el aviso privado de vulnerabilidades de GitHub y actualiza la política de seguridad con las versiones con soporte. `35b4c19` define un procedimiento privado para los incidentes de conducta. `eecdf5b` excluye `CLAUDE.local.md` en `.gitignore`, registra que los perfiles de agentes no se versionan y deja el roadmap sin decisiones pendientes.

## 2.9.1 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-016

- [SPEC-016](specs/016-segunda-ronda-ensayo-qa/spec.md) cierra la segunda ronda del ensayo real de QA sin veredicto y sin cambiar la política de producción. Sus correcciones de las herramientas del ensayo entraron con 2.7.0. `202ba1e` registra la medición real: el piloto de presentabilidad cerró el ensayo antes de la matriz, con 6, 7 y 7 rechazos presentables de 12 por variante, por debajo de los dos tercios exigidos. `2af03b8` registra el resultado de la ronda sin clasificación humana.

## 2.9.0 · 2026-12-21

- Incremento: MINOR
- Especificaciones: SPEC-018

- [SPEC-018](specs/018-ensayo-real-adaptativo/spec.md) mide con el motor local si el razonamiento Adaptativo de tres niveles compensa frente a un nivel fijo, sin cambiar la política de producción. `81dc9ee` añade `tests/adaptive_trial.py`, que ejecuta los escenarios sencillo, de auditoría y exigente con Bajo fijo, Muy alto fijo y Adaptativo en copias independientes, con oráculos reservados. `7805fb8` y `7c17150` añaden los agregados por plan, la regla de decisión fijada antes de medir y la reanudación. `eccc021` y `cc380df` registran el ensayo real: Adaptativo tiene ventaja frente a Muy alto fijo y ninguna frente a Bajo fijo.

## 2.8.2 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-022

- [SPEC-022](specs/022-releases-github/spec.md) publica cada versión del registro como release de GitHub sin cambiar el producto. `17b87ab` añade `tests/release_notes.py`, que extrae las notas de una versión con enlaces absolutos y propone el commit de su etiqueta: el que verificó sus especificaciones o, en las versiones sin `spec.md`, el más reciente que cita su sección. `4efe8ac` añade la orden `publicar` y el flujo `.github/workflows/release.yml`, que crea o edita la release al recibir una etiqueta `vX.Y.Z` y marca la mayor versión como la más reciente. `237b2fc` lo documenta en las guías de publicación y de pruebas. `80af2cc` registra la publicación de las etiquetas y releases de `2.0.0` a `2.8.1`. `13e4f93` conserva los bloques de código en las notas y exige dígitos ASCII en las etiquetas.

## 2.8.1 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-019

- [SPEC-019](specs/019-integracion-continua/spec.md) añade integración continua sin cambiar el producto. `e505719` crea el flujo `.github/workflows/suite.yml`: en cada envío a `main` y en cada propuesta de cambio contra `main` ejecuta `./custodia test` con Python 3.11 y 3.14, Bubblewrap y OpenCode verificado por suma, comprueba la sintaxis del panel y recorre el panel en Chromium con Playwright instalado desde un archivo de bloqueo. `4a1c48c` corrige una prueba de `test_review_cost` que dependía de la pila del intérprete y fallaba en el ejecutor. `fb4370d` lo documenta en las guías de pruebas y de publicación.

## 2.8.0 · 2026-12-21

- Incremento: MINOR
- Especificaciones: SPEC-021

- [SPEC-021](specs/021-casos-qa-dificiles/spec.md) añade un conjunto difícil de casos de QA y su piloto, sin cambiar los casos A a F ni el ensayo existente. `2741671` crea las familias G a K en `tests/review_hard_cases.py`: dependencia entre archivos, regresión indirecta, recuperación tras una interrupción, pruebas propias que no cubren el criterio y una solución alternativa correcta, cada una con oráculo reservado. `6405fae` y `c8df441` separan la sesión de revisión del banco y crean `tests/hard_pilot.py`, que revisa dos veces cada entrega con la política de producción y aplica un criterio de saturación fijado antes de medir. `3562674` lo documenta en la guía de pruebas.

## 2.7.1 · 2026-12-21

- Incremento: PATCH
- Especificaciones: SPEC-020

- [SPEC-020](specs/020-vigencia-aprobaciones/spec.md) añade la comprobación de vigencia de las aprobaciones. `762e36d` y `2446097` crean `tests/vigencia.py`, una orden de solo lectura que lista, por cada revisión aprobada de las especificaciones activas, los commits posteriores que cambian su alcance, descartando lo que la política de QA declara no invalidante. `f2ad5a9` la integra en la trazabilidad y la convergencia del flujo, en la política de QA y en la guía de pruebas. `f412568` lee correctamente las rutas con tildes y espacios.

## 2.7.0 · 2026-12-21

- Incremento: MINOR
- Especificaciones: SPEC-017

- [SPEC-017](specs/017-adaptativo-tres-niveles/spec.md) amplía el razonamiento adaptativo a tres niveles. `385b906` pide Bajo, Alto o Muy alto por intento según el peso, el trabajo visual, los fallos, los rechazos y el tipo de revisión, explica el motivo en el panel y conserva la referencia histórica del ensayo de QA. `857ad25` mide por nivel solicitado los intentos, el tiempo, los tokens, los rechazos y el peso aprobado, y los muestra en el detalle del proyecto. `4f6d7ff` actualiza la guía del panel y el glosario.

Esta versión incluye también los commits técnicos de [SPEC-016](specs/016-segunda-ronda-ensayo-qa/spec.md) (`51e38a8`, `61ba3ef`, `5108af4`, `738e03b`, `948006e`), que corrigen las herramientas de prueba del ensayo de QA, y `610e0b5`, que documenta la clasificación y la decisión conservadora en la guía de pruebas, el registro de validación y el contrato del ensayo de SPEC-008. SPEC-016 sigue bloqueada y sin versión asignada: no cambia el comportamiento del producto.

## 2.6.0 · 2026-12-18

- Incremento: MINOR
- Especificaciones: SPEC-010

- [SPEC-010](specs/010-ensayo-real-revision/spec.md) añade el ejecutor del ensayo real de QA: `--local --run` en `tests/live_review.py`. Incluye los seis pares de casos con su oráculo reservado, la revisión y los planes completos con el `Office` real, la clasificación ciega por entrada estándar o provisional, el estado reanudable y el veredicto. Su primera ejecución completa se cerró sin veredicto porque la clasificación ciega resultó imposible con los recibos del motor.

## 2.5.5 · 2026-12-18

- Incremento: PATCH
- Especificaciones: SPEC-013

- [SPEC-013](specs/013-evidencia-live/spec.md) exige evidencia en las pruebas opcionales con inferencia. `5a789ab` acredita por separado el rechazo del revisor en `live-queue`, `2bc69fc` exige cuatro casos distintos ejecutados en `live` y `69c7aaf` distingue la causa de cada cierre incompleto.

## 2.5.4 · 2026-12-18

- Incremento: PATCH
- Especificaciones: SPEC-014

- [SPEC-014](specs/014-decision-ensayo-qa/spec.md) corrige la clasificación ciega y la decisión del banco de QA. `d1ab1b9` y `effacc8` ocultan las pistas del recibo y `1a3695a` compara las alternativas elegibles por calidad, tiempo y tokens con una regla reproducible, y publica la cobertura de tokens de los planes.

## 2.5.3 · 2026-12-18

- Incremento: PATCH
- Especificaciones: SPEC-015

- [SPEC-015](specs/015-validacion-versiones/spec.md) endurece la validación documental del registro. `cef93d0` rechaza los encabezados de versión visibles que no empiezan en la primera columna y exige la asignación histórica de SPEC-001, SPEC-002 y SPEC-003.

## 2.5.2 · 2026-12-18

- Incremento: PATCH
- Especificaciones: SPEC-012

- [SPEC-012](specs/012-disponibilidad-motor/spec.md) comprueba la ocupación del motor en las pruebas opcionales y el banco local. `6a56a6f` impide iniciar turnos con trabajo activo, en espera o sin métricas suficientes. `a84aced` rechaza respuestas HTTP con longitudes ambiguas.

## 2.5.1 · 2026-12-17

- Incremento: PATCH
- Especificaciones: SPEC-011

- [SPEC-011](specs/011-versionado/spec.md) establece la asignación de versiones por especificación, registra las versiones históricas y comprueba su coherencia. `c09196e` documenta la regla, `bd8dd2e` asigna las versiones retroactivas y `286b7f8` incorpora las comprobaciones.

## 2.5.0 · 2026-12-17

- Incremento: MINOR
- Especificaciones: SPEC-008

- [SPEC-008](specs/008-revision-eficiente/spec.md) afina la revisión independiente: `850019e` acota los motivos de rechazo, `b36fa34` evita contexto duplicado y notas de desarrollo heredadas, `56a3ed4` libera las copias temporales de QA en cuanto dejan de hacer falta y `afe9da1` añade un banco simulado para comparar esfuerzos de razonamiento. El ensayo con motor real no está implementado: queda en el borrador [SPEC-010](specs/010-ensayo-real-revision/spec.md).

## 2.4.0 · 2026-12-17

- Incremento: MINOR
- Especificaciones: SPEC-007

- [SPEC-007](specs/007-productividad/spec.md) mide tiempos y uso por turno, calcula el coste por aprobación y presenta los indicadores y la cobertura en Seguimiento. `d735d92` instrumenta los turnos, `810f9d6` guarda los acumulados y `0a087b2` incorpora la vista bilingüe.

## 2.3.0 · 2026-12-17

- Incremento: MINOR
- Especificaciones: SPEC-009

- [SPEC-009](specs/009-capturas/spec.md) incorpora un destino efímero para capturas y un diagnóstico Git por checkpoint. `a11d065` prepara el destino y `89be320` registra las imágenes versionadas.

## 2.2.2 · 2026-12-15

- Incremento: PATCH
- Especificaciones: SPEC-006

Rama `006-estabilidad-qa`, a partir de `506a9d2`.

- [SPEC-006](specs/006-estabilidad-qa/spec.md): estabilidad de las revisiones de QA, a raíz de una noche en la que 21 revisiones seguidas se descartaron.
  - `9874f87` Clasifica las diferencias de la copia de QA y `b70b700` conserva el dictamen cuando solo cambia documentos o imágenes. `a114310` Conserva el final de las rutas largas en el evento del descarte.
  - `8374886` El encargo de QA prohíbe modificar archivos versionados y las rutas descartadas llegan a la revisión siguiente.
  - `3fc9950` Al tercer descarte seguido de la misma entrega la tarea se bloquea sin rondas de recuperación. `0605f27` Desbloquear y Reanudar vacían la nota del bloqueo.
  - `b4c5580` Las copias de revisión y comprobación llevan un `.git` superficial si el almacén supera 1 GiB. `1d4b603` Con índice dividido usa la copia completa y copia `info/attributes`.
  - `ad351fe` Aviso informativo del crecimiento del repositorio gestionado. `6b2dfd7` Tolera un estado mal formado y precisa qué checkpoints se miden.
  - `92f9de0` Auditoría final: el tercer descarte conserva en el historial el dictamen perdido, los dos umbrales de crecimiento avisan por separado y una medición fallida no pierde el checkpoint.

## 2.2.1 · 2026-12-15

- Incremento: PATCH
- Especificaciones: SPEC-005

Rama `005-sdd-foundation`, a partir de `b15dae7`.

- `1509bca` Traslada las propuestas de `docs/propuestas/` a `specs/`, que pasan a ser SPEC-001 a SPEC-004.
- [SPEC-005](specs/005-sdd-foundation/spec.md): adopción del desarrollo dirigido por especificaciones para el propio Custodia.
  - `4ad0447` La constitución 1.0.0 pasa a `specs/constitution.md`.
  - Flujo de trabajo, política de QA, Definition of Ready, Definition of Done, plantillas, índice de especificaciones y roadmap en `specs/`.
  - `docs/` se reorganiza por responsabilidades, con referencia, arquitectura, integraciones, guías de desarrollo, ADR y este registro.
  - `tests/test_docs.py` comprueba los enlaces, el índice de `docs/`, la sincronía de los README y los artefactos SDD.

## 2.2.0 · 2026-12-14

- Incremento: MINOR
- Especificaciones: SPEC-002, SPEC-003

- `b15dae7` Mejora la recuperación y la integridad de las revisiones de QA. Incluye [SPEC-002](specs/002-recuperacion-qa/spec/overview.md) y [SPEC-003](specs/003-integridad-y-continuidad/spec/overview.md).

## 2.1.0 · 2026-12-13

- Incremento: MINOR
- Especificaciones: SPEC-001

- `6041679` Añade `custodia update` para actualizar desde `main` sin interrumpir sesiones.
- `05f96f1` Documenta los permisos de Git y revisa las guías de Custodia.
- `e9d24eb` Añade el razonamiento adaptativo y el relevo seguro para la inferencia local de [SPEC-001](specs/001-razonamiento-adaptativo/spec/overview.md).

## 2.0.0 · 2026-12-13

- `065e121` Publica Custodia 2.0.0 con supervisión local, revisión independiente y panel bilingüe.
