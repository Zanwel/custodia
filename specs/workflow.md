# Flujo de trabajo

Este documento define cómo se desarrolla Custodia con especificaciones. Desarrolla la [constitución](constitution.md) y no puede contradecirla. Los roles y las revisiones se definen en la [política de QA](qa-policy.md). Las condiciones para empezar y cerrar están en la [Definition of Ready](definition-of-ready.md) y la [Definition of Done](definition-of-done.md).

Este flujo gobierna el repositorio de Custodia. Los proyectos que Custodia gestiona usan su propio contrato, [`custodia-sdd/1`](../docs/reference/managed-sdd-contract.md), y este documento no lo modifica. Los estados que define aquí no guardan relación con la máquina de estados del supervisor.

## Cuándo se necesita una especificación

Cuando el usuario pide una funcionalidad, una corrección o un cambio de arquitectura, el agente aplica este flujo sin esperar a que se lo recuerden. Si la petición encaja en el alcance de una especificación activa, continúa esa especificación. Si no encaja, crea una nueva. Divide los cambios grandes en especificaciones independientes y declara sus dependencias.

Un cambio es **editorial menor** si cumple estas tres condiciones:

1. Solo cambia Markdown o comentarios de código, sin tocar ninguna línea ejecutable.
2. No altera comportamiento, contratos, requisitos ni el significado de ninguna regla.
3. Corrige erratas, gramática, formato o enlaces, aclara o reordena un texto sin cambiar su significado, o alinea un documento descriptivo con el comportamiento vigente, comprobado en el código.

Cualquier otro cambio es **significativo**. Por ejemplo, los que modifican código ejecutable, estilos o pruebas de `core/`, `web/`, `custodia` o `tests/`, un contrato (la CLI, la API del panel, la configuración, los archivos de estado o `custodia-sdd/1`), la seguridad, el aislamiento, los permisos, las dependencias o el significado de una regla de la constitución, de los documentos normativos de `specs/`, de `AGENTS.md` o de una especificación aprobada.

Ante la duda, el cambio es significativo. Un cambio significativo pequeño requiere una especificación pequeña, no menos rigor.

| Ejemplo | Clase |
| --- | --- |
| Corregir una errata o un enlace roto en `docs/` | Editorial |
| Cambiar en `docs/` un valor que no coincide con el código, después de comprobar que el código es el correcto | Editorial |
| Reordenar una sección sin cambiar lo que dice | Editorial |
| Corregir una errata en un comentario de `core/office.py` | Editorial |
| Añadir una opción a la CLI o un campo a la API | Significativo, Funcionalidad |
| Corregir un fallo de recuperación de `core/office.py` | Significativo, Corrección |
| Cambiar un límite de espera o un umbral | Significativo |
| Ajustar el estilo del panel | Significativo, porque cambia el comportamiento visible de `web/` |
| Aclarar la redacción de una regla de la constitución sin cambiar su significado | Editorial, versión PATCH |
| Añadir una regla al flujo de trabajo | Significativo, Proceso |

### Procedimiento editorial

1. Comprueba que el cambio cumple las tres condiciones. Si no las cumple, crea una especificación.
2. Ejecuta `./custodia test`. Si el cambio toca `web/`, aunque sea un comentario, haz también la comprobación en navegador del principio [VIII.3](constitution.md#viii-calidad-y-pruebas).
3. Pide una revisión proporcional a un revisor distinto del autor: un subagente o una sesión con contexto nuevo, o el responsable del proyecto. El revisor comprueba en el diff que el cambio es editorial y que la suite pasa.
4. El revisor examina el diff preparado (`git diff --cached`). Con su aprobación, haz el commit con una línea `Revisión editorial: APPROVED, <revisor>, <fecha>` en el mensaje. Una revisión puede cubrir varios cambios editoriales del mismo commit.

## Numeración

Cada especificación ocupa una carpeta `specs/NNN-nombre-en-kebab-case/`, con un número de tres cifras como mínimo y un nombre descriptivo en minúsculas, sin tildes.

1. Calcula el mayor número usado en el árbol de trabajo y en todas las ramas conocidas:

   ```bash
   { ls specs; git for-each-ref --format='%(refname)' refs/heads refs/remotes |
       xargs -r -I{} git ls-tree --name-only {} specs/ | sed 's|^specs/||'; } |
     grep -oE '^[0-9]{3,}' | sort -un | tail -1
   ```

2. Contrasta el resultado con el [índice](index.md) y el historial de carpetas (`git log --all --name-only --format= -- specs/`). Incluye los números retirados. Suma uno al máximo histórico y usa tres cifras como mínimo. Si no hay ninguno, empieza por 001.
3. Reserva el número de inmediato: crea la carpeta con `spec.md` en estado `DRAFT`, añade su fila a [index.md](index.md) y haz un commit local. Desde ese momento, el número es visible para cualquier agente que trabaje en este clon.
4. Si al integrar una rama en `main` su número ya existe allí, la rama que se integra después toma el siguiente número libre antes de integrarse. Renumera la carpeta y todos sus identificadores en un único commit que explique el motivo y la correspondencia entre los números antiguos y los nuevos. Es el único caso en que se renumera. Las rondas de revisión ya emitidas no se modifican: conservan los identificadores antiguos y se interpretan con esa correspondencia. La renumeración no cambia el contenido revisado, pero antes de integrar, el coordinador pide una ronda nueva de cada revisión vigente sobre el commit renumerado, para que su último veredicto cite el número nuevo.

No cambies nombres salvo causa excepcional documentada. No reutilices números eliminados ni renumeres especificaciones existentes. Los números son permanentes en cuanto llegan a `main`. No se reutilizan los números de especificaciones canceladas, sustituidas o abandonadas. El orden numérico no implica orden de ejecución: las dependencias se declaran en la cabecera.

## Identificadores

| Elemento | Formato | Ejemplo |
| --- | --- | --- |
| Especificación | `SPEC-NNN` | `SPEC-006` |
| Requisito funcional | `SPEC-NNN-FR-NNN` | `SPEC-006-FR-001` |
| Requisito no funcional | `SPEC-NNN-NFR-NNN` | `SPEC-006-NFR-001` |
| Criterio de aceptación | `SPEC-NNN-AC-NNN` | `SPEC-006-AC-001` |
| Tarea | `TNNN` en su `tasks.md`; `SPEC-NNN-TNNN` fuera de él | `SPEC-006-T001` |
| Decisión de arquitectura | `ADR-NNNN` | `ADR-0001` |

Los identificadores son secuenciales dentro de su especificación y no se reutilizan. Un requisito o un criterio retirado conserva su identificador y su línea se sustituye por `- ~~SPEC-NNN-FR-NNN~~ Retirado el AAAA-MM-DD: motivo.`, con `NFR` o `AC` según corresponda. La retirada sigue la [gestión de cambios](#gestión-de-cambios):

- Al retirar un requisito se retiran también los criterios que solo lo cubren, y los demás criterios dejan de citarlo.
- Una tarea sin commits ni revisiones que solo cubría elementos retirados se elimina de `tasks.md`. Su identificador no se reutiliza.
- Una tarea con commits o revisiones se conserva con sus referencias y su historial, y se marca `- Obligatoria: no` si solo cubría elementos retirados.

Los identificadores `RF` y `RNF` pertenecen al contrato de los proyectos gestionados y no se usan aquí.

## Artefactos

Cada especificación nueva contiene:

| Artefacto | Obligatorio | Se crea en |
| --- | --- | --- |
| `spec.md` | Sí | Fase 1 |
| `plan.md` | Sí | Fase 3 |
| `research.md`, `data-model.md`, `contracts/` | Si hay incertidumbre técnica, cambios de datos o cambios de interfaz | Fase 3 |
| `quickstart.md` | Si la comprobación manual aporta evidencia | Fase 3 |
| `checklists/requirements.md` | Sí | Fase 4 |
| `checklists/*.md` especializados | Si el riesgo lo justifica: seguridad, UX, recuperación, rendimiento o compatibilidad | Fase 4 |
| `tasks.md` | Sí | Fase 5 |
| `analysis.md` | Sí | Fase 6 |
| `reviews/spec-review.md` | Sí | Fase 7 |
| `reviews/TNNN-review.md` | Uno por tarea revisada | Fase 9 |
| `reviews/final-review.md` | Sí | Fase 11 |

Las plantillas están en [templates/](templates/). Ningún artefacto se crea vacío ni antes de su fase. Los contratos se escriben preferiblemente como pruebas o esquemas ejecutables. La profundidad de cada artefacto depende del riesgo del cambio.

## Formatos

`tests/test_docs.py` interpreta estos formatos. Las plantillas los aplican.

| Elemento | Formato |
| --- | --- |
| Cabecera de `spec.md` | Tras el título `# SPEC-NNN · Título`, las líneas `- Identificador: SPEC-NNN`, `- Estado: ESTADO`, `- Tipo: TIPO`, `- Creada: AAAA-MM-DD`, `- Dependencias:` y `- Relacionadas:` (las dos listas usan `ninguna` o `SPEC-NNN, …`), seguidas de `- Incremento: MAJOR\|MINOR\|PATCH` y `- Versión: pendiente` o `- Versión: X.Y.Z` |
| Campos adicionales de la cabecera | `- Bloqueo: motivo` si el estado es `BLOCKED`. `- Sustituida por: SPEC-NNN` si es `SUPERSEDED`. `- Cancelación: AAAA-MM-DD, motivo` si es `CANCELLED` |
| Tipo | `Funcionalidad`, `Corrección`, `Refactorización`, `Arquitectura`, `Seguridad`, `Documentación` o `Proceso` |
| Requisito | `- **SPEC-NNN-FR-NNN** (MUST) Texto.` o con `NFR`. La prioridad es `MUST`, `SHOULD` o `MAY` |
| Criterio | `- **SPEC-NNN-AC-NNN** (SPEC-NNN-FR-NNN, …) Given …, When …, Then ….` |
| Requisito o criterio retirado | `- ~~SPEC-NNN-FR-NNN~~ Retirado el AAAA-MM-DD: motivo.`, con `NFR` o `AC` según corresponda. Se puede seguir citando, pero no necesita cobertura |
| Tarea | Encabezado `### [ ] TNNN — Título`, o `### [x] TNNN — Título` si está verificada, seguido de los campos de la tabla siguiente |
| Revisión | Rondas `## Ronda N · AAAA-MM-DD` con los campos de la [política de QA](qa-policy.md#registro). Cada ronda termina con `- Veredicto: APPROVED`, `CHANGES_REQUESTED` o `BLOCKED`, y cuenta la última |
| Fila del índice | `\| SPEC-NNN \| Nombre \| ESTADO \| Tipo \| Dependencias \| [spec.md](NNN-nombre/spec.md) \| Revisión final \|` |
| ADR | `docs/adr/NNNN-nombre.md` con `- Identificador: ADR-NNNN` y `- Estado: PROPOSED`, `ACCEPTED`, `SUPERSEDED` o `DEPRECATED` |

Campos de una tarea, en este orden:

| Campo | Contenido |
| --- | --- |
| `- Estado:` | Uno de los estados de tarea |
| `- Requisitos:` | Identificadores FR y NFR de la especificación |
| `- Criterios asociados:` | Identificadores AC de la especificación |
| `- Dependencias:` | `ninguna` o `TNNN, …` |
| `- Archivos:` | Rutas que la tarea crea o modifica |
| `- Implementación:` | Cambio concreto |
| `- Aceptación:` | Condición observable que debe cumplirse |
| `- Validación:` | Órdenes que se ejecutan |
| `- Evidencias:` | Lo que debe quedar registrado |
| `- Commit:` | `pendiente` o uno o varios SHA |
| `- QA:` | `pendiente` o enlace a `reviews/TNNN-review.md` |
| `- Obligatoria: no` | Opcional. Por defecto, todas las tareas son obligatorias. Cada requisito MUST no retirado necesita al menos una tarea obligatoria, así que solo puede ser opcional una tarea que no sea la única que cubre un requisito MUST |
| `- Bloqueo:` | Motivo y quién puede resolverlo. Obligatorio si el estado es `BLOCKED` |

### Carpetas anteriores a la adopción

Las carpetas de SPEC-001 a SPEC-004 se crearon antes de este flujo y conservan sus propuestas en el formato de los proyectos gestionados. Las carpetas legadas que aún carecen de `spec.md` se conservan como registro y se comprueban sus enlaces y su fila del índice. En el índice, `LEGACY` indica que el trabajo se implementó antes de la adopción. Una propuesta legada sin implementar figura como `DRAFT`. Para retomarla, se redactan los artefactos vigentes en la misma carpeta, con su número original y la cabecera de versionado, como en SPEC-004.

## Versionado

La constante `VERSION` en [core/common.py](../core/common.py) es la versión SemVer del producto. Cada especificación declara `Incremento` y `Versión` desde que se crea. Los cambios editoriales menores se integran sin alterar la versión.

| Tipo de especificación | Incremento mínimo |
| --- | --- |
| Funcionalidad, Arquitectura | `MINOR` |
| Corrección, Refactorización, Seguridad, Documentación, Proceso | `PATCH` |

Un cambio incompatible exige `MAJOR` para cualquier tipo. En Compatibilidad, un incremento superior al mínimo exige `- Incremento justificado: motivo`. `MAJOR` exige también `- Incompatibilidad: contrato afectado`. Ambas líneas deben tener contenido. La segunda identifica la CLI, la API, la configuración, los archivos de estado o `custodia-sdd/1`. El revisor de la especificación y el auditor final comprueban el motivo y su correspondencia con el contrato. Un incremento `MAJOR` pone a cero los componentes `MINOR` y `PATCH`. Un incremento `MINOR` pone a cero `PATCH`.

### Asignación y registro

La cabecera lleva `- Versión: pendiente` hasta la primera convergencia. El commit que pasa por primera vez a `IN_FINAL_REVIEW` actualiza juntos `VERSION`, la cabecera, [CHANGELOG.md](../CHANGELOG.md) y el valor en [Configuración](../docs/reference/configuration.md#valores-por-defecto-y-límites). Ese diff forma parte de la auditoría final. La versión puede ser nueva o la que comparte con otras especificaciones, según [Versiones compartidas](#versiones-compartidas). La asignación se conserva si se vuelve a revisar requisitos o si la especificación queda bloqueada o sustituida. Otra convergencia reutiliza la asignación vigente.

El registro usa encabezados `## X.Y.Z · AAAA-MM-DD` en orden descendente. Las secciones nuevas llevan la fecha de primera convergencia, que se conserva al integrar o recalcular. Las secciones retroactivas llevan las fechas históricas de integración. Salvo la base `2.0.0`, cada sección lleva una línea `- Incremento: MAJOR`, `- Incremento: MINOR` o `- Incremento: PATCH` y una línea `- Especificaciones: SPEC-NNN`. En una sección con varias especificaciones, el incremento es el mayor de los suyos. Si hay varias referencias, sus identificadores se escriben sin Markdown, separados por coma y espacio. Los enlaces se incluyen en el texto de la sección. La suite identifica las especificaciones por la línea de metadatos. La base carece de ambas líneas.

### Versiones compartidas

Los cambios que se publican juntos comparten una versión, una sección del registro y una release. Si los cambios de una petición son pequeños y se pueden revisar juntos, conviene una sola especificación con varias tareas. Los cambios grandes se dividen en especificaciones independientes, como indica [Cuándo se necesita una especificación](#cuándo-se-necesita-una-especificación), y comparten versión.

Una versión está publicada si su sección figura en el `CHANGELOG.md` de `origin/main`. Compruébalo después de ejecutar `git fetch origin`. Cuando una especificación converge por primera vez:

- Si la versión más reciente está publicada, abre una versión nueva. Una versión publicada no admite más especificaciones.
- Si no lo está, se incorpora a ella, salvo que el responsable pida separarlas. El commit de convergencia añade su identificador a `Especificaciones` y su texto a la sección, y escribe esa versión en su cabecera.

El `Incremento` de la sección es el mayor de los de sus especificaciones, y cada cabecera conserva el suyo. Si la incorporación lo eleva, el mismo commit recalcula la versión sobre la inmediatamente anterior a la sección y actualiza su encabezado, las cabeceras de todas sus especificaciones, `VERSION` y Configuración. Por ejemplo, si una Funcionalidad se incorpora a `3.2.1`, que era `PATCH` sobre `3.2.0`, la sección pasa a `MINOR` y a `3.3.0`. La sección conserva la fecha de la convergencia que la abrió.

### Cancelación y recálculo

El commit que registra `CANCELLED` devuelve la cabecera a `- Versión: pendiente`. Si la especificación es la única de su sección, elimina la sección. Si la comparte, retira solo su identificador y su texto, y el incremento de la sección pasa a ser el mayor de las restantes. Si ese valor cambia, recalcula la sección sobre la versión inmediatamente anterior a ella.

Si se ha eliminado o recalculado una sección y quedan otras posteriores, reaplica todos sus incrementos del más antiguo al más reciente sobre la versión que las precede. El mismo commit sincroniza los encabezados del registro y las cabeceras afectadas y actualiza `VERSION` y Configuración con la última versión resultante.

Al retirar la última versión `2.5.2`, `VERSION` y Configuración recuperan el valor de la anterior, `2.5.1`. Al retirar `2.5.1` con `2.5.2` posterior y `2.5.0` como predecesora, se reaplica el incremento `PATCH` de la sección posterior sobre `2.5.0`. La sección de `2.5.2` y su cabecera pasan a `2.5.1`, igual que la constante y Configuración.

Si `main` avanzó desde que la rama asignó su versión, el coordinador recalcula en un commit propio:

- Una especificación que todavía no está `VERIFIED` integra `main` en la rama antes de su auditoría final y sigue [Versiones compartidas](#versiones-compartidas) con la versión más reciente de `main`. Por ejemplo, un `PATCH` que dio `2.5.2` en la rama se incorpora a `2.6.0` si esta no está publicada, o abre `2.6.1` si lo está.
- Una especificación ya `VERIFIED` conserva una versión propia, y las pendientes que comparten su sección siguen en ella, porque los commits que verifican las especificaciones de una sección deben formar una cadena para publicar su release. Las secciones de la rama reaplican sus incrementos del más antiguo al más reciente sobre la versión actual de `main`: el mismo `PATCH` da `2.6.1`.
- Si parte de las especificaciones de una sección de la rama ya está publicada, las demás forman una sección nueva con el mayor de sus incrementos.

Si una especificación reabierta después de su primera auditoría cambia su incremento, el commit que somete el cambio a revisión actualiza `Incremento` en su cabecera. Su sección lleva el mayor de los incrementos de sus especificaciones y solo se recalcula si ese valor cambia. En ese caso, aplica el nuevo incremento sobre la versión inmediatamente anterior y reaplica los incrementos de las secciones posteriores en orden. Por ejemplo, tras asignar `2.5.1` sobre `2.5.0` y una segunda corrección en `2.5.2`, la primera conserva `2.5.1` si sigue en `PATCH`. Si pasa a `MAJOR`, las dos asignaciones pasan a `3.0.0` y `3.0.1`. La constante y Configuración pasan a `3.0.1` y la siguiente auditoría de la primera especificación incluye el diff del recálculo.

En cada recálculo se documenta la correspondencia de versiones en el mensaje del commit y se sincronizan los metadatos del registro, las cabeceras, `VERSION` y Configuración. Se conservan las fechas, las descripciones de las secciones vigentes y los informes. La [política de QA](qa-policy.md#invalidación) delimita los ajustes administrativos. Ejecuta `./custodia test` con el resultado completo para comprobar la coherencia.

## Fases

Los papeles se definen en la [política de QA](qa-policy.md#roles). El coordinador puede asumir los de arquitecto e implementador, pero nunca el de revisor de su propio trabajo.

| Fase | Papel | Entradas | Salidas | Condición de salida |
| --- | --- | --- | --- | --- |
| 1. Specify | Arquitecto | Petición del usuario, constitución, código y documentación afectados | Carpeta reservada y `spec.md` en `DRAFT` con contexto, problema, objetivos, alcance, requisitos y criterios | Cada requisito es atómico y tiene al menos un criterio Given/When/Then |
| 2. Clarify | Arquitecto, y el responsable del proyecto en las decisiones de producto | `spec.md` | Sección de aclaraciones y suposiciones en `spec.md` | No quedan incertidumbres críticas. Las decisiones menores y reversibles se documentan como suposiciones |
| 3. Plan | Arquitecto | `spec.md` aclarada | `plan.md`, más `research.md`, `data-model.md`, `contracts/` y `quickstart.md` cuando procedan, y un ADR si la decisión es transversal | El plan cumple la constitución y permite implementar sin rediseñar. Todavía no se implementa nada |
| 4. Checklist | Arquitecto | `spec.md`, `plan.md` | `checklists/requirements.md` y las listas especializadas | Todos los puntos están marcados o justificados. Evalúa los requisitos, no el código |
| 5. Tasks | Arquitecto | `plan.md` | `tasks.md` | Cada tarea cita requisitos y criterios, tiene dependencias y produce un resultado revisable por separado |
| 6. Analyze | Arquitecto | Todos los artefactos, contratos y la constitución. Primero inspecciona en solo lectura la cobertura, coherencia, dependencias y verificabilidad | `analysis.md` | No quedan hallazgos CRITICAL ni HIGH abiertos. Cada corrección se hace en el documento responsable y el análisis se repite |
| 7. Spec Review | Revisor QA | Artefactos de las fases 1 a 6 en un commit | `reviews/spec-review.md` | Veredicto `APPROVED` y autorizaciones adicionales obtenidas. Se cumple la [Definition of Ready](definition-of-ready.md) y el estado pasa a `READY` |
| 8. Implement | Implementador | Tareas `READY` | Cambios, pruebas y un commit por tarea. Tarea en `IMPLEMENTED` | Las validaciones de la tarea pasan y el commit cita la tarea. Anota el SHA en el siguiente commit antes de pedir QA |
| 9. Task QA | Revisor QA | Tarea `IMPLEMENTED`, su commit y sus validaciones | `reviews/TNNN-review.md` | Con `APPROVED` y las dependencias verificadas, la tarea pasa a `VERIFIED`. Con `APPROVED` y alguna dependencia pendiente, sigue en `IN_QA` hasta que se verifique. Con `CHANGES_REQUESTED` vuelve a implementación con las observaciones |
| 10. Convergence | Coordinador | Todos los requisitos, la implementación completa y la salida de la [comprobación de vigencia](#trazabilidad) | Tareas nuevas para los hallazgos dentro del alcance y la decisión sobre cada aprobación candidata. Desviaciones justificadas de requisitos SHOULD o MAY registradas en `spec.md`. [Versión asignada](#asignación-y-registro) en el commit que solicita la primera auditoría final | Se verifica la cobertura de cada requisito y se justifican las desviaciones opcionales. No quedan hallazgos bloqueantes |
| 11. Final Audit | Revisor QA | La especificación completa en un commit y las validaciones de `quickstart.md` cuando exista | `reviews/final-review.md` | `APPROVED`. Se cumple la [Definition of Done](definition-of-done.md) y el estado pasa a `VERIFIED` |
| 12. Publication | Coordinador y responsable del proyecto | Commits locales verificados | Resumen de entrega y petición de autorización | El responsable autoriza ese push concreto. La publicación no forma parte de la Definition of Done |

```mermaid
flowchart TD
    C[Constitución] --> S1[1. Specify] --> S2[2. Clarify] --> S3[3. Plan e investigación]
    S3 --> S4[4. Checklist] --> S5[5. Tasks] --> S6[6. Analyze] --> S7{7. Spec Review}
    S7 -- CHANGES_REQUESTED --> F[Corrección en la fase afectada] --> S6
    S7 -- APPROVED --> S8[8. Implement y pruebas] --> S9{9. Task QA}
    S9 -- CHANGES_REQUESTED --> S8
    S9 -- APPROVED y quedan tareas --> S8
    S9 -- todas las tareas obligatorias verificadas --> S10{10. Convergence}
    S10 -- tareas nuevas --> S8
    S10 -- requisitos cubiertos --> S11{11. Final Audit}
    S11 -- CHANGES_REQUESTED --> S8
    S11 -- APPROVED --> L[Cierre local] --> A{Autorización del responsable}
    A -- concedida --> P[Push]
```

Un rechazo en la fase 7 se corrige en la fase donde está el problema y el análisis se repite antes de la siguiente ronda. En la fase 10, los hallazgos dentro del alcance se convierten en tareas nuevas que citan los requisitos existentes. Si exigen cambiar requisitos o ampliar el plan de forma sustancial, se aplica la [gestión de cambios](#gestión-de-cambios) antes de implementarlos.

## Estados de una especificación

El estado vive en la cabecera de `spec.md`, y [index.md](index.md) lo replica. Ambos se actualizan en el mismo commit.

La columna Papel indica quién decide o ejecuta la transición. La registra siempre el coordinador en `spec.md`, `tasks.md` e [index.md](index.md). Cuando una sesión trabaja sin otros agentes, ella misma es el coordinador. El revisor QA nunca registra transiciones: emite su veredicto en el informe y el coordinador actualiza los estados y los campos `- Bloqueo:` en el commit de registro. El responsable del proyecto decide las cancelaciones y el coordinador las registra. Cualquier papel puede señalar un bloqueo, pero lo registra el coordinador. Las mismas reglas valen para las tareas.

| Origen | Destino | Papel | Condición |
| --- | --- | --- | --- |
| — | `DRAFT` | Arquitecto | Se reserva el número |
| `DRAFT` | `IN_SPEC_REVIEW` | Arquitecto | Existen los artefactos obligatorios de las fases 1 a 6, el análisis no tiene hallazgos CRITICAL ni HIGH abiertos y se pide la revisión |
| `IN_SPEC_REVIEW` | `CHANGES_REQUESTED` | Coordinador | El último veredicto de `reviews/spec-review.md` es `CHANGES_REQUESTED` |
| `CHANGES_REQUESTED` | `IN_SPEC_REVIEW` | Arquitecto | Los hallazgos están corregidos, el análisis se ha repetido y se pide otra ronda |
| `IN_SPEC_REVIEW` | `READY` | Coordinador | Veredicto `APPROVED` y autorizaciones adicionales obtenidas |
| `READY` | `IN_PROGRESS` | Implementador | Empieza o se retoma la implementación con dependencias de especificación verificadas o legadas con evidencia |
| `READY`, `IN_PROGRESS` | `IN_SPEC_REVIEW` | Coordinador | Cambia de forma sustancial un requisito, un criterio, el plan o las tareas aprobadas |
| `IN_PROGRESS` | `IN_FINAL_REVIEW` | Coordinador | Todas las tareas obligatorias están `VERIFIED`, la convergencia no deja hallazgos abiertos y se pide la auditoría final |
| `IN_FINAL_REVIEW` | `IN_PROGRESS` | Coordinador | El último veredicto de `reviews/final-review.md` es `CHANGES_REQUESTED`. El coordinador convierte los hallazgos en tareas |
| `IN_FINAL_REVIEW` | `VERIFIED` | Coordinador | Veredicto `APPROVED` de la auditoría final |
| `DRAFT`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `IN_PROGRESS`, `IN_FINAL_REVIEW` | `BLOCKED` | Coordinador | Un veredicto `BLOCKED`, una decisión pendiente del responsable o una dependencia impiden avanzar. Se registra `- Bloqueo:` |
| `BLOCKED` | Estado anterior al bloqueo | Coordinador | El bloqueo se ha resuelto y se retira `- Bloqueo:` |
| Cualquiera salvo `VERIFIED`, `CANCELLED` y `SUPERSEDED` | `CANCELLED` | Responsable del proyecto | Se abandona el trabajo. Se registra `- Cancelación:` |
| Cualquiera salvo `CANCELLED` y `SUPERSEDED` | `SUPERSEDED` | Coordinador | Otra especificación la sustituye. Se registra `- Sustituida por:` |

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> IN_SPEC_REVIEW
    IN_SPEC_REVIEW --> CHANGES_REQUESTED
    CHANGES_REQUESTED --> IN_SPEC_REVIEW
    IN_SPEC_REVIEW --> READY
    READY --> IN_PROGRESS
    READY --> IN_SPEC_REVIEW
    IN_PROGRESS --> IN_SPEC_REVIEW
    IN_PROGRESS --> IN_FINAL_REVIEW
    IN_FINAL_REVIEW --> IN_PROGRESS
    IN_FINAL_REVIEW --> VERIFIED: auditoría final APPROVED
    DRAFT --> BLOCKED
    BLOCKED --> DRAFT: si era el estado anterior
    IN_SPEC_REVIEW --> BLOCKED
    BLOCKED --> IN_SPEC_REVIEW: si era el estado anterior
    CHANGES_REQUESTED --> BLOCKED
    BLOCKED --> CHANGES_REQUESTED: si era el estado anterior
    READY --> BLOCKED
    BLOCKED --> READY: si era el estado anterior
    IN_PROGRESS --> BLOCKED
    BLOCKED --> IN_PROGRESS: si era el estado anterior
    IN_FINAL_REVIEW --> BLOCKED
    BLOCKED --> IN_FINAL_REVIEW: si era el estado anterior
    DRAFT --> CANCELLED
    IN_SPEC_REVIEW --> CANCELLED
    CHANGES_REQUESTED --> CANCELLED
    READY --> CANCELLED
    IN_PROGRESS --> CANCELLED
    IN_FINAL_REVIEW --> CANCELLED
    BLOCKED --> CANCELLED
    DRAFT --> SUPERSEDED
    IN_SPEC_REVIEW --> SUPERSEDED
    CHANGES_REQUESTED --> SUPERSEDED
    READY --> SUPERSEDED
    IN_PROGRESS --> SUPERSEDED
    IN_FINAL_REVIEW --> SUPERSEDED
    BLOCKED --> SUPERSEDED
    VERIFIED --> SUPERSEDED
```

Las especificaciones canceladas o sustituidas conservan su carpeta y su fila en el índice. Una especificación verificada evoluciona con especificaciones nuevas que la citan en `- Relacionadas:`.

## Estados de una tarea

El estado vive solo en `tasks.md`. La casilla `[x]` equivale a `VERIFIED` y exige una revisión `APPROVED` de la tarea. El implementador puede llevar una tarea hasta `IMPLEMENTED`. **`IMPLEMENTED` no significa `VERIFIED`.**

| Origen | Destino | Papel | Condición |
| --- | --- | --- | --- |
| — | `PENDING` | Arquitecto | La tarea se crea en `tasks.md` |
| `PENDING` | `READY` | Coordinador | La especificación está en `READY` o `IN_PROGRESS` y cada dependencia está en `VERIFIED` |
| `READY` | `IN_PROGRESS` | Implementador | Empieza el trabajo |
| `IN_PROGRESS` | `IMPLEMENTED` | Implementador | Las validaciones de la tarea pasan y existe su commit, anotado en `- Commit:` |
| `IMPLEMENTED` | `IN_QA` | Coordinador | Se pide la revisión de la tarea |
| `IN_QA` | `VERIFIED` | Coordinador | El último veredicto de `reviews/TNNN-review.md` es `APPROVED`, el commit revisado contiene el de la tarea y todas sus dependencias están `VERIFIED`. No queda ninguna comprobación obligatoria pendiente |
| `IN_QA` | `CHANGES_REQUESTED` | Coordinador | El último veredicto de `reviews/TNNN-review.md` es `CHANGES_REQUESTED` |
| `CHANGES_REQUESTED` | `IN_PROGRESS` | Implementador | Empieza la corrección de los hallazgos |
| `IN_QA` | `IN_PROGRESS` | Coordinador | Un cambio en el alcance de la tarea invalida una aprobación que esperaba a sus dependencias o una revisión en curso, según la [política de QA](qa-policy.md#invalidación) |
| `VERIFIED` | `IN_PROGRESS` | Coordinador | Un cambio posterior invalida la aprobación según la [política de QA](qa-policy.md#invalidación). Se desmarca la casilla |
| `PENDING`, `READY`, `IN_PROGRESS`, `IMPLEMENTED`, `IN_QA`, `CHANGES_REQUESTED` | `BLOCKED` | Coordinador | Un veredicto `BLOCKED` o un impedimento que la tarea no puede resolver. Se registra `- Bloqueo:` |
| `BLOCKED` | Estado anterior al bloqueo | Coordinador | El bloqueo se ha resuelto y se retira `- Bloqueo:` |

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> READY
    READY --> IN_PROGRESS
    IN_PROGRESS --> IMPLEMENTED
    IMPLEMENTED --> IN_QA
    IN_QA --> CHANGES_REQUESTED
    CHANGES_REQUESTED --> IN_PROGRESS
    IN_QA --> IN_PROGRESS: aprobación o revisión invalidada
    IN_QA --> VERIFIED: APPROVED y dependencias verificadas
    VERIFIED --> IN_PROGRESS: aprobación invalidada
    PENDING --> BLOCKED
    BLOCKED --> PENDING: si era el estado anterior
    READY --> BLOCKED
    BLOCKED --> READY: si era el estado anterior
    IN_PROGRESS --> BLOCKED
    BLOCKED --> IN_PROGRESS: si era el estado anterior
    IMPLEMENTED --> BLOCKED
    BLOCKED --> IMPLEMENTED: si era el estado anterior
    IN_QA --> BLOCKED
    BLOCKED --> IN_QA: si era el estado anterior
    CHANGES_REQUESTED --> BLOCKED
    BLOCKED --> CHANGES_REQUESTED: si era el estado anterior
```

Si una dependencia cambia, aplica la [invalidación](qa-policy.md#invalidación) también a las tareas que dependen de ella. La excepción temporal para las dependencias dentro de un lote de SPEC-005 está acotada en su [plan](005-sdd-foundation/plan.md#estrategia-de-implementación).

## Progreso

El progreso de una especificación es el porcentaje de tareas obligatorias en `VERIFIED` sobre el total de tareas obligatorias, redondeado hacia abajo. Las tareas con `- Obligatoria: no` no cuentan. Si una especificación necesita ponderaciones, las define y justifica `plan.md` antes de la fase 8. Sin tareas obligatorias el porcentaje queda sin definir. Un 100 % no cierra la especificación: falta la auditoría final.

## Trazabilidad

La cadena se reconstruye a partir de los propios artefactos:

```text
SPEC-NNN → SPEC-NNN-FR-NNN → SPEC-NNN-AC-NNN → TNNN → prueba → commit → reviews/TNNN-review.md
```

`./custodia test` ejecuta `tests/test_docs.py`, que detecta requisitos sin criterio o sin tarea, criterios sin tarea, tareas sin requisitos, identificadores duplicados, dependencias inexistentes o circulares, casillas que no corresponden a su estado, tareas verificadas sin revisión aprobada, commits citados que no existen o que no contiene el commit revisado, y estados incoherentes con el índice. No detecta las aprobaciones invalidadas por cambios posteriores: de eso se encarga una orden aparte, de solo lectura, que aplica las reglas de [invalidación](qa-policy.md#invalidación).

```bash
python3 tests/vigencia.py
```

La orden recorre las especificaciones activas del índice y escribe una línea por revisión: `vigente`, `sin aprobación vigente` cuando la última ronda no está aprobada, `candidatos` con los commits y archivos posteriores que cambian su alcance, o `error` con el motivo. Termina con código 0 sin candidatos ni errores, 1 con candidatos y 2 con algún error, que prevalece sobre el 1. Compara el commit revisado con `HEAD`, no con el árbol de trabajo. El alcance de una tarea son las rutas entre comillas invertidas de su campo `Archivos`, con «ambos README» como los dos README; una carpeta solo cubre su contenido si su ruta termina en `/`.

Ejecútala antes de pedir la revisión de una tarea o la auditoría final y en la convergencia. Cada candidato es una decisión del coordinador, no una invalidación automática: o el cambio invalida la aprobación y se aplica la [invalidación](qa-policy.md#invalidación), o no la invalida y se explica por qué en el cuerpo del commit que pide la revisión. La orden no examina el árbol de trabajo, las dependencias ni las entradas de la revisión, que siguen a cargo del coordinador.

## Gestión de cambios

Una especificación aprobada no se modifica en silencio para adaptarla a una implementación.

1. Identifica el requisito, el criterio o la decisión afectados.
2. Registra la propuesta en `spec.md`, en la sección de aclaraciones, con la fecha y el motivo.
3. Evalúa el impacto en el plan, las tareas, los contratos y las aprobaciones.
4. Si el cambio pertenece al alcance de la especificación, actualízala. Si no, crea una especificación nueva vinculada en `- Relacionadas:`.
5. Actualiza `plan.md` y `tasks.md` y repite el análisis.
6. Invalida las aprobaciones afectadas: la especificación vuelve a `IN_SPEC_REVIEW` y se desmarcan las tareas verificadas afectadas y se registra su vuelta a `IN_PROGRESS`. Detén las dependientes hasta verificar de nuevo sus prerrequisitos.
7. Pide una revisión de los artefactos modificados. Durante esa revisión se suspende la implementación de la especificación.
8. Tras la aprobación, continúa la implementación.

Las observaciones de QA dentro del alcance se corrigen en la especificación activa, sin crear otra. La deuda técnica ajena al alcance se registra en [roadmap.md](roadmap.md) y no se resuelve sin especificación.

## Discrepancias

Cuando la especificación, la documentación y el código no coinciden:

1. Busca en el historial y en las especificaciones si existe un cambio aprobado que explique la diferencia.
2. Si la documentación describe mal el comportamiento vigente, corrígela con el [procedimiento editorial](#procedimiento-editorial).
3. Si el código no cumple un requisito aprobado, trátalo como un defecto: tarea nueva en la especificación activa o especificación de tipo Corrección.
4. No cambies un requisito para que coincida con una implementación incorrecta.
5. Si dos documentos se contradicen, aplica el de mayor rango según la [constitución](constitution.md#jerarquía) y registra la discrepancia.

## Bloqueos

1. El coordinador registra `- Bloqueo:` en la tarea o en la cabecera de `spec.md` con el motivo, lo que falta y quién puede resolverlo. Si detecta el bloqueo otro papel, se lo comunica con esos datos.
2. El coordinador hace un commit con el registro.
3. Continúa con las tareas independientes cuyas dependencias y garantías lo permitan.
4. Si el bloqueo requiere una decisión de producto, una autorización o una operación que la [constitución](constitution.md#x-autonomía-controlada) reserva al responsable, pregúntale y espera su respuesta.
5. Al resolverse, retira `- Bloqueo:` y devuelve el elemento a su estado anterior.

## Trabajo en paralelo

1. Asigna a cada agente tareas sin archivos ni contratos compartidos, o usa ramas o worktrees separados.
2. Solo el coordinador edita los archivos compartidos: `spec.md`, `tasks.md`, [index.md](index.md) y los índices de documentación.
3. Los cambios de contratos compartidos se coordinan antes de implementarse.
4. Tras integrar el trabajo de varios agentes, ejecuta de nuevo las pruebas afectadas.
5. Varias aprobaciones aisladas no garantizan el resultado combinado. La auditoría final revisa el conjunto.

## Commits e integración

- Haz commits pequeños y trazables. Los mensajes siguen Conventional Commits con la descripción en español: `tipo(ámbito): descripción`. Tipos: `feat`, `fix`, `docs`, `test`, `refactor` y `chore`. El ámbito es `spec-NNN` o el área afectada.
- Commit de tarea: `feat(spec-006): T003 valida las transiciones`. El cuerpo indica la tarea, el estado `IMPLEMENTED` y el resultado de las validaciones.
- Checkpoint: `chore(spec-006): checkpoint de T003`. Guarda trabajo incompleto, la tarea sigue en `IN_PROGRESS` y el cuerpo incluye `Siguiente paso:` y la acción concreta.
- Registro de QA: `docs(spec-006): registra la revisión de T003`. Solo actualiza estados, casillas, los campos `Commit`, `QA` y `- Bloqueo:` y la fila del índice, e incorpora los informes.
- Un commit nunca equivale a una aprobación. Las reglas previas a cada commit, al push y a las operaciones destructivas están en la [constitución](constitution.md#xi-git-y-publicación).
- Si se reconoce coautoría, utiliza únicamente `Co-Authored-By` con atribución pública veraz y autorizada. No se incluyen identificadores de sesión ni de cuenta.
- La integración en `main` debe conservar los commits citados en las revisiones: avance rápido o commit de merge, nunca squash ni rebase de commits revisados. Integrar en `main` y publicar distribuye la versión a quien ejecute `custodia update`. La guía de publicación se mantiene en `docs/development/release-process.md`.

## Reanudación

Ante una sesión nueva, una compactación del contexto, una interrupción o un cambio de agente:

1. Ejecuta `git status` y `git log --oneline -15`. No descartes cambios sin confirmar: pueden ser del usuario o de otro agente.
2. Identifica la especificación activa: la rama `NNN-nombre` y las filas de [index.md](index.md) en `DRAFT`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `IN_PROGRESS`, `IN_FINAL_REVIEW` o `BLOCKED`.
3. Lee su `spec.md`, su `plan.md` y su `tasks.md`.
4. Lee la última ronda de cada revisión pendiente o rechazada.
5. Comprueba los estados con evidencia: `./custodia test` valida casillas, revisiones y commits citados. Las tareas en `IN_PROGRESS` o `IMPLEMENTED` se contrastan con `git log` y con el último checkpoint.
6. Identifica los cambios sin verificar con `git diff` desde el último commit revisado.
7. Continúa desde el último punto verificable: la primera tarea no verificada cuyas dependencias lo permitan. No repitas tareas verificadas.

## Relevo entre agentes y proveedores

Antes de detenerse por fin de sesión, agotamiento de cuota o cambio de proveedor, el agente:

1. Hace un commit local con el trabajo, aunque esté incompleto, como checkpoint.
2. Actualiza los estados de `tasks.md`.
3. Escribe en el cuerpo del checkpoint la última tarea implementada, las revisiones pendientes, los errores encontrados y el siguiente paso concreto.
4. Registra las decisiones nuevas en las aclaraciones de `spec.md` o en `plan.md`, nunca solo en la conversación.

El agente que continúa aplica la [reanudación](#reanudación). Cambiar de proveedor o de modelo no invalida una revisión si los artefactos y el código revisados no han cambiado. Las guías de cada herramienta están en `docs/development/`.
