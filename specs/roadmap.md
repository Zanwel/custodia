# Roadmap

Propuestas y decisiones identificadas que todavía no tienen una especificación aprobada. Una entrada no autoriza a implementar nada: para empezar, se crea una especificación según el [flujo de trabajo](workflow.md). Cada entrada cita la fuente que la justifica.

## Decisiones pendientes del responsable del proyecto

No hay ninguna. Las cinco que abrió SPEC-005 se cerraron en [SPEC-023](023-gobierno-repositorio/spec.md#aclaraciones): licencia MIT, aviso privado de vulnerabilidades de GitHub, procedimiento privado de incidentes de conducta, perfiles de agentes sin versionar y exclusión de `CLAUDE.local.md`.

## Propuestas

| Propuesta | Situación | Fuente |
| --- | --- | --- |
| Razonamiento del revisor en modo Adaptativo | [SPEC-004](004-razonamiento-qa/spec.md) se canceló el 2026-12-18: el ensayo real de SPEC-010 se cerró sin veredicto y el responsable decidió conservar la política vigente. Reabrirla exige una especificación nueva con una segunda ronda del ensayo | [Resumen de SPEC-004](004-razonamiento-qa/spec/overview.md) |
| Segunda ronda del ensayo real de QA | SPEC-010 cerró su primera ejecución sin veredicto porque la clasificación ciega resultó imposible con los recibos del motor. La [segunda ronda](016-segunda-ronda-ensayo-qa/spec.md) también cerró sin veredicto, en su piloto: solo el 50 al 58 % de los rechazos se pudieron presentar a ciegas, por debajo de los dos tercios exigidos. Una tercera ronda necesitaría recibos más neutros o un criterio de validez distinto | [Registro de validación](../docs/development/validation.md#segunda-ronda-del-ensayo-de-qa-spec-016) |
| Medición del razonamiento adaptativo | [SPEC-018](018-ensayo-real-adaptativo/spec.md) midió con el motor local la escala de tres niveles: tiene ventaja frente a Muy alto fijo y ninguna frente a Bajo fijo. Siguen sin medir Predeterminado del motor y las subidas de nivel tras un rechazo, que sus escenarios no provocaron | [Registro de validación](../docs/development/validation.md#ensayo-real-del-adaptativo-spec-018) |
| Comparación de Muy alto y de un nivel intermedio en QA | SPEC-010 solo compara la política anterior, Alto uniforme y la candidata. Probar `xhigh` o `medium` exigiría ampliar el ensayo | [SPEC-004](004-razonamiento-qa/spec.md#fuera-de-alcance) |
| Casos de QA más difíciles | El piloto real de [SPEC-021](021-casos-qa-dificiles/spec.md) declaró saturado el conjunto G a K: el revisor no cometió ningún error en 40 revisiones. Un conjunto útil para comparar políticas necesitaría casos más difíciles todavía | [Registro de validación](../docs/development/validation.md#piloto-del-conjunto-difícil-spec-021) |
| Huellas con bloques de código | Una almohadilla dentro de un bloque de código corta la sección que se usa para calcular la huella de una tarea. El texto del implementador ya no se corta, pero un cambio posterior a esa línea no vuelve a abrir la tarea. Corregirlo cambiaría las huellas guardadas | [SPEC-028](028-creacion-guiada/spec.md) |
| Ensayo real de la documentación generada | El encargo y las reglas de SPEC-028 solo se han probado con agentes simulados. Un ensayo con Claude Code o Codex y el modelo local consumiría cuota y necesita autorización | [Registro de validación](../docs/development/validation.md#creación-guiada-spec-028) |
| Carpetas que son un worktree de Git | Su `.git` es un archivo. El examen las anuncia sin Git y el alta falla sin modificarlas. Admitirlas exige revisar los montajes y el bloqueo del repositorio | [SPEC-028](028-creacion-guiada/spec.md) |
| Servicio desde una carpeta con espacios | `custodia install` escribe la ruta del repositorio en la unidad de systemd sin comillas, así que el servicio no arranca si contiene espacios | [SPEC-031](031-auditoria-general/spec.md#fuera-de-alcance) |
| Defectos de un rechazo tras un relevo | La nota con los defectos de QA solo llega a la primera sesión de corrección. Si esa sesión cambia de contexto, el encargo siguiente lleva el motivo del relevo | [SPEC-032](032-revision-antes-de-comprobar/spec.md#fuera-de-alcance) |
| Aviso de relevo en el escalado | El supervisor de escalado, desactivado por defecto, recibe como último error el aviso de relevo sin avance dirigido a la sesión local. Convendría pasarle la nota original del agente | [Revisión de T002 de SPEC-034](034-entrega-con-suite-pendiente/reviews/T002-review.md) |
| Encargo fuera de los argumentos de OpenCode | `opencode run` recibe el encargo como argumento. Un `pkill -f` del agente con el texto de un comando que figure en él termina su propia sesión con el código 143, y Custodia la reintenta. Hay que comprobar si esta versión de OpenCode admite el encargo por la entrada estándar | [SPEC-035](035-fallos-completos/spec.md#aclaraciones) |
