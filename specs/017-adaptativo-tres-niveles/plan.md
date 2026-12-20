# Plan · SPEC-017

## Resumen técnico

Extender la selección por intento en `core/reasoning.py`. Agregar costes por nivel en el cierre de Office. Reutilizar la ayuda de configuración, la sesión y el detalle del proyecto.

## Contexto arquitectónico

Office copia la configuración al reservar bajo bloqueo y guarda la decisión en el turno. La pasarela ya entiende xhigh. El estado adaptativo y el relevo pertenecen a la tarea. El panel lee instantáneas y la productividad de SPEC-007 sigue siendo independiente.

## Comprobación de la constitución

| Principio | Garantía |
| --- | --- |
| I | Revisión previa y dos tareas con QA propia |
| II | Biblioteca estándar, panel sin compilación |
| III | Solo contadores y claves enumeradas, textos traducidos y escapados |
| IV | Bubblewrap y repositorios temporales, sin cambios de permisos |
| V | Reserva, épocas, bloqueo y reemplazo atómico existentes |
| VI | Mantener el veredicto independiente, sin inferir aprobación de un nivel |
| VII | Configuración intacta y objeto de estadísticas opcional |
| VIII | Pruebas deterministas, transporte y navegador |
| IX | Requisitos, criterios, tareas y revisiones enlazados |
| X | Petición de producto registrada, sin activar servicios |
| XI | Commits locales, sin publicación |

## Componentes afectados y archivos relevantes

T001 afecta a la decisión, el banco histórico, las pruebas de transporte y la ayuda. T002 afecta al cierre de Office, API, detalle y pruebas. Las rutas están en [tareas](tasks.md).

## Diseño propuesto

1. Mantener los retornos de manual, rechazo, documentación y ausencia de Bajo. Resolver la escala low, high, xhigh limitada al objetivo. Motivo específico de perfil si hay degradación. Si solo existe Bajo conservar el aviso anterior.
2. En QA priorizar auditoría y después peso. En DEV/FIX priorizar guía, dos rechazos, dos fallos, peso alto, un rechazo, un fallo, visual, peso intermedio y rutina. Referirse a umbrales de contadores incluso si el esfuerzo efectivo se degrada. Usar la decisión de relevo para no consumir la subida doble en el turno guiado.
3. Contar FAIL de QA como rechazo y reiniciar fallos de entrega. En DEV/FIX contar FAIL, GATE y NOCHANGE. OK y DONE limpian fallos y conservan rechazos hasta aprobar, salvo consumo doble. No consumir por el mero hecho de usar Alto o Muy alto. Tras consumir una subida doble reiniciar ambos a cero, incluso si falla. Los resultados técnicos y QA_GATE no suman. Conservar reinicios por perfil, edición, aprobación y unidad de vigilancia.
4. Encapsular la decisión histórica en las herramientas de pruebas antes de aplicar las variantes, sin parámetro nuevo de producción. En el régimen histórico Alto en DEV/FIX solo se da tras umbral doble. Mantener la semántica de consumo anterior en el ensayo. La prueba de separación debe contrastar producción y referencia. La nueva huella del ensayo excluye reanudar mediciones de código anterior si cambia el ejecutor. No cambiar estados ni tareas de SPEC-016.
5. Implementar los agregados según el [modelo](data-model.md). Traducir las etiquetas del panel y reutilizar el diseño de métricas del detalle.

## Flujo de datos

Reserva → decisión → configuración de la pasarela → fin del turno → contadores y persistencia → instantánea para el panel. Las sesiones iniciadas antes de cambiar de política se contabilizan según la decisión reservada.

## Interfaces y contratos

Se conservan CLI y API de escritura. Se añaden motivos y un objeto opcional en la [API de lectura](contracts/lectura.md).

## Dependencias

SPEC-007, SPEC-008 y SPEC-010 verificadas. Playwright y Chromium del recorrido existente solo para validación.

## Alternativas consideradas

Muy alto fijo ignora el coste de tareas sencillas. Cambiar solo el peso ignora reintentos. Cambiar la referencia experimental impediría reproducir el diseño histórico.

## Estrategia de implementación

T001 y después T002, pues comparten el panel y el recorrido de navegador. Asignar MINOR al converger.

## Estrategia de pruebas

Pruebas de decisión y transporte, conservación del banco, oficina temporal, API y [recorrido manual](quickstart.md). Revisar las expectativas antiguas una a una y conservar comprobaciones de aislamiento y recuperación.

## Seguridad y privacidad

Sin acceso a proyectos reales, credenciales ni entradas nuevas. El panel usa una lista fija de niveles y comprueba los datos.

## Rendimiento

Coste constante por intento, hasta cuatro grupos por proyecto. El coste real del modelo se desconoce y puede aumentar.

## Concurrencia y persistencia

Calcular en el turno reservado y guardar los agregados bajo el bloqueo de cierre ya existente. Ningún escritor adicional ni sondeo nuevo.

## Recuperación

La contabilidad empieza en el primer cierre registrado tras actualizar. El reinicio recupera el último estado confirmado. No reconstruir intentos interrumpidos sin cierre a partir de sesiones. Conservar la única orientación permitida por tarea.

## Compatibilidad y migraciones

No hay migración masiva. Los proyectos sin agregados empiezan vacíos. Las tareas antiguas sin peso usan 1. Se conserva la preferencia convencional guardada.

## Rollback

Guardar un nivel fijo permite dejar de aplicar la escala. Al volver al código anterior los datos opcionales carecen de efecto.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Más coste sin mejora demostrada | Desglose de costes y retorno a manual |
| Perfil incompleto | Pruebas de combinaciones y rechazo |
| Atribución excesiva de productividad | Mostrar el peso como aprobado en QA al nivel solicitado y explicar el denominador |
| Alteración de comparaciones anteriores | Pruebas del banco con la referencia histórica independiente |
