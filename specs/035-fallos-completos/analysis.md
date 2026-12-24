# Análisis · SPEC-035

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 14: 12 funcionales y 2 no funcionales |
| Requisitos con criterio de aceptación | 14 de 14 |
| Requisitos con tarea | 14 de 14 |
| Criterios con tarea | 10 de 10 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- El umbral de 10 minutos de FR-004 es el `REUSE_MIN` que ya separa las comprobaciones largas.
- El límite de 1200 caracteres de FR-001, más la primera prueba, cabe en los 1800 de la continuación. El punto 6 del plan lo comprueba.
- Los cortes por 15 minutos sin salida ni CPU quedan fuera de FR-004 y FR-005: indican un proceso detenido, no una suite demasiado larga.

## Dependencias

SPEC-032 y SPEC-034 están verificadas y publicadas en la 3.3.0 y la 3.3.1.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | No repetir ante un fallo claro podía convertir un fallo del entorno en una corrección vacía | Solo en comprobaciones de 10 minutos o más. `NOCHANGE` y las rondas lo acotan |
| AN-02 | MEDIUM | Pedir al agente las pruebas ajenas al comando podía hacerle ejecutar suites enteras | FR-008 lo limita al criterio y a lo que pueda romper el cambio, y el plan pide focalizarlas |
| AN-03 | LOW | La repetición del mismo fallo se detecta por los primeros 160 caracteres de la nota, que ahora empieza por el recuento | La detección ignora las cifras y el nombre de la primera prueba sigue dentro de ese tramo. No cambia |
| AN-04 | LOW | Una versión anterior recorta el historial ampliado | Declarado en Compatibilidad |
