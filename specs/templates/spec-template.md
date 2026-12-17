# SPEC-NNN · Título

- Identificador: SPEC-NNN
- Estado: DRAFT
- Tipo: Funcionalidad
- Creada: AAAA-MM-DD
- Dependencias: ninguna
- Relacionadas: ninguna
- Incremento: MINOR
- Versión: pendiente

<!--
Sustituye NNN, los marcadores y los ejemplos. Elimina este comentario.
Tipo: Funcionalidad, Corrección, Refactorización, Arquitectura, Seguridad, Documentación o Proceso.
Aplica la sección Versionado de specs/workflow.md. El incremento mínimo es MINOR para
Funcionalidad y Arquitectura, y PATCH para los demás tipos. Cualquier cambio incompatible exige MAJOR.
Formatos y estados: specs/workflow.md. Las decisiones técnicas van en plan.md.
Campos condicionales, al final de la cabecera y solo en su estado:
- `- Bloqueo: motivo y quién puede resolverlo` si el estado es BLOCKED.
- `- Sustituida por: SPEC-NNN` si es SUPERSEDED.
- `- Cancelación: AAAA-MM-DD, motivo` si es CANCELLED.
Un requisito o criterio retirado conserva su identificador con la línea
`- ~~SPEC-NNN-FR-NNN~~ Retirado el AAAA-MM-DD: motivo.`, como explica specs/workflow.md.
-->

## Contexto

Situación actual y documentos relacionados.

## Problema

Qué falla o qué falta, con evidencia: archivo y línea, orden ejecutada o registro.

## Motivación

Por qué conviene resolverlo ahora.

## Objetivos

- O1. Resultado observable.

## Alcance

- Lo que cambia.

## Fuera de alcance

- Lo que no cambia, aunque esté relacionado.

## Comportamiento existente relevante

Comportamiento actual que el cambio debe conservar o modificar, con referencias al código.

## Historias de usuario

- HU1. Como papel, quiero acción, para beneficio.

## Requisitos funcionales

- **SPEC-NNN-FR-001** (MUST) El sistema hace algo concreto y verificable.
- **SPEC-NNN-FR-002** (SHOULD) El sistema ofrece una mejora deseable que puede aplazarse con justificación.

## Requisitos no funcionales

- **SPEC-NNN-NFR-001** (MUST) Restricción medible de seguridad, rendimiento, compatibilidad o privacidad.

## Invariantes

- Propiedad que debe mantenerse antes, durante y después del cambio.

## Casos límite

- Entrada o situación extrema y resultado esperado.

## Escenarios de error

- Fallo y comportamiento esperado.

## Criterios de aceptación

- **SPEC-NNN-AC-001** (SPEC-NNN-FR-001) Given un estado inicial, When ocurre una acción, Then se observa un resultado concreto.
- **SPEC-NNN-AC-002** (SPEC-NNN-NFR-001) Given un estado inicial, When se mide algo, Then cumple el umbral.
- **SPEC-NNN-AC-003** (SPEC-NNN-FR-002) Given un estado inicial, When ocurre una acción, Then se observa la mejora.

## Compatibilidad

Contratos afectados de la CLI, la API, la configuración, los archivos de estado o `custodia-sdd/1`, y su estrategia de migración. Si no hay ninguno, indícalo.

<!--
Si el incremento supera al mínimo del tipo, añade la línea `- Incremento justificado: motivo`.
Para MAJOR, añade también `- Incompatibilidad: contrato afectado`.
El revisor de la especificación y el auditor final contrastan la justificación
y la declaración de incompatibilidad con el contrato afectado y el cambio.
-->

## Aclaraciones

Preguntas resueltas y decisiones, con su fecha. Incluye las autorizaciones del responsable del proyecto o la constancia de que no se necesita ninguna.

## Suposiciones

- Suposición y cómo se confirmará.

## Criterios de éxito

- Resultado medible que indica que el objetivo se ha cumplido.
