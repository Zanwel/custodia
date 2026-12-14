# Pruebas de aceptación

El [registro de validación](../../../docs/development/validation.md#razonamiento-adaptativo) vincula los casos con las pruebas automatizadas y el recorrido en navegador.

## Casos funcionales

Usar repositorios y directorios de datos temporales, un perfil sintético y un servidor simulado en loopback. Capturar únicamente el esfuerzo enviado y las señales numéricas de prueba. Verificar tanto el estado en memoria como el recuperado desde disco.

| Caso | Entrada y secuencia | Resultado exigido |
| --- | --- | --- |
| C01 | Configuración anterior sin política. Alternar predeterminado, fijo, adaptativo y fijo. Reiniciar | El valor anterior se respeta, el modo delegado no inyecta esfuerzo y los valores fijos se envían sin cambios. Una opción inválida se rechaza sin modificar el estado |
| C02 | Perfil con `off`, `low`, `high` y `xhigh`. Desarrollo correcto, QA, tarea siguiente y auditoría SDD | Secuencia `low → low → low → high`. Nunca se elige `off` o `xhigh` automáticamente |
| C03 | Dos `GATE` en DEV, otro `GATE` con Alto, siguiente intento y aprobación | `low → low → high → low`. El intento Alto no encadena otro Alto. La revisión de la tarea sigue en Bajo |
| C04 | QA rechaza, FIX supera la prueba, QA rechaza otra vez, FIX corrige y QA aprueba | `QA low → FIX low → QA low → FIX high → QA low`. El segundo rechazo cuenta aunque la comprobación de FIX haya pasado |
| C05 | Un fallo de entrega y un rechazo de revisión. Después, desconexión, `STOP`, `SILENT` y rotación de contexto | No mezclar contadores ni activar Alto por incidentes técnicos. Mantener los límites de recuperación normales |
| C06 | Vigilancia con dos unidades, `DONE` y auditoría. Documentación local y agente de nube | Cada unidad comienza limpia. La auditoría usa Alto. Documentación conserva su ajuste y la nube no recibe el parámetro |
| C07 | Perfiles con solo Bajo, solo Alto, desconocido o rechazo explícito del parámetro | Se aplica RF-006 y se informa al usuario. Ningún bucle inmediato ni envío de niveles no declarados |
| C08 | Contador acumulado en Bajo de 8.191, 8.192 y 8.192. Repetir en Alto con 16.383 y 16.384 | Ningún relevo antes del umbral. Un único relevo al cruzarlo en una petición elegible. No sumar muestras repetidas |
| C09 | Dos peticiones de 5.000 tokens. Otra con llamada de herramienta o fin de respuesta en el mismo fragmento del umbral | No sumar peticiones ni cortar la respuesta que ya está actuando o terminando |
| C10 | Prefill, compactación, herramienta lenta, QA, auditoría, contador ausente o decreciente, solo tokens totales | Cero cancelaciones adaptativas. Los límites ordinarios del vigilante siguen funcionando |
| C11 | Contador disponible únicamente al cerrar el paso. Comparar recibo válido, acción realizada y cierre sin acción ni recibo | Respetar la entrega válida y la herramienta. Solo en el último caso orientar el siguiente intento permitido, sin crear otro turno |
| C12 | Exceso en DEV con cambios parciales. Repetición posterior en FIX de la misma versión | El primer relevo conserva el checkpoint y la fase. Una sola orientación, sesión nueva en Bajo y comprobación obligatoria. El segundo exceso no fuerza otro relevo |
| C13 | Pausar al cruzar el umbral con otra petición esperando. Reiniciar en mitad del cierre | Usar barreras entre hilos. Comprobar cierre de conexión, descarte de la petición en espera, liberación del repositorio y pausa persistida. No consumir otro relevo al volver |
| C14 | Dos proyectos simultáneos, cambio de modelo A → B → A, resultado tardío del primer A | Los niveles, contadores y cierres se atribuyen al intento correcto. La decisión antigua no modifica la nueva sesión |
| C15 | Relectura SDD idéntica, criterio modificado, revisión manual nueva y desbloqueo | La relectura idéntica conserva el estado. Los cambios de unidad descritos en RF-003 lo reinician sin alterar otras tareas |
| C16 | Métricas parciales, finales y duplicadas. Incluir texto y credenciales ficticias en la entrada | Conservar el total existente del proyecto. Distinguir cero, dato parcial y ausencia. No exponer contenido ni credenciales en campos o eventos nuevos |
| C17 | Chromium en español e inglés, escritorio y móvil. Cambiar la política con una sesión abierta | Se conserva el nivel del intento activo. Tras pausar y reanudar se refleja la selección nueva. El motivo se lee sin desbordamiento y la pausa permanece accesible |

Consultar las pruebas de [política y medición](../../../tests/test_reasoning.py), [transporte](../../../tests/test_transport.py), [recuperación y perfiles](../../../tests/test_core.py) y [concurrencia](../../../tests/test_audit.py). Ejecutar `./custodia test` y, si se modifica el panel, comprobar además `node --check web/app.js` y los recorridos de C17.

## Ensayo de rendimiento

Con el motor real disponible, comparar **Predeterminado del motor**, **Bajo fijo** y **Adaptativo** sobre copias independientes del mismo commit y plan. Mantener iguales modelo, servidor, contexto, límite de salida, recursos, acceso de red y presupuesto de tiempo. Desactivar la nube. Alternar el orden de las variantes y repetir cada escenario al menos tres veces. Separar tareas sencillas, defectos que requieren varios intentos y auditorías finales.

Al finalizar cada ensayo, esperar al cierre de los intentos y anotar los datos de **Telemetría → Por proyecto**. Para reproducir los cálculos, usar los acumulados de `stats.evaluation` en la instantánea local. Dividir `active_ms` y `generated` por `approved`. Usar el cociente de generación solo cuando `measured` y `requests` coincidan y sean positivos. Registrar también `refocus`, `rejections`, los pasos medidos de `stats.reasoning` y los resultados de las pruebas independientes. Conservar únicamente las cifras agregadas de cada variante.

| Métrica | Cálculo o criterio |
| --- | --- |
| Tiempo por unidad aprobada | Tiempo activo total de desarrollo, corrección y QA, incluidos intentos fallidos, dividido por el peso nuevo aprobado por QA |
| Tokens por unidad aprobada | Tokens de generación contabilizados por la pasarela durante el mismo intervalo, divididos por ese peso. Informar el razonamiento por separado y con su cobertura |
| Calidad | Peso aprobado dentro del plazo, resultados de pruebas de referencia independientes, rechazos, bloqueos y regresiones tras la entrega |
| Coste de intervenir | Relevos, porcentaje que permite avanzar en el siguiente intento y casos donde el corte impidió completar una acción útil |

Excluir el peso adoptado antes de empezar. Si no se aprueba ninguna tarea, informar del consumo y del escenario sin completar. No registrar un coste cero ni eliminar el ensayo de la comparación. Resumir la mediana, la dispersión y los casos sin completar, separados por escenario.

Recomendar el modo adaptativo solo si reduce el tiempo o los tokens por unidad frente a Bajo fijo sin reducir el trabajo aprobado en el mismo plazo ni introducir regresiones en las pruebas de referencia. Si faltan mediciones fiables o los resultados no son consistentes, documentar la incertidumbre. No cambiar el modo predeterminado como parte de esta propuesta.
