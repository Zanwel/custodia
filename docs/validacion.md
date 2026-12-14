# Validación de Custodia 2.0

## Cómo reproducir las pruebas

Desde la raíz del repositorio, con Python 3.11 o posterior, Git, Bubblewrap y OpenCode disponibles, ejecuta las siguientes órdenes.

```bash
./custodia --help
./custodia test
```

La suite usa repositorios temporales, agentes simulados y servidores en loopback. Las pruebas de transporte ejecutan OpenCode instalado contra un modelo simulado. No necesitas iniciar un motor de inferencia ni autorizar consultas a agentes de nube.

Si dispones de Ubuntu y quieres incluir la prueba opcional de pantalla virtual, ejecuta `./custodia display` y repite la suite. Esta orden descarga paquetes y extrae Xvfb en `.local/x11`. Para comprobar también la sintaxis de la interfaz, usa `node --check web/app.js` con Node instalado.

## Cobertura

| Área | Comprobaciones | Pruebas |
| --- | --- | --- |
| Planes y especificaciones | Validación de manifiestos, referencias, dependencias, adopción, cambios en criterios y nueva auditoría | [Contrato](../tests/test_core.py) y [regresiones](../tests/test_audit.py) |
| Ejecución | Bloqueos entre procesos, turnos, revisión independiente, reintentos, checkpoints e interrupciones | [Ciclo de trabajo](../tests/test_core.py) |
| Recuperación de QA | Repetición aislada, diagnósticos, rondas, vigilancia sin comando y límites de salida con motor simulado | [Recuperación](../tests/test_qa_recovery.py) y [transporte](../tests/test_transport.py) |
| Integridad y continuidad | Cambios versionados en QA, adjuntos por intento, relevo tras checkpoint y reparación de recibo después de reiniciar | [Sesiones](../tests/test_session_integrity.py) y [transporte](../tests/test_transport.py) |
| Actualización | Avance directo, cambios locales, ramas divergentes, datos privados, sesiones activas y reinicio del servicio | [Actualización entre clones temporales](../tests/test_update.py) |
| Panel | Restricciones de la API local, edición de tareas, orden visible y cierre de documentación | [Acciones y concurrencia](../tests/test_audit.py) |
| Agentes | Perfiles de prueba, cambios de proveedor, instrucciones de corrección, cuotas y bloqueos | [Regresiones de agentes](../tests/test_audit.py) |
| Red | Filtros de destino, proxy, perfiles con y sin Internet y pasarela de Context7 | [Red](../tests/test_net.py) |
| Inferencia | Cancelación antes y durante la respuesta, descarte de peticiones pendientes, razonamiento y separación de motores | [Transporte](../tests/test_transport.py) |
| Razonamiento adaptativo | Esfuerzo por intento, compatibilidad, relevo, persistencia y cobertura | [Política y medición](../tests/test_reasoning.py) y [panel](../tests/panel_reasoning.cjs) |

## Actualización desde GitHub

Pasaron las 154 pruebas de `./custodia test`, incluida la de pantalla virtual. Las 12 pruebas de actualización usan repositorios temporales, Git real y respuestas simuladas del panel y de systemd. Comprueban que una descarga fallida no aplica una referencia antigua y que una sesión activa impide modificar la instalación.

Se comprobó por separado `custodia update --check` desde otra carpeta contra GitHub y se verificó la identidad del servicio de usuario en ejecución. La instalación local ya incluía la última versión de `main`. El avance directo se probó en clones temporales y el reinicio automático tras ese avance se simuló.

## Razonamiento adaptativo

Los [casos de aceptación](../specs/001-razonamiento-adaptativo/spec/testing.md) se comprobaron con perfiles y respuestas simulados. Las pruebas de transporte usan sockets locales. El ensayo de relevo ejecuta OpenCode en Bubblewrap, escribe un archivo desde una herramienta y comprueba su contenido en Git tras el corte.

| Casos | Evidencia reproducible |
| --- | --- |
| C01 y C07 | `Policy.test_config_compatibility`, `test_discovery_rechecks_current_model_and_endpoint`, `test_stale_epoch_and_rejection` y `Transport.test_effort_on_wire_and_explicit_rejection` comprueban persistencia, perfiles incompletos, rechazo HTTP y delegación |
| C02 a C06 | `Policy` recorre SDD, vigilancia, fallos, interrupciones, documentación y nube. `Transport.test_delivery_and_review_levels_on_wire` verifica en el servidor las secuencias de Bajo y Alto de entrega, corrección y revisión |
| C08 a C10 | `Measurements` comprueba ambos umbrales, fragmentos divididos, llamadas de herramienta, fin de respuesta, muestras repetidas, datos inválidos y separación entre peticiones |
| C11 y C12 | `test_late_measurement_keeps_recovery`, `test_no_intervention_on_delivery_or_qa`, `test_interrupted_checkpoint_failure_blocks` y `test_refocus_after_tool` verifican sesión, orientación única, bloqueo de integridad, checkpoint y retorno a QA |
| C13 | `test_pause_between_reservation_and_disconnect` sincroniza la pausa con el corte y otra petición en espera. `test_reservation_pause_restart` reconstruye el estado durante el cierre y verifica que el relevo sigue consumido |
| C14 y C15 | `test_isolation_and_policy_switch`, `test_stale_epoch_and_rejection` y `test_edit_unblock_and_reread` comprueban simultaneidad, vuelta al modelo anterior, criterios y relectura SDD |
| C16 | `test_coverage_and_no_text` separa cero, ausencia, parciales y fuentes sin duplicar el consumo. `test_sdd_audit_and_cost_of_approved_units` verifica peso aprobado, generación y rechazos |
| C17 | El recorrido de Chromium pasó en español e inglés a 320, 390 y 1280 píxeles. Comprueba teclado, cambio de política durante un intento, pausa, reanudación, historial, telemetría y vuelta a nivel fijo |

Para repetir C17 con Node, el paquete `playwright` disponible para Node y Chromium instalado para Playwright, ejecuta desde la raíz las siguientes órdenes. El [servidor temporal](../tests/panel_reasoning.py) simula la respuesta del trabajador y usa las acciones reales del panel.

```bash
node --check web/app.js
PYTHONPATH=. python3 tests/panel_reasoning.py
```

**Rendimiento pendiente de medición.** NInfer estaba apagado. Queda por comprobar si el servidor real informa del razonamiento durante la generación y qué ahorro se obtiene frente a Bajo fijo y Predeterminado del motor. El [protocolo de comparación](../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento) usa copias independientes y mide tiempo, tokens, cobertura y calidad por peso aprobado. La suite simulada no mide ese ahorro.

## Correcciones de la auditoría (13-12-2026)

Antes de incorporar el modo adaptativo, la suite incluía 117 pruebas. En una instalación limpia sin Xvfb preparado se ejecutaron 116 y se omitió `test_display`. Con la pantalla virtual preparada pasaron las 117. También se comprobaron las órdenes de ejemplo de los README y el manifiesto de la [guía SDD](sdd.md).

En Chromium se recorrieron el panel en español e inglés, la pausa y reanudación, la edición de tareas, la cola, la telemetría y el cambio de agente a 320, 390 y 1280 píxeles de ancho. Las capturas de los README se generaron con proyectos y mediciones ficticios.

## Comprobación de la documentación

Se revisaron los enlaces internos, las imágenes referenciadas y los identificadores de sección de los documentos Markdown. Los ejemplos de alta de los README en español e inglés se ejecutaron contra un panel temporal sin trabajadores. Ambos crearon el plan de dos tareas con igual peso y la implementación en pausa.

El validador aceptó el ejemplo JSON del contrato SDD acompañado de documentos de prueba y la especificación completa del razonamiento adaptativo. Estas comprobaciones cubren el alta y la estructura de los planes. La revisión documental no ejecutó la implementación de los ejemplos ni las pruebas opcionales con inferencia real.

## Pruebas con inferencia real

Estas pruebas opcionales usan el motor local configurado y consumen tiempo de inferencia. Crea una copia de seguridad de los informes anteriores si quieres conservarlos. Al terminar correctamente, cada prueba reemplaza su informe en el directorio de datos.

1. [Pausa el trabajo](operacion.md#interrupciones-y-reinicios) y espera a que se cierren las sesiones. Detén el panel con `./custodia stop` si usas systemd o con `Ctrl+C` si está en primer plano. El panel y las pruebas necesitan los mismos bloqueos.
2. Deja el motor encendido y libre. Comprueba con `./custodia doctor` que responde. Asegúrate de que ningún supervisor externo esté usando el motor.
3. Elige una prueba de la tabla. Ambas usan repositorios temporales, un solo carril local, Internet desactivado para OpenCode y el escalado de nube desactivado.
4. Cuando termine, vuelve a iniciar el panel con el método habitual. Revisa la cola antes de reanudar los proyectos.

| Orden | Comprobación | Informe local |
| --- | --- | --- |
| `./custodia live` | Desarrollo en Python, prueba independiente y revisión de QA | `live.json` |
| `./custodia live-queue` | Dos proyectos, un defecto introducido para QA, corrección y separación de sesiones. Requiere Node además de Python | `live-queue.json` |

Los informes y la salida de terminal pueden contener identificadores de sesión y extractos de registros. Mantén esos datos fuera del repositorio público.

## Límites

Las simulaciones permiten comprobar las decisiones de Custodia y la desconexión del cliente. El tiempo que tarda el motor en liberar sus recursos depende del servidor. Los resultados de la suite tampoco predicen el rendimiento de un modelo ni garantizan la compatibilidad con otras versiones de los agentes.

Las pruebas con inferencia real son optativas. Consulta la [guía de operación](operacion.md) y revisa el [entorno de los agentes](entorno.md) antes de activar conexiones externas. Para informar de un error, comparte un ejemplo mínimo sin datos de proyectos reales, sesiones ni credenciales.
