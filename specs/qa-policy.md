# Política de QA

Este documento define quién revisa, cómo se revisa y cómo se registra el resultado en el desarrollo de Custodia. Desarrolla el principio VI de la [constitución](constitution.md#vi-verificación-independiente). El [flujo de trabajo](workflow.md) indica en qué fase ocurre cada revisión.

## Roles

| Papel | Responsabilidad | Límite |
| --- | --- | --- |
| Arquitecto | Analiza, especifica, diseña y planifica: fases 1 a 6 | No aprueba sus propios artefactos |
| Implementador | Desarrolla, prueba y corrige las tareas: fase 8 | Lleva una tarea hasta `IMPLEMENTED`. No marca su casilla ni redefine requisitos |
| Revisor QA | Comprueba de forma independiente los artefactos y la implementación: fases 7, 9 y 11 | Solo revisa. No corrige lo que evalúa |
| Coordinador | El agente principal. Dirige la especificación, reparte el trabajo, pide las revisiones y registra sus resultados | Comprueba que cada revisión corresponde al estado real. No altera veredictos |
| Responsable del proyecto | La persona propietaria del repositorio. Decide sobre producto, seguridad, permisos, excepciones y publicación | Su autorización no sustituye la revisión técnica, ni la revisión técnica sustituye su autorización |

Un mismo agente puede ser arquitecto, implementador y coordinador. Nunca puede revisar trabajo en el que ha participado.

## Independencia

- El revisor trabaja en una sesión separada o en un subagente con contexto nuevo. No hereda la conversación del implementador: un contexto bifurcado o copiado no es independiente.
- No ha escrito ni corregido el trabajo que revisa. Asumir otro papel dentro de la misma conversación no proporciona independencia.
- Se prefiere un modelo distinto del implementador cuando está disponible y es adecuado. Lo esencial es la independencia de sesión, contexto y responsabilidad.
- El mismo revisor puede revisar rondas sucesivas del mismo trabajo.
- Si no hay un revisor independiente disponible, la revisión queda pendiente. Nadie registra aprobaciones que no se han producido.

Las guías de `docs/development/` explican cómo lanzar un revisor independiente con cada herramienta.

## Entradas

El revisor accede directamente a:

- La [constitución](constitution.md), el [flujo de trabajo](workflow.md) y esta política.
- La especificación, el plan, las tareas, el análisis y sus criterios de aceptación.
- El diff real y los commits afectados.
- Las pruebas, el código relevante y los resultados de validación.

Las afirmaciones del implementador no son evidencia. El revisor ejecuta las comprobaciones necesarias y contrasta el resultado con el código y los artefactos.

## Qué se evalúa

| Revisión | Dimensiones |
| --- | --- |
| Especificación | Claridad, consistencia, completitud, viabilidad y verificabilidad de los requisitos. Cumplimiento de la constitución, trazabilidad, riesgos y control del alcance |
| Tarea y auditoría final | Corrección funcional, cumplimiento de requisitos y criterios, regresiones, seguridad, calidad del código, mantenibilidad, casos límite, tratamiento de errores, compatibilidad, cobertura de pruebas y cambios fuera de alcance |

## Tipos de revisión

| Tipo | Fase | Alcance | Registro |
| --- | --- | --- | --- |
| Especificación | 7 | `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, las listas de comprobación y los artefactos de diseño | `reviews/spec-review.md` |
| Tarea | 9 | Una tarea: su commit, sus pruebas y sus criterios | `reviews/TNNN-review.md` |
| Auditoría final | 11 | La especificación completa, las validaciones de `quickstart.md` cuando exista y la [Definition of Done](definition-of-done.md) | `reviews/final-review.md` |
| Editorial | Fuera del ciclo | El diff de un cambio editorial menor | Línea `Revisión editorial:` del mensaje del commit |

Los identificadores locales de las tareas en el registro están cualificados por el campo Especificación y el directorio de revisión. Una sesión puede revisar varias tareas, pero emite un informe por tarea. La revisión editorial es proporcional: comprueba que el cambio cumple las condiciones del [procedimiento editorial](workflow.md#procedimiento-editorial) y que la suite pasa.

## Modo de revisión

- Salvo en la revisión editorial del diff preparado, el revisor examina un commit concreto. Si hay cambios locales que puedan alterar lo evaluado, revisa ese commit en un worktree temporal: `git worktree add --detach <directorio> <commit>`.
- Solo escribe su informe. No modifica el trabajo revisado, no hace commits ni push, y no amplía permisos ni consume cuotas externas.
- Puede devolver un resultado estructurado para que el coordinador lo registre. En ese caso, el coordinador lo copia fielmente sin alterar hallazgos ni veredicto y lo indica en el informe.
- Cuando encuentra un problema, lo describe con su ubicación y la acción correctiva. La corrección corresponde al implementador, que después pide otra ronda.

## Registro

Cada informe acumula rondas. Una ronda nueva se añade al final y nunca se borran ni reescriben las anteriores. La [plantilla](templates/review-template.md) aplica este formato:

| Campo | Contenido |
| --- | --- |
| `## Ronda N · AAAA-MM-DD` | Número consecutivo y fecha |
| `- Especificación:` | `SPEC-NNN` |
| `- Alcance:` | Tarea o artefactos revisados |
| `- Fecha:` | AAAA-MM-DD |
| `- Revisor:` | Herramienta y tipo de agente, por ejemplo «subagente de Claude Code con contexto nuevo». Nunca identificadores de sesión ni de cuenta |
| `- Modelo:` | Modelo usado, si se conoce |
| `- Documentos evaluados:` | Rutas de los documentos y su versión, que es la del commit revisado salvo que se indique otra |
| `- Commit revisado:` | SHA del commit examinado, preferiblemente con 12 caracteres |
| `### Comprobaciones ejecutadas` | Órdenes y lecturas, con su resultado |
| `### Hallazgos` | Tabla con identificador, severidad, ubicación `archivo:línea`, requisito afectado, descripción y acción correctiva. En las rondas siguientes, estado de los hallazgos anteriores |
| `### Limitaciones` | Lo que no se pudo comprobar, por qué y si bloquea la aceptación |
| `- Veredicto:` | Última línea de la ronda |

Los hallazgos se identifican como `RN-NN`, por ejemplo `R1-03`: ronda 1, hallazgo 3. El informe es público: solo contiene evidencias publicables. Los registros completos y los datos sensibles se quedan en sus ubicaciones privadas.

## Veredictos y severidades

| Veredicto | Significado |
| --- | --- |
| `APPROVED` | Se cumplen los requisitos MUST y todos los criterios de aceptación del alcance, y no quedan hallazgos CRITICAL ni HIGH |
| `CHANGES_REQUESTED` | Hay que corregir al menos un hallazgo antes de aprobar |
| `BLOCKED` | No se puede evaluar: falta evidencia, el entorno no lo permite o se necesita una decisión del responsable del proyecto |

| Severidad | Criterio |
| --- | --- |
| CRITICAL | Compromete la seguridad, la privacidad, el aislamiento o la integridad de los datos, o rompe una garantía de la constitución |
| HIGH | Incumple un requisito MUST o un criterio de aceptación, introduce una regresión o impide verificar el resultado |
| MEDIUM | Desviación justificada de un requisito SHOULD, o defecto de robustez, mantenibilidad, pruebas o documentación. Se corrige antes del cierre salvo deuda justificada |
| LOW | Mejora o inconsistencia menor que no afecta a la aceptación |

- Un requisito MUST o un criterio de aceptación incumplidos impiden aprobar, sea cual sea la severidad asignada.
- Un requisito SHOULD o MAY puede quedar sin cumplir si la desviación está registrada, con su motivo y sus consecuencias, en las aclaraciones de `spec.md` o en la fase de convergencia. Con ese registro, el revisor da por satisfechos sus criterios si la justificación es suficiente, y la desviación queda como deuda. Sin él, sus criterios se evalúan como los de cualquier otro requisito.
- Un hallazgo MEDIUM o LOW puede aceptarse como deuda técnica si el informe lo justifica. La deuda ajena al alcance se registra en el [roadmap](roadmap.md).

## Vinculación al commit

Una aprobación cubre exactamente el contenido del commit revisado. El coordinador comprueba que el commit existe, que contiene los commits de la tarea y que el alcance del informe coincide con la tarea. `./custodia test` comprueba lo primero y lo segundo.

## Invalidación

Invalida una aprobación cualquier cambio sustancial dentro del mismo alcance posterior al commit revisado en:

- Los requisitos, criterios, plan o tareas que cubrió una revisión de especificación.
- El código, las pruebas, los contratos o la documentación que produjo una tarea revisada.
- Cualquier elemento del alcance auditado antes de su cierre. Tras el cierre, los cambios se hacen en una nueva especificación vinculada y la evidencia histórica sigue referida al commit original.

No la invalidan:

- El propio informe de revisión.
- Las actualizaciones administrativas que registran su resultado: el estado, la casilla, los campos `Commit` y `QA` y la fila del índice.
- Los ajustes administrativos de [versionado](workflow.md#versionado). Comprenden la migración de cabeceras, la retirada de la sección cancelada y los recálculos que conservan el incremento de las demás asignaciones y solo cambian su número de versión. Se limitan a la constante, el valor de Configuración, los campos de versión de las cabeceras, la sección retirada y los números de versión de los encabezados del registro. También comprenden las líneas `Incremento` y `Especificaciones` de una sección y el número de versión de sus especificaciones cuando los cambia la incorporación o la cancelación de otra, o la integración de una rama, siempre que las cabeceras conserven su incremento. Se conservan las fechas y el texto de las secciones vigentes. La primera asignación, incluida la incorporación a una [versión compartida](workflow.md#versiones-compartidas) con su texto, y el recálculo de una especificación cuyo incremento cambia tras reabrirse forman parte de su auditoría final.
- Los cambios editoriales aprobados con su procedimiento.
- Los cambios en archivos ajenos al alcance revisado que no afectan a su comportamiento.
- El cambio de proveedor o de modelo.

Para comprobar la vigencia, ejecuta la [comprobación de vigencia](workflow.md#trazabilidad), que aplica estas reglas a los commits posteriores al SHA de cada última ronda. Revisa a mano lo que la orden no decide: el árbol de trabajo con `git diff HEAD`, las dependencias y las entradas de la revisión, y si un cambio candidato es sustancial. Documenta qué aprobaciones se ven afectadas y por qué.

El coordinador devuelve los elementos afectados a su estado de trabajo en el mismo commit que integra el cambio que invalida la aprobación, como indica el [flujo de trabajo](workflow.md#estados-de-una-tarea), y pide una ronda nueva. Si el cambio lo prepara otro agente, este lo señala al entregarlo.

## Encargo de revisión

El coordinador sustituye los marcadores y envía el texto al revisor. No añade resúmenes ni valoraciones del implementador: solo el alcance y las rutas. El encargo nombra los documentos porque algunos subagentes arrancan sin las instrucciones del proyecto.

```text
Actúas como revisor QA independiente de Custodia. No has participado en el trabajo que revisas.

Tipo de revisión: {{TIPO}}  (especificación, tarea o auditoría final)
Especificación: {{SPEC}}  (carpeta specs/{{CARPETA}}/)
Alcance: {{ALCANCE}}
Commit revisado: {{COMMIT}}
Informe: specs/{{CARPETA}}/reviews/{{INFORME}}

1. Comprueba con `git rev-parse HEAD` y `git status --short` que examinas {{COMMIT}} sin cambios que afecten a la revisión.
   Si no es así, revisa en un worktree temporal: git worktree add --detach <directorio> {{COMMIT}}.
2. Lee AGENTS.md, specs/constitution.md, specs/workflow.md y specs/qa-policy.md.
3. Lee los artefactos de specs/{{CARPETA}}/ que correspondan al alcance y, en revisiones de tarea
   o finales, el diff de sus commits.
4. Verifica cada requisito y criterio del alcance por tus propios medios: lee el código, ejecuta
   ./custodia test y las validaciones indicadas. Las afirmaciones de los artefactos no son evidencia.
5. Evalúa las dimensiones de specs/qa-policy.md para este tipo de revisión.
6. No modifiques ningún archivo salvo el informe. No hagas commits ni push. No leas .local/ ni
   archivos ignorados por Git. No consumas cuotas externas ni amplíes permisos.
7. Escribe el informe con el formato de specs/templates/review-template.md. Si ya existe,
   añade una ronda al final sin modificar las anteriores. No incluyas rutas personales,
   correos, tokens ni identificadores de sesión.
8. Responde con el veredicto, el número de hallazgos por severidad y una línea por hallazgo.
```
