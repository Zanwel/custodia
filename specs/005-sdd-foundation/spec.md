# SPEC-005 · Adopción de SDD para el desarrollo de Custodia

- Identificador: SPEC-005
- Estado: VERIFIED
- Tipo: Proceso
- Creada: 2026-12-14
- Dependencias: ninguna
- Relacionadas: SPEC-001, SPEC-002, SPEC-003, SPEC-004
- Incremento: PATCH
- Versión: 2.2.1

[Anexo de criterios](criteria.md) · [Plan](plan.md) · [Investigación](research.md) · [Tareas](tasks.md) · [Análisis](analysis.md) · [Comprobación manual](quickstart.md) · [Requisitos](checklists/requirements.md) · [Seguridad](checklists/security.md)

## Contexto

Custodia es un supervisor local de agentes de programación escrito con la biblioteca estándar de Python. Hasta esta especificación, su desarrollo se regía por `constitution.md` y `AGENTS.md` en la raíz. Las propuestas del supervisor estaban en `specs/001` a `specs/004`, escritas con el contrato `custodia-sdd/1` de los proyectos gestionados. Toda la documentación técnica ocupaba cuatro archivos de `docs/`.

El responsable del proyecto encargó el 2026-12-14 una metodología de desarrollo dirigido por especificaciones (SDD) que tomara como referencia GitHub Spec Kit sin instalarlo. Esta especificación aplica la metodología a su propia adopción.

## Problema

1. No hay un procedimiento de desarrollo verificable: faltan fases, estados, revisión independiente formal, Definition of Ready y Definition of Done.
2. Las propuestas del supervisor reutilizan el formato de los proyectos gestionados, de modo que ambos ámbitos se confunden. La guía del contrato prescribía `AGENTS.md` y `spec/` para las propuestas del propio Custodia.
3. `docs/operacion.md` reúne 17 secciones con responsabilidades distintas en 245 líneas. El README resume órdenes, pero falta una referencia completa de CLI, API y configuración, y no hay un índice.
4. Las instrucciones para agentes no indican cómo localizar el trabajo activo, pedir QA, retomar una sesión interrumpida o usar Claude Code, Codex y OpenCode para desarrollar Custodia.
5. Faltan `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md` y `CODE_OF_CONDUCT.md`.
6. Ninguna prueba comprueba enlaces, anclas ni trazabilidad. La suite actual solo comprueba la ruta del contrato y los ejemplos del README.

## Motivación

Custodia ofrece a los proyectos que supervisa especificación previa, autonomía acotada, verificación independiente y progreso basado en evidencias. Su propio desarrollo debe cumplir las mismas garantías para que cualquier agente pueda continuarlo desde el repositorio, sin depender de una conversación anterior.

## Objetivos

- O1. Una constitución versionada como única fuente de principios.
- O2. Un flujo de 12 fases con estados, transiciones, QA independiente, Definition of Ready y Definition of Done.
- O3. `specs/` para el desarrollo de Custodia y `docs/` para su funcionamiento actual, sin cambiar el contrato de los proyectos gestionados.
- O4. Puntos de entrada comunes para Claude Code, Codex y OpenCode, con guías por proveedor que complementan las reglas sin repetirlas.
- O5. Comprobaciones automáticas de enlaces, identificadores, trazabilidad y aprobaciones dentro de `./custodia test`.

## Alcance

- Constitución, flujo, política de QA, Definition of Ready, Definition of Done, plantillas, índice, roadmap y `specs/README.md`.
- Reorganización de `docs/` mediante traslado literal de secciones, con documentos nuevos de referencia, arquitectura, integraciones y desarrollo derivados del código actual.
- `AGENTS.md`, `CLAUDE.md`, archivos de comunidad y secciones de documentación y contribución de ambos README.
- `tests/test_docs.py` y la actualización de la ruta del contrato en `tests/test_core.py`.
- Corrección de enlaces en `specs/001` a `specs/004`.

## Fuera de alcance

- Cualquier cambio en `core/`, `web/`, `custodia`, `pyproject.toml` y `.gitignore`.
- El contrato `custodia-sdd/1`: formato, validador, importación y comportamiento.
- La conversión de `specs/001` a `specs/004` al formato nuevo y la implementación de SPEC-004.
- Los perfiles versionados de agentes en `.claude/agents/`, `.codex/agents/` u `.opencode/agents/`.
- Push, etiquetas, releases y cambios de configuración en GitHub.
- El uso de cuotas de proveedores distintos de la sesión que ejecuta esta especificación.
- La licencia del proyecto y la política de versiones. Son decisiones del responsable y la tarea T006 las registra en `specs/roadmap.md`.

## Comportamiento existente relevante

- `./custodia test` ejecuta `python -m unittest discover -s tests -v` desde la raíz (`custodia:202`). La línea base es de 171 pruebas en verde.
- `tests/test_core.py:714` lee `docs/sdd.md` y exige que su primer bloque JSON coincida con `spec.SCHEMA`. `tests/test_core.py:735` exige un único ejemplo de `custodia add … --plan` en cada README y carga `docs/plan-ejemplo.json`.
- `core/legacy.py` lee `specs/*/tasks.md` solo en repositorios que contienen `supervision/runner.py` (`core/legacy.py:35`, `core/legacy.py:158`). Custodia no lo contiene.
- `custodia update` exige la rama `main` y solo avanza con `--ff-only` (`core/update.py:42`, `core/update.py:115`). Integrar en `main` y publicar equivale a distribuir la versión.
- El servicio `custodia-local.service` se ejecuta desde este clon.

## Historias de usuario

- HU1. Como agente nuevo, sin conversación previa, quiero saber qué leer, qué especificación está activa y cuál es la siguiente acción, para continuar el trabajo sin rehacer lo verificado.
- HU2. Como revisor QA, quiero una política, un formato y un encargo neutrales para emitir un veredicto ligado a un commit concreto.
- HU3. Como responsable del proyecto, quiero que ningún push, operación destructiva o ampliación de permisos ocurra sin mi autorización, y que las aprobaciones técnicas nunca la sustituyan.
- HU4. Como usuario de Custodia, quiero que la documentación describa el funcionamiento real y que mis proyectos gestionados conserven su contrato.

## Requisitos funcionales

El [anexo de criterios](criteria.md) forma parte de estos requisitos. Fija los contenidos mínimos, enumeraciones y responsabilidades de esta adopción. Cada obligación se evalúa por separado. Los formatos se concretan en el [plan](plan.md#formatos-legibles-por-la-prueba).

### Gobierno

- **SPEC-005-FR-001** (MUST) `specs/constitution.md` es la única fuente normativa de principios globales. Contiene los principios I a XI del anexo con reglas numeradas y verificables.
- **SPEC-005-FR-002** (MUST) La constitución define su ámbito, su supremacía, el procedimiento de enmienda, el versionado semántico, la fecha de ratificación, las excepciones y un historial de versiones. Su versión inicial es la 1.0.0.
- **SPEC-005-FR-003** (MUST) Cada regla de `constitution.md` y `AGENTS.md` anteriores se conserva en la constitución nueva o en el documento normativo responsable.
- **SPEC-005-FR-004** (MUST) La constitución de la raíz se retira y todas sus referencias se actualizan a `specs/constitution.md`.

### Flujo de trabajo

- **SPEC-005-FR-005** (MUST) `specs/workflow.md` define las 12 fases del anexo con responsable, entradas, salidas y condición de salida.
- **SPEC-005-FR-006** (MUST) `specs/workflow.md` define los 10 estados de especificación y los 8 de tarea del anexo con transiciones condicionadas.
- **SPEC-005-FR-007** (MUST) `specs/workflow.md` define la numeración, la reserva de números, la resolución de colisiones entre ramas y el formato de los identificadores SPEC, FR, NFR, AC, T y ADR.
- **SPEC-005-FR-008** (MUST) `specs/workflow.md` distingue los cambios significativos de los editoriales menores con criterios y ejemplos, y define la revisión proporcional de estos últimos.
- **SPEC-005-FR-009** (MUST) `specs/workflow.md` define la gestión de cambios de requisitos aprobados.

### Revisión independiente

- **SPEC-005-FR-010** (MUST) `specs/qa-policy.md` define los roles, la independencia del revisor, sus entradas obligatorias, las dimensiones de evaluación, el modo de solo revisión y los tipos de revisión.
- **SPEC-005-FR-011** (MUST) `specs/qa-policy.md` define el formato del registro, los veredictos, las severidades, la vinculación al commit revisado, la conservación de las rondas y cómo detectar a mano la invalidación mediante el diff desde el commit revisado.
- **SPEC-005-FR-012** (MUST) `specs/qa-policy.md` incluye un encargo de revisión neutral que cualquier agente puede usar.

### Preparación y cierre

- **SPEC-005-FR-013** (MUST) `specs/definition-of-ready.md` enumera los 13 criterios del anexo con la evidencia que acredita cada uno.
- **SPEC-005-FR-014** (MUST) `specs/definition-of-done.md` enumera los 12 criterios del anexo con su evidencia, excluye el push y distingue tarea implementada, tarea verificada, especificación verificada y versión publicada.

### Plantillas y registro

- **SPEC-005-FR-015** (MUST) `specs/templates/` contiene las nueve plantillas del anexo con las secciones que exige y los formatos de línea que lee la prueba documental.
- **SPEC-005-FR-016** (MUST) `specs/index.md` registra todas las especificaciones con identificador, nombre, estado, tipo, dependencias, enlace a la especificación y enlace a la revisión final, sin estados de tareas.
- **SPEC-005-FR-017** (MUST) `specs/roadmap.md` recoge solo objetivos y propuestas con fuente verificable y las decisiones pendientes del responsable, separados de las especificaciones aprobadas. Incluye licencia, versiones, canales privados para seguridad y conducta, adaptación de SPEC-004, medición de SPEC-001, perfiles de agentes, exclusión de `CLAUDE.local.md` y detección automática de aprobaciones invalidadas.
- **SPEC-005-FR-018** (MUST) `specs/README.md` explica la estructura de `specs/`, su separación de `docs/` y del contrato de los proyectos gestionados, y el formato de las carpetas 001 a 004.

### Entradas de los agentes

- **SPEC-005-FR-019** (MUST) `AGENTS.md` es el punto de entrada operativo. Contiene los 15 contenidos del anexo y el orden de lectura de 10 pasos, y enlaza los documentos responsables sin copiarlos. Debe iniciar SDD automáticamente para todo cambio significativo, continuar la especificación activa cuando proceda y evitar autorizaciones redundantes.
- **SPEC-005-FR-020** (MUST) `CLAUDE.md` importa `AGENTS.md` con `@AGENTS.md` y no contiene reglas propias.

### Documentación

- **SPEC-005-FR-021** (MUST) El contenido de `docs/operacion.md`, `docs/entorno.md`, `docs/sdd.md` y `docs/validacion.md` se traslada según la tabla del plan. Solo cambian enlaces, niveles de encabezado y las reescrituras justificadas del plan.
- **SPEC-005-FR-022** (MUST) `docs/panel.png`, `docs/panel.en.png` y `docs/plan-ejemplo.json` conservan su ruta y su contenido.
- **SPEC-005-FR-023** (MUST) `docs/reference/` incluye `cli.md`, `api.md`, `configuration.md` y `glossary.md`, derivados del código actual e indicando el archivo fuente de cada dato. La referencia completa de la CLI prevalece sobre el resumen de cada README.
- **SPEC-005-FR-024** (MUST) `docs/architecture/overview.md` incluye diagramas Mermaid de contexto y componentes.
- **SPEC-005-FR-025** (MUST) `docs/README.md` enlaza cada documento de `docs/` con su responsabilidad.
- **SPEC-005-FR-026** (MUST) `docs/development/` incluye `setup.md`, `coding-standards.md`, `release-process.md`, `testing.md` y `validation.md`.
- **SPEC-005-FR-027** (MUST) `docs/development/claude-code.md` documenta cómo desarrollar Custodia con Claude Code según el anexo.
- **SPEC-005-FR-028** (MUST) `docs/development/codex.md` documenta cómo desarrollar Custodia con Codex según el anexo.
- **SPEC-005-FR-029** (SHOULD) `docs/development/opencode.md` documenta cómo desarrollar Custodia con OpenCode y modelos locales.
- **SPEC-005-FR-030** (MUST) Existen `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md` y `CODE_OF_CONDUCT.md`, sin datos privados ni canales de contacto inexistentes.
- **SPEC-005-FR-031** (MUST) `README.md` y `README.en.md` enlazan las rutas nuevas e incluyen secciones de documentación y contribución equivalentes.

### Comprobación automática

- **SPEC-005-FR-032** (MUST) `tests/test_docs.py` forma parte de `./custodia test` con las comprobaciones positivas y negativas del plan.

### Reglas desglosadas de aceptación

- **SPEC-005-FR-033** (MUST) El avance cuenta solo tareas obligatorias verificadas.
- **SPEC-005-FR-034** (MUST) La numeración es permanente.
- **SPEC-005-FR-035** (MUST) La convergencia resuelve omisiones dentro del alcance.
- **SPEC-005-FR-036** (MUST) Los estados de desarrollo preservan el historial.
- **SPEC-005-FR-037** (MUST) El flujo regula el trabajo en paralelo.
- **SPEC-005-FR-038** (MUST) El flujo fija la convención de Git.
- **SPEC-005-FR-039** (MUST) El flujo permite reanudar tras interrupción o cambio de proveedor.
- **SPEC-005-FR-040** (MUST) El flujo documenta bloqueos y discrepancias.
- **SPEC-005-FR-041** (MUST) La arquitectura explica el panel.
- **SPEC-005-FR-042** (MUST) La arquitectura delimita la confianza.
- **SPEC-005-FR-043** (MUST) Las integraciones explican la supervisión.
- **SPEC-005-FR-044** (MUST) Los ADR documentan decisiones transversales.
- **SPEC-005-FR-045** (MUST) La plantilla de ADR contiene los campos del anexo.
- **SPEC-005-FR-046** (MUST) La suite exige trazabilidad de requisitos, criterios y tareas.
- **SPEC-005-FR-047** (MUST) La suite valida las aprobaciones según el estado.
- **SPEC-005-FR-048** (MUST) La suite detecta referencias obsoletas.
- **SPEC-005-FR-049** (MUST) La constitución controla las enmiendas.
- **SPEC-005-FR-050** (MUST) Las excepciones constitucionales son acotadas.
- **SPEC-005-FR-051** (MUST) La constitución establece su precedencia.
- **SPEC-005-FR-052** (MUST) La ratificación queda fechada.

## Requisitos no funcionales

- **SPEC-005-NFR-001** (MUST) La adopción no cambia el comportamiento de Custodia: `core/`, `web/`, `custodia`, `pyproject.toml` y `.gitignore` quedan intactos.
- **SPEC-005-NFR-002** (MUST) El contrato `custodia-sdd/1` queda intacto, incluido el manifiesto documentado que comprueba la suite.
- **SPEC-005-NFR-003** (MUST) `./custodia test` pasa con las pruebas de la línea base y las nuevas, sin omisiones adicionales.
- **SPEC-005-NFR-004** (MUST) Ningún archivo nuevo o modificado contiene credenciales, tokens, claves, correos o rutas personales, identificadores de sesión ni datos de `.local/` o de proyectos gestionados.
- **SPEC-005-NFR-005** (MUST) Los cambios solo usan la biblioteca estándar y no añaden dependencias ni herramientas obligatorias.
- **SPEC-005-NFR-006** (MUST) Las reglas comunes viven en `AGENTS.md` y `specs/`. Las guías de proveedor solo las complementan y presentan las asignaciones de modelos como orientativas.
- **SPEC-005-NFR-007** (MUST) Un agente nuevo sin acceso a conversaciones anteriores responde correctamente las 13 preguntas de [quickstart.md](quickstart.md#8-prueba-de-reanudación-con-un-agente-nuevo) usando solo el repositorio.
- **SPEC-005-NFR-008** (MUST) No hay archivos vacíos, especificaciones ficticias ni revisiones creadas antes de alcanzar su fase.
- **SPEC-005-NFR-009** (MUST) El español es el idioma principal de la documentación y `README.en.md` se mantiene sincronizado con `README.md`.
- **SPEC-005-NFR-010** (MUST) Todos los enlaces relativos y anclas del Markdown versionado resuelven a destinos existentes dentro del repositorio.
- **SPEC-005-NFR-011** (SHOULD) Los diagramas Mermaid representan el sistema real o se identifican como diseño propuesto.

- **SPEC-005-NFR-012** (MUST) Los únicos cambios de pruebas permitidos son la ruta del contrato en test_core.py y la adición de test_docs.py.

## Invariantes

- Los proyectos gestionados conservan su contrato, su validador y su importación.
- Ningún documento contradice la constitución.
- Una casilla `[x]` en `tasks.md` implica una revisión independiente `APPROVED` de esa tarea.
- Ninguna revisión se crea antes de que el trabajo alcance su fase ni se borra para ocultar un rechazo.

## Casos límite

- Un enlace antiguo apunta a una sección que queda en otro archivo. Se reescribe al archivo nuevo y conserva el ancla.
- Una carpeta de especificación usa el formato legado y no tiene `spec.md`. La prueba la reconoce por su manifiesto y solo comprueba sus enlaces y su fila del índice.
- Dos ramas reservan el mismo número. La que se integra después toma el siguiente libre antes de llegar a `main`.
- La suite se ejecuta sin repositorio Git o en un clon superficial. Las comprobaciones que necesitan el historial se omiten y lo indican.

## Escenarios de error

- No hay un revisor independiente disponible. La revisión queda pendiente y la especificación no avanza de estado.
- Un revisor rechaza la especificación o una tarea. Se corrige en el documento responsable y se abre otra ronda sin borrar la anterior.
- Un traslado pierde texto. La comprobación de conservación lo detecta y la tarea no se aprueba.

## Criterios de aceptación

- **SPEC-005-AC-001** (SPEC-005-FR-001) Given `specs/constitution.md`, When se leen sus principios, Then aparecen los principios I a XI del anexo y cada uno contiene reglas numeradas con «debe» o «no debe».
- **SPEC-005-AC-002** (SPEC-005-FR-002) Given la constitución, When se busca su gobierno, Then contiene la versión 1.0.0, la fecha de ratificación, el ámbito, la supremacía, el procedimiento de enmienda con revisión independiente y autorización del responsable, las reglas MAJOR, MINOR y PATCH, las excepciones con sus límites y el historial de versiones.
- **SPEC-005-AC-003** (SPEC-005-FR-003) Given `analysis.md`, When se revisa la correspondencia de reglas, Then cada regla de `constitution.md` y `AGENTS.md` en el commit `1509bca` figura asociada a una regla de la constitución nueva o al documento normativo que la asume.
- **SPEC-005-AC-004** (SPEC-005-FR-004) Given el árbol final, When se ejecuta `./custodia test`, Then `constitution.md` no existe en la raíz y ningún Markdown fuera de SPEC-005 y `CHANGELOG.md` lo enlaza o menciona.
- **SPEC-005-AC-005** (SPEC-005-FR-005) Given `specs/workflow.md`, When se lee la sección de fases, Then las 12 fases aparecen en orden con responsable, entradas, salidas y condición de salida, junto con un diagrama del ciclo hasta el push autorizado.
- **SPEC-005-AC-006** (SPEC-005-FR-006) Given `specs/workflow.md`, When se consultan los estados, Then cada transición indica origen, destino, responsable y condición. Además, hay diagramas de estados, la regla de que IMPLEMENTED no equivale a VERIFIED y la fórmula del progreso.
- **SPEC-005-AC-007** (SPEC-005-FR-007) Given `specs/workflow.md`, When un agente va a crear una especificación, Then encuentra cómo obtener el siguiente número libre en `main` y en las ramas, cómo resolver una colisión y el formato de cada identificador.
- **SPEC-005-AC-008** (SPEC-005-FR-008) Given `specs/workflow.md`, When se clasifica un cambio, Then hay criterios y ejemplos de cada tipo, la regla de que la duda implica cambio significativo y la revisión exigida a los cambios editoriales.
- **SPEC-005-AC-009** (SPEC-005-FR-009) Given `specs/workflow.md`, When un agente retoma trabajo, cambia un requisito aprobado, se bloquea, trabaja en paralelo o hereda trabajo de otro proveedor, Then dispone de un procedimiento numerado para cada caso.
- **SPEC-005-AC-010** (SPEC-005-FR-010) Given `specs/qa-policy.md`, When se lee, Then define los roles, la independencia de sesión o subagente con contexto nuevo y no bifurcado, las entradas del revisor, las dimensiones de evaluación, el modo de solo revisión y las revisiones de especificación, de tarea, final y proporcional.
- **SPEC-005-AC-011** (SPEC-005-FR-011) Given `specs/qa-policy.md`, When se prepara un informe, Then se conocen sus campos y su ubicación, los veredictos, las severidades, la regla que impide aprobar con un MUST o un criterio incumplido, la deuda justificada, el commit revisado y qué invalida una aprobación y qué no la invalida.
- **SPEC-005-AC-012** (SPEC-005-FR-012) Given `specs/qa-policy.md`, When un agente de cualquier proveedor pide una revisión, Then dispone de un encargo con marcadores para la especificación, el alcance, el commit y los documentos que no incluye conclusiones del implementador.
- **SPEC-005-AC-013** (SPEC-005-FR-013) Given `specs/definition-of-ready.md`, When se lee, Then contiene los 13 criterios con su evidencia y declara que la existencia de los archivos no basta.
- **SPEC-005-AC-014** (SPEC-005-FR-014) Given `specs/definition-of-done.md`, When se lee, Then contiene los 12 criterios con su evidencia, excluye el push y distingue los cuatro niveles de avance.
- **SPEC-005-AC-015** (SPEC-005-FR-015) Given `specs/templates/`, When se ejecuta `./custodia test`, Then existen las nueve plantillas, contienen las secciones y campos del anexo, y la prueba documental reconoce sus formatos de cabecera, requisito, criterio, tarea y veredicto.
- **SPEC-005-AC-016** (SPEC-005-FR-016) Given `specs/index.md`, When se ejecuta `./custodia test`, Then cada carpeta numerada tiene una fila y cada fila una carpeta, los estados coinciden con `spec.md`, las dependencias existen y cada revisión final existente queda enlazada. Desde READY se exige revisión previa APPROVED, en VERIFIED auditoría final APPROVED y para cada [x] estado VERIFIED y revisión propia APPROVED.
- **SPEC-005-AC-017** (SPEC-005-FR-017) Given `specs/roadmap.md`, When se lee, Then cada entrada cita su fuente y ninguna figura como especificación aprobada.
- **SPEC-005-AC-018** (SPEC-005-FR-018) Given `specs/README.md`, When se lee, Then explica la estructura, la separación de `docs/` y de `custodia-sdd/1`, y el formato legado de 001 a 004.
- **SPEC-005-AC-019** (SPEC-005-FR-019) Given `AGENTS.md`, When se compara con el anexo, Then contiene los 15 contenidos y el orden de lectura, enlaza los documentos responsables y no supera 150 líneas. Ante una petición significativa inicia SDD por defecto, reutiliza la especificación activa que corresponda y avanza sin pedir de nuevo los permisos ya concedidos.
- **SPEC-005-AC-020** (SPEC-005-FR-020) Given `CLAUDE.md`, When se lee, Then importa `@AGENTS.md`, no añade reglas y [research.md](research.md) cita la documentación oficial que respalda la importación.
- **SPEC-005-AC-021** (SPEC-005-FR-021) Given los documentos antiguos en el commit `1509bca`, When se ejecuta la comprobación de conservación de [quickstart.md](quickstart.md), Then cada bloque aparece en el árbol nuevo tras normalizar enlaces y encabezados, o figura entre las reescrituras justificadas de [plan.md](plan.md).
- **SPEC-005-AC-022** (SPEC-005-FR-022) Given los recursos de `docs/`, When se ejecuta `git diff 1509bca -- docs/panel.png docs/panel.en.png docs/plan-ejemplo.json`, Then no hay diferencias y la prueba de los ejemplos del README pasa.
- **SPEC-005-AC-023** (SPEC-005-FR-023) Given `docs/reference/`, When el revisor contrasta cada orden, opción, ruta, acción, campo y variable con el código citado, Then no encuentra discrepancias ni elementos inventados.
- **SPEC-005-AC-024** (SPEC-005-FR-024) Given la arquitectura y las integraciones, When se revisan, Then los diagramas corresponden a los módulos reales, `sandbox-and-security.md` muestra los límites de confianza, `docs/integrations/` describe cómo Custodia supervisa agentes y no cómo desarrollarlo, y ningún documento duplica `agent-environment.md`.
- **SPEC-005-AC-025** (SPEC-005-FR-025) Given `docs/README.md`, When se ejecuta `./custodia test`, Then cada Markdown de `docs/` está enlazado desde el índice.
- **SPEC-005-AC-026** (SPEC-005-FR-026) Given `docs/development/`, When se lee, Then existen los cinco documentos. `setup.md` explica cómo usar `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales sin afectar al servicio activo, y `release-process.md` explica que integrar en `main` distribuye la versión y que cada push requiere autorización.
- **SPEC-005-AC-027** (SPEC-005-FR-027) Given `docs/development/claude-code.md`, When se lee, Then cubre la entrada por `CLAUDE.md`, la distribución orientativa de modelos, el revisor con contexto nuevo, la exclusión de ediciones simultáneas, el contexto mínimo y la persistencia, y cita la versión consultada de la documentación oficial.
- **SPEC-005-AC-028** (SPEC-005-FR-028) Given `docs/development/codex.md`, When se lee, Then cubre `AGENTS.md` como entrada, la distribución orientativa de Astra, Sol, Terra y modelos ligeros, los subagentes, la revisión de Codex sin sustituir la verificación SDD, los permisos y el sandbox, y cita la versión consultada sin inventar identificadores ni parámetros. Distingue lo comprobado en CLI y Desktop de las limitaciones.
- **SPEC-005-AC-029** (SPEC-005-FR-029) Given `docs/development/opencode.md`, When se lee, Then explica cómo carga `AGENTS.md`, cuándo conviene un modelo local, cómo obtener una revisión independiente y sus límites.
- **SPEC-005-AC-030** (SPEC-005-FR-030) Given los archivos de comunidad, When se revisan, Then `CHANGELOG.md` solo recoge cambios del historial de Git, `SECURITY.md` describe un canal existente o declara que falta y cómo solicitar uno sin revelar detalles en público, y ningún archivo publica contactos personales.
- **SPEC-005-AC-031** (SPEC-005-FR-031, SPEC-005-NFR-009) Given ambos README, When se ejecuta `./custodia test`, Then tienen el mismo número de secciones de segundo nivel y los mismos destinos internos, sin contar las anclas de la propia página, el enlace entre idiomas ni las capturas localizadas. Cada ancla local se valida en su idioma.
- **SPEC-005-AC-032** (SPEC-005-FR-032) Given `tests/test_docs.py`, When se ejecuta `./custodia test`, Then cada comprobación pasa sobre el repositorio y detecta su defecto en un árbol sintético temporal.
- **SPEC-005-AC-033** (SPEC-005-NFR-001) Given la rama, When se ejecuta `git diff --stat 1509bca -- core web custodia pyproject.toml .gitignore tests`, Then solo aparecen `tests/test_core.py` con una línea cambiada y `tests/test_docs.py`.
- **SPEC-005-AC-034** (SPEC-005-NFR-002) Given la guía del contrato trasladada, When `tests/test_core.py` extrae su primer bloque JSON, Then coincide con `spec.SCHEMA` y con el bloque de `docs/sdd.md` en `1509bca`, y `core/spec.py` no cambia.
- **SPEC-005-AC-035** (SPEC-005-NFR-003) Given la rama final, When se ejecuta `./custodia test`, Then pasan al menos 171 pruebas más las de `tests/test_docs.py`, con las mismas omisiones que la línea base.
- **SPEC-005-AC-036** (SPEC-005-NFR-004) Given los archivos nuevos o modificados, When se ejecuta el escaneo de privacidad de [quickstart.md](quickstart.md), Then no hay coincidencias de datos privados.
- **SPEC-005-AC-037** (SPEC-005-NFR-005) Given `tests/test_docs.py`, When se revisan sus importaciones, Then solo usa la biblioteca estándar y `pyproject.toml` no cambia.
- **SPEC-005-AC-038** (SPEC-005-NFR-006) Given `AGENTS.md`, `specs/` y las guías de proveedor, When se buscan reglas, Then las guías no redefinen ni contradicen reglas comunes y presentan los modelos como asignaciones orientativas.
- **SPEC-005-AC-039** (SPEC-005-NFR-007) Given un subagente nuevo que solo recibe el repositorio, When responde las 13 preguntas de la prueba de reanudación, Then la auditoría final da por correctas todas las respuestas y el resultado queda en `docs/development/validation.md`.
- **SPEC-005-AC-040** (SPEC-005-NFR-008) Given el árbol final, When se ejecuta `./custodia test`, Then cada Markdown tiene al menos tres líneas con contenido salvo `CLAUDE.md`, que contiene solo la importación. Se rechazan las revisiones prematuras según las reglas del plan.
- **SPEC-005-AC-041** (SPEC-005-NFR-009) Given los documentos nuevos de `docs/` y `specs/`, When se revisan, Then están en español, salvo identificadores, órdenes y nombres de archivo.
- **SPEC-005-AC-042** (SPEC-005-NFR-010) Given todo el Markdown versionado, When se ejecuta `./custodia test`, Then ningún enlace relativo apunta a un archivo o ancla inexistentes ni sale del repositorio.
- **SPEC-005-AC-043** (SPEC-005-NFR-011) Given los diagramas Mermaid, When se revisan, Then los de estados coinciden con las tablas de transiciones y los de arquitectura con los módulos de `core/`, salvo los marcados como diseño propuesto.

- **SPEC-005-AC-044** (SPEC-005-FR-033) Given los artefactos de T002, When se contrasta FR-033, Then el cálculo excluye las opcionales, justifica los pesos antes de implementar y mantiene abierta la especificación al 100 % hasta aprobar la auditoría.
- **SPEC-005-AC-045** (SPEC-005-FR-034) Given los artefactos de T002, When se contrasta FR-034, Then se reserva el siguiente número con al menos tres cifras y nombre kebab-case, sin reutilizar números ni renumerar registros establecidos. Solo una reserva en conflicto puede cambiar antes de integrarse. El orden depende del grafo.
- **SPEC-005-AC-046** (SPEC-005-FR-035) Given los artefactos de T002, When se contrasta FR-035, Then cada hallazgo se vincula a una tarea, se repite implementación y QA y una ampliación sustancial requiere nueva revisión previa.
- **SPEC-005-AC-047** (SPEC-005-FR-036) Given los artefactos de T002, When se contrasta FR-036, Then se conservan cancelaciones, se enlazan sucesoras y se impide verificar con pruebas obligatorias pendientes. Los estados son independientes de los internos del supervisor.
- **SPEC-005-AC-048** (SPEC-005-FR-037) Given los artefactos de T002, When se contrasta FR-037, Then se reparten archivos, se coordinan contratos, se usan ramas o worktrees cuando procede y se revisa y prueba la integración conjunta.
- **SPEC-005-AC-049** (SPEC-005-FR-038) Given los artefactos de T002, When se contrasta FR-038, Then los commits son pequeños y trazables, siguen Conventional Commits cuando sea compatible y distinguen checkpoints de entregas verificadas.
- **SPEC-005-AC-050** (SPEC-005-FR-039) Given los artefactos de T002, When se contrasta FR-039, Then el relevo recupera Git, decisiones, evidencias, errores, dependencias, revisiones y siguiente acción sin repetir lo ya verificado.
- **SPEC-005-AC-051** (SPEC-005-FR-040) Given los artefactos de T002, When se contrasta FR-040, Then se identifica el impedimento y cómo resolverlo, se distingue regresión de documentación obsoleta y se permite continuar trabajo independiente.
- **SPEC-005-AC-052** (SPEC-005-FR-041) Given los artefactos de T010, When se contrasta FR-041, Then frontend.md identifica las vistas y el flujo de acciones desde web/ hasta el servidor.
- **SPEC-005-AC-053** (SPEC-005-FR-042) Given los artefactos de T010, When se contrasta FR-042, Then sandbox-and-security.md identifica fronteras, permisos y aislamiento con referencias al código.
- **SPEC-005-AC-054** (SPEC-005-FR-043) Given los artefactos de T010, When se contrasta FR-043, Then se documentan agentes y motores con sus límites y fuentes, sin duplicar la guía del entorno.
- **SPEC-005-AC-055** (SPEC-005-FR-044) Given los artefactos de T012, When se contrasta FR-044, Then docs/adr/README.md recoge proceso y estados del anexo, con conservación y enlace a sucesores.
- **SPEC-005-AC-056** (SPEC-005-FR-045) Given los artefactos de T012, When se contrasta FR-045, Then 0000-template.md contiene todos los campos sin inventar decisiones históricas.
- **SPEC-005-AC-057** (SPEC-005-FR-046) Given los artefactos de T008, When se contrasta FR-046, Then detecta identificadores duplicados, referencias ausentes, dependencias inexistentes y ciclos.
- **SPEC-005-AC-058** (SPEC-005-FR-047) Given los artefactos de T008, When se contrasta FR-047, Then READY, IN_PROGRESS, IN_FINAL_REVIEW y VERIFIED exigen spec-review.md APPROVED. VERIFIED exige además final-review.md APPROVED y las tareas obligatorias verificadas. Cada [x] exige VERIFIED, commit y TNNN-review.md APPROVED.
- **SPEC-005-AC-059** (SPEC-005-FR-048) Given los artefactos de T008, When se contrasta FR-048, Then se rechazan menciones no exentas a rutas retiradas y enlaces locales inválidos según la tabla del plan.
- **SPEC-005-AC-060** (SPEC-005-FR-049) Given los artefactos de T001, When se contrasta FR-049, Then cada enmienda exige motivo, revisión y autorización. Se distingue cada nivel semántico.
- **SPEC-005-AC-061** (SPEC-005-FR-050) Given los artefactos de T001, When se contrasta FR-050, Then se documentan autorización, ámbito, motivo, plazo, compensación y exclusiones.
- **SPEC-005-AC-062** (SPEC-005-FR-051) Given los artefactos de T001, When se contrasta FR-051, Then se define el ámbito y cómo resolver una contradicción entre documentos.
- **SPEC-005-AC-063** (SPEC-005-FR-052) Given los artefactos de T001, When se contrasta FR-052, Then el historial identifica 1.0.0, fecha y especificación.
- **SPEC-005-AC-064** (SPEC-005-NFR-012) Given el diff de tests/ desde 1509bca, When se examinan los archivos, Then solo se añade test_docs.py y cambia la línea de la ruta del contrato en test_core.py.

## Compatibilidad

No cambia ningún contrato de CLI, API, configuración ni proyectos gestionados. Cambian las rutas de la documentación. Los enlaces externos a `docs/operacion.md`, `docs/entorno.md`, `docs/sdd.md`, `docs/validacion.md` y `constitution.md` dejarán de funcionar en `main` cuando se integre la rama. La [tabla de traslados](plan.md#tabla-de-traslados) indica el destino de cada sección.

## Aclaraciones

Decisiones del responsable del 2026-12-14:

1. Los cambios previos sin confirmar se guardan tal cual en un commit propio. Es el `1509bca` de esta rama.
2. No se versionan perfiles de agentes y `.gitignore` no cambia. Los perfiles quedan como propuesta.
3. La comprobación documental es una prueba de la suite (`tests/test_docs.py`).
4. Los commits terminan solo con `Co-Authored-By`, sin identificadores de sesión.

Decisiones de diseño de esta especificación:

5. Las carpetas 001 a 004 conservan su formato. 001 a 003 figuran como `LEGACY` y 004 como `DRAFT` en formato legado. No se inventan aprobaciones.
6. FR, NFR y AC se distinguen de los identificadores RF y RNF del contrato gestionado.
7. Los nombres de archivo nuevos siguen la estructura del encargo en inglés y el contenido está en español.
8. El responsable autoriza la primera constitución. Entra en vigor en el commit de T001 tras la aprobación de la propuesta. T001 registra la fecha y el estado. Cualquier cambio sustancial exige otra revisión previa.
9. La regla XI fija los permisos y controles de Git. Las convenciones de commit y la coordinación en paralelo se concretan en el flujo para poder ajustar los procedimientos sin modificar los principios.
10. El responsable pidió continuar en Codex al agotarse la cuota de Claude Code. La continuación usa subagentes de este entorno con contexto independiente para QA. Los commits que incorporan material de Opus conservan su coautoría pública, sin identificadores privados.

Decisiones de la convergencia (2026-12-15):

11. La convergencia aplica `borradores/qs5_patch.py` al §5 del quickstart: en un archivo que ya existía en la base solo cuentan las coincidencias nuevas. Resuelve T007-R1-01. Las coincidencias que quedan son el dato sintético `/home/x` de las revisiones de T002, T005 y T007 y la dirección de coautoría autorizada `noreply@qwen.ai`, todas justificadas.
12. Los hallazgos LOW de los lotes A a D se resuelven o aceptan así: T005-R3-01 alinea la plantilla de tareas con el flujo; T007-R1-02 y R1-03 actualizan el plan y el campo Archivos de T007; T008-R1-01 extiende la excepción de rutas retiradas a `borradores/` y T008-R1-02 alinea su redacción; T010-R1-01 distingue en `frontend.md` el sondeo pausado del renderizado posponido; T011-R1-01 queda resuelto porque T013 creó `CLAUDE.md` con la línea `@AGENTS.md`.

## Suposiciones

- Claude Code, Codex y OpenCode siguen leyendo `AGENTS.md` como en las versiones consultadas en [research.md](research.md).
- Las rutas antiguas de `docs/` no tienen enlaces entrantes desde fuera del repositorio que deban conservarse. Si los hubiera, la tabla de traslados indica el destino.

## Criterios de éxito

- Un agente nuevo localiza la especificación activa y su siguiente acción en menos de diez lecturas, siguiendo el orden de `AGENTS.md`.
- `./custodia test` detecta un enlace roto, un identificador duplicado, un requisito sin tarea o una casilla sin aprobación.
- La auditoría final independiente aprueba SPEC-005.

## Limitaciones del arranque

- La política de QA, el flujo y las plantillas aún no existían al redactar esta especificación. Sus formatos se fijan en [plan.md](plan.md#formatos-legibles-por-la-prueba) y se codifican en T002, T003 y T005.
- La propuesta de constitución se revisa junto con esta especificación. Hasta la tarea T001 rige `constitution.md` de la raíz.
- La primera revisión se hizo en Claude Code. La independencia se exige por contexto nuevo y responsabilidad, sin garantizar un proveedor o modelo distinto en cada ronda.
