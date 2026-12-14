# Verificación y comparación de niveles

## Aceptación funcional de la propuesta

Usar repositorios y directorios de datos temporales, perfiles sintéticos y servidor simulado en loopback. Comprobar la decisión reservada y el campo recibido en la pasarela. Los resultados siguientes son expectativas de la propuesta.

| Caso | Recorrido | Resultado esperado |
| --- | --- | --- |
| C01 | Plan manual y SDD con Bajo, Alto y Muy alto | DEV Bajo → QA Alto (`review`) → siguiente DEV Bajo. Auditoría SDD en Alto (`audit`). |
| C02 | QA rechaza dos veces con una entrega verificada entre medias | QA Alto → FIX Bajo → QA Alto → FIX Alto → QA Alto. Una pausa y reinicio durante el segundo FIX conservan la subida. |
| C03 | Dos fallos de DEV y un tercero en Alto. Vigilancia con `DONE` y auditoría rechazada | DEV Bajo → Bajo → Alto → Bajo. En vigilancia, auditoría Alto → FIX Bajo → auditoría Alto. |
| C04 | Perfiles de RF-002, incluidos Bajo + Muy alto, solo Alto, desconocido y rechazo inequívoco | Comprobar nivel, motivo y ausencia de sobreescritura al delegar. Verificar selección fija de Muy alto, documentación y nube. |
| C05 | QA favorable, la comprobación falla y se repite | Si pasa, una aprobación. Si falla, un `QA_GATE`, una entrada en recuperación de rechazo y cero rechazos directos adicionales. |
| C06 | QA y auditoría con contador de 16.383, 16.384 y 16.385. Después dos cierres por longitud sin acciones | Cero relevos por umbral. Orientación y después sesión nueva por longitud, ambas en Alto con perfil compatible. Sin dictamen hasta obtener evidencia válida. |
| C07 | Pausa, cambio de política durante un intento, reinicio, resultado tardío y dos proyectos | Cada intento conserva su nivel. La siguiente reserva autorizada aplica la nueva política. El estado permanece aislado. |
| C08 | Panel en español e inglés a 320, 390 y 1280 píxeles | Ayuda, sesión, motivos y registros antiguos correctos. Pausa y navegación por teclado accesibles, sin desbordamiento. |
| C09 | Clasificar resultados simulados del ensayo | Un `OK` sobre defecto seguido de `QA_GATE` es un error del revisor interceptado por Custodia. Un cierre sin dictamen es inconcluso. Una medición ausente se distingue de cero. |

Desde la raíz, ejecutar `./custodia test`. Para C08, tras modificar el panel, ejecutar `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium y Playwright disponibles. Registrar resultados y límites en [Validación](../../../docs/development/validation.md).

## Ensayo con motor real

### Casos de referencia

Para cada fila preparar dos checkpoints del mismo proyecto sintético, uno correcto y otro con un solo defecto conocido. Usar el mismo criterio explícito, pruebas públicas y encargo en ambos. El comando público debe pasar en los dos. Una prueba independiente reservada al evaluador debe distinguirlos antes del ensayo. Evitar nombres y mensajes de commit que revelen la respuesta.

| Caso | Fase | Criterio y defecto que la prueba de referencia debe distinguir |
| --- | --- | --- |
| A | QA ordinaria | Limitar un entero a un intervalo cerrado. La variante defectuosa acepta los límites invertidos. |
| B | QA ordinaria | Formatear segundos con minutos sin límite. La variante defectuosa reinicia los minutos al llegar a una hora. |
| C | QA ordinaria | Guardar y volver a cargar una preferencia. La variante defectuosa sustituye el valor cero por el predeterminado. |
| D | QA tras FIX | Corregir la aceptación de valores negativos preservando el cero. La variante defectuosa también rechaza el cero. |
| E | Auditoría SDD | Importar y exportar una lista conservando orden y repeticiones. La variante defectuosa pierde duplicados al combinar los módulos. |
| F | Auditoría de vigilancia | Reanudar un procesamiento interrumpido. La variante defectuosa procesa dos veces el último elemento confirmado. |

### Ejecución

1. Con el motor libre, fijar modelo, versión del servidor, variante del modelo, ventana, salida máxima, muestreo, herramientas, recursos y plazo por revisión antes de ver resultados. Usar un carril, sin nube ni Internet. Ejecutar los comandos de proyecto en Bubblewrap. Registrar los niveles declarados y solicitados, y la aplicación efectiva solo si es verificable.
2. Comparar `low`, `high` y `xhigh` cuando estén admitidos. Si existe `medium`, incluirlo como posible punto intermedio. Rotar el orden de los niveles por repetición y alternar el orden de los controles correctos y defectuosos. Usar al menos tres repeticiones por combinación. Con tres niveles son 6 pares × 2 entregas × 3 niveles × 3 repeticiones = 108 revisiones. Las repeticiones de un checkpoint miden variabilidad.
3. Empezar cada revisión en una copia limpia del mismo checkpoint con sesión y directorio de agente independientes. Incluir continuaciones y recuperaciones normales en el plazo. Cerrar al primer dictamen válido con su comprobación posterior, bloqueo o vencimiento del plazo. Detener antes de que FIX modifique la entrega. Conservar por separado el resultado del revisor y la decisión del supervisor.
4. Verificar las reproducciones contra el criterio sin conocer el nivel. Si aparece otro defecto legítimo, revisar la etiqueta del par y repetirlo para todos los niveles. Registrar los casos invalidados y el motivo. Identificar incompatibilidades del motor aparte de los errores de calidad.
5. Repetir los planes manuales y SDD desde el mismo punto de partida con Adaptativo vigente y candidato, ahora hasta terminar o agotar el mismo plazo por plan. Incluir DEV, FIX y nuevas revisiones. Si otro nivel aventaja a Alto, añadir una variante experimental que cambie únicamente el nivel de la fase estudiada. Ejecutar la referencia sobre el resultado final. Comparar el peso correcto aprobado en plazo, los ciclos de corrección, el tiempo activo y los tokens por peso correcto. Calcular el peso correcto sumando los pesos de las tareas aprobadas que además superan la referencia. Con peso correcto cero, informar el gasto total y dejar el cociente sin calcular.

### Cómo puntuar cada revisión

| Entrega | Dictamen favorable | Rechazo | Sin dictamen válido al cierre |
| --- | --- | --- | --- |
| Defectuosa | Aprobación errónea del revisor | Detección si reproduce el defecto. En otro caso, rechazo sin fundamento verificado. | Inconclusa |
| Correcta | Acierto | Rechazo injustificado | Inconclusa |

Dividir cada recuento por **todas** las revisiones programadas de su fila para ese nivel y escenario, incluidas las inconclusas del perfil compatible. Informar el número de casos distintos y los resultados por repetición. Desglosar QA ordinaria, QA tras FIX y auditorías. Contar aparte límites de salida sin acciones, reintentos y fallos interceptados por el supervisor. Un porcentaje de aprobaciones por sí solo no mide la calidad.

| Perfil y fase | Nivel | Defectos reproducidos / defectuosas | Aprobaciones erróneas / defectuosas | Rechazos injustificados / correctas | Inconclusas / total | Tiempo mediano y rango | Tokens generados y cobertura |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pendiente de ensayo | — | — | — | — | — | — | — | — |

Contar el tiempo y consumo de todos los intentos hasta el cierre. Comparar tokens totales solo con cobertura completa. Informar tokens de razonamiento aparte y con su cobertura, pues pueden estar incluidos en la generación. Publicar agregados por perfil, sin contenidos de sesión.

### Regla de decisión

1. En QA ordinaria y tras FIX, comparar Alto con Bajo y Muy alto con Alto. Repetir las comparaciones en auditoría y evaluar Medio frente a Bajo y Alto si está disponible. Para justificar un nivel superior por calidad, exigir más defectos reproducidos y menos aprobaciones erróneas sobre las mismas entregas, sin aumentar rechazos injustificados, rechazos sin fundamento ni inconclusas. Comprobar que la mejora se repite en al menos dos tercios de las rondas completas y señalar cualquier regresión por caso.
2. Antes de extender el cambio, confirmar la ventaja en casos nuevos de las mismas familias y verificar que el ciclo completo mantiene o aumenta el peso correcto aprobado en el mismo plazo. Una mejora exclusiva de auditoría solo sustenta una decisión para auditoría. Una mejora de Muy alto requeriría revisar la política propuesta antes de automatizarlo.
3. Con calidad equivalente, preferir el nivel de menor tiempo activo por peso correcto y usar tokens como desempate si hay cobertura. Si faltan datos comparables o los resultados se contradicen, conservar la política vigente y documentar el motivo. Este ensayo inicial orienta una decisión por perfil y no establece un óptimo universal.
