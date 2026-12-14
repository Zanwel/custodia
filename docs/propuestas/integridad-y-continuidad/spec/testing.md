# Pruebas de aceptación

Ejecuta `./custodia test` con repositorios temporales. Los casos de transporte usan OpenCode en Bubblewrap con un motor simulado en loopback.

| Caso | Resultado esperado |
| --- | --- |
| Copia modificada | Un agente cambia una prueba versionada y devuelve OK o FAIL. Se descarta el dictamen antes de aprobar o pasar a FIX. La sesión nueva recibe el original y un límite de recuperación evita un ciclo indefinido. |
| QA y sondas | Una sonda en un temporal y los resultados de compilación no versionados permiten completar la evaluación. La auditoría sin comando conserva el mismo control de integridad. |
| Adjuntos por intento | Dos comprobaciones fallidas generan rutas distintas con traza y contexto. La captura omite enlaces, archivos ajenos y adjuntos mayores que el límite. |
| Relevo | Un checkpoint queda guardado tras un corte. El sucesor recibe resultados observados, desconocidos y la comprobación pendiente. Un cambio de entrega invalida el resumen vinculado. |
| Recibo mal formateado | Un comando seguido de un recibo pegado a texto habilita un turno corto. Tras reiniciar, un recibo válido de la misma sesión permite continuar a la comprobación normal. |
| Evidencia inválida | Cambia la sesión, fase, criterio, HEAD o tipo de recibo. Introduce una herramienta sin comandos en la continuación. Ninguno permite reutilizar la evidencia anterior. |
