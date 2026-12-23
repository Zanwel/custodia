# Análisis · SPEC-033

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 6: 5 funcionales y 1 no funcional |
| Requisitos con criterio de aceptación | 6 de 6 |
| Requisitos con tarea | 6 de 6 |
| Criterios con tarea | 4 de 4 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- La ruta y las herramientas coinciden en los requisitos, las reglas del plan y los criterios.
- La autorización cubre la lectura. FR-002 y las reglas de denegación respetan ese límite.

## Dependencias

SPEC-032 cambia los mismos textos. La implementación espera a que esté verificada.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | Permitir `external_directory` habría permitido también `write` y `edit` en la carpeta | Reglas de denegación específicas y AC-002 |
| AN-02 | LOW | `read` sigue los enlaces simbólicos creados dentro de la carpeta | Descrito en los casos límite y en el plan |

Ronda 1 de revisión, aprobada con cinco hallazgos que no bloquean:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 | `docs/development/testing.md` se añade al plan y a T001 |
| R1-02 | FR-003, AC-003 y el texto del plan limitan el examen a las capturas necesarias para el criterio |
| R1-03 | El uso como directorio de trabajo se describe en los casos límite y en Seguridad |
| R1-04 | El enlace dentro de `/work` se describe en los casos límite y en Seguridad |
| R1-05 | AC-004 incluye el uso de la constante en `isolated` |

Ronda 2, aprobada. R2-01 se corrige con una precisión editorial en el caso límite del directorio de trabajo, sin cambiar requisitos, criterios ni diseño.
