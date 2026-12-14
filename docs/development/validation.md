# Registro de validación

Cada sección registra la validación de un cambio concreto. Los recuentos corresponden al momento de cada registro: la suite tenía 117 pruebas en `065e121`, 142 en `e9d24eb`, 154 en `6041679` y 171 en `b15dae7`. Para ejecutar las pruebas, consulta [Pruebas](testing.md).

## Actualización desde GitHub

Pasaron las 154 pruebas de `./custodia test`, incluida la de pantalla virtual. Las 12 pruebas de actualización usan repositorios temporales, Git real y respuestas simuladas del panel y de systemd. Comprueban que una descarga fallida no aplica una referencia antigua y que una sesión activa impide modificar la instalación.

Se comprobó por separado `custodia update --check` desde otra carpeta contra GitHub y se verificó la identidad del servicio de usuario en ejecución. La instalación local ya incluía la última versión de `main`. El avance directo se probó en clones temporales y el reinicio automático tras ese avance se simuló.

## Razonamiento adaptativo

Los [casos de aceptación](../../specs/001-razonamiento-adaptativo/spec/testing.md) se comprobaron con perfiles y respuestas simulados. Las pruebas de transporte usan sockets locales. El ensayo de relevo ejecuta OpenCode en Bubblewrap, escribe un archivo desde una herramienta y comprueba su contenido en Git tras el corte.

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

Para repetir C17 con Node, el paquete `playwright` disponible para Node y Chromium instalado para Playwright, ejecuta desde la raíz las siguientes órdenes. El [servidor temporal](../../tests/panel_reasoning.py) simula la respuesta del trabajador y usa las acciones reales del panel.

```bash
node --check web/app.js
PYTHONPATH=. python3 tests/panel_reasoning.py
```

**Rendimiento pendiente de medición.** NInfer estaba apagado. Queda por comprobar si el servidor real informa del razonamiento durante la generación y qué ahorro se obtiene frente a Bajo fijo y Predeterminado del motor. El [protocolo de comparación](../../specs/001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento) usa copias independientes y mide tiempo, tokens, cobertura y calidad por peso aprobado. La suite simulada no mide ese ahorro.

## Correcciones de la auditoría (13-12-2026)

Antes de incorporar el modo adaptativo, la suite incluía 117 pruebas. En una instalación limpia sin Xvfb preparado se ejecutaron 116 y se omitió `test_display`. Con la pantalla virtual preparada pasaron las 117. También se comprobaron las órdenes de ejemplo de los README y el manifiesto de la [guía SDD](../reference/managed-sdd-contract.md).

En Chromium se recorrieron el panel en español e inglés, la pausa y reanudación, la edición de tareas, la cola, la telemetría y el cambio de agente a 320, 390 y 1280 píxeles de ancho. Las capturas de los README se generaron con proyectos y mediciones ficticios.

## Comprobación de la documentación

Se revisaron los enlaces internos, las imágenes referenciadas y los identificadores de sección de los documentos Markdown. Los ejemplos de alta de los README en español e inglés se ejecutaron contra un panel temporal sin trabajadores. Ambos crearon el plan de dos tareas con igual peso y la implementación en pausa.

El validador aceptó el ejemplo JSON del contrato SDD acompañado de documentos de prueba y la especificación completa del razonamiento adaptativo. Estas comprobaciones cubren el alta y la estructura de los planes. La revisión documental no ejecutó la implementación de los ejemplos ni las pruebas opcionales con inferencia real.
