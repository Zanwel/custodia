'use strict';
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (x) =>
      ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[x],
  );

/* Idioma y tema ------------------------------------------------------- */
let lang = localStorage.getItem('custodia.lang') || 'es';
let theme = localStorage.getItem('custodia.theme') || 'auto';
const EN = {
  'Resumen': 'Overview', 'Proyectos': 'Projects', 'Cola de trabajo': 'Work queue', 'Telemetría': 'Telemetry',
  'Actividad': 'Activity', 'Configuración': 'Settings', 'Guía de uso': 'User guide', 'Espacio de trabajo': 'Workspace',
  'Sistema': 'System', 'En ejecución': 'Running', 'En pausa': 'Paused',
  'En cola': 'Queued', 'Bloqueado': 'Blocked', 'Bloqueada': 'Blocked', 'Completado': 'Completed', 'Pendiente': 'Pending',
  'Desarrollo': 'Development', 'Revisión': 'Review', 'Corrección': 'Fix', 'Documentación': 'Documentation',
  'Nuevo proyecto': 'New project', 'Crear proyecto': 'Create project', 'Ver proyecto': 'Open project',
  'Ver sesión': 'View session', 'Ver todos': 'View all', 'Ver actividad': 'View activity', 'Ver plan': 'View plan',
  'Actividad reciente': 'Recent activity', 'Próximas tareas': 'Next tasks', 'Sin pendientes': 'Nothing pending',
  'La cola está libre.': 'The queue is free.', 'No hay proyectos': 'No projects yet',
  'El primer proyecto aparecerá aquí.': 'Your first project will show up here.', 'Sin actividad': 'No activity',
  'Aquí quedarán los eventos de ejecución.': 'Execution events will appear here.', 'Motor local': 'Local engine',
  'Menú': 'Menu', 'Saltar al contenido': 'Skip to content', 'Hoy': 'Today', 'Ayer': 'Yesterday',
  'En curso': 'In progress', 'En curso y bloqueadas': 'In progress and blocked', 'Tareas aprobadas': 'Approved tasks',
  'Buscar tarea': 'Find a task', 'Buscar tarea por identificador o título': 'Find a task by ID or title', 'No hay tareas que coincidan.': 'No matching tasks.',
  'Mostrar las pendientes que faltan': 'Show the remaining pending tasks', 'Mostrar más': 'Show more', 'Añade tareas al plan para empezar.': 'Add tasks to the plan to get started.',
  'Cambios sin guardar': 'Unsaved changes', 'Descartar': 'Discard', 'Agentes': 'Agents', 'Herramientas': 'Tools',
  'Instálalo y pulsa Comprobar.': 'Install it and click Check.', 'Instala el paquete': 'Install the package',
  'Pico de Prefill': 'Peak Prefill', 'Pico de Decode': 'Peak Decode',
  'Velocidad media por petición local': 'Average speed per local request',
  'Conectado': 'Connected', 'Sin conexión': 'Offline', 'Contexto total': 'Total context',
  'Salida máxima': 'Max output', 'Sesiones en curso': 'Running sessions', 'tokens': 'tokens',
  'Aislamiento de proyectos': 'Project isolation', 'Tu primer proyecto': 'Your first project',
  'Describe lo que quieres construir, elige quién lo documenta y deja que el modelo local lo implemente.':
  'Describe what you want to build, pick who documents it and let the local model implement it.',
  'Estudio local': 'Local studio', 'Proyecto gestionado': 'Managed project', 'Supervisor externo': 'External supervisor',
  'Plan completado': 'Plan completed', 'de': 'of', 'tareas': 'tasks', 'Pausar': 'Pause', 'Poner en cola': 'Add to queue',
  'Reintentar': 'Retry', 'Pausando…': 'Pausing…', 'Reintentar ahora': 'Retry now', 'Añadir tarea': 'Add task',
  'Pantalla virtual activada': 'Virtual display on', 'Sin pantalla virtual': 'No virtual display',
  'Editar criterio': 'Edit criteria', 'Retirar': 'Remove', 'Volver': 'Back', 'Plan de trabajo': 'Work plan',
  'Todas': 'All', 'Pendientes': 'Pending', 'Aprobadas': 'Approved', 'Bloqueadas': 'Blocked', 'Sin tareas': 'No tasks',
  'Último checkpoint': 'Last checkpoint',
  'Sin guardar': 'Not saved', 'Comando de validación': 'Validation command', 'Historial': 'History',
  'En espera': 'Waiting', 'Cola vacía': 'Queue empty', 'Abre un proyecto para ponerlo en cola.': 'Open a project to queue it.',
  'Dar prioridad': 'Move to top', 'Subir': 'Move up', 'Bajar': 'Move down', 'Motor disponible': 'Engine available',
  'Motor desconectado': 'Engine offline', 'No hay sesiones en ejecución.': 'No running sessions.',
  'Inferencia local': 'Local inference', 'Identificador de OpenCode': 'OpenCode model id',
  'Razonamiento': 'Reasoning', 'Predeterminado del motor': 'Engine default',
  'Adaptativo': 'Adaptive', 'Nivel solicitado': 'Requested effort', 'Ajuste manual': 'Manual setting',
  'Dos fallos de entrega': 'Two delivery failures', 'Dos rechazos de QA': 'Two QA rejections',
  'Auditoría final': 'Final audit', 'Revisión ordinaria': 'Regular review', 'Nivel inicial': 'Starting level',
  'Después de una generación prolongada': 'After prolonged generation',
  'Documentación local': 'Local documentation', 'Sin medición': 'No measurement',
  'pasos medidos': 'steps measured', 'parciales': 'partial', 'Pasarela': 'Gateway',
  'El perfil solo permite solicitar Bajo en modo adaptativo.': 'This profile only supports Low in adaptive mode.',
  'Bajo sin confirmar. Decide el motor.': 'Low is unconfirmed. The engine decides.',
  'El motor rechazó el nivel solicitado': 'The engine rejected the requested effort',
  'Decide el motor hasta que guardes la configuración o detectes modelos de nuevo.':
  'The engine decides until you save the settings or detect models again.',
  'Peso de 3 a 4': 'Weight 3–4', 'Peso de 5 o más': 'Weight 5 or more', 'Tarea visual': 'Visual task',
  'Primer fallo de entrega': 'First delivery failure', 'Primer rechazo de QA': 'First QA rejection',
  'Nivel reducido por el perfil': 'Lower effort due to profile limits',
  'Peso 1–2': 'Weight 1–2',
  'Peso 3–4, tareas visuales, QA ordinaria y primer fallo o rechazo':
  'Weight 3–4, visual tasks, regular QA and first failure or rejection',
  'Peso 5 o más, auditoría final, dos fallos o dos rechazos':
  'Weight 5 or more, final audits, two failures or two rejections',
  'Se aplica el mayor nivel que corresponda. El relevo guiado usa Bajo.':
  'The highest applicable level wins. Guided recovery uses Low.',
  'Con un contador en directo fiable, puede detener una generación sin acciones una vez por tarea.':
  'With a reliable live counter, it can stop generation without actions once per task.',
  'Relevo por generación prolongada': 'Session stopped after prolonged generation',
  'Umbral observado al finalizar el paso': 'Threshold reached at the end of the step',
  'Umbral observado sin interrupción': 'Threshold reached without stopping',
  'Se aplicará en el siguiente intento.': 'Applies to the next attempt.',
  'Tiempo por unidad aprobada': 'Time per approved unit', 'Tokens por unidad aprobada': 'Tokens per approved unit',
  'Peso aprobado': 'Approved weight', 'Relevos': 'Session stops', 'Rechazos de QA': 'QA rejections',
  'Solo lectura': 'Read only', 'Herramienta': 'Tool',
  'Mínimo': 'Minimal', 'Bajo': 'Low', 'Medio': 'Medium', 'Alto': 'High', 'Muy alto': 'Extra high',
  'Se aplica al iniciar o retomar una sesión local. Un nivel bajo puede reducir el tiempo de generación.':
  'Applies when starting or resuming a local session. A low setting can reduce generation time.',
  'El perfil no indica niveles. Elige solo los que admita tu servidor.':
  'The profile lists no levels. Only select values supported by your server.',
  'Servidor compatible con OpenAI': 'OpenAI-compatible server', 'Ventana de contexto en tokens': 'Context window (tokens)',
  'Salida máxima en tokens': 'Max output (tokens)',
  'El modelo acepta imágenes': 'The model accepts images', 'Guardar configuración': 'Save settings',
  'Diagnóstico': 'Diagnostics', 'Detectado': 'Detected', 'Ausente': 'Missing', 'Con clave': 'With key',
  'Anónimo': 'Anonymous', 'Desactivado': 'Disabled', 'Pantalla virtual': 'Virtual display', 'Preparada': 'Ready',
  'Ejecuta ./custodia display': 'Run ./custodia display', 'Comprobar': 'Check', 'Directorio de proyectos': 'Projects folder',
  'Detección automática': 'Automatic detection', 'Detectar modelos': 'Detect models', 'Usar': 'Use',
  'Modelos locales encontrados': 'Local models found', 'Cola y autonomía': 'Queue and autonomy',
  'Proyectos locales simultáneos': 'Concurrent local projects', 'Si un proyecto se bloquea': 'When a project gets blocked',
  'Seguir con el siguiente de la cola': 'Continue with the next one', 'Detener la cola': 'Stop the queue',
  'Supervisor de escalado': 'Escalation supervisor', 'Desactivado (sin escalado)': 'Off (no escalation)',
  'El supervisor propio del repositorio decide tareas, revisiones y commits. Custodia lo lanza y lo detiene, y muestra su estado en solo lectura.':
  'The repository has its own supervisor, which decides tasks, reviews and commits. Custodia starts and stops it and shows its status read-only.',
  Reanudar: 'Resume', 'Sesión': 'Session', 'Midiendo ahora': 'Measuring now', 'En pantalla': 'On screen', Avisos: 'Alerts', 'Documentación fallida': 'Documentation failed',
  'Abre el proyecto para volver a documentar.': 'Open the project to document it again.', 'Abre el proyecto para ver el motivo.': 'Open the project to see why.',
  'Motor local sin conexión': 'Local engine offline',
  'Hay trabajo en cola que lo necesita. Arráncalo o revisa Configuración.': 'Queued work needs it. Start it or check Settings.',
  Leyendo: 'Reading', Escribiendo: 'Writing', 'Leyendo la entrada': 'Reading the input', 'Escribiendo la respuesta': 'Writing the response',
  'Última medición': 'Last measurement',
  'Disponible': 'Available', 'No instalado': 'Not installed', 'Sin sesión iniciada': 'Not signed in', ejecuta: 'run',
  'Proyecto nuevo': 'New project', 'Ampliar un proyecto': 'Extend a project', 'Importar una especificación': 'Import a specification',
  'Describe una idea. Un agente la documenta al detalle y el modelo local la implementa.':
  'Describe an idea. An agent documents it in detail and the local model implements it.',
  'Añade una funcionalidad a un proyecto que ya existe, lo gestione Custodia o no.':
  'Add a feature to an existing project, whether or not Custodia manages it.',
  'La carpeta ya contiene un spec/custodia.json válido.': 'The folder already contains a valid spec/custodia.json.',
  'Proyecto no encontrado': 'Project not found', 'Vuelve a la lista para seleccionar un proyecto.': 'Go back to the list to choose a project.',
  'Punto de partida': 'Starting point', 'Encargo': 'Request', 'Otras formas de empezar': 'Other ways to start', 'Proyecto': 'Project',
  'Elige un proyecto': 'Choose a project', 'Otra carpeta…': 'Another folder…',
  'Para ampliar un proyecto en marcha, páusalo antes.': 'To extend a running project, pause it first.',
  'Carpeta del proyecto': 'Project folder', 'Inicializar Git en la carpeta': 'Initialise Git in the folder',
  '¿Qué quieres construir?': 'What do you want to build?', '¿Qué quieres añadir?': 'What do you want to add?',
  'Qué hace, para quién es y cómo se usa. Cuanto más concretes, menos tendrá que suponer el agente.':
  'What it does, who it is for and how it is used. The more specific you are, the less the agent has to assume.',
  'Qué debe hacer la funcionalidad, dónde aparece y qué debe seguir igual.':
  'What the feature must do, where it appears and what must stay the same.',
  'Indicaciones opcionales': 'Optional guidance', 'Tecnologías': 'Technologies', 'Imprescindible': 'Must have', 'Límites': 'Limits', 'Estilo': 'Style',
  'Motor, lenguaje o bibliotecas que debe usar': 'Engine, language or libraries to use',
  'Lo que no puede faltar en el resultado': 'What the result cannot do without',
  'Lo que no quieres o no se puede tocar': 'What you do not want or must not be touched',
  'Aspecto, tono, referencias, idiomas': 'Look, tone, references, languages',
  'Sigue AGENTS.md y la documentación del proyecto. Completa el siguiente trabajo pendiente de su plan.':
  'Follow AGENTS.md and the project documentation. Complete the next pending work in its plan.',
  'El agente deja por escrito cada decisión. Custodia rechaza la documentación con huecos y pide al agente un repaso en otra sesión, que con Claude Code o Codex también consume cuota. La implementación no empieza hasta que pulses Poner en cola.':
  'The agent writes down every decision. Custodia rejects documentation with gaps and asks the agent for a review in another session, which also uses quota with Claude Code or Codex. Implementation does not start until you click Add to queue.',
  'Empezar a documentar ahora': 'Start documenting now', 'Atrás': 'Back', 'Siguiente': 'Next', 'Documentar la ampliación': 'Document the extension',
  'Guardar como borrador': 'Save as draft', 'El agente recibirá': 'The agent will receive',
  'Tu petición, tus indicaciones y la lista de decisiones que debe cerrar': 'Your request, your guidance and the list of decisions it must settle',
  'Un mapa del repositorio': 'A map of the repository', 'El plan actual': 'The current plan', 'tareas completadas': 'tasks completed',
  'Los límites del modelo local que implementará': 'The limits of the local model that will implement it',
  'archivo': 'file', 'archivos': 'files', 'tarea': 'task', 'con pruebas': 'with tests', 'sin pruebas': 'no tests', 'sin Git': 'no Git', 'con cambios sin confirmar': 'uncommitted changes',
  'La carpeta no existe.': 'The folder does not exist.', 'La carpeta no contiene spec/custodia.json.': 'The folder does not contain spec/custodia.json.',
  'Ampliación guardada como borrador': 'Extension saved as a draft', 'Añadir funcionalidad': 'Add feature',
  'Cancelar ampliación': 'Cancel extension', 'Ampliación cancelada': 'Extension cancelled', 'Ampliación': 'Extension',
  'El proyecto volverá al plan que tenía. El borrador se conserva en Git, en un stash o en un commit anterior.':
  'The project will go back to its previous plan. The draft is kept in Git, in a stash or in an earlier commit.',
  'Cierre': 'Closing', 'Sin hito': 'No milestone', 'sin código: se documentará como proyecto nuevo': 'no code: it will be documented as a new project', 'Tareas completadas del plan anterior': 'Completed tasks from the previous plan',
  'Lo que el agente ha supuesto': 'What the agent assumed', 'requisito': 'requirement', 'requisitos': 'requirements',
  'decisión': 'decision', 'decisiones': 'decisions', 'hito': 'milestone', 'hitos': 'milestones',
  'avisos': 'warnings', 'Petición': 'Request', 'Qué debe implementar el agente': 'What the agent must implement',
  'Qué resultado concreto debe comprobar el revisor': 'Which concrete result the reviewer must check', 'Mi proyecto': 'My project',
  'Opcional · sustituye al comando general': 'Optional · replaces the general command',
  'Qué quieres construir y con qué tecnologías': 'What you want to build and with which technologies',
  'Editar próxima tarea': 'Edit next task', 'Ampliar el plan': 'Extend the plan',
  'Las tareas aparecerán al validar la documentación.': 'Tasks will appear once the documentation is valid.',
  'Cancelar': 'Cancel', 'Cerrar': 'Close', 'Guardar cambios': 'Save changes', 'Añadir al plan': 'Add to plan',
  'Vigilar un proyecto': 'Watch a project', 'El agente sigue el plan existente y puede actualizar el seguimiento.':
  'The agent follows the existing plan and may update tracking documents.', 'Plan manual': 'Manual plan',
  'Escribes tú las tareas y sus criterios.': 'You write the tasks and their criteria.', 'Ubicación': 'Location',
  'Carpeta nueva': 'New folder', 'Carpeta existente': 'Existing folder', 'Carpeta superior': 'Parent folder',
  'Nombre de la carpeta': 'Folder name', 'Examinar': 'Inspect', 'Nombre': 'Name',
  '¿Quién documenta?': 'Who documents it?',
  'Instrucciones para el agente': 'Instructions for the agent',
  'Archivo de progreso (opcional)': 'Progress file (optional)', 'Comando de validación (opcional)': 'Validation command (optional)',
  'Objetivo del proyecto': 'Project goal', 'Pantalla virtual y GPU para navegadores con WebGL': 'Virtual display and GPU for WebGL browsers',
  'Guardar los cambios actuales en un commit de partida': 'Save current changes in a starting commit',
  'Crear en pausa': 'Create paused', 'Crear y documentar': 'Create and document', 'Tarea': 'Task', 'Entrega': 'Deliverable',
  'Criterio de aceptación': 'Acceptance criteria', 'Prueba específica de esta tarea': 'Task-specific test',
  'Quitar tarea': 'Remove task', 'Otra tarea': 'Another task', 'Importar JSON': 'Import JSON', 'Formato del plan': 'Plan format',
  'Fase de documentación': 'Documentation phase', 'Agente': 'Agent', 'Estado': 'Status', 'Intentos': 'Attempts',
  'Problemas de validación': 'Validation issues', 'Documentar': 'Document', 'Volver a documentar': 'Document again',
  'Deteniendo…': 'Stopping…', 'Cambiar de agente': 'Change agent', 'Elige un agente': 'Choose an agent',
  'Al cambiar de agente se abre una sesión nueva con el encargo y las instrucciones anteriores.':
  'Changing agents starts a new session with the original request and previous instructions.',
  'Detener': 'Stop', 'Instrucciones adicionales (opcional)': 'Extra instructions (optional)', 'Borrador': 'Draft',
  'Documentando': 'Documenting', 'Repasando': 'Reviewing', 'En corrección': 'Fixing', 'Validada': 'Validated', 'Fallida': 'Failed',
  'Límite de uso': 'Usage limit', 'Releer especificación': 'Reload specification', 'Tiempo activo': 'Active time',
  'Tiempo en espera': 'Waiting time', 'Sesiones': 'Sessions', 'Tokens de entrada': 'Input tokens',
  'Tokens de salida': 'Output tokens', 'Errores': 'Errors', 'Restante estimado': 'Estimated remaining',
  'Progreso ponderado': 'Weighted progress', 'Prefill': 'Prefill', 'Decode': 'Decode',
  'Progreso': 'Progress', 'casillas': 'checkboxes', 'Casillas marcadas': 'Checked items',
  'Sin porcentaje disponible': 'Progress unavailable', 'tokens generados': 'tokens generated',
  'Media': 'Average', 'Pico': 'Peak', 'tok/s': 'tok/s', 'Velocidad del motor': 'Engine speed',
  'Tokens totales': 'Total tokens', 'Tiempo de Prefill': 'Prefill time', 'Tiempo de Decode': 'Decode time',
  'Tiempo de medición': 'Measurement time', 'En curso en el motor': 'In flight on the engine',
  'En curso en Custodia': 'In flight in Custodia', 'Peticiones recientes': 'Recent requests',
  'Peticiones completadas': 'Completed requests', 'Peticiones locales': 'Local requests',
  'Tokens en caché': 'Cached tokens',
  'Sin lecturas recientes': 'No recent readings', 'Todos': 'All', 'Sin errores recientes': 'No recent errors',
  'No hay fallos en los eventos conservados.': 'The retained events contain no errors.',
  'El servidor no publica /metrics ni tiempos por petición: no se muestran cifras estimadas.':
  'The server exposes neither /metrics nor per-request timings: no estimated figures are shown.',
  'Sesiones activas': 'Active sessions',
  'generando': 'generating', 'prefill': 'prefill', 'herramienta': 'running a tool', 'esperando': 'waiting',
  'pausando': 'pausing', 'comprobando': 'checking', 'guardando': 'saving',
  'arrancando': 'starting', 'trabajando': 'working', 'Por proyecto': 'Per project', 'Desbloquear': 'Unblock',
  'Depende de': 'Depends on', 'Peso': 'Weight', 'Requisitos': 'Requirements', 'Seguimiento': 'Tracking',
  'Último resultado': 'Last result', 'Tema': 'Theme', 'Idioma': 'Language', 'Automático': 'Automatic', 'Claro': 'Light',
  'Oscuro': 'Dark', 'Pausar seguimiento': 'Pause follow', 'Seguir sesión': 'Follow session',
  'Leyendo sesión…': 'Reading session…', 'Retirar de Custodia': 'Remove from Custodia', 'Detener supervisor': 'Stop supervisor',
  'Lanzar supervisor': 'Launch supervisor', 'Registro de eventos': 'Event log', 'Todos los proyectos': 'All projects',
  'en total': 'in total', 'Crea tu primer proyecto': 'Create your first project',
  'Prepara un plan de trabajo para iniciar el desarrollo.': 'Prepare a work plan to start development.',
  'Proyecto en cola': 'Project queued', 'Pausa solicitada': 'Pause requested', 'Prioridad actualizada': 'Priority updated',
  'Se reintentará en la próxima sesión': 'Will retry in the next session', 'Pantalla virtual actualizada': 'Virtual display updated',
  'Comprobando motor local…': 'Checking local engine…', 'Configuración guardada': 'Settings saved',
  'Proyecto creado en pausa': 'Project created paused', 'Plan actualizado': 'Plan updated', 'Documentación en cola': 'Documentation queued',
  'Sesión detenida': 'Session stopped', 'Tarea desbloqueada': 'Task unblocked', 'Especificación recargada': 'Specification reloaded',
  'modo': 'mode', 'Especificación SDD': 'SDD specification', 'Vigilancia': 'Watch', 'Lista para poner en cola': 'Ready to queue',
  'Reintento a las': 'Retry at', 'Siguiente sesión': 'Next session', 'sesión nueva': 'new session',
  'Continuará la sesión': 'Will continue session', 'rondas de recuperación': 'recovery rounds', 'compactaciones': 'compactions',
  'reintentos técnicos': 'technical retries', 'fallos de comprobación': 'check failures', 'Escalado': 'Escalation',
  'Por defecto hay una sesión local. Cada turno se asigna al primer proyecto de la cola que tenga trabajo disponible.':
  'One local session by default. Each turn goes to the first queued project with work ready to run.',
  'Modelos': 'Models', 'La detección automática usa el perfil de OpenCode. Pulsa Detectar modelos para buscar otros servidores locales.':
  'Automatic detection uses the OpenCode profile. Click Detect models to look for other local servers.',
  'Personalizado': 'Custom', 'Origen': 'Source', 'Recursos con imágenes generadas': 'Generated image assets',
  'El modelo local siempre dispone de Internet y Context7 mediante un proxy que solo alcanza sitios públicos.':
  'The local model always has Internet access and Context7 through a proxy that only reaches public sites.',
  'Si una tarea se atasca, el supervisor elegido puede consultar el proyecto y recomendar una solución. Esta consulta consume cuota de tu cuenta.':
  'If a task stalls, the selected supervisor can inspect the project and suggest a solution. This uses your account quota.',
  'Usa la nube y puede generar imágenes.': 'Uses the cloud and can generate images.',
  'Usa la nube y puede crear recursos SVG.': 'Uses the cloud and can create SVG assets.',
  'Usa el modelo local para documentar.': 'Uses the local model for documentation.',
  'Usa una ruta sin enlaces simbólicos ni carpetas ocultas.': 'Use a path without symlinks or hidden folders.',
  'Se crea un repositorio Git con un README.': 'Creates a Git repository with a README.',
  'Pasos': 'Steps', 'Tiempo': 'Time', 'Estado del agente': 'Agent state',
  'Productividad': 'Productivity', 'Sin mediciones': 'No measurements', 'Medición desde': 'Measured since',
  'Aprobaciones': 'Approvals', 'Peso aprobado por hora activa': 'Approved weight per active hour',
  'Tiempo por aprobación': 'Time per approval', 'Entrada neta por aprobación': 'Net input per approval',
  'Salida por aprobación': 'Output per approval', 'Aprobadas en la primera QA': 'Approved in first QA',
  'Vueltas a corrección por aprobación': 'Rounds of fixes per approval',
  'Salida QA descartada por cambios en la copia': 'QA output discarded due to changes in the copy',
  'Ciclos completos': 'Complete cycles', 'Entrada global medida': 'Overall input coverage',
  'Salida global medida': 'Overall output coverage', 'Entrada QA medida': 'QA input coverage',
  'Salida QA medida': 'QA output coverage', 'turnos medidos': 'measured turns', 'turno medido': 'measured turn',
  'unidades/h': 'units/h', 'Copia': 'Copy', 'Comprobación': 'Check', 'Segunda comprobación': 'Second check',
  'Checkpoint Git': 'Git checkpoint', 'Resto del turno': 'Rest of turn', 'Intentos de comprobación': 'Check attempts',
  'Usos de herramienta': 'Tool uses', 'Turnos con desglose del agente': 'Turns with agent time breakdown',
  'Espera del primer fragmento': 'Wait for first fragment', 'Generación posterior': 'Subsequent generation',
  'Agente fuera de petición': 'Agent time outside requests',
  'El coste incluye los intentos fallidos y el trabajo pendiente. La cobertura indica cuántas peticiones tienen recuento de tokens.':
  'Cost includes failed attempts and pending work. Coverage shows how many requests have token counts.',
  'Coste por nivel solicitado': 'Cost by requested level', 'intento cerrado': 'closed attempt',
  'intentos cerrados': 'closed attempts', 'Tokens generados': 'Generated tokens', 'peticiones medidas': 'requests measured',
  'Peso aprobado en QA': 'Weight approved in QA', 'Sin peticiones': 'No requests',
  'Intentos locales en modo adaptativo, por el nivel que pidió Custodia. El motor puede aplicar otro internamente. La tasa divide el peso aprobado en una QA de ese nivel entre su tiempo activo: no mide el rendimiento completo de la tarea ni prueba que un nivel sea mejor.':
  'Local attempts in adaptive mode, by the level Custodia requested. The engine may apply another one internally. The rate divides the weight approved in a QA at that level by its active time: it does not measure the whole task\'s throughput or prove that one level is better.',
};
const t = (s) => (lang === 'en' && EN[s]) || s;
function applyTheme() {
  const dark =
    theme === 'dark' ||
    (theme === 'auto' && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  document.documentElement.lang = lang;
}
applyTheme();
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);

const paths = {
  home: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  folder:
    'M2 7V5a1 1 0 0 1 1-1h6l2 3h10a1 1 0 0 1 1 1v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z M2 10h20',
  queue: 'M8 5h13M8 12h13M8 19h13M3 5h.3M3 12h.3M3 19h.3',
  pulse: 'M2 12h5l3-9 4 18 3-9h5',
  gauge: 'M3 16a9 9 0 1 1 18 0M12 16l4-6M7 16h.01M17 16h.01',
  arrow: 'M4 12h16m-6-6 6 6-6 6',
  left: 'M20 12H4m6-6-6 6 6 6',
  chevron: 'm6 9 6 6 6-6',
  up: 'M12 19V5m-6 6 6-6 6 6',
  down: 'M12 5v14m6-6-6 6-6-6',
  right: 'm9 6 6 6-6 6',
  plus: 'M5 12h14M12 5v14',
  play: 'M6 4v16l14-8z',
  pause: 'M8 5v14M16 5v14',
  stop: 'M6 6h12v12H6z',
  check: 'm4 12 5 5L20 6',
  close: 'm5 5 14 14M5 19 19 5',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2',
  machine: 'M4 4h16a1 1 0 0 1 1 1v11H3V5a1 1 0 0 1 1-1m8 12v4M8 20h8',
  chip: 'M5 5h14v14H5zM9 9h6v6H9zM8 2v3m8-3v3m-8 14v3m8-3v3M2 8h3m-3 8h3m14-8h3m-3 8h3',
  terminal: 'M2 4h20v16H2zM6 9l3 3-3 3m6 0h5',
  refresh: 'M20 10a8 8 0 0 0-14-4L3 9m0-5v5h5m-4 5a8 8 0 0 0 14 4l3-3m0 5v-5h-5',
  shield: 'M12 2 3 6v6q1 7 9 10 8-3 9-10V6zM8 12l3 3 5-6',
  git: 'M6 3a3 3 0 1 1 0 6 3 3 0 1 1 0-6m0 6v6m0 0a3 3 0 1 1 0 6 3 3 0 1 1 0-6m3 3q9 0 9-9m0 0a3 3 0 1 1 0-6 3 3 0 1 1 0 6',
  gear: 'm10 2-.6 2.7-2.6 1.5L4 5.5 2 9l2 2v2l-2 2 2 3.5 2.8-.7 2.6 1.5L10 22h4l.6-2.7 2.6-1.5 2.8.7 2-3.5-2-2v-2l2-2-2-3.5-2.8.7-2.6-1.5L14 2zM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  help: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M9 9a3 3 0 1 1 4.5 2.6L12 13v1m0 3h.01',
  menu: 'M3 6h18M3 12h18M3 18h18',
  layers: 'm2 8 10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5',
  error: 'M12 8v5m0 3h.01M2 20 12 3l10 17Z',
  book: 'M12 6C9 4 6 4 2 4v14q7 0 10 2 3-2 10-2V4q-7 0-10 2v14',
  lock: 'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 14v3',
  eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12m10 3a3 3 0 1 0 0-6 3 3 0 0 0 0 6',
  pen: 'M4 20h4L19 9l-4-4L4 16zM13 7l4 4',
  sun: 'M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10M12 1v2m0 18v2M4.2 4.2l1.4 1.4m12.8 12.8 1.4 1.4M1 12h2m18 0h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4',
  moon: 'M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10',
  globe: 'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20',
};
const icon = (k, s = 18) =>
  '<svg width="' + s + '" height="' + s +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' +
  paths[k] + '"/></svg>';
const btn = (a, label, ic = '', style = '', id = '', extra = '') =>
  '<button type="button" class="' + style + '" data-do="' + a + '" data-id="' + esc(id) + '"' + extra + '>' +
  (ic ? icon(ic, 17) : '') + esc(t(label)) + '</button>';
const link = (a, label, id = '') =>
  '<button class="link" data-do="' + a + '" data-id="' + esc(id) + '">' + esc(t(label)) + icon('arrow', 15) + '</button>';
const locale = () => (lang === 'en' ? 'en-GB' : 'es-ES');
// En español las cifras de cuatro dígitos no llevan separador si no se pide.
const decimal = (n, digits) => n.toLocaleString(locale(), { maximumFractionDigits: digits, useGrouping: 'always' });
const num = (n) => decimal(+n || 0, 0),
  time = (x) =>
    x ? new Date(x).toLocaleTimeString(locale(), { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '—';
const date = (x) => new Date(x).toLocaleDateString(locale(), { day: 'numeric', month: 'short' });
const hhmm = (x) => new Date(x).toLocaleTimeString(locale(), { hour: '2-digit', minute: '2-digit' });
function span(ms) {
  if (!ms || ms < 0) return '—';
  if (ms < 60000) return Math.floor(ms / 1000) + ' s';
  const m = Math.round(ms / 60000);
  if (m < 60) return m + ' min';
  const h = Math.floor(m / 60);
  return h < 48 ? h + ' h ' + (m % 60) + ' min' : Math.floor(h / 24) + ' d ' + (h % 24) + ' h';
}
const status = {
  running: 'En ejecución', paused: 'En pausa', queued: 'En cola', blocked: 'Bloqueado', done: 'Completado',
  pending: 'Pendiente',
};
const docStatus = {
  draft: 'Borrador', queued: 'En cola', running: 'Documentando', invalid: 'En corrección', valid: 'Validada',
  failed: 'Fallida', stopping: 'Deteniendo…',
};
const docLabel = (d) => (d.status === 'running' && reviewing(d) ? 'Repasando' : docStatus[d.status] || d.status);
const phase = { DEV: 'Desarrollo', QA: 'Revisión', FIX: 'Corrección', DOCS: 'Documentación', ESCALADO: 'Escalado' };
const reviewing = (d) => d.review === 'pending' && !d.errors?.length;
function shown(p) {
  if (p.pause) return ['paused', 'Pausando…'];
  const d = p.doc || {};
  if (p.stage === 'docs' && d.agent) {
    if (d.status === 'stopping') return ['paused', docStatus.stopping];
    if (d.status === 'running') return ['running', reviewing(d) ? 'Repasando' : 'Documentando'];
    if (['queued', 'invalid'].includes(d.status)) return ['queued', d.retry > Date.now() ? t('Reintento a las') + ' ' + hhmm(d.retry) : 'Documentación'];
    if (d.status === 'failed') return ['blocked', 'Fallida'];
    if (d.status === 'draft') return ['paused', 'Borrador'];
  }
  if (p.stage !== 'docs' && p.mode === 'spec' && p.status === 'paused' && !begun(p) && !p.tasks.some((x) => x.status === 'done'))
    return ['paused', 'Lista para poner en cola'];
  return [p.status];
}
// Indica si el usuario ya puso en cola el plan actual. Los proyectos guardados antes de la versión 3.2.0 no llevan la marca.
const begun = (p) => p.begun ?? (p.stats?.sessions > 0 && !(p.doc?.kind === 'feature' && p.doc.status === 'valid'));
const ppill = (p) => pill(...shown(p));
const pill = (s, label) => '<span class="pill ' + esc(s) + '"><i></i>' + esc(t(label || status[s] || s)) + '</span>';
// El ejecutable y la sesión se comprueban aparte: cada ausencia se resuelve de otra forma.
function agentState(id) {
  if (id === 'opencode' ? S.deps.opencode : S.agents[id]) return ['green', t('Disponible')];
  return id !== 'opencode' && S.deps[id] ? ['amber', t('Sin sesión iniciada') + ' · ' + t('ejecuta') + ' ' + id] : ['amber', t('No instalado')];
}
const agentName = { claude: 'Claude Code', codex: 'Codex', opencode: 'OpenCode' };
// Eventos que Actividad añade cada vez.
const PAGE = 200;
let S = null, T = null, focusId = '', view = 'home', filter = '', query = '', only = '', depth = PAGE, showAll = false, dirty = false, composing = false, lastToast = 0, reqId = 0, pulseId = 0, sessionId = '', pin = true;
const pages = {
  home: 'Resumen', folder: 'Proyectos', queue: 'Cola de trabajo', gauge: 'Telemetría', pulse: 'Actividad',
  gear: 'Configuración', help: 'Guía de uso',
};
const project = (id) => S.projects.find((p) => p.id === id);
const next = (p) => p.tasks.find((x) => x.id === p.active) || p.tasks.find((x) => x.status !== 'done');
function stats(p) {
  const g = p.progress || {};
  if (p.external) {
    const n = p.tasks.filter((x) => x.status === 'done').length;
    return [n, p.tasks.length, p.tasks.length ? 100 * n / p.tasks.length : null];
  }
  if (g.file) return [g.file.done, g.file.total, g.percent];
  return [g.done || 0, g.total || 0, g.percent];
}
// Se trunca para no mostrar un 100 % con trabajo pendiente.
const percentage = (pc) => Number.isFinite(pc) ? decimal(Math.floor(pc * 10 + 1e-6) / 10, 1) + ' %' : '—';
const later = (p) => {
  const retry = p.stage === 'docs' ? p.doc?.retry : p.status === 'queued' ? p.retry ?? next(p)?.retry : 0;
  return retry > Date.now() ? retry : 0;
};
function toast(s) {
  const el = $('#toast');
  el.textContent = t(s);
  el.classList.add('show');
  clearTimeout(lastToast);
  lastToast = setTimeout(() => el.classList.remove('show'), 3800);
}
// Un diálogo modal tapa los avisos flotantes: el error se escribe dentro de él.
function fail(err) {
  if (!dialog.open) return toast(err.message);
  let box = dialog.querySelector('.err');
  if (!box) {
    box = document.createElement('div');
    box.className = 'err';
    box.setAttribute('role', 'alert');
    dialog.querySelector('.modalbody').insertBefore(box, dialog.querySelector('footer'));
  }
  box.textContent = err.message;
  box.scrollIntoView({ block: 'nearest' });
}
// Deshabilitar un botón le quita el foco. Al terminar lo recupera, o lo recibe el que ocupa su lugar.
function release(button) {
  button.disabled = false;
  if (document.activeElement !== document.body) return;
  const selector = !button.isConnected && mark(button);
  (selector ? $(selector) : button)?.focus({ preventScroll: true });
}
// Identifica un control para encontrarlo después de volver a componer la vista.
function mark(el) {
  if (el.id) return '#' + CSS.escape(el.id);
  const fold = el.matches('summary') && el.parentElement.dataset.key;
  if (fold) return '[data-key="' + CSS.escape(fold) + '"] > summary';
  return (el.hasAttribute('data-main') ? ['data-main', 'data-id'] : ['data-do', 'data-id', 'data-task', 'data-at', 'name', 'href'])
    .filter((name) => el.hasAttribute(name)).map((name) => '[' + name + '="' + CSS.escape(el.getAttribute(name)) + '"]').join('');
}
// Sustituye el contenido solo si cambia y conserva el foco, el texto y el cursor.
function swap(box, html) {
  if (box._html === html) return false;
  const active = box.contains(document.activeElement) ? document.activeElement : null;
  const selector = active && mark(active);
  const place = selector ? [...box.querySelectorAll(selector)].indexOf(active) : 0;
  const cursor = active?.matches('input[type=search]') ? [active.selectionStart, active.selectionEnd, active.selectionDirection] : null;
  box.innerHTML = html;
  box._html = html;
  $$('#page details[data-key]').forEach((d) => {
    d.open = folds.get(foldKey(d)) ?? d.open;
  });
  sift();
  if (selector) {
    const found = box.querySelectorAll(selector);
    const el = found[place] || found[0];
    // Una tarea aprobada pasa a un desplegable cerrado o queda fuera del filtro: el foco va a lo que la contiene.
    const target = [el, el?.closest('details')?.firstElementChild, el && $('#plan [aria-pressed=true]')].find((x) => x?.checkVisibility());
    target?.focus({ preventScroll: true });
    if (cursor && el && target === el) el.setSelectionRange(...cursor);
  }
  return true;
}
// Desplegables que el usuario ha abierto o cerrado. Una búsqueda tiene los suyos.
const folds = new Map();
const foldKey = (d) => [view, focusId, d.matches('[data-group]') ? filter + '/' + query : '', d.dataset.key].join('|');
const plain = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
// Aplica al plan la búsqueda, el filtro y el límite de pendientes sin volver a componerlo.
function sift() {
  const plan = $('#plan');
  if (!plan || !$('#rest')) return;
  const text = plain(query);
  if ($('#search') && $('#search').value !== query) $('#search').value = query;
  let room = text || showAll ? Infinity : 40, extra = 0, seen = 0;
  for (const el of plan.querySelectorAll('.job')) {
    let ok = (!filter || el.dataset.state === filter) && (!text || plain(el.dataset.find).includes(text));
    if (ok && el.closest('[data-group=pending]') && room-- <= 0) {
      ok = false;
      extra += 1;
    }
    el.hidden = !ok;
    seen += ok;
  }
  for (const group of plan.querySelectorAll('[data-group]')) {
    group.hidden = !group.querySelector('.job:not([hidden])');
    if (group.matches('details')) group.open = folds.get(foldKey(group)) ?? true;
  }
  $('#rest').hidden = !extra;
  $('#rest').textContent = t('Mostrar las pendientes que faltan') + ' (' + num(extra) + ')';
  $('#nohits').hidden = seen > 0;
}
function empty(ic, title, hint, extra = '') {
  return '<div class="empty"><span class="ico">' + icon(ic, 25) + '</span><h3>' + esc(t(title)) + '</h3><p>' +
    esc(t(hint)) + '</p>' + extra + '</div>';
}
async function request(path, data) {
  const r = await fetch(
    '/api/' + path,
    data
      ? { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Custodia': S.token }, body: JSON.stringify(data) }
      : {},
  );
  const obj = await r.json();
  if (!r.ok) throw Error(obj.error || t('Solicitud rechazada. Actualiza la página.'));
  return obj;
}
async function refresh(force = false) {
  const id = ++reqId;
  try {
    const fresh = await request('state');
    if (id !== reqId) return;
    $('#offline').hidden = true;
    S = fresh;
    // Solo un formulario a medio editar o una composición de texto aplazan la vista.
    const editing = view === 'gear' && $('#settings') && (dirty || document.activeElement?.closest('#settings :is(input, select)'));
    if (!force && (editing || composing)) side();
    else render();
  } catch (e) {
    if (id === reqId) $('#offline').hidden = false;
    console.error(e);
  }
}
async function pulse() {
  const id = ++pulseId;
  try {
    const fresh = await request('telemetry');
    if (id !== pulseId) return;
    T = fresh;
  } catch (e) {
    if (id !== pulseId) return;
    T = null;
    console.error(e);
  }
  paintGauges();
}
function route() {
  const [v, id] = location.hash.slice(1).split('/');
  view = Object.hasOwn(pages, v) || v === 'detail' ? v : 'home';
  try {
    focusId = decodeURIComponent(id || '');
  } catch {
    focusId = '';
  }
  filter = query = only = '';
  depth = PAGE;
  showAll = dirty = false;
  if (dialog.open) dialog.close();
  if (S) render();
  document.body.classList.remove('navopen');
  scrollTo(0, 0);
}
function nav(k, id = '') {
  location.hash = k + (id ? '/' + encodeURIComponent(id) : '');
}

/* Estructura ------------------------------------------------------------ */
// Proyectos que muestra la cola: los que tienen una sesión y los que esperan turno.
const turns = () => [S.projects.filter((p) => p.live),
  S.projects.filter((p) => !p.live && (p.status === 'queued' || ['queued', 'invalid'].includes(p.doc?.status)))];
function side() {
  const active = view === 'detail' ? 'folder' : view;
  const navlink = (k) =>
    '<a class="' + (k === active ? 'selected" aria-current="page' : '') + '" href="#' + k + '">' + icon(k, 19) + esc(t(pages[k])) +
    (k === 'queue' ? '<b>' + turns().flat().length + '</b>' : '') +
    '</a>';
  const sidebar =
    '<a href="#home" class="brand"><img src="/logo.svg" alt="">Custodia</a><div class="section">' + esc(t('Espacio de trabajo')) +
    '</div>' + ['home', 'folder', 'queue', 'gauge', 'pulse'].map(navlink).join('') + '<div class="section">' +
    esc(t('Sistema')) + '</div>' + ['gear', 'help'].map(navlink).join('') +
    '<div class="prefs"><button class="pref" data-do="theme" title="' + esc(t('Tema')) + '" aria-label="' + esc(t('Tema')) + '">' +
    icon(theme === 'dark' ? 'moon' : theme === 'light' ? 'sun' : 'eye', 16) + esc(t({ auto: 'Automático', light: 'Claro', dark: 'Oscuro' }[theme])) + '</button><button class="pref lang" data-do="lang" title="' +
    esc(t('Idioma')) + '" aria-label="' + esc(t('Idioma')) + '">' + icon('globe', 16) + (lang === 'en' ? 'English' : 'Español') + '</button></div>' +
    '<div class="local"><span class="ico">' + icon('machine', 20) + '</span><div><strong>' + esc(t('Motor local')) + '</strong><small class="' + (S.engine.ok ? 'green' : 'amber') + '">' +
    esc(t(S.engine.ok ? 'Conectado' : 'Sin conexión')) + '</small><small>Custodia v' + esc(S.version) + '</small></div></div>';
  $('#skip').textContent = t('Saltar al contenido');
  swap($('#side'), sidebar);
}
function liveChip(p) {
  if (!p.live || p.pause) return '';
  return '<span class="chip live">' + icon('pulse', 14) + esc(t(phase[p.live.phase] || p.live.phase)) + (p.live.task && p.live.task !== p.live.phase ? ' · ' + esc(p.live.task) : '') +
    ' · ' + esc(t(p.live.state)) + '</span>';
}
function bar(pc, label = t('Progreso')) {
  if (!Number.isFinite(pc)) return '';
  return `<div class="track" role="progressbar" aria-label="${esc(label)}" aria-valuenow="${pc}"><div style="width:${pc}%"></div></div>`;
}
// La misma acción en Resumen, la ficha y la cola. Sin acción posible no devuelve nada.
function mainAction(p) {
  if (p.external) return p.status === 'done' ? null : p.status === 'running' ? ['halt', 'Detener supervisor', 'stop'] : ['launch', 'Lanzar supervisor', 'play'];
  if (p.stage === 'docs') {
    if (p.doc.status === 'stopping') return null;
    return ['queued', 'running', 'invalid'].includes(p.doc.status) ? ['stopdocs', 'Detener', 'stop']
      : ['document', p.doc.status === 'draft' ? 'Documentar' : 'Volver a documentar', 'pen'];
  }
  if (p.pause) return null;
  if (['running', 'queued'].includes(p.status)) return ['pause', 'Pausar', 'pause'];
  if (p.status === 'blocked') return ['resume', 'Reintentar', 'refresh'];
  if (!p.tasks.some((x) => x.status !== 'done')) return null;
  return ['resume', p.status === 'paused' && begun(p) ? 'Reanudar' : 'Poner en cola', 'play'];
}
function mainButton(p, cls) {
  const found = mainAction(p);
  if (!found) return '';
  const [a, label, ic] = found;
  return btn(a, label, ic, cls ?? (['pause', 'halt', 'stopdocs'].includes(a) ? '' : 'primary'), p.id, ' data-main');
}
// El proyecto en pantalla: el elegido, el último sobre el que se actuó o el que tiene actividad.
let homeId = localStorage.getItem('custodia.home') || '', kept = '';
function onScreen() {
  const list = S.projects;
  if (homeId && !project(homeId)) {
    homeId = '';
    localStorage.removeItem('custodia.home');
  }
  return project(homeId || kept) || list.find((p) => p.live?.lane === 'local') || list.find((p) => p.status === 'running') ||
    list.find((p) => p.live) || list.find((p) => p.status === 'queued') || [...list].sort((a, b) => b.updated - a.updated)[0];
}
function projectPicker() {
  return '<label class="pick"><span>' + esc(t('Proyecto')) + '</span><select id="only"><option value="">' + esc(t('Todos los proyectos')) + '</option>' +
    S.projects.map((p) => '<option value="' + esc(p.id) + '">' + esc(p.name) + '</option>').join('') + '</select></label>';
}
function screenPicker() {
  if (S.projects.length < 2) return '';
  return '<label class="pick"><span>' + esc(t('En pantalla')) + '</span><select id="screen"><option value="">' + esc(t('Automático')) + '</option>' +
    S.projects.map((p) => '<option value="' + esc(p.id) + '">' + esc(p.name) + '</option>').join('') + '</select></label>';
}
const needsEngine = (p) => !p.external && !p.pause && (p.stage === 'docs'
  ? p.doc.agent === 'opencode' && ['queued', 'running', 'invalid'].includes(p.doc.status)
  : ['queued', 'running'].includes(p.status));
function alerts() {
  const row = (view, id, title, detail) => '<button class="alert" data-do="' + view + '"' + (id ? ' data-id="' + esc(id) + '"' : '') + '>' +
    icon('error', 18) + '<span><strong>' + esc(title) + '</strong><small>' + esc(detail) + '</small></span>' + icon('right', 16) + '</button>';
  const list = S.projects.flatMap((p) => {
    if (p.stage === 'docs' && p.doc?.status === 'failed')
      return [row('detail', p.id, p.name + ' · ' + t('Documentación fallida'), p.doc.errors?.[0] || t('Abre el proyecto para volver a documentar.'))];
    if (p.status !== 'blocked') return [];
    const x = p.tasks.find((x) => x.status === 'blocked');
    return [row('detail', p.id, p.name + ' · ' + t('Bloqueado'), x ? x.id + ' · ' + x.title : t('Abre el proyecto para ver el motivo.'))];
  });
  if (!S.engine.ok && S.engine.detail !== 'Comprobando' && S.projects.some(needsEngine))
    list.unshift(row('gear', '', t('Motor local sin conexión'), t('Hay trabajo en cola que lo necesita. Arráncalo o revisa Configuración.')));
  return list.length ? '<section class="alerts" aria-label="' + esc(t('Avisos')) + '">' + list.join('') + '</section>' : '';
}
function hero(p) {
  if (!p)
    return '<section class="hero"><div class="over">' + esc(t('Estudio local')) + '</div><h2>' + esc(t('Tu primer proyecto')) +
      '</h2><p>' + esc(t('Describe lo que quieres construir, elige quién lo documenta y deja que el modelo local lo implemente.')) +
      '</p>' + btn('new', 'Crear proyecto', 'plus', 'light') + '</section>';
  const [n, total, pc] = stats(p), task = next(p);
  const g = p.progress || {};
  const docs = p.stage === 'docs';
  const weighted = !g.file && g.weight_total > total;
  const progress = pc == null ? esc(t('Sin porcentaje disponible')) :
    num(n) + ' ' + esc(t('de')) + ' ' + num(total) + ' ' + esc(t(g.file ? 'casillas' : 'tareas')) +
    (weighted ? ' · <span class="weight">' + esc(t('Peso')) + ' ' + num(g.weight_done) + '/' + num(g.weight_total) + '</span>' : '');
  const meters = p.external ? '' : `<a class="minigauges" href="#gauge">${gaugesHTML(true)}</a>`;
  const title = task?.title?.startsWith(task.id + ' · ') ? task.title.slice(task.id.length + 3) : task?.title;
  return '<section class="hero" data-project="' + esc(p.id) + '"><header>' + ppill(p) + '<span class="eyebrow">' +
    esc(t(p.external ? 'Supervisor externo' : docs ? 'Fase de documentación' : 'Proyecto gestionado')) + '</span>' + liveChip(p) +
    '</header><div class="project-summary"><div class="project-heading"><h2>' + esc(p.name) +
    '</h2><p class="taskline" title="' + esc(title || '') + '">' +
    (docs ? esc(agentName[p.doc.agent]) + ' · ' + esc(t(docLabel(p.doc)))
      : task ? '<b>' + esc(task.id) + '</b> ' + esc(title) : esc(t('Plan completado'))) +
    '</p></div><div class="project-progress"><div class="progresstext"><strong>' + percentage(pc) +
    '</strong><span>' + progress + '</span></div>' + bar(pc) +
    '<div class="project-meta"><span id="generated" hidden></span>' +
    (g.eta_ms ? '<span>' + esc(t('Restante estimado')) + ' ' + span(g.eta_ms) + '</span>' : '') +
    '</div></div><div class="buttons">' + mainButton(p, 'light') + btn('detail', 'Proyecto', 'folder', 'ghost', p.id) +
    btn('session', 'Sesión', 'terminal', 'ghost', p.id) + '</div>' + meters + '</div></section>';
}
const efforts = { auto: 'Predeterminado del motor', adaptive: 'Adaptativo', off: 'Desactivado', none: 'Desactivado', minimal: 'Mínimo',
  low: 'Bajo', medium: 'Medio', high: 'Alto', xhigh: 'Muy alto' };
const effortReasons = {
  manual: 'Ajuste manual', docs: 'Documentación local', review: 'Revisión ordinaria', audit: 'Auditoría final',
  intermediate: 'Peso de 3 a 4', complex: 'Peso de 5 o más', visual: 'Tarea visual',
  failure: 'Primer fallo de entrega', rejection: 'Primer rechazo de QA', fallback: 'Nivel reducido por el perfil',
  routine: 'Nivel inicial', failures: 'Dos fallos de entrega', rejections: 'Dos rechazos de QA',
  refocus: 'Después de una generación prolongada', limited: 'El perfil solo permite solicitar Bajo en modo adaptativo.',
  unknown: 'Bajo sin confirmar. Decide el motor.', rejected: 'El motor rechazó el nivel solicitado',
};
const selectedEffort = (c) => c.reasoning_policy === 'adaptive' ? 'adaptive' : c.reasoning_effort || 'auto';
function effortText(d, showPhase = true) {
  if (!d) return '';
  return [showPhase && t(phase[d.phase]), t('Nivel solicitado'), t(efforts[d.effort]), t(effortReasons[d.reason])]
    .filter(Boolean).join(' · ');
}
function reasoningStats(s) {
  if (!s) return '';
  const count = s.measured ? num(s.tokens) + ' tokens' : s.partial_requests ? '' : '— ' + t('Sin medición');
  const coverage = s.steps ? ' · ' + num(s.measured) + '/' + num(s.steps) + ' ' + t('pasos medidos') : '';
  const source = s.measured ? ' (OpenCode ' + num(s.opencode) + ', ' + t('Pasarela') + ' ' + num(s.gateway) + ')' : '';
  const partial = s.partial_requests ? num(s.partial) + ' tokens ' + t('parciales') : '';
  return [t('Razonamiento'), count, partial].filter(Boolean).join(' · ') + coverage + source;
}
function eventText(e) {
  if (e.kind !== 'reasoning') return e.text;
  return [e.task, e.decision ? effortText(e.decision) : t(e.message), t(efforts[e.effort])].filter(Boolean).join(' · ');
}
function engine() {
  const [prov, ...parts] = S.config.model.split('/');
  const model = parts.join('/');
  const on = S.engine.ok;
  const row = (k, v) => '<div><dt>' + esc(t(k)) + '</dt><dd>' + esc(v) + '</dd></div>';
  return '<section class="card engine"><div class="heading"><h2>' + esc(t('Motor local')) +
    '</h2><button class="round" title="' + esc(t('Comprobar')) + '" aria-label="' + esc(t('Comprobar')) + '" data-do="refresh">' +
    icon('refresh', 16) + '</button></div><div class="model"><span class="ico">' + icon('chip', 24) + '</span><div><strong>' +
    esc(model) + '</strong><small class="' + (on ? 'green' : 'amber') + '"><i></i>' + esc(t(on ? 'Conectado' : 'Sin conexión')) +
    ' · ' + esc(prov) + '</small></div></div><dl>' + row('Razonamiento', t(efforts[selectedEffort(S.config)])) +
    row('Contexto total', num(S.config.window) + ' ' + t('tokens')) + row('Salida máxima', num(S.config.output) + ' ' + t('tokens')) +
    row('Sesiones en curso', S.projects.filter((p) => p.live && p.live.lane === 'local').length + ' / ' + S.config.parallel) + '</dl>' +
    (on ? '' : '<div class="warn">' + esc(S.engine.detail) + '</div>') + link('gear', 'Configuración') + '</section>';
}
function rows(items) {
  return items
    .map((p) => {
      const [, , pc] = stats(p), task = next(p);
      const sub = p.stage === 'docs'
        ? t('Documentación') + ' · ' + agentName[p.doc.agent] + ' · ' + t(docStatus[p.doc.status] || p.doc.status)
        : task?.title || t('Plan completado');
      return '<button class="prow" data-do="detail" data-id="' + esc(p.id) + '"><span class="ico">' +
        icon(p.external ? 'layers' : p.mode === 'watch' ? 'eye' : p.mode === 'spec' ? 'book' : 'folder', 21) +
        '</span><span class="pname"><strong>' + esc(p.name) + '</strong><small>' + esc(p.path) + '</small></span><span class="pstate">' +
        ppill(p) + '</span><span class="preview">' + esc(sub) + '</span><span class="fraction"><strong>' +
        percentage(pc) + '</strong>' + bar(pc) + '</span>' + icon('right', 17) + projectRates(p) + '</button>';
    })
    .join('');
}
const eventIcon = { run: 'play', rotate: 'refresh', git: 'git', qa: 'shield', done: 'check', error: 'error', pause: 'pause', queue: 'queue', create: 'folder' };
function dayName(at) {
  const from = (x) => new Date(x).setHours(0, 0, 0, 0);
  const days = Math.round((from(Date.now()) - from(at)) / 86400000);
  if (days === 0) return t('Hoy');
  if (days === 1) return t('Ayer');
  const name = new Date(at).toLocaleDateString(locale(), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  return name[0].toUpperCase() + name.slice(1);
}
function timeline(projects, n, kind = '', byDay = false) {
  const all = projects
    .flatMap((p) => (p.events || []).filter((e) => !kind || e.kind === kind).map((e) => ({ ...e, p })))
    .sort((a, b) => b.at - a.at);
  const entries = all.slice(0, n);
  if (!entries.length)
    return kind === 'error' ? empty('check', 'Sin errores recientes', 'No hay fallos en los eventos conservados.')
      : empty('pulse', 'Sin actividad', 'Aquí quedarán los eventos de ejecución.');
  const row = (e) => '<button class="event" data-do="detail" data-id="' + esc(e.p.id) + '" data-at="' + esc(e.at) + '"><span class="ico ' + esc(e.kind) + '">' +
    icon(eventIcon[e.kind] || 'pulse', 15) + '</span><span><strong>' + esc(eventText(e)) + '</strong><small>' + esc(e.p.name) +
    (byDay ? '' : ' · ' + date(e.at)) + (kind === 'error' ? ' · #' + esc(e.p.id) : '') + '</small></span><time>' + time(e.at) + '</time></button>';
  if (!byDay) return '<div class="timeline">' + entries.map(row).join('') + '</div>';
  const days = new Map();
  for (const e of entries) days.set(dayName(e.at), (days.get(dayName(e.at)) || '') + row(e));
  return [...days].map(([name, list]) => '<section class="day"><h3>' + esc(name) + '</h3><div class="timeline">' + list + '</div></section>').join('') +
    (all.length > n ? btn('older', 'Mostrar más') : '');
}
const taskState = (x) => (x.status === 'done' || x.status === 'blocked' ? x.status : 'pending');
function taskRows(p, tasks, mini = false) {
  return tasks
    .map((x) =>
      '<button class="job" data-do="task" data-id="' + esc(p.id) + '" data-task="' + esc(x.id) + '" data-state="' + taskState(x) + '" data-find="' +
      esc(x.id + ' ' + x.title) + '"><span class="dot ' + esc(x.status) +
      '">' + icon(x.status === 'done' ? 'check' : x.status === 'running' ? 'play' : x.status === 'blocked' ? 'error' : 'clock', 16) +
      '</span><span><small>' + esc(x.id) + ' · ' + esc(t(phase[x.phase] || x.phase)) + (x.weight > 1 ? ' · ' + esc(t('Peso')) + ' ' + x.weight : '') +
      (x.retry > Date.now() ? ' · ' + esc(t('Reintento a las')) + ' ' + hhmm(x.retry) : '') + '</small><strong>' + esc(x.title) +
      '</strong></span>' + (mini ? '<span class="sr">' + esc(t(status[x.status] || x.status)) + '</span>' : pill(x.status)) + icon('right', 16) + '</button>')
    .join('');
}
// Primero lo que está en marcha o bloqueado, después lo pendiente por hitos y al final lo aprobado, en desplegables.
function taskGroups(p) {
  const stones = p.progress?.milestones || [];
  const known = new Set(stones.map((m) => m.id));
  const current = p.tasks.filter((x) => x.status !== 'done' && (x.id === p.active || ['running', 'blocked'].includes(x.status)));
  const pending = p.tasks.filter((x) => x.status !== 'done' && !current.includes(x));
  const done = p.tasks.filter((x) => x.status === 'done');
  const blocked = current.filter((x) => x.status === 'blocked').length;
  const parts = [
    ...stones.map((m) => ({ id: m.id, title: m.id + ' · ' + m.title, m, has: (x) => x.milestone === m.id })),
    { id: 'none', title: t('Sin hito'), has: (x) => !known.has(x.milestone) && !x.audit },
    { id: 'audit', title: t('Cierre'), has: (x) => !known.has(x.milestone) && x.audit },
  ];
  const group = (kind, head, rows, attrs = '') => rows && '<section class="milestone" data-group="' + kind + '"' + attrs + '>' + head + rows + '</section>';
  const header = (title, extra = '') => '<header><h3>' + esc(title) + '</h3>' + extra + '</header>';
  const fold = (id, title, tasks) => tasks.length ? '<details class="approved" data-group="done" data-key="done-' + esc(id) + '"><summary>' + esc(title) + ' · ' +
    num(tasks.length) + '</summary>' + taskRows(p, tasks) + '</details>' : '';
  return group('current', header(t(!blocked ? 'En curso' : blocked === current.length ? 'Bloqueadas' : 'En curso y bloqueadas')), taskRows(p, current)) +
    (stones.length
      ? parts.map(({ id, title, m, has }) => group('pending', header(title, m && '<b>' + num(m.done) + ' / ' + num(m.total) + ' · ' + percentage(m.percent) + '</b>') +
          (m ? bar(m.percent, title) : ''), taskRows(p, pending.filter(has)), ' data-milestone="' + esc(id) + '"')).join('')
      : group('pending', current.length || done.length ? header(t('Pendientes')) : '', taskRows(p, pending))) +
    '<button type="button" id="rest" data-do="rest" hidden></button>' +
    (stones.length ? parts.map(({ id, title, has }) => fold(id, t('Aprobadas') + ' · ' + title, done.filter(has))).join('') : fold('all', t('Tareas aprobadas'), done));
}
function planTools(p) {
  const count = (k) => p.tasks.filter((x) => !k || taskState(x) === k).length;
  return '<div class="plantools"><div class="tabs">' + [['', 'Todas'], ['pending', 'Pendientes'], ['done', 'Aprobadas'], ['blocked', 'Bloqueadas']].map(([k, label]) =>
    '<button type="button" class="' + (filter === k ? 'isactive' : '') + '" data-do="filter" data-id="' + k + '" aria-pressed="' + (filter === k) + '">' +
    esc(t(label)) + ' <b>' + num(count(k)) + '</b></button>').join('') + '</div><input type="search" id="search" autocomplete="off" placeholder="' +
    esc(t('Buscar tarea')) + '" aria-label="' + esc(t('Buscar tarea por identificador o título')) + '"></div>';
}
function historyList(p) {
  if (!p.history?.length) return '';
  return '<details class="previous" data-key="history"><summary>' + esc(t('Tareas completadas del plan anterior')) + ' · ' + num(p.history.length) + '</summary><ul>' +
    p.history.map((x) => '<li>' + esc(x.id) + ' · ' + esc(x.title) + '</li>').join('') + '</ul></details>';
}
const extendable = (p) => !p.external && p.stage !== 'docs' && !p.live && !p.pause && ['paused', 'blocked', 'done'].includes(p.status) &&
  !['queued', 'running'].includes(p.assist?.status);
const heading = (title, a = '') => '<div class="heading"><h2>' + esc(t(title)) + '</h2>' + a + '</div>';
function home() {
  const list = S.projects;
  const current = onScreen();
  const pending = current?.tasks.filter((x) => x.status !== 'done').slice(0, 3) || [];
  return alerts() + '<div class="twocol">' + hero(current) + engine() + '</div><section class="card projects">' +
    heading('Proyectos', link('folder', 'Ver todos')) + (list.length ? rows(list.slice(0, 5)) : empty('folder', 'No hay proyectos', 'El primer proyecto aparecerá aquí.')) +
    '</section><div class="twocol equal"><section class="card">' + heading('Actividad reciente', link('pulse', 'Ver actividad')) +
    timeline(list, 5) + '</section><section class="card">' + heading('Próximas tareas', current ? link('detail', 'Ver plan', current.id) : '') +
    (pending.length ? taskRows(current, pending, true) : empty('check', 'Sin pendientes', 'La cola está libre.')) + '</section></div>';
}

/* Proyecto ------------------------------------------------------------ */
function controls(p) {
  // Resumen no ofrece acción si el supervisor externo ha terminado. Aquí se puede volver a lanzar.
  if (p.external) return mainButton(p) || btn('launch', 'Lanzar supervisor', 'play', '', p.id);
  if (p.stage === 'docs') {
    const d = p.doc;
    if (d.status === 'stopping') return '';
    const discard = d.previous && !p.live && d.status !== 'running' ? btn('discard', 'Cancelar ampliación', '', 'muted', p.id) : '';
    const waiting = ['queued', 'invalid'].includes(d.status) && d.retry > Date.now();
    return mainButton(p) +
      (waiting ? btn('document', 'Cambiar de agente', 'pen', '', p.id) + btn('now', 'Reintentar ahora', 'refresh', '', p.id) : '') + discard;
  }
  let html = mainButton(p);
  if (later(p)) html += pill('paused', t('Reintento a las') + ' ' + hhmm(later(p))) + btn('now', 'Reintentar ahora', 'refresh', '', p.id);
  if (extendable(p)) html += btn('extend', 'Añadir funcionalidad', 'layers', '', p.id);
  if (p.mode === 'plan') html += btn('append', 'Añadir tarea', 'plus', '', p.id);
  if (p.mode === 'spec' && !p.live && p.status !== 'running') html += btn('reload', 'Releer especificación', 'book', '', p.id);
  if (!p.live && p.status !== 'running')
    html += btn('display', p.display ? 'Pantalla virtual activada' : 'Sin pantalla virtual', 'machine', '', p.id);
  return html;
}
const amount = (n, one, many) => num(n) + ' ' + t(n === 1 ? one : many);
const summaryName = {
  requirements: ['requisito', 'requisitos'], decisions: ['decisión', 'decisiones'], milestones: ['hito', 'hitos'], tasks: ['tarea', 'tareas'],
};
function docCard(p) {
  const d = p.doc || {};
  if (!d.agent) return '';
  const badge = { valid: 'done', failed: 'blocked', running: 'running', stopping: 'paused', draft: 'paused' };
  return '<section class="card">' + heading('Fase de documentación', pill(badge[d.status] || 'queued', docLabel(d))) +
    '<dl><div><dt>' + esc(t('Encargo')) + '</dt><dd>' + esc(t(d.kind === 'feature' ? 'Ampliación' : 'Proyecto nuevo')) + '</dd></div>' + '<div><dt>' + esc(t('Agente')) + '</dt><dd>' + esc(agentName[d.agent]) + '</dd></div><div><dt>' + esc(t('Intentos')) + '</dt><dd>' +
    num(d.attempts) + '</dd></div><div><dt>' + esc(t('Tokens de entrada')) + '</dt><dd>' + num(d.tokens_in) + '</dd></div><div><dt>' +
    esc(t('Tokens de salida')) + '</dt><dd>' + num(d.tokens_out) + '</dd></div></dl>' +
    (d.summary ? '<p class="hint" id="docsummary">' + ['requirements', 'decisions', 'milestones', 'tasks'].map((k) =>
      esc(amount(d.summary[k], ...summaryName[k]))).join(' · ') + '</p>' : '') +
    (d.assumptions ? '<details class="assumptions" data-key="assumptions" open><summary>' + esc(t('Lo que el agente ha supuesto')) + '</summary><pre class="soft">' +
      esc(d.assumptions) + '</pre></details>' : '') +
    (d.errors?.length ? '<div class="subtitle">' + esc(t('Problemas de validación')) + '</div><ul class="issues">' +
      d.errors.slice(0, 12).map((e) => '<li>' + esc(e) + '</li>').join('') + '</ul>' : '') +
    (d.warnings?.length ? '<details data-key="warnings"><summary>' + d.warnings.length + ' ' + esc(t('avisos')) + '</summary><ul class="issues soft">' +
      d.warnings.map((e) => '<li>' + esc(e) + '</li>').join('') + '</ul></details>' : '') +
    '<details data-key="request"><summary>' + esc(t('Petición')) + '</summary><pre>' + [d.prompt, ...Object.keys(indications).filter((k) => d.details?.[k])
      .map((k) => t(indications[k][0]) + ': ' + d.details[k]), d.extra].filter(Boolean).map(esc).join('\n\n') + '</pre></details>' +
    (d.note ? '<details data-key="result"><summary>' + esc(t('Último resultado')) + '</summary><pre>' + esc(d.note) + '</pre></details>' : '') + '</section>';
}
function productivityStats(data, cell) {
  const heading = '<h3 class="sub">' + esc(t('Productividad')) + '</h3>';
  if (!data) return '<div class="productivity">' + heading + '<p class="hint">' + esc(t('Sin mediciones')) + '</p></div>';
  const fmt = (n, unit = '') =>
    Number.isFinite(n) ? esc(decimal(n, 2) + unit) : '—';
  const fraction = (known, total) => esc(num(known) + '/' + num(total));
  const phases = ['DEV', 'FIX', 'QA'];
  const total = (key) => phases.reduce((sum, keyPhase) => sum + data[keyPhase][key], 0);
  const qa = data.QA, ratios = data.ratios;
  const since = new Date(data.since_ms);
  const start = Number.isFinite(+since)
    ? esc(since.toLocaleString(locale(), { dateStyle: 'medium', timeStyle: 'short' }))
    : '—';
  const first = percentage(ratios.first_pct) +
    (data.eligible_first ? ' (' + fraction(data.first, data.eligible_first) + ')' : '');
  const summary = [
    cell('Medición desde', start), cell('Aprobaciones', fmt(data.approved)),
    cell('Peso aprobado por hora activa', fmt(ratios.weight_hour, ' ' + t('unidades/h'))),
    cell('Tiempo por aprobación', fmt(ratios.minutes, ' min')),
    cell('Entrada neta por aprobación', fmt(ratios.input, ' tokens')),
    cell('Salida por aprobación', fmt(ratios.output, ' tokens')),
    cell('Aprobadas en la primera QA', first),
    cell('Vueltas a corrección por aprobación', fmt(ratios.fixes)),
    cell('Salida QA descartada por cambios en la copia', percentage(ratios.dirty_pct)),
    cell('Ciclos completos', fraction(data.eligible_first, data.approved)),
    cell('Entrada global medida', fraction(total('known_in'), total('requests'))),
    cell('Salida global medida', fraction(total('known_out'), total('requests'))),
    cell('Entrada QA medida', fraction(qa.known_in, qa.requests)),
    cell('Salida QA medida', fraction(qa.known_out, qa.requests)),
  ];
  const timings = [
    ['Tiempo activo', 'active_ms'], ['Copia', 'copy_ms'], ['Agente', 'agent_ms'], ['Comprobación', 'check_ms'],
    ['Segunda comprobación', 'retry_ms'], ['Checkpoint Git', 'git_ms'], ['Resto del turno', 'other_ms'],
  ];
  const split = [
    ['Espera del primer fragmento', 'wait_first_ms'], ['Generación posterior', 'generation_ms'],
    ['Agente fuera de petición', 'outside_ms'],
  ];
  const byPhase = phases.filter((key) => data[key].turns).map((key) => {
    const row = data[key];
    const complete = row.requests && row.split_turns === row.turns;
    return '<section class="productivity-phase" data-phase="' + key + '"><h4>' + esc(t(phase[key])) +
      ' <span>' + fmt(row.turns) + ' ' + esc(t(row.turns === 1 ? 'turno medido' : 'turnos medidos')) + '</span></h4><dl>' +
      timings.map(([label, field]) => cell(label, fmt(row[field] / 1000, ' s'))).join('') +
      cell('Intentos de comprobación', fmt(row.attempts)) + cell('Usos de herramienta', fmt(row.tools)) +
      cell('Turnos con desglose del agente', fraction(row.split_turns, row.turns)) +
      split.map(([label, field]) => cell(label, complete ? fmt(row[field] / 1000, ' s') : '—')).join('') +
      '</dl></section>';
  });
  return '<div class="productivity">' + heading + '<p class="hint">' +
    esc(t('El coste incluye los intentos fallidos y el trabajo pendiente. La cobertura indica cuántas peticiones tienen recuento de tokens.')) +
    '</p><dl class="productivity-summary">' + summary.join('') + '</dl>' + byPhase.join('') + '</div>';
}
const effortFields = ['turns', 'active_ms', 'generated', 'requests', 'measured', 'rejections', 'approved'];
const validEffort = (r) => r && typeof r === 'object' && !Array.isArray(r) && Object.keys(r).length === effortFields.length &&
  effortFields.every((k) => Number.isSafeInteger(r[k]) && r[k] >= 0) &&
  r.turns > 0 && r.measured <= r.requests && r.rejections <= r.turns;
function effortStats(data, cell) {
  const heading = '<h3 class="sub">' + esc(t('Coste por nivel solicitado')) + '</h3>';
  const levels = ['low', 'high', 'xhigh', 'auto'];
  const valid = data && typeof data === 'object' && !Array.isArray(data) &&
    Object.keys(data).every((k) => levels.includes(k) && validEffort(data[k]));
  const used = valid ? levels.filter((k) => data[k]) : [];
  if (!used.length) return '<div class="productivity effort-cost">' + heading + '<p class="hint">' + esc(t('Sin mediciones')) + '</p></div>';
  const fmt = (n, unit = '') => esc(decimal(n, 2) + unit);
  const rows = used.map((key) => {
    const r = data[key];
    const tokens = !r.requests ? esc(t('Sin peticiones'))
      : (r.measured ? esc(num(r.generated)) + ' tokens' : '—') +
        (r.measured < r.requests ? ' · ' + esc(num(r.measured) + '/' + num(r.requests) + ' ' + t('peticiones medidas')) : '');
    return '<section class="productivity-phase" data-level="' + key + '"><h4>' + esc(t(efforts[key])) +
      ' <span>' + esc(num(r.turns) + ' ' + t(r.turns === 1 ? 'intento cerrado' : 'intentos cerrados')) + '</span></h4><dl>' +
      cell('Tiempo activo', r.active_ms ? span(r.active_ms) : '0 s') + cell('Tokens generados', tokens) +
      cell('Rechazos de QA', esc(num(r.rejections))) + cell('Peso aprobado en QA', esc(num(r.approved))) +
      cell('Peso aprobado por hora activa', r.active_ms ? fmt(r.approved * 3600000 / r.active_ms, ' ' + t('unidades/h')) : '—') +
      '</dl></section>';
  });
  return '<div class="productivity effort-cost">' + heading + '<p class="hint">' +
    esc(t('Intentos locales en modo adaptativo, por el nivel que pidió Custodia. El motor puede aplicar otro internamente. La tasa divide el peso aprobado en una QA de ese nivel entre su tiempo activo: no mide el rendimiento completo de la tarea ni prueba que un nivel sea mejor.')) +
    '</p>' + rows.join('') + '</div>';
}
function statsCard(p) {
  const st = p.stats || {}, g = p.progress || {};
  const cell = (k, v) => '<div><dt>' + esc(t(k)) + '</dt><dd>' + v + '</dd></div>';
  return '<section class="card">' + heading('Seguimiento') + '<dl class="grid">' +
    (g.file ? cell('Casillas marcadas', num(g.file.done) + ' / ' + num(g.file.total)) :
      cell('Progreso ponderado', g.weight_total ? num(g.weight_done) + ' / ' + num(g.weight_total) : '—')) +
    cell('Restante estimado', g.eta_ms ? span(g.eta_ms) : '—') + cell('Tiempo activo', span(st.active_ms)) +
    cell('Tiempo en espera', span(st.wait_ms)) + cell('Sesiones', num(st.sessions)) + cell('Errores', num(st.errors)) +
    cell('Tokens de entrada', num(tokenCount(p, 'tokens_in'))) + cell('Tokens de salida', num(tokenCount(p, 'tokens_out'))) + '</dl>' +
    (['plan', 'spec'].includes(p.mode) ? productivityStats(st.productivity, cell) : '') +
    effortStats(st.adaptive_effort, cell) + '</section>';
}
function detail(p) {
  if (!p) return empty('folder', 'Proyecto no encontrado', 'Vuelve a la lista para seleccionar un proyecto.', btn('folder', 'Volver'));
  const [n, total, pc] = stats(p);
  const modeLabel = { spec: 'Especificación SDD', watch: 'Vigilancia', plan: 'Plan manual' }[p.mode] || '';
  return '<div class="detailhead">' + ppill(p) + (modeLabel ? '<span class="chip">' + esc(t(modeLabel)) + '</span>' : '') + liveChip(p) +
    '<code>' + esc(p.path) + '</code></div><div class="buttons">' + controls(p) + btn('session', 'Ver sesión', 'terminal', '', p.id) +
    (!p.external && p.mode === 'plan' && p.stage !== 'docs' && next(p) && ['paused', 'blocked'].includes(p.status) ? btn('edit', 'Editar criterio', 'gear', '', p.id) : '') +
    (!p.external && !p.live && !['queued', 'running'].includes(p.status) && p.doc?.status !== 'stopping' ? btn('forget', 'Retirar', '', 'muted', p.id) : '') +
    '</div>' + (p.external
      ? '<div class="note">' + icon('lock') + esc(t('El supervisor propio del repositorio decide tareas, revisiones y commits. Custodia lo lanza y lo detiene, y muestra su estado en solo lectura.')) + '</div>'
      : '<p class="goal">' + esc(p.goal) + '</p>') +
    '<div class="twocol detail"><div>' + (p.stage === 'docs' ? docCard(p) : '') + '<section class="card" id="plan"><div class="heading"><h2>' +
    esc(t('Plan de trabajo')) + '</h2><b>' + num(n) + ' / ' + num(total) + (pc != null ? ' · ' + percentage(pc) : '') + '</b></div>' + bar(pc) + projectRates(p) +
    (p.tasks.length ? planTools(p) + '<p class="hint" id="nohits" role="status" hidden>' + esc(t('No hay tareas que coincidan.')) + '</p>' + taskGroups(p)
      : empty('check', 'Sin tareas', p.stage === 'docs' ? 'Las tareas aparecerán al validar la documentación.' : 'Añade tareas al plan para empezar.')) + historyList(p) +
    '</section></div><div>' + (p.external ? '' : statsCard(p)) + (p.stage !== 'docs' && p.doc?.agent ? docCard(p) : '') +
    '<section class="card">' + heading('Último checkpoint') + '<p class="mono">' + icon('git') + ' ' + esc(p.head?.slice(0, 12) || t('Sin guardar')) + '</p>' +
    (p.check ? '<details data-key="check"><summary>' + esc(t('Comando de validación')) + '</summary><pre>' + esc(p.check) + '</pre></details>' : '') +
    '</section><section class="card">' + heading('Historial') + timeline([p], 12) + '</section></div></div>';
}

/* Cola ------------------------------------------------------------------- */
function queue() {
  const [active, waiting] = turns();
  return '<div class="note">' + icon('layers') + esc(S.waiting || t('Por defecto hay una sesión local. Cada turno se asigna al primer proyecto de la cola que tenga trabajo disponible.')) +
    '</div><section class="card">' + heading('En ejecución') +
    (active.map((p) => '<div class="turn">' + rows([p]) + mainButton(p, '') + '</div>').join('') || empty('chip', S.engine.ok ? 'Motor disponible' : 'Motor desconectado', 'No hay sesiones en ejecución.')) +
    '</section><section class="card">' + heading('En espera') +
    (waiting.map((p, i) => {
      const r = later(p);
      return '<div class="queueitem"><span class="count">' + (i + 1) + '</span><div><strong>' + esc(p.name) + '</strong><small>' +
        esc(p.stage === 'docs' ? t('Documentación') + ' · ' + agentName[p.doc.agent] : next(p)?.title || '') +
        (r ? ' · ' + esc(t('Reintento a las')) + ' ' + hhmm(r) : '') + '</small></div><div class="buttons">' +
        (r ? btn('now', 'Reintentar ahora', 'refresh', '', p.id) : '') +
        (i ? btn('up', 'Subir', 'up', 'round', p.id, ' title="' + esc(t('Subir')) + '"') : '') +
        (i < waiting.length - 1 ? btn('down', 'Bajar', 'down', 'round', p.id, ' title="' + esc(t('Bajar')) + '"') : '') +
        (i ? btn('first', 'Dar prioridad', 'up', '', p.id) : '') +
        mainButton(p, '') + '</div></div>';
    }).join('') || empty('queue', 'Cola vacía', 'Abre un proyecto para ponerlo en cola.', btn('folder', 'Proyectos', 'folder'))) +
    '</section>';
}

/* Telemetría ------------------------------------------------------------- */
const scales = { prefill: [1000, 2500, 5000, 10000, 20000, 50000], decode: [60, 150, 300, 600, 1200, 3000] };
const limits = { prefill: 10000, decode: 600 };
const hotFrom = { prefill: 8000, decode: 480 };
const kinds = ['prefill', 'decode'];
let peaks = {}, peaksFor = '';
// La escala crece con el pico observado y no baja mientras el motor sea el mismo.
function fitScales() {
  if (T?.target && T.target !== peaksFor) [peaks, peaksFor] = [{}, T.target];
  for (const kind of kinds) {
    const values = [T?.peak?.[kind], T?.now?.[kind]].filter(measured);
    peaks[kind] = Math.max(peaks[kind] || 0, ...values);
    limits[kind] = peaks[kind] ? scales[kind].find((x) => peaks[kind] <= 0.9 * x) || scales[kind].at(-1) : scales[kind][3];
  }
}
function ago(s) {
  const [size, unit] = s < 60 ? [1, 's'] : s < 3600 ? [60, 'min'] : s < 86400 ? [3600, 'h'] : [86400, 'd'];
  const value = Math.max(1, Math.floor(s / size)) + ' ' + unit;
  return lang === 'en' ? value + ' ago' : 'hace ' + value;
}
const stale = (speed, kind) => measured(speed?.[kind]) && !speed.fresh?.[kind];
// La fase en curso y la antigüedad se muestran aparte: al empezar una fase, la cifra aún es la anterior.
const activity = (speed, kind) => (speed?.phase === kind ? t(kind === 'prefill' ? 'Leyendo' : 'Escribiendo') : '');
const moment = (speed, kind) => (stale(speed, kind) && Number.isFinite(speed.age?.[kind]) ? ago(speed.age[kind]) : '');
const hot = (speed, kind) => !!speed?.fresh?.[kind] && speed[kind] >= hotFrom[kind];
const measured = (value) => Number.isFinite(value) && value >= 0;
const reading = (value) => measured(value) ? num(value) : '—';
const fraction = (kind, value) => measured(value) ? Math.min(1, value / limits[kind]) : 0;

// Las brasas nacen a distintas alturas y se dispersan mientras se apagan.
function sparks() {
  return Array.from({ length: 10 }, (_, i) => {
    const x = i * 11 % 19 - 9;
    const style = `--drift:${i * 7 % 23 - 9}px;--rise:-${19 + i * 7 % 21}px;--delay:-${i * 270}ms;--life:${860 + i % 4 * 200}ms`;
    return `<circle class="ember" cx="${x}" r="${1 + (i % 3) * .45}" style="${style}"/>`;
  }).join('');
}

function gauge(kind, mini) {
  const id = 'g-' + kind + (mini ? '-m' : '');
  const name = t(kind === 'prefill' ? 'Prefill' : 'Decode');
  // Arco de 240° con centro (140, 126) y radio 108. El indicador gira sobre el mismo centro.
  const arc = 'M46.47 180 A108 108 0 1 1 233.53 180';
  const ticks = Array.from({ length: mini ? 11 : 41 }, (_, i) => {
    const major = i % (mini ? 2 : 4) === 0;
    const angle = -120 + i * (mini ? 24 : 6);
    return `<path class="${major ? 'major' : ''}" transform="rotate(${angle} 140 126)" d="M140 ${mini ? 38 : 32}v${major ? 8 : 4}"/>`;
  }).join('');
  return `<figure class="gauge ${kind}${mini ? ' mini' : ''}" id="${id}">
    <svg viewBox="0 0 280 218" role="img" aria-label="${esc(name)}">
      <defs>
        <linearGradient id="${id}-color">
          <stop stop-color="var(--start)"/><stop offset="1" stop-color="var(--end)"/>
        </linearGradient>
        <linearGradient id="${id}-fire">
          <stop stop-color="#ff5932" stop-opacity="0"/><stop offset=".58" stop-color="#ff6931" stop-opacity=".85"/>
          <stop offset="1" stop-color="#ffb135"/>
        </linearGradient>
      </defs>
      <path class="arc" d="${arc}"/>
      <path class="fill" stroke="url(#${id}-color)" pathLength="100" d="${arc}"/>
      <g class="ticks">${ticks}</g>
      <g class="pointer">
        <path class="heat" stroke="url(#${id}-fire)" d="M92.65 28.93 A108 108 0 0 1 140 18"/>
        <circle class="bead" cx="140" cy="18" r="6.5"/>
        <g transform="translate(140 18)">
          <g class="fire">
            <path class="flame" fill="#ff6824" d="M-6 0 Q-10-9-5-17 Q-6-9 2 0Z"/>
            <path class="flame" fill="#ffaa37" d="M0 0 Q8-7 4-23 Q14-7 6 0Z"/>
            <path class="flame" fill="#ffdb72" d="M-4 0 Q3-6 0-14 Q7-7 3 0Z"/>
            ${sparks()}
          </g>
        </g>
      </g>
      <text class="metric" x="140" y="87">${esc(name)}</text>
      <text class="val" x="140" y="137">—</text>
      <text class="unit" x="140" y="${mini ? 166 : 161}">tok/s</text>
      <text class="activity" x="140" y="${mini ? 190 : 184}"></text>
      <text class="moment" x="140" y="${mini ? 213 : 207}"></text>
      <text class="lo" x="46.47" y="${mini ? 213 : 207}">0</text>
      <text class="hi" x="233.53" y="${mini ? 213 : 207}">${num(limits[kind])}</text>
    </svg>
    ${mini ? '' : `<figcaption>
      <span>${esc(t('Media'))} <strong class="avg">—</strong> tok/s</span>
      <span>${esc(t('Pico'))} <strong class="peak">—</strong> tok/s</span>
    </figcaption>`}
  </figure>`;
}
function gaugesHTML(mini) {
  return gauge('prefill', mini) + gauge('decode', mini);
}
function projectRates(p) {
  if (p.live?.lane !== 'local' || p.pause) return '';
  const meter = (kind, name) => `<span class="rate ${kind}" data-kind="${kind}">
    <b>${name}</b><span><strong>—</strong> tok/s</span><span class="age"></span>
    <span class="rail"><span><svg aria-hidden="true" viewBox="-12 -12 24 24">${sparks()}</svg></span></span>
  </span>`;
  return `<span class="project-rates" data-project="${esc(p.id)}">
    ${meter('prefill', 'Prefill')}${meter('decode', 'Decode')}<small></small>
  </span>`;
}
function liveFor(p) {
  // El estado y las velocidades llegan en consultas independientes. Exige la misma sesión.
  return p?.live?.lane === 'local' && T?.live?.find(
    (l) => l.project === p.id && l.lane === 'local' && l.since === p.live.since,
  );
}
function speedLabel(speed, fallback) {
  if (speed?.phase === 'prefill') return t('Leyendo la entrada');
  if (speed?.phase === 'decode') return t('Escribiendo la respuesta');
  // Otra aplicación puede estar usando el motor: hay medida, pero no se conoce la fase.
  if (kinds.some((k) => measured(speed?.[k]) && speed.fresh?.[k])) return t('Midiendo ahora');
  const ages = kinds.filter((k) => measured(speed?.[k])).map((k) => speed.age?.[k] || 0);
  return ages.length ? t('Última medición') + ' · ' + ago(Math.min(...ages)) : t(fallback);
}
function tokenCount(p, key) {
  return (p.stats?.[key] || 0) + (p.doc?.[key] || 0) + (liveFor(p)?.[key] ?? p.live?.[key] ?? 0);
}
function projectSpeed() {
  const p = project($('.hero').dataset.project);
  if (!p) return null;
  const live = liveFor(p);
  const speed = p.pause ? null : live?.speed;
  $('.minigauges').title = t('Telemetría') + ' · ' + speedLabel(speed, 'Sin lecturas recientes');
  const count = tokenCount(p, 'tokens_out');
  $('#generated').hidden = !count;
  $('#generated').textContent = num(count) + ' ' + t('tokens generados');
  return speed;
}
function paintGauges() {
  fitScales();
  for (const row of $$('.project-rates')) {
    const speed = liveFor(project(row.dataset.project))?.speed;
    row.querySelector('small').textContent = speedLabel(speed, 'Sin lecturas recientes');
    for (const el of row.querySelectorAll('.rate')) {
      const kind = el.dataset.kind;
      const value = speed?.[kind], frac = fraction(kind, value);
      el.querySelector('strong').textContent = reading(value);
      el.style.setProperty('--level', frac * 100 + '%');
      el.classList.toggle('hot', hot(speed, kind));
      el.classList.toggle('stale', stale(speed, kind));
      el.querySelector('.age').textContent = moment(speed, kind);
    }
  }
  const source = T?.source;
  const rates = $('.minigauges') ? projectSpeed() : source ? { ...T.now, fresh: T.fresh, age: T.age, phase: T.phase } : null;
  for (const el of $$('.gauge')) {
    const kind = el.classList.contains('prefill') ? 'prefill' : 'decode';
    const value = rates?.[kind];
    const frac = fraction(kind, value);
    const svg = el.querySelector('svg');
    el.style.setProperty('--angle', (frac * 240 - 120) + 'deg');
    el.style.setProperty('--offset', 100 * (1 - frac));
    el.classList.toggle('idle', !frac);
    el.classList.toggle('hot', hot(rates, kind));
    el.classList.toggle('stale', stale(rates, kind));
    el.classList.toggle('current', rates?.phase === kind);
    el.querySelector('.val').textContent = reading(value);
    el.querySelector('.activity').textContent = activity(rates, kind);
    el.querySelector('.moment').textContent = moment(rates, kind);
    el.querySelector('.hi').textContent = num(limits[kind]);
    const label = el.querySelector('.metric').textContent;
    const detail = [measured(value) ? reading(value) + ' tok/s' : t('Sin lecturas recientes'), activity(rates, kind), moment(rates, kind)].filter(Boolean).join(' · ');
    svg.setAttribute('aria-label', label + ' · ' + detail + ' · 0 – ' + num(limits[kind]) + ' tok/s');
    if (!el.classList.contains('mini')) {
      el.querySelector('.avg').textContent = reading(source ? T.avg?.[kind] : null);
      el.querySelector('.peak').textContent = reading(source ? T.peak?.[kind] : null);
    }
  }
  if (!$('#telemetrylive')) return;
  $('#meter-source').hidden = !source;
  $('#meter-source').textContent = speedLabel(rates, 'Sin lecturas recientes');
  $('#no-metrics').hidden = !T || !!source;
  $('#meter-summary').innerHTML = engineStats();
  swap($('#telemetrylive'), liveTable());
  $('#spark').innerHTML = sparkline(T?.history || []);
}
function sparkline(h) {
  if (h.length < 2) return '';
  const first = h[0][0], last = h.at(-1)[0];
  if (last <= first) return '';
  const series = (kind, k) => {
    // Un tramo sin actividad deja un hueco. Una lectura aislada se dibuja como un punto.
    const line = h.map((r, i) => {
      if (!measured(r[k])) return '';
      const x = 600 * (r[0] - first) / (last - first);
      const y = 100 * (1 - Math.min(1, r[k] / limits[kind]));
      return (measured(h[i - 1]?.[k]) ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1) + (measured(h[i - 1]?.[k]) || measured(h[i + 1]?.[k]) ? '' : 'h4');
    }).join(' ');
    return `<path class="${kind}" d="${line}"/>`;
  };
  const axis = (kind) => `<div class="axis ${kind}"><span>${num(limits[kind])}</span>
    <span>${num(limits[kind] / 2)}</span><span>0</span></div>`;
  return `<div class="legend"><span class="prefill">Prefill</span><span class="decode">Decode</span></div>
    <div class="history">${axis('prefill')}
      <svg viewBox="0 0 600 100" preserveAspectRatio="none" aria-hidden="true">
        ${series('prefill', 1)}${series('decode', 2)}
      </svg>${axis('decode')}
    </div>
    <div class="times"><time>${time(first * 1000)}</time><time>${time(last * 1000)}</time></div>`;
}
function engineStats() {
  const tokens = T?.tokens || {}, metrics = T?.source === 'metrics';
  const total = measured(tokens.input) && measured(tokens.output) ? tokens.input + tokens.output : null;
  const seconds = (s) => !measured(s) ? '—' : s < 60 ? decimal(s, 3) + ' s' : span(s * 1000);
  const fields = [
    ['Tokens de entrada', reading(tokens.input)], ['Tokens de salida', reading(tokens.output)],
    ['Tokens totales', reading(total)], ['En curso en Custodia', reading(T?.flight)],
  ];
  if (metrics) fields.push(
    ['Tiempo de Prefill', seconds(T.busy_s?.prefill)], ['Tiempo de Decode', seconds(T.busy_s?.decode)],
    ['Tiempo de medición', seconds(T.elapsed_s)], ['En curso en el motor', reading(T.busy)],
  );
  else if (T?.request_count) fields.push(['Peticiones recientes', reading(T.request_count)]);
  return fields.map(([k, v]) => `<div><dt>${esc(t(k))}</dt><dd>${v}</dd></div>`).join('');
}
function liveTable() {
  const live = T?.live || [];
  if (!live.length) return empty('chip', 'No hay sesiones en ejecución.', S?.waiting || '');
  return '<div class="table">' + live.map((l) => {
    const local = l.lane === 'local';
    const speed = l.speed;
    const rates = local ? `<span class="session-speeds">
      ${kinds.map((k) => `<span class="${k}${stale(speed, k) ? ' stale' : ''}">${k === 'prefill' ? 'Prefill' : 'Decode'} <b>${reading(speed?.[k])}</b> tok/s${stale(speed, k) ? ' · ' + esc(moment(speed, k)) : ''}</span>`).join('')}
      <small>${esc(speedLabel(speed, 'Sin lecturas recientes'))}</small>
    </span>` : '';
    const counts = local ? `<small>${esc(t('Tokens de entrada'))} ${reading(l.tokens_in)} ·
      ${esc(t('Tokens de salida'))} ${reading(l.tokens_out)} · ${esc(t('Peticiones completadas'))} ${reading(l.requests)}</small>` : '';
    return `<button class="queueitem" data-do="detail" data-id="${esc(l.project)}">
      <span class="ico">${icon(local ? 'chip' : 'globe', 18)}</span>
      <div><strong>${esc(l.name)}</strong>
        <small>${esc(t(phase[l.phase] || l.phase))} · ${esc(l.task || '')} · ${span(Date.now() - l.since)}</small>
        ${l.reasoning ? '<small>' + esc(effortText(l.reasoning, false)) + '</small>' : ''}
        ${rates}${counts}
        ${l.reasoning_stats ? '<small>' + esc(reasoningStats(l.reasoning_stats)) + '</small>' : ''}
      </div><span class="chip live">${esc(t(l.state))}</span>
    </button>`;
  }).join('') + '</div>';
}
function projectReport(p) {
  const st = p.stats || {}, g = p.progress || {}, speeds = st.inference || {};
  const tokens = [tokenCount(p, 'tokens_in'), tokenCount(p, 'tokens_out')];
  const name = '<span class="report-name"><strong>' + esc(p.name) + '</strong>' + ppill(p) + '</span>';
  if (!kinds.some((k) => speeds[k]?.count) && !tokens.some(Boolean) && !st.active_ms && !st.sessions && !st.reasoning && !st.evaluation)
    return '<div class="report bare">' + name + '<span class="hint">' + esc(t('Sin mediciones')) + '</span></div>';
  const mean = (s) => s?.ms ? s.tokens / s.ms * 1000 : s?.count ? s.total / s.count : null;
  const rate = (k) => '<span class="' + k + '">' + (k === 'prefill' ? 'Prefill' : 'Decode') + ' <b>' + reading(mean(speeds[k])) + '</b>' + (speeds[k]?.count ? ' tok/s' : '') + '</span>';
  const fields = [
    ['Pico de Prefill', reading(speeds.prefill?.peak) + ' tok/s'], ['Pico de Decode', reading(speeds.decode?.peak) + ' tok/s'],
    ['Tokens de entrada', num(tokens[0])], ['Tokens de salida', num(tokens[1])],
    ['Tokens en caché', reading(speeds.cached)], ['Peticiones locales', reading(speeds.requests)],
    ['Tiempo en espera', span(st.wait_ms)], ['Sesiones', num(st.sessions)], ['Errores', num(st.errors)],
  ];
  if (g.eta_ms) fields.push(['Restante estimado', span(g.eta_ms)]);
  const cost = st.evaluation;
  if (cost) fields.push(
    ['Peso aprobado', num(cost.approved)],
    ['Tiempo por unidad aprobada', cost.approved ? span(cost.active_ms / cost.approved) : '—'],
    ['Tokens por unidad aprobada', cost.approved && cost.measured === cost.requests && cost.requests
      ? num(cost.generated / cost.approved) : '—'],
    ['Relevos', num(cost.refocus) + ' · ' + esc(t('Rechazos de QA')) + ' ' + num(cost.rejections)],
  );
  return `<details class="report" data-key="report-${esc(p.id)}"><summary>${name}
    ${kinds.map(rate).join('')}<span>Tokens <b>${num(tokens[0] + tokens[1])}</b></span>
    <span>${esc(t('Tiempo activo'))} <b>${span(st.active_ms)}</b></span>${icon('chevron', 16)}</summary>
    <div class="report-data">${fields.map(([k, v]) => `<span>${esc(t(k))} <b>${v}</b></span>`).join('')}</div>
    ${st.reasoning ? '<small class="reasoning-stats">' + esc(reasoningStats(st.reasoning)) + '</small>' : ''}
    ${link('detail', 'Ver proyecto', p.id)}
  </details>`;
}
function telemetryPage() {
  const projects = S.projects.filter((p) => !p.external);
  const total = (key) => projects.reduce((sum, p) => sum + (p.stats?.[key] || 0), 0);
  const totals = [
    ['Tiempo activo', span(total('active_ms'))], ['Tiempo en espera', span(total('wait_ms'))],
    ['Sesiones', num(total('sessions'))], ['Errores', num(total('errors'))],
  ];
  return `<section class="card telemetry">
    ${heading('Velocidad del motor', '<span id="meter-source" class="chip" hidden></span>')}
    <div class="note" id="no-metrics" hidden>${icon('error')}${esc(t('El servidor no publica /metrics ni tiempos por petición: no se muestran cifras estimadas.'))}</div>
    <div class="gauges">${gaugesHTML(false)}</div><div id="spark"></div><dl class="counters" id="meter-summary"></dl>
  </section>
  <section class="card">${heading('Sesiones activas')}<div id="telemetrylive"></div></section>
  <section class="card reports">${heading('Por proyecto', '<span class="chip">' + esc(t('Velocidad media por petición local')) + '</span>')}
    <dl class="counters">${totals.map(([k, v]) => `<div><dt>${esc(t(k))}</dt><dd>${v}</dd></div>`).join('')}</dl>
    <div class="reportlist">${projects.map(projectReport).sort((a, b) => a.startsWith('<div') - b.startsWith('<div')).join('') || empty('folder', 'No hay proyectos', 'El primer proyecto aparecerá aquí.')}</div>
  </section>`;
}

/* Configuración ------------------------------------------------------------- */
function reasoningOptions(levels, selected) {
  const choices = levels?.length ? levels : S.reasoning_levels || [];
  return ['auto', 'adaptive', ...choices].map((level) => {
    const label = t(efforts[level]) + (choices.includes(level) ? ' (' + level + ')' : '');
    return '<option value="' + esc(level) + '"' + (level === selected ? ' selected' : '') + '>' + esc(label) + '</option>';
  }).join('');
}
function docsEffort(profile) {
  const saved = S.config.reasoning_effort || 'auto';
  return profile?.reasoning_levels?.length && !profile.reasoning_levels.includes(saved) ? 'auto' : saved;
}
function effortHint(selected, profile) {
  const levels = profile?.reasoning_levels || [];
  const parts = [];
  if (selected === 'adaptive') {
    if (profile === S.config && S.reasoning_rejected) {
      parts.push(t(effortReasons.rejected) + '. ' + t('Decide el motor hasta que guardes la configuración o detectes modelos de nuevo.'));
    }
    if (!levels.includes('low')) parts.push(t(effortReasons.unknown));
    else {
      const high = levels.includes('high') ? 'high' : 'low';
      const top = levels.includes('xhigh') ? 'xhigh' : high;
      if (top === 'low') parts.push(t(effortReasons.limited));
      else {
        parts.push(t('Peso 1–2') + ' · ' + t(efforts.low));
        parts.push(t('Peso 3–4, tareas visuales, QA ordinaria y primer fallo o rechazo') + ' · ' + t(efforts[high]));
        parts.push(t('Peso 5 o más, auditoría final, dos fallos o dos rechazos') + ' · ' + t(efforts[top]));
        parts.push(t('Se aplica el mayor nivel que corresponda. El relevo guiado usa Bajo.'));
      }
      parts.push(t('Con un contador en directo fiable, puede detener una generación sin acciones una vez por tarea.'));
    }
    parts.push(t('Documentación local') + ' · ' + t(efforts[docsEffort(profile)]));
  } else {
    parts.push(t('Se aplica al iniciar o retomar una sesión local. Un nivel bajo puede reducir el tiempo de generación.'));
    if (!levels.length) parts.push(t('El perfil no indica niveles. Elige solo los que admita tu servidor.'));
  }
  if (S.projects.some((p) => p.live?.lane === 'local')) parts.push(t('Se aplicará en el siguiente intento.'));
  return parts.map((part) => '<span>' + esc(part) + '</span>').join('');
}
function syncReasoning(f, modelChanged = true) {
  const model = f.elements.model.value.trim(), url = f.elements.endpoint.value.trim();
  const current = S.config.model === model && S.config.endpoint === url;
  const profile = current ? S.config : S.models?.find((m) => m.model === model && m.endpoint === url);
  const select = f.elements.reasoning_effort;
  if (modelChanged) {
    const selected = select.value === 'adaptive' ? 'adaptive' : current ? selectedEffort(S.config) : 'auto';
    select.innerHTML = reasoningOptions(profile?.reasoning_levels, selected);
  }
  $('#effort-hint').innerHTML = effortHint(select.value, profile);
}
const packages = { bwrap: 'bubblewrap', node: 'nodejs' };
const check = (name, tone, state, fix = '') => '<div><dt><span>' + esc(name) + '</span>' + (fix ? '<small>' + esc(t(fix)) + '</small>' : '') +
  '</dt><dd class="' + tone + '">' + esc(state) + '</dd></div>';
function settings() {
  const c = S.config;
  const select = (label, key, opts, value) =>
    '<label>' + esc(t(label)) + '<select name="' + key + '">' + opts.map(([v, l]) =>
      '<option value="' + esc(v) + '"' + (String(v) === String(value) ? ' selected' : '') + '>' + esc(t(l)) + '</option>').join('') + '</select></label>';
  const models = (S.models || []).map((m, i) =>
    '<div class="queueitem"><span class="ico">' + icon('chip', 17) + '</span><div><strong>' + esc(m.model) + '</strong><small>' +
    esc(m.source) + ' · ' + esc(m.endpoint) + (m.window ? ' · ' + num(m.window) + ' tokens' : '') + (m.online ? ' · ' + esc(t('Conectado')) : '') +
    '</small></div>' + btn('usemodel', 'Usar', '', '', i) + '</div>').join('');
  return '<div class="twocol"><form class="card" id="settings">' + heading('Inferencia local', '<span class="chip">' + esc(t('Origen')) + ': ' + esc(c.source || '') + '</span>') +
    toggle('Detección automática', 'auto', c.auto) +
    '<p class="hint">' + esc(t('La detección automática usa el perfil de OpenCode. Pulsa Detectar modelos para buscar otros servidores locales.')) + '</p>' +
    '<fieldset class="engine-fields"' + (c.auto ? ' disabled' : '') + '>' +
    field('Identificador de OpenCode', 'model', c.model) + field('Servidor compatible con OpenAI', 'endpoint', c.endpoint) +
    '<div class="formrow">' + field('Ventana de contexto en tokens', 'window', c.window, 'number') + field('Salida máxima en tokens', 'output', c.output, 'number') +
    '</div>' + toggle('El modelo acepta imágenes', 'vision', c.vision) + '</fieldset>' +
    '<label>' + esc(t('Razonamiento')) + '<select name="reasoning_effort" aria-describedby="effort-hint">' +
    reasoningOptions(c.reasoning_levels, selectedEffort(c)) + '</select></label>' +
    '<p class="hint" id="effort-hint" aria-live="polite">' + effortHint(selectedEffort(c), c) + '</p>' +
    btn('discover', 'Detectar modelos', 'refresh') + (models ? '<div class="subtitle">' + esc(t('Modelos locales encontrados')) + '</div>' + models : '') +
    '<h3 class="sub">' + esc(t('Cola y autonomía')) + '</h3>' +
    '<p class="hint">' + esc(t('El modelo local siempre dispone de Internet y Context7 mediante un proxy que solo alcanza sitios públicos.')) + '</p>' +
    '<div class="formrow">' + select('Proyectos locales simultáneos', 'parallel', [[1, '1'], [2, '2'], [3, '3'], [4, '4']], c.parallel) +
    select('Si un proyecto se bloquea', 'after_block', [['next', 'Seguir con el siguiente de la cola'], ['stop', 'Detener la cola']], c.after_block) + '</div>' +
    select('Supervisor de escalado', 'escalate', [['', 'Desactivado (sin escalado)'], ['claude', 'Claude Code'], ['codex', 'Codex']], c.escalate) +
    '<p class="hint">' + esc(t('Si una tarea se atasca, el supervisor elegido puede consultar el proyecto y recomendar una solución. Esta consulta consume cuota de tu cuenta.')) +
    '</p><div class="err" role="alert"></div><footer class="savebar"><span id="unsaved" hidden>' + esc(t('Cambios sin guardar')) + '</span>' +
    btn('undo', 'Descartar', '', 'muted', '', ' hidden') + '<button class="primary">' + esc(t('Guardar configuración')) + '</button></footer></form>' +
    '<section class="card">' + heading('Diagnóstico') + '<h3 class="sub">' + esc(t('Agentes')) + '</h3><dl class="checks">' + Object.keys(agentName).map((a) =>
      check(agentName[a], ...agentState(a), S.deps[a] ? '' : 'Instálalo y pulsa Comprobar.')).join('') + '</dl><h3 class="sub">' + esc(t('Herramientas')) +
    '</h3><dl class="checks">' + Object.entries(S.deps).filter(([k]) => !agentName[k]).map(([k, v]) =>
      check(k, v ? 'green' : 'amber', t(v ? 'Detectado' : 'Ausente'), v ? '' : t('Instala el paquete') + ' ' + (packages[k] || k) + '.')).join('') +
    check('Context7', 'green', t(S.context7 ? 'Con clave' : 'Anónimo')) +
    check(t('Pantalla virtual'), S.display ? 'green' : 'amber', t(S.display ? 'Preparada' : 'Ausente'), S.display ? '' : 'Ejecuta ./custodia display') +
    '</dl><p class="hint">' + esc(S.engine.detail) + ' · ' + time(S.engine.checked) + '</p>' + btn('refresh', 'Comprobar', 'refresh') +
    '</section></div><section class="card">' + heading('Directorio de proyectos') + '<code>' + esc(S.root) + '</code></section>';
}
function help() {
  const items = lang === 'en'
    ? [
        ['pen', 'Choose a starting point', 'In New project, choose New project to turn an idea into a plan, or Extend a project to add a feature to something that already exists. Other ways to start lets you import a specification, watch a project or write the plan yourself. Implementation always starts paused.'],
        ['book', 'Get complete documentation', 'The agent receives your request, a map of the repository, the current plan and the limits of your local model. Custodia rejects tasks without steps, files, edge cases or tests, and asks for a review before importing the plan. Read What the agent assumed on the project page before you click Add to queue.'],
        ['layers', 'Extend a project', 'Pause the project and click Add feature. Approved tasks are kept and only the new work goes into the queue. A manual plan becomes a specification and its completed tasks move to the history. Cancel extension brings back the previous plan and keeps the draft in Git.'],
        ['eye', 'Follow an existing plan', 'Watch a project follows the instructions in the repository. OpenCode can update tracking documents. Select a Markdown checklist to show progress and supply a command for independent checks.'],
        ['queue', 'Start and pause', 'Use Add to queue to start implementation. Before shutting down the local engine, click Pause and wait for Paused. Queued work can resume automatically when the engine reconnects. Use Stop for documentation.'],
        ['shield', 'Check progress', 'For manual and SDD plans, Custodia runs checks offline on temporary copies. A separate session reviews each delivery. Progress counts the weight of approved tasks, including the final audit in SDD.'],
        ['gear', 'Adjust local reasoning', 'Choose Adaptive in Settings → Local inference → Reasoning to request Low, High or Extra high for each attempt by weight, visual work, failures, rejections and review type. The help below the selector shows the scale your profile supports. The next attempt uses the new setting. View session shows the requested level and why.'],
        ['refresh', 'Investigate a delay', 'Open Activity → Errors and check the project history for retries or QA rejections. Custodia can resume a saved session or open a new one. Independent SDD tasks can proceed while another task waits.'],
        ['lock', 'Understand network access', 'Agents run in Bubblewrap and reach the Internet through a proxy limited to public sites. The local model can send project content to those sites, so keep secrets out of the project. Claude Code and Codex also send content to their provider and renew account credentials. To run inference only on your machine, choose OpenCode and keep escalation off. Independent checks have no network.'],
      ]
    : [
        ['pen', 'Elegir un punto de partida', 'En Nuevo proyecto, elige Proyecto nuevo para convertir una idea en un plan o Ampliar un proyecto para añadir una funcionalidad a algo que ya existe. En Otras formas de empezar puedes importar una especificación, vigilar un proyecto o escribir tú el plan. La implementación siempre empieza en pausa.'],
        ['book', 'Conseguir una documentación completa', 'El agente recibe tu petición, un mapa del repositorio, el plan actual y los límites de tu modelo local. Custodia rechaza las tareas sin pasos, archivos, casos límite o pruebas, y pide un repaso antes de importar el plan. Lee Lo que el agente ha supuesto en la ficha antes de pulsar Poner en cola.'],
        ['layers', 'Ampliar un proyecto', 'Pausa el proyecto y pulsa Añadir funcionalidad. Las tareas aprobadas se conservan y solo entra en la cola el trabajo nuevo. Un plan manual pasa a ser una especificación y sus tareas completadas quedan en el historial. Cancelar ampliación recupera el plan anterior y guarda el borrador en Git.'],
        ['eye', 'Seguir un plan existente', 'Vigilar un proyecto sigue las instrucciones del repositorio. OpenCode puede actualizar los documentos de seguimiento. Indica un Markdown con casillas para medir el avance y un comando para las comprobaciones independientes.'],
        ['queue', 'Iniciar y pausar', 'Pulsa Poner en cola para iniciar la implementación. Antes de apagar el motor local, pulsa Pausar y espera a que aparezca En pausa. El trabajo en cola puede reanudarse solo cuando vuelva el motor. Para la documentación usa Detener.'],
        ['shield', 'Comprobar el avance', 'En planes manuales y SDD, Custodia ejecuta las pruebas sin red en copias temporales. Otra sesión revisa cada entrega. El porcentaje cuenta el peso de las tareas aprobadas, incluida la auditoría final de SDD.'],
        ['gear', 'Ajustar el razonamiento local', 'Elige Adaptativo en Configuración → Inferencia local → Razonamiento para pedir Bajo, Alto o Muy alto en cada intento según el peso, el trabajo visual, los fallos, los rechazos y el tipo de revisión. La ayuda bajo el selector muestra la escala que admite tu perfil. El cambio se aplica al siguiente intento. En Ver sesión encontrarás el nivel solicitado y el motivo.'],
        ['refresh', 'Investigar una demora', 'Abre Actividad → Errores y busca reintentos o rechazos de QA en el historial del proyecto. Custodia puede retomar una sesión guardada o abrir otra. En SDD, las tareas independientes pueden avanzar mientras otra espera.'],
        ['lock', 'Conocer el acceso a la red', 'Los agentes trabajan en Bubblewrap y salen a Internet por un proxy que solo alcanza sitios públicos. El modelo local puede enviar contenido del proyecto a esos sitios: mantén los secretos fuera del proyecto. Claude Code y Codex envían además contenido a su proveedor y renuevan credenciales. Para que la inferencia sea solo local, elige OpenCode y deja desactivado el escalado. Las comprobaciones independientes no tienen red.'],
      ];
  return '<section class="card guide">' + items.map(([i, title, v]) =>
    '<article><span class="ico">' + icon(i, 20) + '</span><div><h3>' + esc(title) + '</h3><p>' + esc(v) + '</p></div></article>').join('') + '</section>';
}
function render() {
  side();
  const title = t(pages[view]) || project(focusId)?.name || t('Proyecto');
  document.title = title + ' · Custodia';
  const day = new Date().toLocaleDateString(locale(), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  const bar0 = '<div class="title"><button class="round menu" aria-label="' + esc(t('Menú')) + '" data-do="menu">' + icon('menu') + '</button><div>' +
    (view === 'detail' ? '<button class="link" data-do="folder">' + icon('left', 15) + esc(t('Proyectos')) + '</button>' : '') + '<h1>' + esc(title) + '</h1>' +
    (view === 'home' ? '<p>' + esc(day[0].toUpperCase() + day.slice(1)) + '</p>' : '') + '</div></div>' +
    (view === 'home' || view === 'folder' ? '<div class="baractions">' + (view === 'home' ? screenPicker() : '') + btn('new', 'Nuevo proyecto', 'plus', 'primary') + '</div>' : '') +
    (view === 'pulse' && S.projects.length > 1 ? '<div class="baractions">' + projectPicker() + '</div>' : '');
  swap($('#bar'), bar0);
  let html = '';
  if (view === 'home') html = home();
  if ($('#screen') && $('#screen').value !== homeId) $('#screen').value = homeId;
  if (only && !project(only)) only = '';
  if ($('#only') && $('#only').value !== only) $('#only').value = only;
  if (view === 'folder')
    html = '<section class="card">' + heading('Todos los proyectos', pill('queued', S.projects.length + ' ' + t('en total'))) +
      (rows(S.projects) || empty('folder', 'Crea tu primer proyecto', 'Prepara un plan de trabajo para iniciar el desarrollo.', btn('new', 'Nuevo proyecto', 'plus', 'primary'))) + '</section>';
  if (view === 'detail') html = detail(project(focusId));
  if (view === 'pulse') html = '<section class="card">' + heading('Registro de eventos') +
    '<div class="tabs">' + ['', 'error'].map((k) =>
      btn('filter', k ? 'Errores' : 'Todos', '', filter === k ? 'isactive' : '', k, ' aria-pressed="' + (filter === k) + '"')).join('') +
    '</div>' + timeline(only ? [project(only)] : S.projects, depth, filter, true) + '</section>';
  if (view === 'queue') html = queue();
  if (view === 'gauge') html = telemetryPage();
  if (view === 'gear') html = settings();
  if (view === 'help') html = help();
  const previous = $('.hero');
  const draft = dirty && fields();
  if (swap($('#page'), html)) {
    if (draft) refill(draft);
    const hero = $('.hero');
    const before = previous?.querySelector('.track div')?.style.width;
    const fill = hero?.querySelector('.track div');
    if (fill && before && previous.dataset.project === hero.dataset.project && before !== fill.style.width) {
      fill.style.setProperty('--previous', before);
      fill.classList.add('advanced');
    }
    paintGauges();
  }
}

/* Formularios ------------------------------------------------------------ */
function toggle(label, key, on) {
  return '<label class="check"><input type="hidden" name="' + key + '" value="0"><input type="checkbox" name="' + key + '" value="1"' +
    (on ? ' checked' : '') + '> ' + esc(t(label)) + '</label>';
}
function field(label, key, value = '', type = 'text', ph = '', required = true) {
  return '<label data-field="' + key + '">' + esc(t(label)) +
    (type === 'area'
      ? '<textarea ' + (required ? 'required ' : '') + 'rows="4" name="' + key + '" placeholder="' + esc(t(ph)) + '">' + esc(value) + '</textarea>'
      : '<input ' + (required ? 'required ' : '') + 'name="' + key + '" type="' + type + '" placeholder="' + esc(t(ph)) + '" value="' + esc(value) + '">') +
    '</label>';
}
const dialog = $('#modal');
function openModal(title, content, wide = false) {
  dialog.className = wide ? 'wide' : '';
  dialog.innerHTML = '<header><h2>' + esc(t(title)) + '</h2><button class="round" data-do="close" aria-label="' + esc(t('Cerrar')) + '">' +
    icon('close', 19) + '</button></header><div class="modalbody">' + content + '</div>';
  if (!dialog.open) dialog.showModal();
}
dialog.addEventListener('close', () => {
  sessionId = '';
  dialog.innerHTML = '';
});
function entry(x = {}) {
  return '<fieldset><legend>' + esc(t('Tarea')) + '</legend>' + field('Entrega', 'title', x.title, 'text', 'Qué debe implementar el agente') +
    field('Criterio de aceptación', 'accept', x.accept, 'area', 'Qué resultado concreto debe comprobar el revisor') +
    '<details' + (x.check ? ' open' : '') + '><summary>' + esc(t('Prueba específica de esta tarea')) +
    '</summary><input name="checkTask" placeholder="' + esc(t('Opcional · sustituye al comando general')) + '" value="' + esc(x.check || '') + '"></details>' +
    btn('remove', 'Quitar tarea', '', 'muted') + '</fieldset>';
}
function planEntries() {
  return $$('#entries fieldset').map((s) => ({
    title: s.querySelector('input').value,
    accept: s.querySelector('textarea').value,
    check: s.querySelector('[name=checkTask]').value,
  }));
}
function plan() {
  return '<div id="entries">' + entry() + '</div><div class="buttons">' + btn('more', 'Otra tarea', 'plus') +
    '<label class="file">' + esc(t('Importar JSON')) + '<input type="file" id="import" accept=".json,application/json"></label></div><details><summary>' +
    esc(t('Formato del plan')) + '</summary><pre>[{"title":"Entrega","accept":"Criterio verificable"}]</pre></details>';
}
// Una opción deshabilitada recibe el motivo ya traducido.
function choice(name, value, title, hint, ic, checked, disabled = false) {
  return '<label class="choice' + (disabled ? ' off' : '') + '"><input type="radio" name="' + name + '" value="' + esc(value) + '"' +
    (checked ? ' checked' : '') + (disabled ? ' disabled data-off' : '') + '><span class="ico">' + icon(ic, 19) + '</span><span><strong>' +
    esc(t(title)) + '</strong><small>' + esc(disabled ? hint : t(hint)) + '</small></span></label>';
}
/* Asistente de alta ------------------------------------------------------- */
const origins = {
  new: ['Proyecto nuevo', 'Describe una idea. Un agente la documenta al detalle y el modelo local la implementa.', 'plus'],
  extend: ['Ampliar un proyecto', 'Añade una funcionalidad a un proyecto que ya existe, lo gestione Custodia o no.', 'layers'],
  import: ['Importar una especificación', 'La carpeta ya contiene un spec/custodia.json válido.', 'book'],
  watch: ['Vigilar un proyecto', 'El agente sigue el plan existente y puede actualizar el seguimiento.', 'eye'],
  plan: ['Plan manual', 'Escribes tú las tareas y sus criterios.', 'queue'],
};
const steps = ['Punto de partida', 'Encargo', 'Documentación'];
const lastStep = (origin) => (['new', 'extend'].includes(origin) ? 3 : 2);
const indications = {
  stack: ['Tecnologías', 'Motor, lenguaje o bibliotecas que debe usar'],
  must: ['Imprescindible', 'Lo que no puede faltar en el resultado'],
  avoid: ['Límites', 'Lo que no quieres o no se puede tocar'],
  style: ['Estilo', 'Aspecto, tono, referencias, idiomas'],
};
// Cada bloque declara cuándo se ve: «clave:valor valor;clave:valor». Lo oculto no se envía ni se valida.
const when = (rule, html) => '<div data-when="' + rule + '">' + html + '</div>';
function wizard(p) {
  const agents = [
    ['claude', 'Claude Code', S.agents.claude ? 'Usa la nube y puede crear recursos SVG.' : agentState('claude')[1], 'globe', !S.agents.claude],
    ['codex', 'Codex', S.agents.codex ? 'Usa la nube y puede generar imágenes.' : agentState('codex')[1], 'globe', !S.agents.codex],
    ['opencode', 'OpenCode', S.deps.opencode ? 'Usa el modelo local para documentar.' : agentState('opencode')[1], 'chip', !S.deps.opencode],
  ];
  const first = agents.find((a) => !a[4])?.[0];
  const managed = S.projects.filter((x) => !x.external);
  const option = ([k, [title, hint, ic]]) => choice('origin', k, title, hint, ic, k === (p ? 'extend' : 'new'));
  const all = Object.entries(origins);
  const display = toggle('Pantalla virtual y GPU para navegadores con WebGL', 'display', false);
  return '<ol class="steps">' + steps.map((x, i) => '<li data-mark="' + (i + 1) + '"><b>' + (i + 1) + '</b> <span>' + esc(t(x)) + '</span></li>').join('') + '</ol>' +
    '<section data-step="1"><div class="choices two">' + all.slice(0, 2).map(option).join('') + '</div><details><summary>' +
    esc(t('Otras formas de empezar')) + '</summary><div class="choices">' + all.slice(2).map(option).join('') + '</div></details></section>' +
    '<section data-step="2">' +
    when('origin:extend', '<label>' + esc(t('Proyecto')) + '<select required name="target">' +
      (managed.length ? '<option value="">' + esc(t('Elige un proyecto')) + '</option>' : '') +
      managed.map((x) => '<option value="' + esc(x.id) + '"' + (extendable(x) ? '' : ' disabled') + (x.id === p?.id ? ' selected' : '') + '>' +
        esc(x.name) + ' · ' + esc(t(shown(x)[1] || status[shown(x)[0]])) + '</option>').join('') +
      '<option value="other">' + esc(t('Otra carpeta…')) + '</option></select></label>' +
      (managed.some((x) => !extendable(x)) ? '<p class="hint">' + esc(t('Para ampliar un proyecto en marcha, páusalo antes.')) + '</p>' : '')) +
    when('origin:plan', '<div class="choices two">' + choice('location', 'new', 'Carpeta nueva', 'Se crea un repositorio Git con un README.', 'plus', true) +
      choice('location', 'existing', 'Carpeta existente', 'Usa una ruta sin enlaces simbólicos ni carpetas ocultas.', 'folder', false) + '</div>') +
    when('place:existing', '<div class="inline">' + field('Carpeta del proyecto', 'path', '', 'text', S.home + '/proyectos/mi-juego') +
      btn('inspect', 'Examinar', 'eye') + '</div><datalist id="siblings">' +
      S.sources.map((x) => '<option value="' + esc(S.root + '/' + x) + '">').join('') + '</datalist>') +
    when('place:existing managed', '<div id="inspection" class="hint" role="status"></div>') +
    when('init:yes', toggle('Inicializar Git en la carpeta', 'init', false)) +
    when('baseline:yes', toggle('Guardar los cambios actuales en un commit de partida', 'baseline', false)) +
    when('place:new existing', field('Nombre', 'name', '', 'text', 'Mi proyecto')) +
    when('origin:new', field('¿Qué quieres construir?', 'prompt', '', 'area', 'Qué hace, para quién es y cómo se usa. Cuanto más concretes, menos tendrá que suponer el agente.')) +
    when('origin:extend', field('¿Qué quieres añadir?', 'prompt', '', 'area', 'Qué debe hacer la funcionalidad, dónde aparece y qué debe seguir igual.')) +
    when('origin:new extend', '<details><summary>' + esc(t('Indicaciones opcionales')) + '</summary>' +
      Object.entries(indications).map(([k, [label, ph]]) => field(label, k, '', 'area', ph, false).replace('rows="4"', 'rows="2"')).join('') + '</details>') +
    when('origin:watch', field('Instrucciones para el agente', 'goal', t('Sigue AGENTS.md y la documentación del proyecto. Completa el siguiente trabajo pendiente de su plan.'), 'area') +
      '<div class="formrow">' + field('Archivo de progreso (opcional)', 'progress', '', 'text', 'docs/TODO.md', false) +
      field('Comando de validación (opcional)', 'check', '', 'text', 'npm test', false) + '</div>') +
    when('origin:plan', field('Objetivo del proyecto', 'goal', '', 'area', 'Qué quieres construir y con qué tecnologías') +
      field('Comando de validación', 'check', '', 'text', 'python3 -m unittest discover -v') + plan()) +
    when('place:new', '<details><summary>' + esc(t('Ubicación')) + '</summary><div class="formrow">' + field('Carpeta superior', 'parent', S.root, 'text', S.root) +
      field('Nombre de la carpeta', 'folder', '', 'text', 'mi-proyecto') + '</div></details>') +
    when('origin:import watch plan', display) + '</section>' +
    '<section data-step="3">' + when('origin:new extend', '<div class="subtitle">' + esc(t('¿Quién documenta?')) + '</div><div class="choices">' +
      agents.map(([v, title, hint, ic, off]) => choice('agent', v, title, hint, ic, v === first, off)).join('') + '</div>' +
      '<div class="note" id="briefing"></div><p class="hint">' +
      esc(t('El agente deja por escrito cada decisión. Custodia rechaza la documentación con huecos y pide al agente un repaso en otra sesión, que con Claude Code o Codex también consume cuota. La implementación no empieza hasta que pulses Poner en cola.')) + '</p>' +
      toggle('Empezar a documentar ahora', 'start', true)) +
    when('origin:new extend;place:new existing', display) + '</section>';
}
function openWizard(p) {
  openModal(p ? 'Añadir funcionalidad' : 'Nuevo proyecto', '<form id="editor" novalidate data-action="new" data-step="1">' + wizard(p) +
    '<div class="err" role="alert"></div><footer>' + btn('close', 'Cancelar') + btn('back', 'Atrás') + '<button class="primary"></button></footer></form>', true);
  showStep($('#editor'), p ? 2 : 1);
}
function wizardState(f) {
  const value = (name) => f.querySelector('[name=' + name + ']:checked')?.value;
  const origin = value('origin'), target = f.elements.target.value;
  const place = origin === 'extend' ? (target === 'other' ? 'existing' : target && 'managed')
    : origin === 'new' || (origin === 'plan' && value('location') === 'new') ? 'new' : 'existing';
  const key = place === 'managed' ? 'id ' + target : place === 'existing' ? 'path ' + f.elements.path.value.trim() : '';
  const seen = key && f._seen?.key === key ? f._seen.found : null;
  return { origin, place, target, key, seen, init: seen?.exists && !seen.git && !seen.empty ? 'yes' : '', baseline: seen?.dirty ? 'yes' : '' };
}
function syncWizard() {
  const f = $('#editor');
  if (f?.dataset.action !== 'new') return;
  const state = wizardState(f), step = +f.dataset.step, last = lastStep(state.origin);
  for (const el of f.querySelectorAll('[data-when]'))
    el.hidden = !el.dataset.when.split(';').every((rule) => {
      const [k, values] = rule.split(':');
      return values.split(' ').includes(state[k]);
    });
  for (const i of f.querySelectorAll('input,textarea,select')) i.disabled = 'off' in i.dataset || !!i.closest('[data-when][hidden]');
  for (const name of ['init', 'baseline']) f.querySelector('[name=' + name + '][type=checkbox]').required = true;
  f.elements.path.setAttribute('list', 'siblings');
  for (const el of f.querySelectorAll('section[data-step]')) el.hidden = +el.dataset.step !== step;
  for (const el of f.querySelectorAll('[data-mark]')) {
    el.hidden = +el.dataset.mark > last;
    el.classList.toggle('past', +el.dataset.mark < step);
    if (+el.dataset.mark === step) el.setAttribute('aria-current', 'step');
    else el.removeAttribute('aria-current');
  }
  $('#inspection').textContent = state.seen ? inspectionText(state.seen, state.origin === 'extend' && state.place === 'existing') : '';
  f.querySelector('[data-do=back]').hidden = step === 1;
  const fresh = state.origin === 'new' || (state.place === 'existing' && state.seen?.survey?.code === 0);
  const start = f.querySelector('[name=start][type=checkbox]').checked;
  f.querySelector('button.primary').textContent = t(step < last ? 'Siguiente' : last === 2 ? 'Crear en pausa'
    : fresh ? (start ? 'Crear y documentar' : 'Crear en pausa') : start ? 'Documentar la ampliación' : 'Guardar como borrador');
  if (step === 3) $('#briefing').innerHTML = icon('book') + '<div><strong>' + esc(t('El agente recibirá')) + '</strong><ul>' +
    briefing(state).map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul></div>';
}
function briefing({ origin, target, seen }) {
  const p = project(target), out = [t('Tu petición, tus indicaciones y la lista de decisiones que debe cerrar')];
  if (seen?.survey?.files) out.push(t('Un mapa del repositorio') + ': ' + surveyText(seen.survey));
  if (origin === 'extend' && p?.tasks.length) out.push(t('El plan actual') + ': ' + stats(p)[0] + ' ' + t('de') + ' ' + p.tasks.length + ' ' + t('tareas completadas'));
  else if (seen?.spec?.valid) out.push(t('El plan actual') + ': ' + amount(seen.spec.tasks, 'tarea', 'tareas'));
  out.push(t('Los límites del modelo local que implementará') + ': ' + S.config.model + ' · ' + num(S.config.window) + ' tokens');
  return out;
}
const surveyText = (x) => amount(x.files, 'archivo', 'archivos') + (x.languages.length ? ' · ' + x.languages.slice(0, 4).map(([name, n]) => name + ' ' + num(n)).join(', ') : '') +
  ' · ' + (x.tests ? t('con pruebas') : t('sin pruebas'));
function inspectionText(r, extending) {
  if (!r.exists) return t('La carpeta no existe.');
  return [surveyText(r.survey), r.git ? 'Git' : t('sin Git'), r.dirty ? t('con cambios sin confirmar') : '',
    extending && !r.survey.code ? t('sin código: se documentará como proyecto nuevo') : '',
    r.spec ? 'spec/custodia.json ' + (r.spec.valid ? '✓ ' + amount(r.spec.tasks, 'tarea', 'tareas') : '✗ ' + (r.spec.errors[0] || '')) : ''].filter(Boolean).join(' · ');
}
function forgetInspection(f) {
  f._seen = null;
  syncWizard();
}
async function examine(f) {
  const { key, place, target } = wizardState(f);
  const found = await request('action', place === 'managed' ? { action: 'inspect', id: target } : { action: 'inspect', path: f.elements.path.value.trim() });
  if (!f.isConnected || wizardState(f).key !== key) return null;
  f._seen = { key, found: found.result };
  if (place === 'existing' && found.result.exists && !f.elements.name.value) f.elements.name.value = found.result.path.split('/').pop();
  syncWizard();
  return found.result;
}
// Solo valida lo visible y abre el desplegable que oculte un campo incorrecto.
function validStep(f) {
  const bad = [...f.querySelector('section[data-step="' + f.dataset.step + '"]').querySelectorAll('input,textarea,select')]
    .find((i) => !i.disabled && !i.checkValidity());
  if (!bad) return true;
  if (bad.closest('details')) bad.closest('details').open = true;
  bad.reportValidity();
  return false;
}
function showStep(f, step) {
  f.dataset.step = step;
  f.querySelector('.err').textContent = '';
  syncWizard();
  dialog.scrollTop = 0;
  const section = f.querySelector('section[data-step="' + step + '"]');
  const usable = (i) => !i.disabled && i.type !== 'hidden' && i.offsetParent;
  (section.querySelector('input[type=radio]:checked:not(:disabled)') || [...section.querySelectorAll('input,textarea,select')].find(usable))?.focus();
}
async function submitWizard(f) {
  f.querySelector('.err').textContent = '';
  if (!validStep(f)) return;
  const step = +f.dataset.step;
  if (step === 2 && wizardState(f).key) {
    const found = await examine(f);
    if (!found) return;
    if (!found.exists) throw Error(t('La carpeta no existe.'));
    if (wizardState(f).origin === 'import' && !found.spec?.valid)
      throw Error(found.spec?.errors[0] || t('La carpeta no contiene spec/custodia.json.'));
    if (!validStep(f)) return;
  }
  const { origin, place, target } = wizardState(f);
  if (step < lastStep(origin)) return showStep(f, step + 1);
  const { origin: _, target: __, title: ___, accept: ____, checkTask: _____, ...data } = Object.fromEntries(new FormData(f));
  const managed = place === 'managed';
  const mode = ['watch', 'plan'].includes(origin) ? origin : 'spec';
  const pid = await action(managed ? { ...data, action: 'extend', id: target }
    : { agent: '', ...data, action: 'create', mode, location: place, ...(origin === 'plan' && { tasks: planEntries() }) });
  dialog.close();
  nav('detail', pid);
  toast(lastStep(origin) === 3 && data.start === '1' ? 'Documentación en cola' : managed ? 'Ampliación guardada como borrador' : 'Proyecto creado en pausa');
}
function editor(action, p) {
  let title, body, save;
  if (action === 'new') return openWizard(p);
  if (action === 'edit') {
    title = 'Editar próxima tarea';
    save = 'Guardar cambios';
    const task = next(p);
    body = '<input type="hidden" name="task" value="' + esc(task.id) + '">' +
      '<input type="hidden" name="revision" value="' + esc(task.revision ?? 0) + '">' +
      '<h3>' + esc(task.title) + '</h3>' + field('Criterio de aceptación', 'accept', task.accept, 'area') +
      field('Comando de validación', 'check', task.check || p.check, 'area');
  } else if (action === 'document') {
    title = 'Documentar';
    save = 'Documentar';
    const available = { ...S.agents, opencode: S.deps.opencode };
    const current = p.doc.agent;
    body = '<label>' + esc(t('Agente')) + '<select required name="agent">' +
      (available[current] ? '' : '<option value="" selected disabled>' + esc(t('Elige un agente')) + '</option>') +
      Object.entries(agentName).map(([id, name]) => '<option value="' + esc(id) + '"' +
        (!available[id] ? ' disabled' : current === id ? ' selected' : '') + '>' + esc(name) +
        (available[id] ? '' : ' · ' + esc(agentState(id)[1])) + '</option>').join('') + '</select></label>' +
      '<p class="hint">' + esc(t('Al cambiar de agente se abre una sesión nueva con el encargo y las instrucciones anteriores.')) + '</p>' +
      field('Instrucciones adicionales (opcional)', 'extra', '', 'area', '', false);
  } else {
    title = 'Ampliar el plan';
    save = 'Añadir al plan';
    body = plan();
  }
  openModal(title, '<form id="editor" data-action="' + action + '" data-id="' + esc(p?.id) + '">' + body + '<div class="err"></div><footer>' +
    btn('close', 'Cancelar') + '<button class="primary">' + esc(t(save)) + '</button></footer></form>');
  dialog.querySelector('input:not([type=file]):not([type=radio]):not([type=hidden]):not([disabled]),textarea')?.focus();
}
function inspect(p, id) {
  const x = p.tasks.find((k) => k.id === id);
  openModal(x.id + ' · ' + t(phase[x.phase] || x.phase),
    pill(x.status) + '<h3>' + esc(x.title) + '</h3><div class="subtitle">' + esc(t('Criterio de aceptación')) + '</div><pre class="soft">' + esc(x.accept) + '</pre>' +
    ((x.deps || []).length ? '<p class="hint">' + esc(t('Depende de')) + ': ' + x.deps.map(esc).join(', ') + '</p>' : '') +
    ((x.refs || []).length ? '<p class="hint">' + esc(t('Requisitos')) + ': ' + x.refs.map(esc).join(', ') + ' · ' + esc(t('Peso')) + ' ' + x.weight + '</p>' : '') +
    (x.check ? '<pre>' + esc(x.check) + '</pre>' : '') +
    (x.note ? '<div class="subtitle">' + esc(t('Último resultado')) + '</div><pre>' + esc(x.note) + '</pre>' : '') +
    (x.commit ? '<code>' + esc(x.commit) + '</code>' : '') +
    (x.status !== 'done' ? '<div class="subtitle">' + esc(t('Seguimiento')) + '</div><p class="hint">' + [
      x.resume ? t('Continuará la sesión') + ' ' + esc(x.session) : t('Siguiente sesión') + ': ' + t('sesión nueva'),
      (x.rounds || 0) + ' ' + t('rondas de recuperación'), (x.compactions || 0) + ' ' + t('compactaciones'),
      (x.retries || 0) + ' ' + t('reintentos técnicos'), (x.failures || 0) + ' ' + t('fallos de comprobación'),
      x.retry > Date.now() ? t('Reintento a las') + ' ' + hhmm(x.retry) : '',
    ].filter(Boolean).join(' · ') + '</p>' : '') +
    (x.status === 'blocked' && !p.external && p.stage !== 'docs' ? '<footer>' + btn('unblock', 'Desbloquear', 'refresh', 'primary', p.id, ' data-task="' + esc(x.id) + '"') + '</footer>' : ''));
}
async function live() {
  if (!sessionId) return;
  const target = sessionId;
  try {
    const log = await request('session?id=' + encodeURIComponent(target));
    if (!sessionId || target !== sessionId) return;
    $('#logmeta').textContent = (log.session || t('Sin sesión registrada')) + (log.context ? ' · ' + num(log.context) + ' tokens' : '') +
      (log.updated ? ' · ' + time(log.updated) : '');
    $('#logeffort').textContent = effortText(log.reasoning);
    $('#logcounts').textContent = reasoningStats(log.reasoning_stats);
    const stream = $('#stream');
    const html = log.lines.map((l) => '<div class="line"><small>' + time(l.at) + ' · ' + esc(t(l.type === 'tool_use' ? 'Herramienta' : 'Agente')) +
      '</small><pre>' + esc(l.text) + '</pre></div>').join('') || '<p>' + esc(t('La sesión todavía no tiene mensajes registrados.')) + '</p>';
    if (stream._html !== html) {
      const scroll = stream.scrollTop;
      stream.innerHTML = html;
      stream._html = html;
      stream.scrollTop = pin ? stream.scrollHeight : scroll;
    }
  } catch (e) {
    if ($('#logmeta')) $('#logmeta').textContent = e.message;
  }
}
function session(p) {
  sessionId = p.id;
  pin = true;
  openModal(t('Ver sesión') + ' · ' + p.name, '<div class="meta"><span id="logmeta">' + esc(t('Leyendo sesión…')) + '</span>' +
    btn('pin', 'Pausar seguimiento', 'pause') + '</div><strong id="logeffort"></strong><small id="logcounts"></small>' +
    '<div id="stream"></div><small>' + esc(t('Solo lectura')) + '</small>', true);
  live();
}
async function action(data) {
  const res = await request('action', data);
  await refresh(true);
  return res.result;
}
document.addEventListener('click', async (e) => {
  if (e.target.closest('#skip')) {
    e.preventDefault();
    $('main').focus();
    return;
  }
  const fold = e.target.closest('#page details[data-key] > summary')?.parentElement;
  if (fold) folds.set(foldKey(fold), !fold.open);
  const b = e.target.closest('[data-do]');
  if (!b) return;
  const { do: a, id, task } = b.dataset,
    p = S && project(id);
  if (p && b.closest('.hero') && mainAction(p)?.[0] === a) kept = id;
  try {
    if (a === 'menu') document.body.classList.toggle('navopen');
    else if (a === 'close') dialog.close();
    else if (a === 'theme') {
      theme = { auto: 'light', light: 'dark', dark: 'auto' }[theme];
      localStorage.setItem('custodia.theme', theme);
      applyTheme();
      render();
    } else if (a === 'lang') {
      lang = lang === 'es' ? 'en' : 'es';
      localStorage.setItem('custodia.lang', lang);
      applyTheme();
      $('#page')._html = '';
      render();
    } else if (a === 'filter') {
      if (filter !== id) depth = PAGE;
      filter = id;
      showAll = !id;
      render();
      // Pulsar el filtro activo no cambia el HTML, pero Todas retira el límite.
      sift();
    } else if (a === 'older') {
      const next = $$('#page .event').length;
      depth += PAGE;
      render();
      $$('#page .event')[next]?.focus({ preventScroll: true });
    } else if (a === 'rest') {
      const first = [...$$('#plan [data-group=pending] .job')].find((el) => el.hidden);
      showAll = true;
      sift();
      first?.focus();
    } else if (a === 'undo') {
      dirty = false;
      $('#page')._html = '';
      render();
    } else if (a in pages || a === 'detail') nav(a, id);
    else if (['new', 'append', 'edit'].includes(a)) editor(a, p);
    else if (a === 'extend') openWizard(p);
    else if (a === 'document') editor('document', p);
    else if (a === 'task') inspect(p, task);
    else if (a === 'more') {
      $('#entries').insertAdjacentHTML('beforeend', entry());
      $$('#entries fieldset').at(-1).querySelector('input').focus();
    } else if (a === 'remove') {
      if ($$('#entries fieldset').length > 1) b.closest('fieldset').remove();
    } else if (a === 'session') session(p);
    else if (a === 'pin') {
      pin = !pin;
      b.innerHTML = icon(pin ? 'pause' : 'play', 16) + esc(t(pin ? 'Pausar seguimiento' : 'Seguir sesión'));
      if (pin) $('#stream').scrollTop = $('#stream').scrollHeight;
    } else if (a === 'back') showStep($('#editor'), +$('#editor').dataset.step - 1);
    else if (a === 'inspect') {
      b.disabled = true;
      $('#editor .err').textContent = '';
      try {
        await examine($('#editor'));
      } finally {
        release(b);
      }
    } else if (a === 'usemodel') {
      const m = S.models[id];
      const f = $('#settings');
      f.querySelector('[name=auto][type=checkbox]').checked = false;
      f.querySelector('.engine-fields').disabled = false;
      f.querySelector('[name=model]').value = m.model;
      f.querySelector('[name=endpoint]').value = m.endpoint;
      if (m.window) f.querySelector('[name=window]').value = m.window;
      f.querySelector('[name=vision][type=checkbox]').checked = !!m.vision;
      syncReasoning(f);
      touched();
    } else if (a === 'discover') {
      b.disabled = true;
      try {
        await action({ action: 'discover' });
        $('#page')._html = '';
        render();
      } finally {
        release(b);
      }
    } else if (a === 'forget') {
      openModal('Retirar de Custodia', '<p>' + esc(t('Se quitará')) + ' <strong>' + esc(p.name) + '</strong> ' +
        esc(t('del panel. Su carpeta y su historial Git se conservarán.')) + '</p><footer>' + btn('close', 'Cancelar') +
        btn('removeProject', 'Retirar', '', 'danger', p.id) + '</footer>');
    } else if (a === 'halt') {
      openModal('Detener supervisor', '<p><strong>' + esc(p.name) + '</strong></p><footer>' + btn('close', 'Cancelar') +
        btn('haltProject', 'Detener', 'stop', 'danger', p.id) + '</footer>');
    } else if (a === 'discard') {
      openModal('Cancelar ampliación', '<p><strong>' + esc(p.name) + '</strong></p><p>' +
        esc(t('El proyecto volverá al plan que tenía. El borrador se conserva en Git, en un stash o en un commit anterior.')) + '</p><footer>' +
        btn('close', 'Volver') + btn('discardFeature', 'Cancelar ampliación', '', 'danger', p.id) + '</footer>');
    } else if (a === 'discardFeature') {
      b.disabled = true;
      try {
        await action({ action: 'discard', id });
        dialog.close();
        toast('Ampliación cancelada');
      } finally {
        release(b);
      }
    } else if (a === 'haltProject' || a === 'launch') {
      b.disabled = true;
      try {
        await action({ action: a === 'launch' ? 'launch' : 'halt', id });
        if (a === 'haltProject') dialog.close();
      } finally {
        release(b);
      }
    } else if (a === 'removeProject') {
      await action({ action: 'forget', id });
      dialog.close();
      nav('folder');
    } else if (a === 'unblock') {
      await action({ action: 'unblock', id, task });
      dialog.close();
      toast('Tarea desbloqueada');
    } else if (['resume', 'pause', 'first', 'up', 'down', 'refresh', 'now', 'display', 'stopdocs', 'reload'].includes(a)) {
      b.disabled = true;
      try {
        await action({ action: a, id });
        toast({ resume: 'Proyecto en cola', pause: project(id)?.pause ? 'Pausa solicitada' : 'En pausa', first: 'Prioridad actualizada', up: 'Prioridad actualizada',
          down: 'Prioridad actualizada', now: 'Se reintentará en la próxima sesión', display: 'Pantalla virtual actualizada',
          refresh: 'Comprobando motor local…', stopdocs: project(id)?.doc?.status === 'stopping' ? 'Deteniendo…' : 'Sesión detenida',
          reload: 'Especificación recargada' }[a]);
        if (a === 'pause' && project(id)?.pause) setTimeout(async () => {
          await refresh();
          if (project(id)?.status === 'paused' && $('#toast').textContent === t('Pausa solicitada')) toast('En pausa');
        }, 650);
        if (a === 'refresh') setTimeout(() => refresh(), 2400);
      } finally {
        release(b);
      }
    }
  } catch (err) {
    fail(err);
  }
});
document.addEventListener('compositionstart', () => { composing = true; });
document.addEventListener('compositionend', () => { composing = false; });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') document.body.classList.remove('navopen');
});
// Los cambios sin guardar sobreviven al cambio de tema o de idioma y a la detección de modelos.
const fields = () => $$('#settings :is(input:not([type=hidden]), select)');
function refill(draft) {
  const form = $('#settings');
  const put = () => fields().forEach((el, i) => {
    if (el.type === 'checkbox') el.checked = draft[i].checked;
    else if (el.type !== 'select-one' || [...el.options].some((o) => o.value === draft[i].value)) el.value = draft[i].value;
  });
  put();
  form.querySelector('.engine-fields').disabled = form.querySelector('[name=auto][type=checkbox]').checked;
  // Los niveles de razonamiento dependen del modelo: se rehacen antes de recuperar el elegido.
  syncReasoning(form);
  put();
  syncReasoning(form, false);
  touched();
}
// La barra de guardado queda a la vista mientras haya cambios.
function touched(on = true) {
  dirty = on;
  $('#settings .savebar')?.classList.toggle('dirty', on);
  for (const el of $$('#unsaved, #settings [data-do=undo]')) el.hidden = !on;
}
document.addEventListener('input', (e) => {
  if (e.target.id === 'search') {
    query = e.target.value;
    sift();
  }
  if (e.target.closest('#settings')) touched();
  if (e.target.closest('#editor') && ['path', 'target'].includes(e.target.name)) forgetInspection(e.target.form);
  if (e.target.name === 'folder') e.target.dataset.manual = '1';
  if (e.target.name === 'name' && $('#editor')?.dataset.action === 'new') {
    const dest = $('[name=folder]');
    if (dest && !dest.dataset.manual)
      dest.value = e.target.value.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  }
});
document.addEventListener('change', async (e) => {
  if (e.target.id === 'only') {
    only = e.target.value;
    depth = PAGE;
    render();
  }
  if (e.target.id === 'screen') {
    homeId = e.target.value;
    kept = '';
    if (homeId) localStorage.setItem('custodia.home', homeId);
    else localStorage.removeItem('custodia.home');
    render();
  }
  if (e.target.closest('#editor')) syncWizard();
  if (e.target.closest('#settings') && ['model', 'endpoint'].includes(e.target.name)) syncReasoning(e.target.form);
  if (e.target.name === 'reasoning_effort') syncReasoning(e.target.form, false);
  if (e.target.name === 'auto' && e.target.type === 'checkbox') {
    const fs = $('#settings .engine-fields');
    if (fs) {
      fs.disabled = e.target.checked;
      if (fs.disabled && S.config.auto) {
        fs.querySelector('[name=model]').value = S.config.model;
        fs.querySelector('[name=endpoint]').value = S.config.endpoint;
        syncReasoning(e.target.form);
      }
    }
  }
  if (e.target.id !== 'import' || !e.target.files[0]) return;
  try {
    const file = e.target.files[0];
    if (file.size > 1500000) throw Error();
    const data = JSON.parse(await file.text());
    if (!Array.isArray(data) || !data.length || data.length > 400 || !data.every((x) => typeof x.title === 'string' && typeof x.accept === 'string'))
      throw Error();
    $('#entries').innerHTML = data.map(entry).join('');
    $('.err').textContent = '';
  } catch {
    $('.err').textContent = t('El plan debe contener entre 1 y 400 tareas con title y accept.');
  }
});
document.addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = e.target,
    data = Object.fromEntries(new FormData(f)),
    submit = f.querySelector('button.primary');
  const change = f.dataset.action;
  submit.disabled = true;
  try {
    if (change === 'new') {
      await submitWizard(f);
      return;
    }
    if (f.id === 'settings') {
      data.reasoning_policy = data.reasoning_effort === 'adaptive' ? 'adaptive' : 'configured';
      if (data.reasoning_policy === 'adaptive') data.reasoning_effort = S.config.reasoning_effort || 'auto';
      await request('action', { ...data, action: 'configure' });
      touched(false);
      await refresh(true);
      toast(S.projects.some((p) => p.live?.lane === 'local') ? 'Se aplicará en el siguiente intento.' : 'Configuración guardada');
      setTimeout(() => refresh(true), 850);
      return;
    }
    if (change === 'document') {
      await action({ action: 'document', id: f.dataset.id, agent: data.agent, extra: data.extra || '' });
      dialog.close();
      toast('Documentación en cola');
      return;
    }
    const tasks = planEntries();
    const pid = await action({ ...data, action: change, id: f.dataset.id, tasks });
    dialog.close();
    nav('detail', pid);
    toast('Plan actualizado');
  } catch (err) {
    if (f.id === 'editor') fail(err);
    else f.querySelector('.err').textContent = err.message;
  } finally {
    release(submit);
  }
});
$('#veil').onclick = () => document.body.classList.remove('navopen');
addEventListener('hashchange', route);
route();
refresh().then(pulse);
setInterval(() => {
  if (!document.hidden && !dialog.open) refresh();
}, 3500);
setInterval(() => {
  if (!document.hidden && (view === 'gauge' || $('.minigauges, .project-rates'))) pulse();
}, 1000);
setInterval(() => {
  if (!document.hidden && sessionId) live();
}, 1100);
