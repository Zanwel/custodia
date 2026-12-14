# Plan · SPEC-005 · Adopción de SDD para el desarrollo de Custodia

[Especificación](spec.md) · [Investigación](research.md) · [Tareas](tasks.md) · [Análisis](analysis.md) · [Comprobación manual](quickstart.md)

## Resumen técnico

La adopción solo cambia documentación y añade una prueba de la suite. Crea los documentos normativos de `specs/` y traslada las secciones de los cuatro documentos de `docs/` a una estructura por responsabilidades mediante un script determinista que reescribe los enlaces. Además, añade documentos de referencia y de desarrollo derivados del código actual. `tests/test_docs.py` convierte las reglas de enlaces, identificadores, trazabilidad y aprobaciones en comprobaciones ejecutables.

## Contexto arquitectónico

El supervisor no lee ningún documento de `specs/` ni de `docs/` durante su funcionamiento normal. Hay tres acoplamientos con la documentación, todos verificados en la [investigación](research.md#hallazgos-de-la-auditoría):

| Acoplamiento | Efecto en este plan |
| --- | --- |
| `tests/test_core.py:714` lee el primer bloque JSON de `docs/sdd.md` | La tarea T007 cambia esa ruta y no toca el bloque |
| `tests/test_core.py:735` comprueba un único ejemplo `custodia add … --plan` por README y carga `docs/plan-ejemplo.json` | Los README conservan ese ejemplo y el JSON no se mueve |
| `core/legacy.py:158` lee `specs/*/tasks.md` en repositorios con `supervision/runner.py` | Custodia no tiene ese archivo. `specs/005-sdd-foundation/tasks.md` no se lee |

## Comprobación de la constitución

Se comprueba contra la vigente (`constitution.md` en la raíz) y contra la propuesta 1.0.0 (`specs/constitution.md`).

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Esta especificación pasa por las 12 fases. La implementación espera a la revisión de especificación aprobada |
| II. Simplicidad | Solo Markdown y una prueba con la biblioteca estándar. Sin dependencias, herramientas ni perfiles nuevos |
| III. Seguridad y privacidad | Sin cambios en el panel ni en los permisos. Escaneo de privacidad en [quickstart.md](quickstart.md#5-privacidad) y lista de [seguridad](checklists/security.md) |
| IV. Aislamiento | No se tocan `.local/`, los proyectos gestionados ni los supervisores externos. La prueba usa árboles temporales |
| V. Resiliencia | Sin cambios en recuperación, bloqueos ni pasarelas. El progreso se guarda con un commit por tarea |
| VI. Verificación independiente | Revisores con contexto nuevo para la especificación, cada tarea y la auditoría final |
| VII. Compatibilidad | CLI, API, configuración y `custodia-sdd/1` intactos. Cambian solo rutas de documentación, con la tabla de traslados |
| VIII. Calidad y pruebas | `./custodia test` al cerrar cada tarea, sobre el árbol integrado de su lote. `tests/test_docs.py` incluye pruebas negativas |
| IX. Trazabilidad | Formatos de identificadores y comprobaciones automáticas de cobertura y aprobaciones |
| X. Autonomía controlada | Alcance cerrado. Las decisiones de producto pendientes quedan en el roadmap |
| XI. Git y publicación | Rama local, commits por tarea y ningún push sin autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `specs/` | Documentos normativos, plantillas, índice, roadmap y SPEC-005. En 001 a 004 solo cambian enlaces |
| `docs/` | Nueva estructura por responsabilidades, índice y ADR |
| Raíz | `AGENTS.md` reescrito, `CLAUDE.md`, archivos de comunidad, enlaces y secciones de los README, y retirada de `constitution.md` |
| `tests/` | `test_docs.py` nuevo y una línea de `test_core.py` |

## Diseño propuesto

### Estructura objetivo

```text
AGENTS.md · CLAUDE.md · README.md · README.en.md
CONTRIBUTING.md · CHANGELOG.md · SECURITY.md · CODE_OF_CONDUCT.md
docs/
  README.md
  architecture/   overview · scheduling-and-concurrency · orchestration · recovery · reasoning
                  telemetry · state-and-persistence · frontend · sandbox-and-security
  guides/         managed-projects · spec-driven-development · troubleshooting
  integrations/   coding-agents · inference-engines
  reference/      cli · api · configuration · glossary · managed-sdd-contract · agent-environment
  operations/     service-management · backup-and-restore
  development/    setup · coding-standards · testing · validation · release-process
                  claude-code · codex · opencode
  adr/            README · 0000-template
  panel.png · panel.en.png · plan-ejemplo.json
specs/
  README · constitution · workflow · index · roadmap · definition-of-ready · definition-of-done · qa-policy
  templates/      spec · plan · tasks · research · data-model · quickstart · checklist · analysis · review
  001…004         formato legado custodia-sdd/1
  005-sdd-foundation/
```

### Diferencias con la estructura de referencia

| Referencia | Decisión | Motivo |
| --- | --- | --- |
| `getting-started/` | Se omite | El README es el inicio rápido. La instalación va en `operations/service-management.md` y la configuración en `reference/configuration.md` |
| `architecture/components.md` | Dentro de `overview.md` | La tabla de módulos y el diagrama de componentes forman una sola vista |
| `architecture/agent-lifecycle.md`, `qa-verification.md` | Dentro de `orchestration.md` y `recovery.md` | El ciclo de una tarea ya describe sesión, QA y recuperación como un único proceso numerado |
| `guides/manual-plans.md`, `watch-mode.md` | Se omiten | Su único contenido actual está en el README y en `orchestration.md`. Crearlos duplicaría texto |
| `integrations/opencode.md`, `codex.md`, `claude-code.md` | `integrations/coding-agents.md` | Los tres comparten mecanismo de sesión, sandbox y recibo. Las diferencias caben en una tabla |
| `development/repository-structure.md`, `debugging.md` | Dentro de `setup.md`, `testing.md` y `guides/troubleshooting.md` | Su contenido sería una sección breve |
| `operations/monitoring.md`, `incident-response.md` | Se omiten | No existe un procedimiento real que documentar. Inventarlo contravendría el encargo |
| Añadido `architecture/reasoning.md` | Nuevo archivo | El razonamiento es un componente propio (`core/reasoning.py`) con una sección extensa |
| Añadido `development/opencode.md` | Nuevo archivo | El encargo exige poder desarrollar con OpenCode con las mismas garantías |

No se crean ADR. Ninguna decisión de esta adopción cambia la arquitectura del supervisor.

### Tabla de traslados

Cada sección se traslada completa. Solo cambian los destinos de los enlaces, los niveles de encabezado y las [reescrituras justificadas](#reescrituras-justificadas).

| Origen | Sección | Destino | Encabezado en destino |
| --- | --- | --- | --- |
| `docs/operacion.md` | Arquitectura | `docs/architecture/overview.md` | H1 |
| `docs/operacion.md` | Instalación y servicio · Actualizar Custodia | `docs/operations/service-management.md` | `##` bajo H1 «Gestión del servicio» |
| `docs/operacion.md` | Estados de un proyecto · Supervisores externos | `docs/guides/managed-projects.md` | `##` bajo H1 «Proyectos gestionados» |
| `docs/operacion.md` | Cola | `docs/architecture/scheduling-and-concurrency.md` | H1 |
| `docs/operacion.md` | Ciclo de una tarea | `docs/architecture/orchestration.md` | H1 |
| `docs/operacion.md` | Vigilante de sesión · Recuperación con Contexto e Interrupciones y reinicios | `docs/architecture/recovery.md` | `##` y `###` bajo H1 «Vigilancia y recuperación» |
| `docs/operacion.md` | Razonamiento del modelo local con Generación prolongada | `docs/architecture/reasoning.md` | H1 y `##` |
| `docs/operacion.md` | Documentación con agentes | `docs/guides/spec-driven-development.md` | `##` bajo H1 «SDD en proyectos gestionados» |
| `docs/operacion.md` | Telemetría | `docs/architecture/telemetry.md` | H1 |
| `docs/operacion.md` | Datos | `docs/architecture/state-and-persistence.md` | H1 |
| `docs/operacion.md` | Copias de seguridad y traslado | `docs/operations/backup-and-restore.md` | H1 |
| `docs/operacion.md` | Diagnóstico | `docs/guides/troubleshooting.md` | H1 |
| `docs/sdd.md` | Título, introducción, Estructura, Manifiesto, Validación | `docs/reference/managed-sdd-contract.md` | Sin cambios |
| `docs/sdd.md` | Importar una especificación existente · Releer una especificación | `docs/guides/spec-driven-development.md` | `##` |
| `docs/entorno.md` | Completo | `docs/reference/agent-environment.md` | Sin cambios |
| `docs/validacion.md` | Cómo reproducir las pruebas · Cobertura · Pruebas con inferencia real · Límites | `docs/development/testing.md` | `##` bajo H1 «Pruebas» |
| `docs/validacion.md` | Actualización desde GitHub · Razonamiento adaptativo · Correcciones de la auditoría · Comprobación de la documentación | `docs/development/validation.md` | `##` bajo H1 «Registro de validación» |
| `constitution.md` y reglas de `AGENTS.md` | Todas | `specs/constitution.md` | Reorganizadas en principios. Correspondencia en [analysis.md](analysis.md#correspondencia-de-reglas) |

Los enlaces sin ancla a los archivos antiguos se reescriben así: `docs/operacion.md` a `docs/README.md`, `docs/entorno.md` a `docs/reference/agent-environment.md`, `docs/sdd.md` a `docs/reference/managed-sdd-contract.md` y `docs/validacion.md` a `docs/development/validation.md`.

### Reescrituras justificadas

| Id | Texto antiguo | Cambio | Motivo |
| --- | --- | --- | --- |
| R1 | H1 «Operación» y «Validación de Custodia 2.0» | Se sustituyen por los H1 de la tabla | El archivo de origen se divide |
| R2 | Párrafo de `docs/sdd.md` que empieza «Las propuestas del propio supervisor se guardan en specs/» | Se sustituye por una referencia a `specs/workflow.md` y al formato legado de 001 a 004 | Era la mezcla de ámbitos que resuelve esta especificación |
| R3 | Frase de `docs/sdd.md` «El archivo constitution.md recoge las reglas de desarrollo del supervisor» | Pasa a nombrar y enlazar `specs/constitution.md` | La constitución cambia de ubicación |
| R4 | Ninguno. Introducción nueva en `docs/development/validation.md` | Relaciona cada recuento de pruebas con su commit | Un lector podría tomar «154 pruebas» por un error. Era el recuento de `6041679` |
| R5 | Ninguno. Introducción nueva en `docs/guides/spec-driven-development.md` | Indica que la guía trata de proyectos gestionados y enlaza `specs/workflow.md` | Evita confundir ambos ámbitos SDD |

Los manifiestos `spec/custodia.json` de 001 y 004 citan `docs/operacion.md` y `docs/validacion.md` en `files`. No se modifican. En 001 son el registro de lo implementado. En 004, la adaptación al formato vigente reescribirá esas rutas.

### Reglas de reescritura de enlaces

1. Cada encabezado trasladado conserva su texto, así que su ancla no cambia. Las anclas siguen las reglas de GitHub: minúsculas, letras con tilde conservadas, espacios a guiones y puntuación eliminada.
2. Un script construye el mapa `(archivo antiguo, ancla) → (archivo nuevo, ancla)` a partir de la tabla y reescribe los enlaces de todo el Markdown versionado y de los atributos `href` y `src` de los README.
3. Los enlaces a anclas del mismo archivo que ahora quedan en otro pasan a ser enlaces entre archivos.
4. Las rutas relativas se recalculan desde la ubicación nueva de cada archivo.
5. Tras el script, la comprobación de enlaces de [quickstart.md](quickstart.md#3-enlaces-y-anclas) y la de conservación deben terminar sin incidencias.

## Formatos legibles por la prueba

`tests/test_docs.py` interpreta estos formatos. Las plantillas de T005 los reproducen y la prueba comprueba que las plantillas los cumplen.

| Elemento | Formato |
| --- | --- |
| Cabecera de `spec.md` | Tras el H1 `# SPEC-NNN · Título`, líneas `- Identificador: SPEC-NNN`, `- Estado: ESTADO`, `- Tipo: TIPO`, `- Creada: AAAA-MM-DD`, `- Dependencias: ninguna` o `SPEC-NNN, …` y `- Relacionadas: ninguna` o `SPEC-NNN, …` |
| Tipos | `Funcionalidad`, `Corrección`, `Refactorización`, `Arquitectura`, `Seguridad`, `Documentación`, `Proceso` |
| Requisito | `- **SPEC-NNN-FR-NNN** (MUST) Texto` o con `NFR`. Prioridad `MUST`, `SHOULD` o `MAY` |
| Criterio | `- **SPEC-NNN-AC-NNN** (SPEC-NNN-FR-NNN, …) Given … When … Then …` |
| Tarea | Encabezado `### [ ] TNNN — Título` o `### [x] TNNN — Título`, seguido de los campos de la tabla siguiente |
| Revisión | Rondas `## Ronda N · AAAA-MM-DD`. Cada ronda incluye `- Commit revisado: SHA` y termina con `- Veredicto: APPROVED`, `CHANGES_REQUESTED` o `BLOCKED`. Cuenta la última ronda completa |
| Índice | Filas `\| SPEC-NNN \| Nombre \| ESTADO \| Tipo \| Dependencias \| [spec.md](…) \| Revisión final \|` |
| ADR | `docs/adr/NNNN-nombre.md` con `- Identificador: ADR-NNNN` y `- Estado: PROPOSED`, `ACCEPTED`, `SUPERSEDED` o `DEPRECATED` |

Campos de cada tarea, en este orden:

| Campo | Contenido |
| --- | --- |
| `- Estado:` | Uno de los 8 estados de tarea |
| `- Requisitos:` | Identificadores FR y NFR de la misma especificación |
| `- Criterios asociados:` | Identificadores AC de la misma especificación |
| `- Dependencias:` | `ninguna` o `TNNN, …` |
| `- Archivos:` | Rutas afectadas |
| `- Implementación:` | Cambio concreto |
| `- Aceptación:` | Condición observable de la tarea |
| `- Validación:` | Órdenes que se ejecutan |
| `- Evidencias:` | Lo que debe quedar registrado |
| `- Commit:` | `pendiente` o uno o varios SHA |
| `- QA:` | `pendiente` o enlace a `reviews/TNNN-review.md` |
| `- Obligatoria: no` | Opcional. Por defecto todas las tareas son obligatorias |
| `- Bloqueo:` | Obligatorio si el estado es `BLOCKED` |

Las carpetas históricas 001 a 004 sin `spec.md` y con `spec/custodia.json` se tratan como formato legado. Solo se comprueban sus enlaces y su fila del índice, cuyo estado puede ser `LEGACY`. `LEGACY` no es un estado del ciclo: marca trabajo anterior a la adopción.

## Flujo de datos

```mermaid
flowchart LR
    A["docs/ antiguos en 1509bca"] -->|script de traslado| B["docs/ por responsabilidades"]
    B -->|script de enlaces| C["Markdown versionado"]
    D["specs/ normativos y plantillas"] --> E["tests/test_docs.py"]
    C --> E
    F["SPEC-005: spec, tasks, reviews"] --> E
    E -->|./custodia test| G["Resultado de la suite"]
```

## Interfaces y contratos

- Ningún contrato de ejecución cambia: CLI, API del panel, `motor.json`, variables de entorno, archivos de estado ni `custodia-sdd/1`.
- Aparece un contrato documental: los [formatos legibles por la prueba](#formatos-legibles-por-la-prueba). Su fuente de verdad pasa a ser `specs/workflow.md` en T002, con este plan como origen.

## Archivos relevantes

Las rutas de cada tarea figuran en [tasks.md](tasks.md). Los scripts de traslado y reescritura son herramientas de un solo uso y viven en `borradores/`, versionadas con T007 junto con los borradores de los archivos de comunidad. Sus efectos quedan comprobados por la conservación de contenido y por `tests/test_docs.py`.

## Dependencias

No se añaden dependencias. `tests/test_docs.py` usa la biblioteca estándar. Las comprobaciones que leen el historial usan el ejecutable `git`, ya imprescindible para Custodia.

## Alternativas consideradas

| Alternativa | Decisión |
| --- | --- |
| Instalar Spec Kit y su CLI | Descartada por el encargo y por el principio II |
| Convertir 001 a 004 al formato nuevo | Descartada. Fabricaría historial y aprobaciones que no existieron |
| Mantener `docs/operacion.md` como guía única | Descartada. Mezcla 17 responsabilidades y el encargo pide separarlas |
| Un archivo por apartado de la estructura de referencia | Descartada. Algunos quedarían vacíos o duplicarían el README |
| Comprobaciones documentales en un script aparte | Descartada por el responsable en favor de una prueba de la suite |
| Perfiles versionados de agentes | Aplazada por el responsable. Requiere una excepción en `.gitignore` y un análisis de seguridad |

## Estrategia de implementación

1. **Arranque.** Redactar los artefactos de SPEC-005 y la propuesta de `specs/constitution.md`. Calcular la cobertura y registrar `analysis.md`. Commit y paso a `IN_SPEC_REVIEW`.
2. **Revisión de especificación.** Un revisor con contexto nuevo examina este paquete, incluido el [anexo](criteria.md). Se corrige hasta obtener `APPROVED` y la especificación pasa a `READY`.
3. **Implementación.** Orden: T001 a T006, después T007, T008, T009 a T011, T012, T013 y T014. Cada tarea tiene su propio commit y validación específica. Antes de enviar el lote a QA se ejecuta `./custodia test` sobre el conjunto. El commit de envío registra resultados y SHA por tarea en `tasks.md`. El dictamen se registra después. La comprobación de enlaces se hace con los archivos del lote preparados porque hay enlaces cruzados entre documentos que se crean juntos.

   La regla general exige dependencias verificadas. Solo durante la adopción documental, dentro del mismo lote, se admite avanzar tras implementar la dependencia para verificar juntos los enlaces cruzados. Se revisa y verifica en orden de dependencias. Un rechazo detiene la verificación dependiente, obliga a revisar el impacto, corregir y repetir pruebas y revisiones afectadas. Entre lotes se espera la verificación.
4. **Paralelismo.** T009, T010 y T011 pueden delegarse a la vez salvo la edición de índices compartidos. `docs/README.md`, `tasks.md`, `spec.md` y `specs/index.md` solo los edita el coordinador, de uno en uno.
5. **QA por lotes.** Lote A (T001 a T006) y lote D (T012 y T013) con un revisor de mayor capacidad. Lotes B (T007 y T008) y C (T009 a T011) con un revisor ordinario. Cada sesión puede revisar varias tareas, pero emite un `TNNN-review.md` por tarea, ligado al commit revisado.
6. **Convergencia y auditoría final.** Se comparan todos los requisitos con el resultado. En T014 un agente nuevo responde las preguntas de reanudación. Tras su revisión de tarea por separado, un auditor independiente emite `reviews/final-review.md`.

### Distribución orientativa de agentes

La tabla recoge la planificación en Claude Code. Tras el relevo, Codex asume la coordinación y distribuye el trabajo entre subagentes disponibles en esta sesión. Cada QA recibe contexto nuevo, sin bifurcar la conversación, y solo el repositorio y el alcance.

| Trabajo | Ejecutor |
| --- | --- |
| Especificación, constitución, flujo, política de QA, DoR, DoD, `AGENTS.md`, guías de proveedor, prueba documental y coordinación | Agente principal (Claude Opus) |
| Plantillas y documentos derivados del código (T005, T009, T010 y parte de T011) | Subagentes Sonnet con archivos sin solapamiento, revisados por el coordinador antes del commit |
| Traslados y reescritura de enlaces | Scripts deterministas |
| Prueba de reanudación con un agente nuevo | Subagente Haiku sin participación previa |
| Revisiones | Subagentes Opus o Sonnet con contexto nuevo, nunca bifurcados |

## Estrategia de pruebas

| Nivel | Comprobación |
| --- | --- |
| Suite | `./custodia test` en cada tarea y al final. Línea base: 171 pruebas |
| Documental | `tests/test_docs.py`: enlaces y anclas, rutas retiradas, índice, identificadores únicos, cobertura de requisitos y criterios, estados, casillas, aprobaciones, dependencias, índice de `docs/`, sincronía de los README, archivos vacíos y formatos de las plantillas. Cada comprobación tiene una prueba negativa sobre un árbol temporal |
| Contrato | `test_documented_manifest_matches_agent_and_imports` con la ruta nueva y el mismo bloque JSON |
| Conservación | Comprobación única de [quickstart.md](quickstart.md#4-conservación-del-contenido) |
| No regresión | `git diff --stat 1509bca -- core web custodia pyproject.toml .gitignore tests` |
| Estilo | `uvx ruff check tests/test_docs.py tests/test_core.py` si `uvx` puede ejecutar Ruff. Si no, se registra como limitación |
| Reanudación | Prueba con un agente nuevo (NFR-007) |

No hay cambios en `web/`, así que no se requiere recorrido en navegador.

### Diseño de la prueba documental

Los requisitos de formato se agrupan por artefacto. Cada campo o regla de los criterios, tablas del anexo y casos siguientes es una comprobación independiente. Un solo incumplimiento impide la aceptación. Los casos negativos usan árboles sintéticos temporales. Las comprobaciones de contenido leen el árbol de trabajo sobre la lista versionada de `git ls-files -z`, incluidos los archivos preparados. Excluir privados y enlaces simbólicos antes de leer. No recorrer archivos no versionados, informes `docs/auditoria-*.md`, carpetas ocultas ni `CLAUDE.local.md`. Sin índice Git se omiten con aviso las pruebas del repositorio para evitar leer material privado. En un clon superficial solo se omite la comprobación histórica. Los casos sintéticos siguen disponibles.

| Entrada | Regla | Ejemplo negativo |
| --- | --- | --- |
| Markdown versionado | Enlaces en línea, imágenes, href y src locales resuelven dentro del árbol. Comprobar anclas de encabezados fuera de bloques de código | Archivo ausente, ancla rota o salida del árbol |
| Rutas retiradas | No deben existir las cuatro guías antiguas ni la constitución de raíz. Detectar también menciones textuales de sus nombres de archivo y de `docs/propuestas` salvo en SPEC-005, CHANGELOG y `borradores/`. Admitir la constitución bajo specs/ y su nombre relativo allí. JSON legado fuera de alcance | Mención de la guía retirada |
| Contenido | Tres líneas no vacías como mínimo, excepto CLAUDE.md que solo importa AGENTS.md | Documento vacío |
| Índices y ADR | El índice de docs enlaza todos sus documentos, el de ADR sus decisiones. Comprobar plantilla, identificador y estado de ADR desde T012 | Guía omitida o ADR incompleto |
| README bilingüe | Comparar número de H2 y destinos según AC-031 | Referencia que falta en inglés |
| Plantillas | Nueve archivos, secciones y formatos de línea de este plan | Sección ausente |
| Índice SDD | Biyectivo con las carpetas. ID, enlace, tipo, dependencias, estado y enlace final coherentes. Legados según la excepción anterior | Número repetido, fila ausente, estado distinto |
| Especificación y tareas | Validar cabecera y estados. Exigir artefactos y cobertura completa al enviar a revisión, sin impedir la reserva DRAFT. Identificadores únicos y referencias válidas. Comprobar ciclos y dependencias, bloqueo con motivo | Requisito huérfano, ciclo o tarea sin criterio |
| Informes | Rondas consecutivas, SHA y un veredicto por ronda. Rechazar informe de especificación en DRAFT inicial, de tarea desconocida o PENDING/READY inicial, o final antes de implementación. Conservar históricos tras reapertura. QA comprueba la cronología real | Informe prematuro o ronda sin fallo ni aprobación |
| Aprobaciones | AC-016 y AC-058 sobre el último veredicto. Verificar casilla, enlace al informe de la tarea, commit y dependencias verificadas | Casilla sin aprobación, READY sin dictamen o VERIFIED sin auditoría |
| Historial completo | Comprobar existencia de los commits revisados y que el commit de cada tarea verificada sea ancestro del revisado o el mismo. Los cambios sustanciales posteriores se evalúan manualmente | SHA inexistente o posterior a QA |

## Seguridad

No cambia el código ni los permisos. Los riesgos están en el contenido publicado: datos privados en documentos, revisiones o commits, y canales de contacto inventados. Se mitigan con la lista de [seguridad](checklists/security.md), el escaneo de privacidad y la revisión final. `SECURITY.md` declara que el aviso privado de vulnerabilidades está desactivado en GitHub y deja la activación como decisión del responsable según H8. Mientras falte un canal privado, no se deben divulgar detalles en público ni para seguridad ni para conducta.

## Privacidad

Las revisiones identifican al revisor por herramienta, tipo de agente y modelo, nunca por identificadores de cuenta o sesión. Los ejemplos usan datos sintéticos. No se leen datos de proyectos gestionados.

## Rendimiento

`tests/test_docs.py` debe añadir menos de 5 s a la suite en este equipo. Se mide al cerrar T008.

## Concurrencia

Los subagentes de una misma ronda reciben archivos disjuntos. El coordinador integra sus resultados, actualiza los archivos compartidos y ejecuta la suite tras cada integración. Las aprobaciones aisladas no garantizan el resultado combinado. Por eso la auditoría final revisa el conjunto.

## Persistencia

El estado vive en Git: un commit por tarea, estados en `tasks.md` y veredictos en `reviews/`. Una sesión nueva puede retomar el trabajo con `git log`, `tasks.md` y la última revisión.

## Recuperación

Si se interrumpe la sesión, el siguiente agente sigue el procedimiento de reanudación de `AGENTS.md`. Hasta que exista, sigue estos pasos: comprobar `git status`, leer el estado de esta especificación y de `tasks.md`, revisar la última revisión y continuar con la primera tarea no verificada cuyas dependencias cumplan la regla del lote. Un lote implementado sin dictamen pasa a QA antes de avanzar.

## Compatibilidad

Solo cambian las rutas de la documentación. Los enlaces externos a las rutas antiguas dejarán de funcionar en `main` tras la integración. La [tabla de traslados](#tabla-de-traslados) sirve de correspondencia.

## Migraciones

No hay migración de datos ni de configuración.

## Rollback

`main` no cambia hasta que el responsable autorice integrar y publicar la rama `005-sdd-foundation`. Antes de integrarla, basta con no hacerlo. Después de integrarla, cada tarea puede revertirse con `git revert` de su commit, en orden inverso, porque ningún commit cambia el comportamiento del supervisor.

## Riesgos

| Riesgo | Probabilidad | Mitigación |
| --- | --- | --- |
| Anclas rotas o texto perdido al dividir | Media | Script determinista, `tests/test_docs.py` y comprobación de conservación |
| Prueba acoplada a una ruta antigua | Conocida | T007 cambia la línea y ejecuta la suite |
| Documentos de referencia con datos inexactos | Media | Cada dato cita su fuente en el código y el revisor lo contrasta |
| Exceso de burocracia | Media | Artefactos proporcionales, apartados no aplicables declarados como tales y sin archivos vacíos |
| Revisores que dependen del resumen del implementador | Media | Encargo neutral, acceso directo al diff y a las órdenes de validación |
| Servicio activo desde este clon | Baja | Sin cambios de código. `custodia update` exige `main`, así que no se ejecutará en esta rama |
