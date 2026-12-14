# Contenido exigible en SPEC-005

Este anexo concreta los criterios de aceptación de la [especificación](spec.md). El revisor comprueba cada elemento de las listas contra el documento entregado. Los [formatos del plan](plan.md#formatos-legibles-por-la-prueba) fijan la sintaxis. Una vez implantado el proceso, los cambios futuros se rigen por la constitución, el flujo y la política de QA vigentes.

## Constitución

La [constitución](../constitution.md#principios) debe cubrir los once principios siguientes, en orden y con reglas numeradas.

| I a VI | VII a XI |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | VII. Compatibilidad |
| II. Simplicidad arquitectónica | VIII. Calidad y pruebas |
| III. Seguridad y privacidad | IX. Trazabilidad |
| IV. Aislamiento de proyectos | X. Autonomía controlada |
| V. Resiliencia e integridad | XI. Git y publicación |
| VI. Verificación independiente | |

## Ciclo de desarrollo

El flujo debe identificar en cada fase al responsable, las entradas, las salidas y la condición para avanzar. Debe representar el ciclo completo desde la constitución hasta la publicación autorizada.

| Orden y fase | Resultado exigible |
| --- | --- |
| 1. Specify | Carpeta numerada con propósito, requisitos y criterios en `spec.md` |
| 2. Clarify | Ambigüedades críticas resueltas antes de cerrar el plan. Aclaraciones y suposiciones reversibles registradas |
| 3. Plan | Diseño, riesgos, contratos, migración, pruebas y control constitucional. Investigar cuando haga falta. La implementación sigue pendiente |
| 4. Checklist | Calidad de los requisitos y el diseño evaluada antes de programar |
| 5. Tasks | Tareas concretas, revisables por separado y ordenadas por dependencias |
| 6. Analyze | Análisis inicial de solo lectura. Corregir en la fuente y repetir hasta resolver inconsistencias |
| 7. Spec Review | Revisión independiente de todos los artefactos. Repetir tras un rechazo y comprobar la preparación antes de implementar |
| 8. Implement | Implementar y probar las tareas aprobadas, guardar commits locales y registrar el estado real |
| 9. Task QA | Revisión independiente por tarea. Devolver observaciones a implementación y repetir hasta aprobar o documentar un bloqueo |
| 10. Convergence | Contrastar el conjunto con todos los requisitos. Convertir omisiones, inconsistencias y regresiones dentro del alcance en tareas trazables. Revisar ampliaciones sustanciales antes de implementarlas y repetir el ciclo |
| 11. Final Audit | Validaciones del conjunto y dictamen independiente en la revisión final. Comprobar el cierre local |
| 12. Publication | Entrega resumida con commits, pruebas, QA y riesgos. Publicar solo tras la autorización expresa del envío |

El flujo debe definir las transiciones, sus responsables y condiciones para dos ciclos distintos del desarrollo de Custodia.

- **Especificación** · `DRAFT`, `IN_SPEC_REVIEW`, `CHANGES_REQUESTED`, `READY`, `IN_PROGRESS`, `IN_FINAL_REVIEW`, `VERIFIED`, `BLOCKED`, `CANCELLED`, `SUPERSEDED`.
- **Tarea** · `PENDING`, `READY`, `IN_PROGRESS`, `IMPLEMENTED`, `IN_QA`, `CHANGES_REQUESTED`, `VERIFIED`, `BLOCKED`.

## Condiciones de preparación y cierre

Cada condición debe tener evidencia identificable. La existencia de los archivos por sí sola resulta insuficiente. Las dos columnas son listas independientes.

| N.º | Definition of Ready | Definition of Done |
| --- | --- | --- |
| 1 | Objetivos claros | Todos los requisitos obligatorios satisfechos |
| 2 | Alcance delimitado | Todas las tareas obligatorias verificadas |
| 3 | Requisitos verificables | Pruebas pertinentes superadas |
| 4 | Criterios de aceptación definidos | Sin regresiones conocidas introducidas por el cambio |
| 5 | Incertidumbres críticas resueltas | Hallazgos bloqueantes resueltos |
| 6 | Plan técnico disponible | Garantías de seguridad preservadas |
| 7 | Trabajo descompuesto en tareas | Contratos compatibles o migrados correctamente |
| 8 | Dependencias identificadas | Documentación afectada actualizada |
| 9 | Riesgos evaluados | Auditoría final independiente aprobada |
| 10 | Constitución respetada | Evidencias reproducibles |
| 11 | Análisis de consistencia satisfactorio | Trabajo guardado en commits locales |
| 12 | Artefactos aprobados por QA independiente | Límites de validación documentados |
| 13 | Autorizaciones adicionales necesarias obtenidas | |

Se deben distinguir tarea implementada, tarea verificada, especificación verificada y versión publicada. El cierre local es independiente del push.

## Plantillas y artefactos

Los nueve nombres de la tabla llevan el sufijo `-template.md` en `specs/templates/`. Cada plantilla debe orientar su uso mediante marcadores o ejemplos sintéticos. El conjunto mínimo por especificación consta de `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md` y los informes de las revisiones al alcanzar cada fase.

| Plantilla | Contenido que debe poder registrarse |
| --- | --- |
| `spec` | Identificador, título, estado, tipo, creación, dependencias, especificaciones relacionadas, contexto, problema, motivación, objetivos, alcance y exclusiones, comportamiento actual relevante, historias o casos de uso, requisitos funcionales y no funcionales, invariantes, casos límite, escenarios de error, aceptación, compatibilidad, aclaraciones, suposiciones y criterios de éxito |
| `plan` | Resumen técnico, contexto arquitectónico, control constitucional, componentes, diseño, flujo de datos, interfaces y contratos, archivos, dependencias, alternativas, estrategia de implementación y de pruebas, seguridad, privacidad, rendimiento, concurrencia, persistencia, recuperación, compatibilidad, migraciones, reversión y riesgos |
| `tasks` | Identificador, descripción, estado y casilla, requisitos, criterios, dependencias, archivos, implementación, aceptación observable, comandos de validación, evidencias, commits y enlace a QA. Señalar bloqueos y trabajo opcional, paralelizable o con recursos compartidos |
| `research` | Preguntas, alternativas, evidencias, fuentes, decisión, justificación y riesgos pendientes cuando haya incertidumbre técnica |
| `data-model` | Entidades, relaciones, restricciones, esquemas, validaciones, transiciones de estado, migraciones e integridad cuando cambien estructuras de datos |
| `quickstart` | Condiciones previas, pasos reproducibles, resultados esperados y límites de la comprobación manual cuando proceda |
| `checklist` | Comprobaciones de claridad, consistencia, completitud, viabilidad y verificabilidad con evidencia. Añadir listas específicas cuando lo justifiquen seguridad, UX, recuperación, rendimiento o compatibilidad |
| `analysis` | Consistencia entre artefactos, cobertura, dependencias, contradicciones, hallazgos, severidad, resolución y resultado. Buscar requisitos y tareas sin correspondencia, ciclos y criterios imposibles de verificar |
| `review` | Una ronda por dictamen con todos los campos del [registro de QA](#registro-de-qa), válida para especificación, tarea o auditoría final |

Cada requisito debe expresar una obligación comprobable con prioridad MUST, SHOULD o MAY. Los criterios deben describir observaciones concretas mediante Given/When/Then. Las historias deben poder validarse por separado cuando sea viable. El plan debe indicar los puntos de extensión reutilizables y justificar los apartados inaplicables. Si cambia una interfaz, aportar en `contracts/` el contrato pertinente de API, CLI, eventos, protocolo, JSON, comunicación interna o configuración. Priorizar contratos ejecutables y enlazarlos desde el plan.

## Registro de QA

El arquitecto analiza, especifica y planifica. El implementador desarrolla, prueba y corrige. Un tercero independiente revisa sin modificar lo evaluado. El coordinador delimita el alcance y comprueba la vigencia de la evidencia. Puede transcribir un resultado estructurado sin alterar su contenido. A falta de independencia, la revisión queda pendiente.

El encargo neutral debe indicar el alcance, el commit y las fuentes. El revisor debe leer la constitución, especificación, plan, tareas y criterios, examinar commits, diff real, código, pruebas y resultados, y ejecutar las comprobaciones necesarias. Debe evaluar corrección, requisitos, regresiones, seguridad, calidad, mantenibilidad, casos límite, errores, compatibilidad, cobertura y cambios fuera de alcance.

- Guardar `reviews/spec-review.md`, `reviews/TNNN-review.md` y `reviews/final-review.md` al llegar a la revisión correspondiente. Conservar todas las rondas.
- Cada ronda debe identificar especificación, tarea o alcance, fecha, agente revisor sin identificadores privados, modelo si se conoce, documentos y versiones evaluados, commit revisado, comprobaciones, resultados, hallazgos, severidad, archivos y líneas, requisitos incumplidos, acciones correctivas, limitaciones y veredicto.
- Los veredictos son `APPROVED`, `CHANGES_REQUESTED` y `BLOCKED`. Las severidades son `CRITICAL`, `HIGH`, `MEDIUM` y `LOW`. Cualquier MUST o criterio de aceptación incumplido impide aprobar. La deuda menor admisible debe justificarse.
- Una modificación sustancial de los requisitos, código, pruebas o contratos exige revisar de nuevo lo afectado. Conservar el informe y registrar su resultado son actos administrativos que mantienen su validez.

## Decisiones arquitectónicas

Reservar los ADR para decisiones transversales significativas. En `docs/adr/NNNN-nombre.md` deben constar identificador, título, fecha, estado, contexto, decisión, alternativas, justificación, consecuencias, riesgos y especificaciones relacionadas. Los estados son `PROPOSED`, `ACCEPTED`, `SUPERSEDED` y `DEPRECATED`. El plan enlaza el ADR. Al sustituirlo se conserva el original y se enlaza el sucesor. La plantilla usa el número 0000.

## Entrada común

El contenido mínimo de `AGENTS.md` consta de quince puntos.

1. Descripción breve de Custodia.
2. Ámbito autorizado y exclusiones.
3. Documentos de lectura obligatoria.
4. Orden de lectura.
5. Localización de la especificación activa.
6. Inicio automático del flujo SDD y continuación dentro de una especificación activa si corresponde.
7. Garantías esenciales de seguridad.
8. Convenciones del repositorio.
9. Comandos de validación.
10. Política Git y autorizaciones sin solicitudes redundantes.
11. Solicitud de QA independiente.
12. Actuación ante bloqueos y discrepancias.
13. Recuperación del trabajo interrumpido.
14. Distinción entre cambios significativos y editoriales menores.
15. Mantenimiento de los artefactos SDD.

El orden de lectura es `AGENTS.md` → `specs/constitution.md` → `specs/workflow.md` → `specs/index.md` → `spec.md` activo → su `plan.md` → su `tasks.md` → revisiones relevantes → documentación técnica necesaria → código y pruebas afectados. Si falta una especificación aplicable, iniciar la fase correspondiente sin cargar todas las propuestas históricas.

## Guías de proveedores

Las guías de desarrollo deben explicar las opciones disponibles y sus límites con [fuentes comprobadas](research.md). La asignación es orientativa y depende de la disponibilidad, capacidad, coste y riesgo. Ningún nombre de esta tabla es un parámetro de configuración exigido por el proyecto.

| Trabajo | Claude Code | Codex |
| --- | --- | --- |
| Arquitectura, planificación compleja, seguridad crítica y auditoría final | Opus | Astra |
| Implementación compleja, refactorización, integración y revisiones avanzadas | Sonnet | Sol |
| Implementación moderada, pruebas, mantenimiento, documentación y QA ordinaria | Sonnet | Terra |
| Inventarios, comprobaciones sencillas y exploración | Haiku | Modelos ligeros disponibles |

- Claude Code debe usar `CLAUDE.md` para importar las instrucciones comunes. Codex CLI y Desktop deben poder seguir `AGENTS.md`. Indicar los límites comprobados en cada entorno. La revisión de código disponible en Codex debe complementarse con la comprobación de los requisitos SDD.
- Ajustar el esfuerzo de razonamiento al riesgo. Usar comandos deterministas para comprobaciones mecánicas y considerar OpenCode con modelos locales cuando sean suficientes. Explicar cómo lanzar QA con contexto nuevo, o abrir una sesión independiente si falta delegación.
- El coordinador debe repartir trabajo independiente con archivos disjuntos, alcance, entradas mínimas y criterios de entrega explícitos. Explorar en solo lectura, evitar delegación recursiva innecesaria y repetir validaciones al integrar. QA debe examinar directamente los cambios.
- Las herramientas pueden actuar dentro de los permisos efectivos. Conservar el aislamiento y distinguir las aprobaciones automáticas de herramientas de la autorización para publicar. Dejar los perfiles personales fuera del repositorio.
- Ante límites de cuota, persistir en Git y los artefactos activos la última tarea, las revisiones pendientes, errores, decisiones, bloqueos y siguiente acción. Al retomar, cotejar estado real, requisitos, plan, cambios sin verificar, dependencias y últimos dictámenes. Cambiar de proveedor conserva la evidencia vigente. Mantener las comprobaciones y la independencia.

El ensayo de relevo debe cubrir las [trece preguntas de la prueba de reanudación](quickstart.md#8-prueba-de-reanudación-con-un-agente-nuevo). El auditor final contrasta todas las respuestas con sus fuentes.
