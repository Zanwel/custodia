# Constitución de Custodia

- Versión: 1.0.0
- Estado: PROPUESTA. Entrará en vigor con el commit de SPEC-005-T001 tras la aprobación de SPEC-005 en revisión de especificación. Hasta entonces rige la [constitución de la raíz](../constitution.md).
- Ratificada: pendiente

## Ámbito

Esta constitución gobierna el desarrollo del repositorio de Custodia: el supervisor, el panel, la CLI, las integraciones, las pruebas y la documentación. No gobierna los proyectos gestionados, que se rigen por su contrato `custodia-sdd/1` y sus propias instrucciones.

Las reglas usan los términos de RFC 2119: «debe» equivale a MUST, «no debe» a MUST NOT, «debería» a SHOULD y «puede» a MAY.

## Jerarquía

1. Esta constitución.
2. Los documentos normativos de `specs/`: el flujo de trabajo, la política de QA, la Definition of Ready y la Definition of Done.
3. `AGENTS.md`.
4. Las especificaciones aprobadas.
5. Las guías de desarrollo por proveedor y el resto de `docs/`.

Ningún documento puede contradecir a otro de nivel superior. Ante una contradicción se aplica el documento superior, se registra la discrepancia en la especificación activa y se corrige el documento inferior con el procedimiento que corresponda.

## Principios

### I. Desarrollo dirigido por especificaciones

- **I.1** Todo cambio significativo debe tener una especificación numerada en `specs/` con su revisión de especificación aprobada antes de implementarse. El flujo de trabajo define qué cambios son significativos y cuáles son editoriales menores.
- **I.2** El implementador no debe redefinir requisitos ni criterios aprobados. Si los considera erróneos, aplica la gestión de cambios del flujo de trabajo.
- **I.3** La implementación debe limitarse a las tareas aprobadas. Las mejoras que se detecten fuera del alcance se registran como propuestas.

### II. Simplicidad arquitectónica

- **II.1** El supervisor debe usar la biblioteca estándar de Python y el panel debe funcionar sin dependencias ni servicios remotos, salvo excepción aprobada en una especificación.
- **II.2** Una dependencia, un framework o una herramienta obligatoria nuevos deben justificarse en `plan.md` con alternativas y riesgos, y aprobarse en la revisión de especificación.
- **II.3** No deben introducirse abstracciones, refactorizaciones ni configuraciones fuera del alcance aprobado.
- **II.4** Los cambios deberían reutilizar los puntos de extensión existentes.

### III. Seguridad y privacidad

- **III.1** El panel debe escuchar solo en loopback. Para cambiarlo se debe obtener una especificación de tipo Seguridad y la autorización del responsable.
- **III.2** Cada acción del panel debe validar el host, los indicadores de origen presentes y el token de escritura. Debe validar el objeto y el destino según la operación, incluidos los datos de entrada y las rutas o procesos afectados. Si actúa sobre un proyecto debe comprobar su identidad y las condiciones de la acción. Si modifica un objeto versionado debe comprobar su versión, como ocurre con el criterio de una tarea.
- **III.3** El contenido dinámico, incluidas las respuestas de los modelos, debe escaparse antes de mostrarse. El HTML no debe contener secretos.
- **III.4** Las entradas externas, los repositorios gestionados y las respuestas de los modelos deben tratarse como contenido no confiable.
- **III.5** El repositorio es público. No deben versionarse credenciales, tokens, claves privadas, configuraciones personales, registros privados, datos de proyectos gestionados, contenido de `.local/`, identificadores de cuentas o sesiones ni rutas privadas innecesarias.
- **III.6** Las exclusiones de `.gitignore` no deben retirarse sin justificación y sin autorización del responsable.
- **III.7** Los permisos de los agentes gestionados no deben ampliarse (montajes, red, credenciales o herramientas) sin una especificación de tipo Seguridad y la autorización del responsable. Quien desarrolla Custodia debe respetar los permisos efectivos del entorno y no debe desactivar el aislamiento ni ampliar permisos para eludir autorizaciones.

### IV. Aislamiento de proyectos

- **IV.1** Los agentes y las comprobaciones de los proyectos gestionados deben ejecutarse en Bubblewrap.
- **IV.2** Deben respetarse los límites de sistema de archivos, permisos, red y entorno de cada papel, incluidas las copias separadas de QA y de las comprobaciones.
- **IV.3** El desarrollo de Custodia no debe modificar los proyectos gestionados, los supervisores externos o anteriores ni los datos privados de `.local/`.
- **IV.4** Las pruebas deben usar repositorios temporales, datos sintéticos y directorios de datos temporales.

### V. Resiliencia e integridad

- **V.1** Deben conservarse la recuperación, la persistencia con reemplazo atómico, los checkpoints, los bloqueos del repositorio y el tratamiento de interrupciones.
- **V.2** El plan de cada cambio debe explicar cómo se comporta ante reinicios, operaciones incompletas, reintentos, concurrencia e idempotencia, o justificar por qué no aplica.
- **V.3** Cada pasarela debe atender una sola petición de inferencia a la vez, salvo que una especificación aprobada y autorizada por el responsable lo cambie.

### VI. Verificación independiente

- **VI.1** Toda implementación significativa debe aprobarla un revisor QA independiente según la política de QA.
- **VI.2** El implementador no debe aprobar su propio trabajo. Cambiar de rol dentro de la misma conversación no proporciona independencia.
- **VI.3** No se debe dar una tarea por verificada solo por implementarla o guardar un commit.
- **VI.4** Custodia debe conservar la verificación independiente de las entregas de los proyectos gestionados: un checkpoint guarda el trabajo, pero solo la revisión correspondiente lo aprueba.

### VII. Compatibilidad

- **VII.1** Deben conservarse los contratos de la CLI, la API del panel, la configuración, los archivos de estado y el contrato `custodia-sdd/1`, incluidas su importación y su validación.
- **VII.2** Un cambio incompatible debe declararse en la especificación con su estrategia de migración y aprobarse en la revisión.
- **VII.3** Un cambio de `custodia-sdd/1` debe contar con su propia especificación, un análisis de compatibilidad y la aprobación de QA.

### VIII. Calidad y pruebas

- **VIII.1** Cada cambio debe incluir pruebas reproducibles y proporcionales a su alcance. Cada defecto corregido debe tener una prueba de regresión cuando sea viable.
- **VIII.2** `./custodia test` debe pasar antes de cerrar un cambio significativo.
- **VIII.3** Un cambio en `web/` debe comprobarse en navegador en escritorio y en al menos un ancho móvil, incluidos los errores de consola, los estados de carga y error y las interacciones modificadas. Se deben registrar las evidencias y los límites.
- **VIII.4** No deben rebajarse las exigencias de una prueba para que pase, ocultarse errores con excepciones genéricas o silenciamientos, ni eliminarse comprobaciones sin justificación.
- **VIII.5** Las pruebas con inferencia real son optativas. No deben interrumpir ejecuciones reales ni consumir cuotas externas sin autorización.
- **VIII.6** No deben declararse resultados de órdenes que no se hayan ejecutado. Una prueba que no pueda ejecutarse debe registrarse con su motivo, su impacto y si bloquea la aceptación.

### IX. Trazabilidad

- **IX.1** Cada requisito debe poder seguirse hasta sus criterios, tareas, pruebas, commits y revisiones mediante los identificadores definidos en el flujo de trabajo.
- **IX.2** El estado de cada tarea y de cada especificación debe reflejar su situación real.
- **IX.3** No deben modificarse documentos para ocultar decisiones, rechazos o fallos anteriores.

### X. Autonomía controlada

- **X.1** Los agentes pueden avanzar sin pedir autorización dentro del alcance de una especificación aprobada, incluidos los commits locales y las peticiones de revisión.
- **X.2** Deben pedir autorización al responsable ante una decisión de producto no prevista, un cambio de seguridad, una operación destructiva, una ampliación de permisos, un cambio funcional fuera de alcance, una publicación remota o un bloqueo que no puedan resolver con seguridad.
- **X.3** Custodia debe mantener en pausa la implementación de los proyectos nuevos hasta que el usuario la autorice. La documentación debe conservar su propia cola y autorización. Debe poder encolarse y ejecutarse mientras la implementación está en pausa.

### XI. Git y publicación

- **XI.1** Los commits locales están permitidos sin autorización individual, también en ramas, checkpoints y worktrees. Antes de cada commit se debe revisar `git status`, el diff y los archivos preparados, comprobar que pertenecen a la tarea y no contienen datos privados, y ejecutar las validaciones pertinentes. No debe usarse `git add` sin revisar lo que se añade.
- **XI.2** Cada `git push` debe contar con la autorización expresa del responsable para ese envío. Antes de pedirla se debe indicar el repositorio, el remoto, la rama, los commits, un resumen de los cambios, el estado de las pruebas y de las revisiones, y los riesgos. Una petición explícita de publicar esos cambios cuenta como autorización para ese envío. La autorización no se extiende a envíos posteriores ni a un conjunto de commits, remoto o rama diferente.
- **XI.3** Ni la aprobación de QA ni los modos de aprobación automática de las herramientas autorizan una publicación. No deben usarse APIs, la CLI de GitHub ni otros medios para publicar sin esa autorización.
- **XI.4** Se debe obtener autorización expresa para el force push, el reset destructivo, la reescritura de historial compartido, la eliminación de ramas remotas, la eliminación de cambios ajenos o de archivos no relacionados, la limpieza destructiva del árbol de trabajo y la publicación de releases o etiquetas remotas.
- **XI.5** Deben conservarse las modificaciones preexistentes del usuario.

## Gobierno

### Enmiendas

1. La enmienda se propone en una especificación de tipo Proceso que cita los principios afectados y justifica el cambio.
2. Debe obtener la aprobación de un revisor independiente y la autorización expresa del responsable del proyecto.
3. Al ratificarla se actualizan la versión, la fecha y el historial. En la misma especificación se corrigen los documentos inferiores afectados.

### Versionado

| Nivel | Cuándo |
| --- | --- |
| MAJOR | Se elimina o redefine un principio, o se debilita una garantía |
| MINOR | Se añade un principio o se amplía materialmente una regla |
| PATCH | Se aclara la redacción sin cambiar su significado |

Un cambio PATCH puede seguir el procedimiento de cambios editoriales del flujo de trabajo. Ante la duda, se aplica el procedimiento de enmienda.

### Excepciones

Una excepción temporal debe contar con la autorización expresa del responsable. Se registra en la especificación activa con la regla afectada, su alcance, el motivo, la fecha de expiración y las medidas compensatorias. No se deben admitir excepciones a III.5, IV.1, VI.2 ni XI.2.

## Historial de versiones

| Versión | Fecha | Cambio | Especificación |
| --- | --- | --- | --- |
| 1.0.0 | Pendiente | Traslado desde la raíz y ampliación con los principios I a XI | SPEC-005 |
