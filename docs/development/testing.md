# Pruebas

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
| Planes y especificaciones | Validación de manifiestos, referencias, dependencias, adopción, cambios en criterios y nueva auditoría | [Contrato](../../tests/test_core.py) y [regresiones](../../tests/test_audit.py) |
| Ejecución | Bloqueos entre procesos, turnos, revisión independiente, reintentos, checkpoints e interrupciones | [Ciclo de trabajo](../../tests/test_core.py) |
| Recuperación de QA | Repetición aislada, diagnósticos, rondas, vigilancia sin comando, límites de salida con motor simulado y bloqueo al tercer descarte seguido | [Recuperación](../../tests/test_qa_recovery.py) y [transporte](../../tests/test_transport.py) |
| Integridad y continuidad | Cambios versionados en QA y su clasificación, dictamen conservado con cambios de seguimiento, encargo de QA, adjuntos por intento, relevo tras checkpoint y reparación de recibo después de reiniciar | [Sesiones](../../tests/test_session_integrity.py) y [transporte](../../tests/test_transport.py) |
| Copias y crecimiento | `.git` superficial de las copias de QA, su recurso a la copia completa y el aviso de crecimiento del repositorio | [Copias](../../tests/test_qa_copies.py) |
| Actualización | Avance directo, cambios locales, ramas divergentes, datos privados, sesiones activas y reinicio del servicio | [Actualización entre clones temporales](../../tests/test_update.py) |
| Panel | Restricciones de la API local, edición de tareas, orden visible y cierre de documentación | [Acciones y concurrencia](../../tests/test_audit.py) |
| Agentes | Perfiles de prueba, cambios de proveedor, instrucciones de corrección, cuotas y bloqueos | [Regresiones de agentes](../../tests/test_audit.py) |
| Red | Filtros de destino, proxy, perfiles con y sin Internet y pasarela de Context7 | [Red](../../tests/test_net.py) |
| Inferencia | Cancelación antes y durante la respuesta, descarte de peticiones pendientes, razonamiento y separación de motores | [Transporte](../../tests/test_transport.py) |
| Razonamiento adaptativo | Esfuerzo por intento, compatibilidad, relevo, persistencia y cobertura | [Política y medición](../../tests/test_reasoning.py) y [panel](../../tests/panel_reasoning.cjs) |
| Revisión eficiente | Pauta de rechazo, contexto sin duplicados, liberación de copias y banco de comparación de esfuerzos con puntuación ciega | [Sesiones](../../tests/test_session_integrity.py), [copias](../../tests/test_qa_copies.py) y [banco](../../tests/test_review_cost.py) |

## Validar las capturas y el historial

El [recorrido de SPEC-009](../../specs/009-capturas/quickstart.md) compara dos repositorios sintéticos. Los generadores se ejecutan en Bubblewrap. Comprueba los blobs alcanzables y el evento de cada checkpoint. La prueba `ImageCheckpoints` cubre además el recuento de contenido compartido y los errores de medición. El [transporte](../../tests/test_transport.py) verifica que OpenCode con visión puede leer la copia auxiliar de QA.

## Comparar esfuerzos de razonamiento en QA

El [banco de SPEC-008](../../tests/live_review.py) compara la política vigente, Alto uniforme y una candidata por riesgo que pide Alto con peso 5 o más, carácter visual o dos vueltas a corrección. Es una herramienta de pruebas: no cambia la CLI ni la política de producción. Exige exactamente una opción y termina con código 0 si el ensayo es correcto, incluso sin ventaja, 1 si se cierra sin recomendación y 2 si se usa mal.

```bash
PYTHONPATH=. python3 tests/live_review.py --simulate
```

La simulación usa datos prefijados y reloj inyectado, sin motor ni red. Publica por separado, por variante y ronda y por variante, fase y caso, detecciones, falsos OK, rechazos injustificados y sin fundamento, inconclusas, tiempo, cobertura de tokens, coste por peso correcto y gasto total. La recomendación solo sale de los resultados contrastados con el oráculo y de la clasificación ciega de cada rechazo: una persona independiente, sin conocer la variante, marca cada FAIL como «reproducido», «sin fundamento» o «invalidar». Sin clasificación completa, con un perfil ausente o incompatible, con cobertura desigual o incompleta, con un dictamen desconocido o con un rechazo reproducido sobre un control correcto, el ensayo se cierra sin recomendación. La cobertura completa exige los casos A a F con ambos controles, tres repeticiones por combinación, al menos tres rondas de referencia y los planes manual y SDD. Se descarta cualquier variante que empeore un contador de errores, reduzca las detecciones de un caso o reduzca el peso correcto. La calidad solo cuenta como ventaja si mejora cada medida con margen (más detecciones y menos falsos OK) sin empeorar ninguna. Solo se recomienda una variante con ventaja en dos de cada tres rondas y confirmada en una ronda de casos nuevos. Una recomendación orienta una decisión y no activa nada.

`--local` **no ejecuta el ensayo real**: está sin implementar y lo cubre el borrador [SPEC-010](../../specs/010-ensayo-real-revision/spec.md). Solo comprueba sus condiciones: `HOME`, datos y raíz definidos y dentro del directorio temporal del sistema, un perfil que no sea un enlace con un único proveedor de loopback y los niveles Bajo y Alto, un `motor.json` adaptativo con `auto` desactivado cuyo modelo y servidor coincidan con el perfil y que supere la validación de Custodia, que `providers.OPENCODE` apunte a ese perfil, y que el motor responda con el modelo y no esté ocupado por otro proceso. Los niveles Bajo y Alto los resuelve el propio Custodia a partir del perfil, no `motor.json`. Después se cierra sin recomendación. Para ejecutarlo faltan los seis pares de repositorios sintéticos con su oráculo, el ejecutor de revisiones en Bubblewrap con la separación de dictamen y comprobación, y la lectura por entrada estándar de la clasificación ciega. Cuando exista, exigirá además tu autorización expresa, el motor libre y una persona que clasifique los rechazos sin conocer la variante.

## Pruebas con inferencia real

Estas pruebas opcionales usan el motor local configurado y consumen tiempo de inferencia. Crea una copia de seguridad de los informes anteriores si quieres conservarlos. Al terminar correctamente, cada prueba reemplaza su informe en el directorio de datos.

1. [Pausa el trabajo](../architecture/recovery.md#interrupciones-y-reinicios) y espera a que se cierren las sesiones. Detén el panel con `./custodia stop` si usas systemd o con `Ctrl+C` si está en primer plano. El panel y las pruebas necesitan los mismos bloqueos.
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

Las pruebas con inferencia real son optativas. Consulta la [guía de operación](../README.md) y revisa el [entorno de los agentes](../reference/agent-environment.md) antes de activar conexiones externas. Para informar de un error, comparte un ejemplo mínimo sin datos de proyectos reales, sesiones ni credenciales.
