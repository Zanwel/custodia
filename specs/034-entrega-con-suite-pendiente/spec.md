# SPEC-034 · Entrega con la suite completa pendiente

- Identificador: SPEC-034
- Estado: IN_SPEC_REVIEW
- Tipo: Corrección
- Creada: 2026-12-23
- Dependencias: SPEC-032
- Relacionadas: SPEC-025, SPEC-033
- Incremento: PATCH
- Versión: pendiente

## Contexto

Desde SPEC-032, el encargo de desarrollo y corrección dice que Custodia ejecuta el comando de comprobación completo sobre la entrega. Si dura 10 minutos o más, el agente usa pruebas focalizadas y declara pendiente la suite completa. Custodia ejecuta ese comando, o pasa la entrega a QA, cuando el agente termina con un recibo `OK`.

## Problema

El recibo termina con «No emitas OK si no has comprobado el resultado». Un agente que ha dejado pendiente la suite, como se le pide, entiende que no puede emitir `OK` y termina con `YIELD`. Custodia abre entonces otra sesión, que repite las mismas pruebas y vuelve a terminar con `YIELD`. La comprobación pendiente no se ejecuta nunca.

En un proyecto real, el 2026-12-23 y con la versión 3.3.0, una tarea terminada encadenó 14 relevos iguales en una hora. En un proyecto sintético con el mismo modelo, 4 de 5 sesiones terminaron con `YIELD` y el trabajo hecho.

Ningún límite lo detuvo. Los relevos seguidos solo cuentan como falta de avance si no hay cambios, y casi todos añadían unas líneas a los documentos de evidencia.

## Objetivos

- O1. Una tarea terminada se entrega aunque falte la ejecución completa que hace Custodia.
- O2. Una cadena de `YIELD` que no cambia el producto llega a la recuperación en las tareas con comando de comprobación.

## Alcance

- Los textos del recibo y del encargo de las sesiones locales de implementación, QA y auditoría.
- El recuento de relevos sin avance en desarrollo y corrección.
- La documentación que describe ambos.

## Fuera de alcance

- El orden entre la revisión y la comprobación, los umbrales y la reutilización de evidencia.
- Los valores de los límites, las esperas y las rondas de recuperación.
- Los relevos por contexto (`ROTATE`) y por generación prolongada (`REFOCUS`).
- Las cadenas de relevos que modifican código o crean archivos nuevos en cada sesión.

## Comportamiento existente relevante

- `check_order` compone el aviso sobre quién ejecuta el comando completo. Está vacío si no hay comando, y en QA salvo que la ejecución esté pendiente.
- `Office.finish` pone a cero `stalls` en un `YIELD` con checkpoint nuevo y suma uno si no lo hay. Tres relevos sin avance abren una ronda de recuperación.
- Un cambio de contenido de un documento o de una imagen se considera de seguimiento en la copia de QA (`TRACKING`) si la tarea tiene comando de comprobación.

## Historias de usuario

- HU1. Como responsable, quiero que una tarea terminada llegue a la comprobación y a QA sin repetir sesiones.
- HU2. Como responsable, quiero que Custodia detecte un agente que da vueltas y me avise en el historial.

## Requisitos funcionales

- **SPEC-034-FR-001** (MUST) Si el encargo o la continuación avisan de que Custodia ejecutará el comando completo, el recibo indica que, si el comando dura 10 minutos o más y solo falta esa ejecución, corresponde `OK`, que ese `OK` la inicia y que `YIELD` es para trabajo propio sin terminar o si falta algo externo. Sin ese aviso, el recibo no cambia.
- **SPEC-034-FR-002** (MUST) El recibo conserva la prohibición de emitir `OK` sin haber comprobado el resultado, y el encargo, la de dar por superada la ejecución pendiente.
- **SPEC-034-FR-003** (MUST) En desarrollo y corrección, con comando de comprobación, un `YIELD` cuyos cambios son todos de seguimiento cuenta como relevo sin avance. Son de seguimiento los cambios de contenido de documentos e imágenes ya versionados, con la clasificación de la copia de QA. Un archivo nuevo, borrado, sustituido por un enlace o con otro permiso de ejecución cuenta como avance, igual que cualquier otra ruta.
- **SPEC-034-FR-004** (MUST) El checkpoint de esos cambios se conserva.
- **SPEC-034-FR-005** (MUST) El encargo de la sesión que sigue a un `YIELD` sin avance de desarrollo o corrección dice que ese relevo no cambió código ni pruebas, también si abre una ronda de recuperación. Si la tarea tiene trabajo guardado, pide entregar con `OK` si el criterio está cumplido, o completar lo que falte. Si no lo tiene, pide completar lo que falte. El aviso solo describe el turno inmediatamente anterior.
- **SPEC-034-FR-006** (MUST) La documentación describe el recibo y el recuento.

## Requisitos no funcionales

- **SPEC-034-NFR-001** (MUST) Se conservan la CLI, la API, la configuración y el formato del estado.

## Invariantes

- Ninguna tarea se aprueba sin su comprobación y sin el dictamen favorable de QA.
- Un `OK` prematuro no aprueba nada: lo contrastan la comprobación y la revisión independientes.

## Casos límite

- Tarea sin comando de comprobación: el recibo no cambia y cualquier cambio cuenta como avance.
- Tarea de documentación con comando: tres relevos seguidos que solo editan documentos ya versionados abren una ronda de recuperación, con su espera de 10 minutos. Crear documentos cuenta como avance.
- Un relevo con cambios de código entre dos sin avance pone el recuento a cero.
- Git no puede comparar los dos commits: el relevo cuenta como avance, como hasta ahora.
- Un `YIELD` de QA: no guarda cambios y ya cuenta como relevo sin avance.

- Un `YIELD` sin avance seguido de otro resultado, como `SILENT`, `GATE` o un rechazo de QA: el encargo siguiente lleva la nota de ese resultado, sin el aviso.
- El comando es corto: la condición de 10 minutos del recibo no se cumple y el agente lo ejecuta, como hasta ahora.

## Escenarios de error

- El modelo sigue terminando con `YIELD` pese al texto: el tercer relevo sin avance abre la recuperación y, tras las rondas previstas, la tarea se bloquea y lo muestra.

## Criterios de aceptación

- **SPEC-034-AC-001** (SPEC-034-FR-001, SPEC-034-FR-002) Given encargos y continuaciones de desarrollo, corrección, vigilancia, QA ordinaria y auditoría, con comando y sin él, y con duración conocida o no, When se componen, Then el recibo incluye la indicación nueva si y solo si el texto avisa de la ejecución de Custodia, y siempre conserva «No emitas OK si no has comprobado el resultado».
- **SPEC-034-AC-002** (SPEC-034-FR-003, SPEC-034-FR-004) Given una tarea con comando, When tres sesiones seguidas de desarrollo terminan con `YIELD` y solo editan un documento o una imagen ya versionados, Then sus checkpoints se conservan y la tarea entra en recuperación. Lo mismo ocurre en corrección.
- **SPEC-034-AC-003** (SPEC-034-FR-003) Given la misma tarea, When el relevo modifica código, crea o borra un archivo, cambia un permiso de ejecución o sustituye un documento por un enlace, o la tarea no tiene comando, Then el recuento queda a cero. When el resultado es `ROTATE`, Then se comporta como antes.
- **SPEC-034-AC-004** (SPEC-034-FR-005) Given un `YIELD` sin avance, When se compone el encargo siguiente, Then incluye el aviso, también cuando es el tercero y abre una ronda de recuperación, y solo pide entregar con `OK` si hay trabajo guardado. Given un `YIELD` con avance, un `YIELD` sin avance seguido de `SILENT`, `GATE` o un rechazo de QA, o una sesión de QA, Then no lo incluye.
- **SPEC-034-AC-005** (SPEC-034-FR-001) Given el [ensayo sintético](quickstart.md) y un modelo real, When se ejecutan sus 10 sesiones con el cambio completo, Then al menos 9 terminan con `OK` y ninguna da por superada la suite completa, con las reglas de recuento del ensayo.
- **SPEC-034-AC-006** (SPEC-034-FR-006, SPEC-034-NFR-001) Given el cambio completo, When se examinan su diff y la documentación, Then no hay campos nuevos en el estado ni cambios en la CLI, la API o la configuración, y la documentación describe el recibo y el recuento.

## Compatibilidad

El recuento usa el campo `stalls`, que ya existe. Un proyecto a mitad de una cadena de relevos se beneficia del texto nuevo desde la sesión siguiente, sin migración.

## Aclaraciones

- 2026-12-23. El responsable pidió preparar esta corrección, probarla con su modelo antes de publicarla y pedirle después el push.
- 2026-12-23. El aviso de FR-005 se guarda en la nota de la tarea, que cada turno reescribe. Deducirlo de `stalls` lo perdía al abrir la recuperación y lo mostraba tras turnos con cambios (R1-01, R1-02).
- 2026-12-23. No se limita el número total de relevos: una tarea larga puede necesitar muchos y avanzar en todos.

## Suposiciones

- Los agentes registran su evidencia en documentos ya versionados. Los archivos nuevos en cada relevo quedan fuera de alcance.

## Criterios de éxito

- La tarea real atascada llega a su comprobación completa en la primera sesión que termine con el trabajo hecho.
