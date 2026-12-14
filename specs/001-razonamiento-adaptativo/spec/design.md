# Diseño del panel

El modo adaptativo utiliza el selector de razonamiento y las vistas de sesión, actividad y telemetría. En Resumen, la tarjeta del motor muestra la preferencia global.

## Configuración

En **Inferencia local → Razonamiento**, mantener las opciones manuales y añadir **Adaptativo** junto a **Predeterminado del motor**. Al seleccionarlo, mostrar una explicación breve y la compatibilidad detectada antes de guardar.

> Empieza en Bajo. Tras dos fallos de entrega o dos rechazos de QA, pide Alto para un intento. La auditoría final pide Alto.
>
> Con un contador en directo fiable, puede detener una generación sin acciones una vez por tarea.

Mostrar por separado el ajuste que conservará la documentación local. Si el perfil está incompleto, explicar la decisión degradada. Nunca presentar el relevo en directo como disponible por el mero hecho de conocer los niveles del modelo.

## Resumen, sesión y actividad

| Lugar | Ejemplo | Comportamiento |
| --- | --- | --- |
| Motor local | Razonamiento · Adaptativo | Siempre muestra la preferencia global. Con varios proyectos, el detalle de cada nivel pertenece a su sesión |
| Ver sesión | Corrección · Nivel solicitado · Alto · Dos rechazos de QA | Mostrar la fase, el nivel de ese intento y el motivo, incluso si se acaba de cambiar la configuración |
| Telemetría | Razonamiento · 6400 tokens · 4/5 pasos medidos (OpenCode 4, Pasarela 0) | Identificar las fuentes y los parciales. Usar un guion y una explicación si falta el dato |
| Historial | T003 · Relevo por generación prolongada · Alto | Un evento por intervención, con el nivel anterior y el motivo. El nivel del siguiente intento se indica cuando comienza |
| Configuración modificada | Se aplicará en el siguiente intento | Aviso si hay sesiones activas. No mostrar un cambio retroactivo |

El historial distingue el umbral observado en directo sin interrumpir la sesión del que se detecta al cerrar un paso sin recibo. Una sesión finalizada correctamente mantiene su resultado. Una tarea pausada no debe indicar que se va a reanudar sola.

## Textos y accesibilidad

| Español | English |
| --- | --- |
| Adaptativo | Adaptive |
| Nivel solicitado | Requested effort |
| Dos fallos de entrega | Two delivery failures |
| Dos rechazos de QA | Two QA rejections |
| Auditoría final | Final audit |
| El perfil solo permite solicitar Bajo en modo adaptativo | This profile only supports Low in adaptive mode |
| Bajo sin confirmar. Decide el motor. | Low is unconfirmed. The engine decides. |
| Umbral observado al finalizar el paso | Threshold reached at the end of the step |
| Umbral observado sin interrupción | Threshold reached without stopping |
| Relevo por generación prolongada | Session stopped after prolonged generation |

Comprobar el selector con teclado, la lectura de etiquetas y el ajuste de textos largos en español e inglés. Verificar anchos de 320, 390 y 1280 píxeles. La pausa debe seguir accesible. El motivo se expresa con texto y se escapa como cualquier dato dinámico.
