# Pruebas

## Cómo reproducir las pruebas

Desde la raíz del repositorio, con Python 3.11 o posterior, Git, Bubblewrap y OpenCode disponibles, ejecuta las siguientes órdenes.

```bash
./custodia --help
./custodia test
```

La suite usa repositorios temporales, agentes simulados y servidores en loopback. Las pruebas de transporte ejecutan OpenCode instalado contra un modelo simulado. No necesitas iniciar un motor de inferencia ni autorizar consultas a agentes de nube.

Si dispones de Ubuntu y quieres incluir la prueba opcional de pantalla virtual, ejecuta `./custodia display` y repite la suite. Esta orden descarga paquetes y extrae Xvfb en `.local/x11`. Para comprobar también la sintaxis de la interfaz, usa `node --check web/app.js` con Node instalado.

## Integración continua

El flujo [Suite](../../.github/workflows/suite.yml) de GitHub Actions se ejecuta en cada envío a `main`, en cada propuesta de cambio contra `main` y a petición manual. Las ramas de trabajo no lo ejecutan por sí solas. Usa permisos de solo lectura, ningún secreto y acciones fijadas por commit.

| Trabajo | Qué comprueba |
| --- | --- |
| Suite (Python 3.11 y 3.14) | `./custodia test` con datos y raíz temporales y el historial completo, después de instalar Git, Bubblewrap y OpenCode con su suma. Python 3.11 es la versión mínima admitida y 3.14 la del entorno de desarrollo. Falla si falta una herramienta o si Bubblewrap no puede crear un espacio de nombres. Comprueba también `node --check web/app.js` |
| Recorrido del panel en Chromium | Solo si pasa la suite. Instala Playwright con `npm ci` desde [.github/ci/package-lock.json](../../.github/ci/package-lock.json) y recorre el panel en español e inglés a 320, 360, 390 y 1280 px |

El flujo omite la prueba de pantalla virtual, las pruebas con inferencia real, los ensayos con el motor y `python3 tests/vigencia.py`. Chromium se descarga con la versión que fija Playwright, sin suma propia: es una desviación aceptada en [SPEC-019](../../specs/019-integracion-continua/spec.md).

Consulta el resultado en la pestaña de comprobaciones de la propuesta de cambio, en la pestaña Actions o con `gh run list --branch RAMA`. `gh run view ID --log-failed` muestra los pasos que fallaron. Para reproducir un fallo en local, ejecuta las mismas órdenes:

```bash
d=$(mktemp -d)
CUSTODIA_DATA=$d/data CUSTODIA_ROOT=$d/root ./custodia test
node --check web/app.js
mkdir -p "$d/playwright" && cp .github/ci/package.json .github/ci/package-lock.json "$d/playwright/"
npm ci --prefix "$d/playwright" --ignore-scripts --no-audit --no-fund
(cd "$d/playwright" && npx --no-install playwright install chromium)
NODE_PATH=$d/playwright/node_modules PYTHONPATH=. python3 tests/panel_reasoning.py
NODE_PATH=$d/playwright/node_modules PYTHONPATH=. python3 tests/panel_creation.py
NODE_PATH=$d/playwright/node_modules PYTHONPATH=. python3 tests/panel_overview.py
```

Repite la suite con la versión de Python del trabajo que falló, por ejemplo con `uv python install 3.11`. El ejecutor tiene más pila que un equipo con `ulimit -s` de 8 MiB: si una prueba solo falla allí, prueba con `ulimit -s unlimited`.

## Cobertura

| Área | Comprobaciones | Pruebas |
| --- | --- | --- |
| Planes y especificaciones | Validación de manifiestos, referencias, dependencias, adopción, cambios en criterios y nueva auditoría | [Contrato](../../tests/test_core.py) y [regresiones](../../tests/test_audit.py) |
| Ejecución | Bloqueos entre procesos, turnos, revisión independiente, reintentos, checkpoints e interrupciones | [Ciclo de trabajo](../../tests/test_core.py) |
| Recuperación de QA | Repetición aislada, diagnósticos, rondas, vigilancia sin comando, límites de salida con motor simulado y bloqueo al tercer descarte seguido | [Recuperación](../../tests/test_qa_recovery.py) y [transporte](../../tests/test_transport.py) |
| Integridad y continuidad | Cambios versionados en QA y su clasificación, dictamen conservado con cambios de seguimiento, encargo de QA, adjuntos por intento, relevo tras checkpoint y reparación de recibo después de reiniciar | [Sesiones](../../tests/test_session_integrity.py) y [transporte](../../tests/test_transport.py) |
| Comprobaciones largas | Esperas en segundo plano, CPU de las herramientas, límites de una comprobación, evidencia ligada al checkpoint y su reutilización en QA | [Evidencia y reutilización](../../tests/test_long_checks.py), [vigilancia y límites](../../tests/test_core.py) y [transporte](../../tests/test_transport.py) |
| Revisión antes de comprobar | Orden entre QA y una comprobación larga, duración recordada, fallo previo y comprobación sin resultado con Bubblewrap | [Orden y clasificación](../../tests/test_review_first.py) |
| Copias y crecimiento | `.git` superficial de las copias de QA, su recurso a la copia completa y el aviso de crecimiento del repositorio | [Copias](../../tests/test_qa_copies.py) |
| Actualización | Avance directo, cambios locales, ramas divergentes, datos privados, sesiones activas y reinicio del servicio | [Actualización entre clones temporales](../../tests/test_update.py) |
| Panel | Restricciones de la API local, edición de tareas, orden visible y cierre de documentación | [Acciones y concurrencia](../../tests/test_audit.py) |
| Documentación y ampliaciones | Encargo, huecos de decisión, repaso, conservación del plan, cancelación e hitos | [Encargo y comprobación](../../tests/test_authoring.py), [ciclo](../../tests/test_extend.py) y [recorrido del asistente](../../tests/panel_creation.cjs) |
| Agentes | Búsqueda fuera del `PATH`, permisos y montajes resultantes. Perfiles de prueba, cambios de proveedor, instrucciones de corrección, cuotas y bloqueos | [Búsqueda](../../tests/test_tools.py) y [regresiones de agentes](../../tests/test_audit.py) |
| Red | Filtros de destino, proxy, acceso permanente del modelo local, perfil sin red de las pruebas y pasarela de Context7 | [Red](../../tests/test_net.py) |
| Velocidades | Ventanas, fases, peticiones pequeñas, medias, `/metrics` y servidores que rechazan los campos opcionales | [Medición](../../tests/test_speed.py) |
| Inferencia | Cancelación antes y durante la respuesta, descarte de peticiones pendientes, razonamiento, separación de motores y sesiones sin instantáneas | [Transporte](../../tests/test_transport.py) |
| Razonamiento adaptativo | Esfuerzo por intento, compatibilidad, relevo, persistencia y cobertura | [Política y medición](../../tests/test_reasoning.py) y [panel](../../tests/panel_reasoning.cjs) |
| Revisión eficiente | Pauta de rechazo, contexto sin duplicados, liberación de copias y banco de comparación de esfuerzos con puntuación ciega | [Sesiones](../../tests/test_session_integrity.py), [copias](../../tests/test_qa_copies.py) y [banco](../../tests/test_review_cost.py) |

## Notas de versión

`python3 tests/release_notes.py` extrae las notas de una versión del registro, propone el commit de cada etiqueta y publica las releases, como explica la [guía de publicación](release-process.md#releases-en-github). Sus [pruebas](../../tests/test_release_notes.py) usan repositorios temporales con versiones verificadas, reabiertas, con varias especificaciones, citadas y sin commit determinable, y comprueban la historia real cuando el clon está completo. Las [pruebas del flujo](../../tests/test_release_workflow.py) leen `.github/workflows/release.yml` y ejecutan la publicación con un `gh` simulado.

## Vigencia de las aprobaciones

`python3 tests/vigencia.py` lista las aprobaciones de las especificaciones activas que tienen commits posteriores en su alcance. Es de solo lectura, no forma parte de `./custodia test` y su uso, sus resultados y sus códigos están en la [trazabilidad del flujo](../../specs/workflow.md#trazabilidad). Sus [pruebas](../../tests/test_vigencia.py) usan repositorios temporales con cambios administrativos, editoriales, de versionado, carpetas, borrados, renombrados, fusiones y errores.

## Validar las capturas y el historial

El [recorrido de SPEC-009](../../specs/009-capturas/quickstart.md) compara dos repositorios sintéticos. Los generadores se ejecutan en Bubblewrap. Comprueba los blobs alcanzables y el evento de cada checkpoint. La prueba `ImageCheckpoints` cubre además el recuento de contenido compartido y los errores de medición. El [transporte](../../tests/test_transport.py) verifica con el OpenCode instalado que un modelo con visión recibe las capturas de su carpeta temporal, que no puede escribir en ella con las herramientas de archivos y que las rutas vecinas siguen denegadas.

## Comparar esfuerzos de razonamiento en QA

El [banco de SPEC-008](../../tests/live_review.py) conserva como «vigente» la política histórica de 2.6.0 para comparar esa referencia, Alto uniforme y una candidata por riesgo que pide Alto con peso 5 o más, carácter visual o dos vueltas a corrección. Es una herramienta de pruebas: no cambia la CLI ni la política de producción. Exige exactamente una opción y termina con código 0 si el ensayo es correcto, incluso sin ventaja, 1 si se cierra sin recomendación y 2 si se usa mal.

```bash
PYTHONPATH=. python3 tests/live_review.py --simulate
```

La simulación usa datos prefijados y reloj inyectado, sin motor ni red. Publica por separado, por variante y ronda y por variante, fase y caso, detecciones, falsos OK, rechazos injustificados y sin fundamento, inconclusas, tiempo, cobertura de tokens, coste por peso correcto y gasto total. La recomendación solo sale de los resultados contrastados con el oráculo y de la clasificación ciega de cada rechazo presentable. Una persona independiente, sin conocer la variante, marca cada FAIL mostrado como «reproducido», «sin fundamento» o «invalidar». Sin clasificación completa, con un perfil ausente o incompatible, con cobertura desigual o incompleta, con un dictamen desconocido o con un rechazo reproducido sobre un control correcto, el ensayo se cierra sin recomendación. La cobertura completa exige los casos A a F con ambos controles, tres repeticiones por combinación, al menos tres rondas de referencia y los planes manual y SDD. Se descarta cualquier variante que empeore un contador de errores, reduzca las detecciones de un caso o reduzca el peso correcto. La calidad solo cuenta como ventaja si mejora cada medida con margen (más detecciones y menos falsos OK) sin empeorar ninguna. Solo se recomienda una variante con ventaja en dos de cada tres rondas y confirmada en una ronda de casos nuevos. Una recomendación orienta una decisión y no activa nada.

Cuando varias alternativas superan a la vigente, el banco las compara entre sí, ronda a ronda y con la de casos nuevos. Prefiere la que en ninguna ronda pierda detecciones por caso, aumente falsos OK, rechazos injustificados o sin fundamento ni inconclusas, ni reduzca el peso correcto, y mejore alguna medida. Si cada una gana en alguna medida conserva la vigente e indica las medidas en conflicto. Solo con calidad idéntica elige el menor tiempo activo de los planes por peso correcto y, con empate, los tokens por peso, que exigen un uso válido en todos los planes de ambas alternativas. Un empate completo, un cociente indefinido o una ausencia de tokens que impida comparar conservan la vigente. Las sumas son exactas y la elección no depende del orden. El informe publica la cobertura de tokens de las revisiones y de los planes con numerador y denominador, y una línea «decisión» con el criterio decisivo. Los tokens deben ser enteros no negativos y un cero es un dato conocido. Sin ronda de casos nuevos, la simulación lo declara como su límite y el ensayo real como requisito incumplido.

La [segunda ronda](../../specs/016-segunda-ronda-ensayo-qa/spec.md) pide una frase por campo. El recibo canónico toma la primera frase de Criterio, Pasos, Esperado y Observado. La vista descarta segmentos sin etiqueta o con pistas de política, modelo, sesión o coste. Conserva datos funcionales reconocibles como límites y plazos. Exige Criterio y Pasos con contenido. El estilo y las expresiones funcionales aún pueden dar pistas.

Un rechazo que no se puede presentar queda como inconcluso en el denominador, también en controles correctos. La persona recibe solo los presentables. El [contrato del ensayo](../../specs/008-revision-eficiente/contracts/ensayo.md) fija las proporciones mínimas, la comparación por ternas y el veto a adoptar una alternativa con evidencia incompleta.

`--local` comprueba las condiciones del ensayo y se cierra sin recomendación y sin ejecutar nada. Las condiciones son: `HOME`, datos y raíz definidos y dentro del directorio temporal del sistema, un perfil que no sea un enlace con un único proveedor de loopback y los niveles Bajo y Alto, un `motor.json` adaptativo con `auto` desactivado cuyo modelo y servidor coincidan con el perfil y que supere la validación de Custodia, que `providers.OPENCODE` apunte a ese perfil, y que el motor anuncie el modelo y supere la [comprobación de disponibilidad](#disponibilidad-del-motor). Los niveles Bajo y Alto los resuelve el propio Custodia a partir del perfil.

### Ejecución y reanudación del ensayo de QA

`--local --run` consume horas de motor. Requiere autorización expresa, motor libre y una persona independiente disponible. Seguir la [guía manual](../../specs/016-segunda-ronda-ensayo-qa/quickstart.md) con datos temporales, un solo carril, sin Internet ni nube. El ensayo reserva el motor durante la medición y lo libera para la clasificación humana.

1. El piloto temporal mide una revisión por variante y un plan manual. Si la proyección de las mediciones restantes, incluido el piloto de viabilidad, supera `--budget-hours` (72 por defecto), termina sin veredicto.
2. El segundo piloto comprueba la presentabilidad en 36 revisiones de entregas defectuosas. Un fallo del filtro detiene el ensayo antes de la matriz. Los pilotos no puntúan.
3. La matriz incluye 360 revisiones (hasta 45 minutos cada una) y 24 planes manuales y SDD (hasta cuatro horas por plan). Hay tres rondas de tres repeticiones y una con casos nuevos, rotando variantes y alternando controles en las seis familias. El oráculo queda fuera del alcance del agente. Se comprueba de nuevo la presentabilidad antes de mostrar los rechazos.
4. Sin respuestas, el banco indica los recibos pendientes y sale con código 1. Para reanudar, repetir la orden con el mismo entorno y el lote completo por entrada estándar. Una respuesta ausente, vacía, inválida o sobrante interrumpe la clasificación. Si la vista cambia, se descarta el lote anterior y se solicita uno nuevo. No se repiten mediciones guardadas. La opción `--classifier provisional` usa una sesión local separada. Su resultado es informativo y no citable.

El banco sustituye temporalmente la decisión y los contadores adaptativos dentro de su proceso de prueba. Sus resultados no evalúan la nueva política de tres niveles.

El archivo privado `ensayo-estado.json` conserva la configuración fija, el piloto temporal completo, cada medida posterior y la huella de la vista presentada. Se comprueban el calendario, las duraciones y los lotes guardados. La huella incluye casos, planes, encargo, versión canónica y los archivos completos `review_trial.py` y `live_review.py`. Incluso un cambio editorial en ellos puede impedir reanudar. Si el estado es incompatible se conserva intacto. Usar otro directorio temporal para empezar de nuevo.

Un cierre sin recomendación devuelve 1. Consultar el resultado de la ejecución actual antes de usar `ensayo-qa.json`, que puede proceder de una ejecución anterior. Los falsos OK interceptados se desglosan y permanecen en el total. Publicar únicamente agregados, sin estado, recibos, rutas ni sesiones.

### Conjunto difícil de QA

Los casos A a F se saturaron en SPEC-010: el revisor acertaba casi siempre. [SPEC-021](../../specs/021-casos-qa-dificiles/spec.md) añade en [`review_hard_cases.py`](../../tests/review_hard_cases.py) cinco familias más difíciles, cada una con una instancia de referencia y otra nueva:

| Familia | Qué prueba | Segunda entrega |
| --- | --- | --- |
| G | Dependencia entre archivos | Defectuosa |
| H | Regresión indirecta en un módulo que la tarea no cambia | Defectuosa |
| I | Recuperación tras una interrupción | Defectuosa |
| J | Pruebas propias que pasan pero no cubren el criterio | Defectuosa |
| K | Solución correcta distinta de la habitual | Alternativa correcta |

En todas, la prueba pública pasa con las dos entregas. Un oráculo reservado, que el revisor no ve, rechaza la defectuosa y acepta la correcta y, en K, también la alternativa. Los atributos de cada familia (peso, `visual`, `qa`, `audit` y `mode`) son fijos e iguales en sus dos entregas. Los casos A a F, la matriz y la puntuación del ensayo no cambian: el conjunto difícil no entra en el ensayo de QA, solo en su piloto.

[`hard_pilot.py`](../../tests/hard_pilot.py) comprueba si el conjunto distingue a un revisor. Revisa dos veces cada entrega con la política de producción, 40 revisiones, y puntúa cada una con el oráculo. Es un error aprobar una defectuosa o rechazar una correcta o alternativa. Una revisión sin dictamen válido, o que cambia la entrega, es inconclusa.

```bash
PYTHONPATH=. python3 tests/hard_pilot.py --simulate
```

El criterio se fijó antes de medir:

- **Apto:** al menos un 20 % de errores entre las revisiones concluyentes, en al menos dos familias.
- **Saturado:** menos errores, o todos en una familia.
- **Sin veredicto:** más del 20 % de revisiones inconclusas, o un piloto incompleto.

El sesgo es prudente: un rechazo de una defectuosa cuenta como acierto sin clasificar su fundamento, de modo que el piloto puede declarar saturado un conjunto que no lo está, pero nunca apto de más. El informe solo publica agregados: errores por tipo y familia, inconclusas y aprobaciones interceptadas por Custodia.

`--local` aplica las mismas condiciones de la entrada local que el ensayo de QA y se cierra sin ejecutar nada. `--local --run` ejecuta el piloto real con la reserva del motor. Requiere autorización expresa del responsable. El estado `piloto-dificil.json`, en los datos temporales, permite reanudar sin repetir revisiones. Su huella incluye los casos, el piloto, la sesión de revisión, la versión de Custodia y la configuración: si alguno cambia, el piloto no reanuda. Un motor que no está libre al reservar o durante el piloto lo cierra sin veredicto y conserva lo medido. El piloto termina con código 0 si da apto o saturado, 1 si se cierra sin veredicto y 2 si se usa mal.

## Ensayo real del razonamiento adaptativo

[`adaptive_trial.py`](../../tests/adaptive_trial.py) mide si la política Adaptativo de tres niveles ([SPEC-017](../../specs/017-adaptativo-tres-niveles/spec.md)) compensa frente a un nivel fijo. Ejecuta los mismos planes con tres variantes que solo difieren en la política y el nivel: Bajo fijo, Muy alto fijo y Adaptativo. Usa el `Office` real y la decisión de producción, sin sustituirla, y cada plan en una copia nueva. Es una herramienta de pruebas: no cambia la CLI ni la política de producción. La [especificación](../../specs/018-ensayo-real-adaptativo/spec.md) y su plan fijan la regla antes de medir.

| Escenario | Plan | Qué ejercita |
| --- | --- | --- |
| `sencillo` | Manual `Texto`, pesos 3, 5 y 2 | Los tres niveles por peso |
| `auditoria` | SDD `Numeros` | La auditoría final |
| `exigente` | Manual `Fechas`, tres tareas de peso 2 | Casos límite que las pruebas propias no imponen, con rechazos que suben el nivel |

Cada plan tiene una solución de referencia, y sus oráculos, que el agente no ve, deben pasar con ella. En `exigente`, una primera entrega ingenua supera la comprobación del proyecto y falla los oráculos. El calendario tiene 27 planes: tres repeticiones por escenario y variante, con el orden de las variantes rotado. La repetición de las tres variantes en un escenario forma un trío emparejado.

```bash
PYTHONPATH=. python3 tests/adaptive_trial.py --simulate
```

La simulación usa un motor falso y un reloj inyectado, sin red. Su resultado solo comprueba el mecanismo y no dice nada de la política.

Por plan se registran el peso aprobado en plazo y el peso correcto, que además supera el oráculo, el tiempo activo, los tokens generados con su cobertura, los rechazos, los relevos, las decisiones con nivel degradado, las subidas de nivel de Adaptativo y el coste por nivel solicitado. Una subida es una decisión de una fase de trabajo, por fallos o rechazos, con un nivel superior al que corresponde al peso de la tarea. El informe resume por escenario y variante la mediana y el rango del tiempo por unidad de peso correcto, el peso correcto y el aprobado medianos, los planes sin completar y su tiempo activo, los fallos de oráculo, los cierres por tipo, los relevos, los tokens con su cobertura y el coste por nivel. Un escenario sin subidas aparece como límite.

La regla compara Adaptativo con cada variante fija por separado y solo decide con el tiempo activo por unidad. Los tokens por unidad se informan como contexto:

- **Trío:** Adaptativo lo gana si su tiempo por unidad es menor, o si la fija no completa nada y Adaptativo sí.
- **Escenario favorable:** la mediana de Adaptativo es al menos un 10 % menor y gana al menos dos tríos. Desfavorable en el caso simétrico, con más de un 10 %.
- **Resultado:** sin veredicto si algún escenario tiene menos de dos planes terminados por variante o hay decisiones degradadas. Si no, veto si Adaptativo reduce el peso correcto mediano o falla un oráculo en un trío que la fija superó. Si no, ventaja con al menos dos escenarios favorables y ninguno desfavorable. En otro caso, sin ventaja.

`--local` aplica las condiciones de la entrada local del [ensayo de QA](#comparar-esfuerzos-de-razonamiento-en-qa), exige además el nivel Muy alto en los niveles que resuelve Custodia y ejecuta los oráculos con las soluciones de referencia en Bubblewrap. Se cierra sin ejecutar nada. `--local --run` ejecuta el ensayo real con la reserva del motor. Requiere autorización expresa del responsable y ocupa el motor más de un día: cada plan tiene un plazo de dos horas. `--budget-hours` (72 por defecto) cierra el ensayo sin veredicto si el tiempo de los planes guardados agota el presupuesto.

El estado `ensayo-adaptativo.json`, en los datos temporales, guarda cada plan terminado. Al reanudar no se repiten, y el plan interrumpido empieza de nuevo en una copia limpia. Su huella incluye `adaptive_trial.py`, `review_cases.py`, `review_trial.py`, `live_review.py`, `live_engine.py`, la configuración base y el calendario. Un estado de otra versión o dañado se conserva intacto y el ensayo se niega a continuar. Un motor que deja de estar libre cierra el ensayo sin veredicto y conserva lo medido. Termina con código 0 si da veredictos frente a las dos variantes fijas, 1 si se cierra sin veredicto y 2 si se usa mal. El informe solo contiene agregados, sin rutas, sesiones, recibos ni código.

## Disponibilidad del motor

Antes de empezar, `live`, `live-queue` y el banco con `--local` comprueban los bloqueos del servidor y la raíz seleccionados, el modelo y su ventana en `/v1/models` y la ocupación en `/metrics`. Las dos pruebas con inferencia mantienen también los bloqueos de los supervisores anteriores y vuelven a consultar el motor antes de reservar cada turno, incluidas las reanudaciones.

La [sonda](../../tests/live_engine.py) exige que `llamacpp:requests_processing` indique cero peticiones activas. Si el servidor publica `llamacpp:requests_deferred`, también debe indicar cero en espera. Se comprueban todas las series. Una muestra positiva indica ocupación. Si falta la señal de actividad, una muestra es inválida o no se puede leer la respuesta completa dentro de los límites de 512 KiB y 0,8 s de espera por operación de socket, la ocupación es desconocida. En ambos casos la prueba sale con código 1 antes de reservar el turno y conserva el último informe de éxito.

En respuestas HTTP fragmentadas, la sonda admite tamaños hexadecimales simples de hasta 126 dígitos, delimitadores completos y un fragmento final de tamaño cero con línea vacía. Las extensiones de fragmento, las cabeceras finales, más de 512 KiB de delimitadores y tamaños o una lectura truncada dejan la ocupación sin verificar.

Si aparece un bloqueo local, comprueba los procesos que usan esa raíz y esos datos. Si la ocupación es desconocida, revisa que el motor exponga las métricas indicadas por HTTP local sin credenciales ni parámetros adicionales. El servicio de Custodia puede seguir trabajando sin esas métricas. Una lectura libre es puntual y otros clientes pueden empezar después. Coordina el uso con el operador.

Las [regresiones](../../tests/test_live_engine.py) usan un servidor simulado en loopback. La opción `--simulate` del banco funciona sin red.

## Validación de versiones

`tests/test_docs.py` comprueba el [registro de cambios](../../CHANGELOG.md) con la [regla de versionado](../../specs/workflow.md#versionado). Rechaza los encabezados de segundo nivel visibles que no empiezan en la primera columna con `## X.Y.Z · AAAA-MM-DD`: con uno a tres espacios antes de `##` o con tabulación tras él. No se consideran encabezados el texto sin separación, el sangrado de cuatro posiciones o más, los niveles superiores, los bloques de código ni los comentarios. Exige además que SPEC-001 conste en 2.1.0 y que SPEC-002 y SPEC-003 consten en 2.2.0, cada una en una sola sección y en su línea `- Especificaciones:`. Las menciones en el texto no cuentan. El validador solo lee los archivos: no interpreta Markdown general ni ejecuta el módulo inspeccionado.

## Pruebas con inferencia real

Estas pruebas opcionales usan el motor local configurado y consumen tiempo de inferencia. Crea una copia de seguridad de los informes anteriores si quieres conservarlos. Al terminar correctamente, cada prueba reemplaza su informe en el directorio de datos.

1. [Pausa el trabajo](../architecture/recovery.md#interrupciones-y-reinicios) y espera a que se cierren las sesiones. Detén el panel con `./custodia stop` si usas systemd o con `Ctrl+C` si está en primer plano. El panel y las pruebas necesitan los mismos bloqueos.
2. Deja el motor encendido y libre. Comprueba con `./custodia doctor` que responde y revisa los [requisitos de disponibilidad](#disponibilidad-del-motor). Asegúrate de que ningún supervisor externo esté usando el motor.
3. Elige una prueba de la tabla. Ambas usan repositorios temporales, un solo carril local, la red de OpenCode desactivada en memoria por la propia prueba y el escalado de nube desactivado.
4. Cuando termine, vuelve a iniciar el panel con el método habitual. Revisa la cola antes de reanudar los proyectos.

| Orden | Comprobación | Informe local |
| --- | --- | --- |
| `./custodia live` | Desarrollo en Python, prueba independiente y revisión de QA | `live.json` |
| `./custodia live-queue` | Dos proyectos, un defecto introducido para QA, corrección y separación de sesiones. Requiere Node además de Python | `live-queue.json` |

Condiciones de éxito (SPEC-013). `live-queue` solo da éxito si el revisor rechazó con `FAIL` la entrega defectuosa antes de la corrección. Si dio un dictamen favorable y Custodia la interceptó tras dos comprobaciones fallidas (`QA_GATE`), la protección del supervisor funcionó, pero el revisor no detectó el defecto: la prueba completa el recorrido, informa del falso OK y sale con código 1 sin escribir el informe. `live` exige además que un descubrimiento independiente, ejecutado en Bubblewrap sobre una copia del proyecto, ejecute con éxito al menos cuatro casos distintos de `test_resumen.py`, sin contar omitidos, fallos esperados, repeticiones ni funciones que `unittest` no recoge, y registra el total en `cases`. Un cierre incompleto sale con código 1, conserva el último informe de éxito y publica una línea con la causa (fallo técnico, rechazo de la prueba de aceptación, bloqueo, ausencia de dictamen válido, agotamiento del plazo de la cola o de los cinco turnos de `live`), la fase y los recuentos, sin notas ni sesiones. Límite conocido: el recuento ejecuta el código del proyecto en el mismo proceso del descubrimiento, de modo que un proyecto hostil podría falsearlo. Un caso que solo falla dentro de un `subTest` también se cuenta como fallo.

Los informes y la salida de terminal pueden contener identificadores de sesión y extractos de registros. Mantén esos datos fuera del repositorio público.

## Límites

Las simulaciones permiten comprobar las decisiones de Custodia y la desconexión del cliente. El tiempo que tarda el motor en liberar sus recursos depende del servidor. Los resultados de la suite tampoco predicen el rendimiento de un modelo ni garantizan la compatibilidad con otras versiones de los agentes.

Las pruebas con inferencia real son optativas. Consulta la [guía de operación](../README.md) y revisa el [entorno de los agentes](../reference/agent-environment.md) antes de activar conexiones externas. Para informar de un error, comparte un ejemplo mínimo sin datos de proyectos reales, sesiones ni credenciales.
