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
| Panel | Restricciones de la API local, edición de tareas, orden visible y cierre de documentación | [Acciones y concurrencia](../tests/test_audit.py) |
| Agentes | Perfiles de prueba, cambios de proveedor, instrucciones de corrección, cuotas y bloqueos | [Regresiones de agentes](../tests/test_audit.py) |
| Red | Filtros de destino, proxy, perfiles con y sin Internet y pasarela de Context7 | [Red](../tests/test_net.py) |
| Inferencia | Cancelación antes y durante la respuesta, descarte de peticiones pendientes, razonamiento y separación de motores | [Transporte](../tests/test_transport.py) |

## Correcciones de la auditoría (13-12-2026)

La suite incluye 117 pruebas. En una instalación limpia sin Xvfb preparado se ejecutan 116 y se omite `test_display`. Con la pantalla virtual preparada pasaron las 117. También se comprobaron las órdenes de ejemplo de los README y el manifiesto de la [guía SDD](sdd.md).

En Chromium se recorrieron el panel en español e inglés, la pausa y reanudación, la edición de tareas, la cola, la telemetría y el cambio de agente a 320, 390 y 1280 píxeles de ancho. Las capturas de los README se generaron con proyectos y mediciones ficticios.

## Límites

Las simulaciones permiten comprobar las decisiones de Custodia y la desconexión del cliente. El tiempo que tarda el motor en liberar sus recursos depende del servidor. Los resultados de la suite tampoco predicen el rendimiento de un modelo ni garantizan la compatibilidad con otras versiones de los agentes.

Las pruebas con inferencia real son optativas. Consulta la [guía de operación](operacion.md) y revisa el [entorno de los agentes](entorno.md) antes de activar conexiones externas. Para informar de un error, comparte un ejemplo mínimo sin datos de proyectos reales, sesiones ni credenciales.
