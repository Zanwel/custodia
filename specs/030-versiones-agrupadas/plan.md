# Plan · SPEC-030

## Resumen técnico

Se añade al flujo un apartado sobre versiones compartidas, se ajustan la cancelación, la integración de ramas, la reapertura y la política de QA, y la suite compara el incremento de cada sección con el mayor de sus especificaciones. Aparte, se renombra la copia histórica de `borradores/` y se actualizan las instrucciones de SPEC-001.

## Contexto arquitectónico

`check_release_specs` (`tests/test_docs.py`) recibe las secciones de `parse_changelog` y las cabeceras de cada `spec.md`. `check_version_steps` valida los saltos y no cambia.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | El cambio de reglas del flujo y de `AGENTS.md` sigue esta especificación |
| II. Simplicidad arquitectónica | Se amplía una función existente, sin dependencias |
| III. Seguridad y privacidad | Sin datos personales ni cambios de seguridad |
| IV. Aislamiento de proyectos | Sin cambios |
| V. Resiliencia e integridad | No aplica: no hay estado del supervisor |
| VI. Verificación independiente | Revisión de especificación, de cada tarea y auditoría final con revisores de contexto nuevo |
| VII. Compatibilidad | Sin contratos afectados |
| VIII. Calidad y pruebas | Pruebas nuevas para los casos válidos y los errores. La comprobación sigue detectando incrementos incoherentes |
| IX. Trazabilidad | Cada tarea cita requisitos y criterios. El historial y las secciones publicadas se conservan |
| X. Autonomía controlada | El responsable autorizó la regla y el cambio de nombre |
| XI. Git y publicación | Commits locales. La publicación sigue sujeta a autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `specs/workflow.md` | Apartado «Versiones compartidas» y ajustes en registro, cancelación, integración y reapertura |
| `specs/qa-policy.md` | Ajustes administrativos de una sección compartida |
| `AGENTS.md`, `docs/development/release-process.md` | Resumen de la regla |
| `tests/test_docs.py` | Comparación con el mayor incremento y pruebas |
| `borradores/AGENTS.md` | Pasa a `borradores/AGENTS.borrador.md` |
| `specs/001-razonamiento-adaptativo/AGENTS.md` | Texto de registro |

## Diseño propuesto

1. `specs/workflow.md`, apartado nuevo «### Versiones compartidas» entre «Asignación y registro» y «Cancelación y recálculo»:

   ```markdown
   ### Versiones compartidas

   Los cambios que se publican juntos comparten una versión, una sección del registro y una release. Si los cambios de una petición son pequeños y se pueden revisar juntos, conviene una sola especificación con varias tareas. Los cambios grandes se dividen en especificaciones independientes, como indica [Cuándo se necesita una especificación](#cuándo-se-necesita-una-especificación), y comparten versión.

   Una versión está publicada si su sección figura en el `CHANGELOG.md` de `origin/main`. Compruébalo después de ejecutar `git fetch origin`. Cuando una especificación converge por primera vez:

   - Si la versión más reciente está publicada, abre una versión nueva. Una versión publicada no admite más especificaciones.
   - Si no lo está, se incorpora a ella, salvo que el responsable pida separarlas. El commit de convergencia añade su identificador a `Especificaciones` y su texto a la sección, y escribe esa versión en su cabecera.

   El `Incremento` de la sección es el mayor de los de sus especificaciones, y cada cabecera conserva el suyo. Si la incorporación lo eleva, el mismo commit recalcula la versión sobre la inmediatamente anterior a la sección y actualiza su encabezado, las cabeceras de todas sus especificaciones, `VERSION` y Configuración. Por ejemplo, si una Funcionalidad se incorpora a `3.2.1`, que era `PATCH` sobre `3.2.0`, la sección pasa a `MINOR` y a `3.3.0`. La sección conserva la fecha de la convergencia que la abrió.
   ```
2. En «Asignación y registro», la frase del formato de `Incremento` y la que describe la primera convergencia remiten a ese apartado.
3. En «Cancelación y recálculo», el primer párrafo distingue los dos casos: si la especificación cancelada es la única de su sección, la sección se elimina como hasta ahora. Si la comparte, se retiran su identificador y su texto, y el incremento de la sección pasa a ser el mayor de las restantes. Si cambia, se recalculan esa sección y las posteriores. En ambos casos la cabecera cancelada vuelve a `pendiente`. En el párrafo de la reapertura, el commit actualiza `Incremento` en la cabecera, la sección lleva el mayor de los de sus especificaciones y solo se recalcula si ese valor cambia. El párrafo de integración queda así:

   ```markdown
   Si `main` avanzó desde que la rama asignó su versión, el coordinador reúne en una sola sección las especificaciones de la rama que no están en una versión publicada, en un commit propio de recálculo. Si la versión más reciente de `main` no está publicada, se incorporan a su sección, como en [Versiones compartidas](#versiones-compartidas). Si lo está, abren una versión nueva sobre ella con el mayor de sus incrementos, también cuando la sección que compartían se publicó antes desde `main`. Por ejemplo, un `PATCH` que dio `2.5.2` en la rama da `2.6.1` si `2.6.0` está publicada en `main`, y se incorpora a `2.6.0` si no lo está. Si el responsable pidió separarlas, se reaplican sus incrementos del más antiguo al más reciente.
   ```
4. `specs/qa-policy.md`, en los ajustes administrativos de versionado: se añaden las líneas `Incremento` y `Especificaciones` de una sección compartida y el número de versión de sus demás especificaciones. La incorporación y su texto forman parte de la auditoría final de la especificación que se incorpora.
5. `AGENTS.md`, la línea de versionado queda así:

   ```markdown
   - Cada especificación declara su incremento y recibe una versión en la primera convergencia. Las que aún no se han publicado comparten versión y sección del registro, según [Versionado](specs/workflow.md#versionado).
   ```
6. `docs/development/release-process.md`, sección Versión: una frase equivalente con enlace a «Versiones compartidas».
7. `check_release_specs`: por cada especificación con cabecera, conserva el mensaje actual «Incremento de cabecera X, sección Y» si el incremento de la cabecera o el de la sección falta o no es válido, o si el de la cabecera supera al de la sección. Los valores solo se comparan por orden cuando ambos son válidos. Tras recorrer la sección, si la sección tiene un incremento válido, todas sus referencias tienen cabecera con incremento válido y el mayor es inferior al de la sección, informa «CHANGELOG.md, V: Incremento Y, el mayor de sus especificaciones es X».
8. `git mv borradores/AGENTS.md borradores/AGENTS.borrador.md`.
9. `specs/001-razonamiento-adaptativo/AGENTS.md`:

   ```markdown
   # Registro de la propuesta

   El [resumen](spec/overview.md) y el [manifiesto](spec/custodia.json) registran SPEC-001, implementada antes de adoptar SDD y marcada `LEGACY` en el [índice](../index.md). Este directorio se conserva como registro y no contiene trabajo pendiente. La política vigente es la de [SPEC-017](../017-adaptativo-tres-niveles/spec.md), y lo que queda por medir figura en el [roadmap](../roadmap.md). Las rutas de código y los comandos parten de la raíz del código fuente.

   Para cualquier cambio relacionado, aplica las [instrucciones de Custodia](../../AGENTS.md) y su [constitución](../constitution.md). Trabaja con repositorios temporales, conserva el aislamiento y ejecuta la suite desde la raíz. Las pruebas simuladas no necesitan datos ni sesiones de proyectos reales.
   ```

## Flujo de datos

No aplica: no hay datos ni llamadas del supervisor.

## Interfaces y contratos

El formato de `CHANGELOG.md` no cambia. Cambia la relación que la suite exige entre la línea `Incremento` de una sección y las cabeceras.

## Archivos relevantes

- `tests/release_notes.py`: ya propone el último commit de la cadena para varias especificaciones. No cambia.
- `specs/011-versionado/spec.md`: origen de la regla anterior. No cambia.

## Dependencias

Ninguna.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Asignar la versión al publicar y no en la convergencia | Cambia el momento de la auditoría y la Definition of Done. La incorporación logra el mismo resultado con menos cambios |
| Igualar el incremento de todas las cabeceras de la sección | Falsearía el tipo de cambio de cada especificación y obligaría a justificar incrementos superiores al mínimo |
| Corregir el contenido de `borradores/AGENTS.md` | Es un borrador histórico. Mantener dos copias de las instrucciones volvería a separarlas |
| Eliminar `borradores/AGENTS.md` | Perdería un archivo que SPEC-023 decidió conservar |

## Estrategia de implementación

T001 aplica los puntos 1 a 7 y T002 los puntos 8 y 9. Son independientes.

## Estrategia de pruebas

Pruebas unitarias en `tests/test_docs.py` con el repositorio sintético: sección compartida válida, incremento inferior, incremento superior, incremento de sección ausente y especificación legada. `./custodia test` valida enlaces, anclas y el registro real.

## Seguridad

No aplica: no cambia ninguna superficie.

## Privacidad

No aplica: no se leen ni guardan datos.

## Rendimiento

No aplica.

## Concurrencia

Dos ramas que convergen a la vez se reúnen al integrarse: la segunda se incorpora a la sección de la primera si no está publicada, o abre una versión nueva si lo está.

## Persistencia

No aplica.

## Recuperación

No aplica.

## Compatibilidad

Se conservan todos los contratos. Los registros anteriores, con incrementos iguales, siguen siendo válidos.

## Migraciones

No aplica.

## Rollback

Revertir los commits de T001 y T002.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| La comprobación deja pasar incrementos incoherentes | AC-004 exige que fallen los dos sentidos del error |
| Un agente modifica una versión publicada | El flujo define cómo comprobarlo y lo prohíbe |
| `tests/vigencia.py` muestra como candidatos los cambios de cabecera que la política considera administrativos | Limitación aceptada: solo examina especificaciones activas, y la [política de QA](../qa-policy.md#invalidación) deja la decisión sobre cada candidato al coordinador |
| Documentos históricos citan `borradores/AGENTS.md` | Lo nombran como texto y no como enlace. La suite comprueba los enlaces |
