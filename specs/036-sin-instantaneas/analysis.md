# Análisis · SPEC-036

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 5: 4 funcionales y 1 no funcional |
| Requisitos con criterio de aceptación | 5 de 5 |
| Requisitos con tarea | 5 de 5 |
| Criterios con tarea | 4 de 4 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- La opción, la carpeta de los almacenes y el momento de borrarlos coinciden en los requisitos, el plan y los criterios.
- Ningún requisito obliga a Custodia a borrar datos.

## Dependencias

Ninguna. No comparte archivos con especificaciones activas.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | Una sesión guardada puede citar instantáneas que ya no existen | FR-002 y AC-002, con almacenes y sin ellos |
| AN-02 | LOW | Los almacenes existentes siguen ocupando espacio | Fuera de alcance, con indicaciones en la documentación |
