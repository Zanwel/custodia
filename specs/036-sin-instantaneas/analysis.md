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

Ronda 1 de revisión, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 | La opción pasa del perfil a `OPENCODE_CONFIG_CONTENT`, que prevalece sobre la configuración del proyecto. FR-001, AC-001, AC-003, los casos límite, el plan y la prueba cubren un proyecto que activa las instantáneas |
| R1-02 | `docs/architecture/sandbox-and-security.md` se añade al plan y a T001 |
| R1-03 | AC-004 y el plan piden que no haya ninguna sesión en marcha, tampoco de documentación |

La misma prevalencia alcanza a los permisos del perfil. El modelo no cambia, porque Custodia lo pasa con `--model`. Es anterior a esta especificación y queda como propuesta en el roadmap.

Ronda 2, aprobada. R2-01, R2-02 y R2-03 se corrigen al pasar a `READY`, sin cambiar requisitos ni criterios.
