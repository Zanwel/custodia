# Diseño del panel

La propuesta reutiliza los controles y espacios actuales. No añade una tarjeta a Resumen ni cambia los medidores de velocidad.

## Configuración

En **Inferencia local → Razonamiento**, mantener las opciones manuales y añadir **Adaptativo** junto a **Predeterminado del motor**. Al seleccionarlo, mostrar una explicación breve y la compatibilidad detectada antes de guardar.

> Empieza en Bajo. Tras dos fallos solicita Alto durante un intento. La auditoría final solicita Alto. Puede detener una generación sin acciones una vez por tarea si recibe mediciones fiables.

Mostrar por separado el ajuste que conservará la documentación local. Si el perfil está incompleto, explicar la decisión degradada. Nunca presentar el relevo en directo como disponible por el mero hecho de conocer los niveles del modelo.

## Resumen, sesión y actividad

| Lugar | Ejemplo | Comportamiento |
| --- | --- | --- |
| Motor local | Razonamiento · Adaptativo | Siempre muestra la preferencia global. Con varios proyectos, el detalle de cada nivel pertenece a su sesión |
| Ver sesión | Solicitado · Alto · Dos rechazos de QA | Mostrar la fase, el nivel de ese intento y el motivo, incluso si se acaba de cambiar la configuración |
| Telemetría | Razonamiento · 6.400 tokens · 4 de 5 pasos medidos | Señalar mediciones incompletas. Usar un guion y una explicación si falta el dato |
| Historial | T003 · Relevo por generación prolongada · Próximo intento en Bajo | Un evento por intervención, con el nivel anterior y el motivo. La pausa mantiene su estado visible |
| Configuración modificada | Se aplicará en el siguiente intento | Aviso si hay sesiones activas. No mostrar un cambio retroactivo |

En el historial de una observación sin corte, emplear «Umbral observado al finalizar el paso». Una sesión finalizada correctamente mantiene su resultado. Una tarea pausada no debe indicar que se va a reanudar sola.

## Textos y accesibilidad

| Español | English |
| --- | --- |
| Adaptativo | Adaptive |
| Nivel solicitado | Requested effort |
| Dos fallos de entrega | Two delivery failures |
| Dos rechazos de QA | Two QA rejections |
| Auditoría final | Final audit |
| El perfil solo permite solicitar Bajo en modo adaptativo | This profile only supports Low in adaptive mode |
| Sin niveles confirmados. Decide el motor | No confirmed levels. The engine decides |
| Medición disponible al cerrar el paso | Measurement available when the step ends |
| Relevo por generación prolongada | Session stopped after prolonged generation |

Comprobar el selector con teclado, la lectura de etiquetas y el ajuste de textos largos en español e inglés. Verificar anchos de 320, 390 y 1280 píxeles. La pausa debe seguir accesible. El motivo se expresa con texto y se escapa como cualquier dato dinámico.
