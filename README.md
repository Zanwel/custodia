<p align="center"><img src="web/logo.svg" width="56" alt=""></p>
<h1 align="center">Custodia</h1>
<p align="center"><strong>Supervisa el trabajo de tus agentes de programación con un modelo local.</strong></p>
<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="#inicio-rápido">Inicio rápido</a> ·
  <a href="#prueba-un-proyecto">Ejemplo</a> ·
  <a href="docs/README.md">Operación</a> ·
  <a href="docs/reference/agent-environment.md">Privacidad</a>
</p>

Dale a Custodia un repositorio, un plan y un comando de prueba. OpenCode implementa cada tarea con tu modelo local. Custodia ejecuta las pruebas en una copia aislada, guarda el avance en Git y pide a otra sesión que revise el resultado. Si la revisión falla, el agente recibe los motivos para corregirlo.

Desde el panel puedes ver **qué se ha aprobado, qué está bloqueado y qué se está ejecutando**. Puedes pausar una sesión, cambiar la prioridad de los proyectos y continuar después de reiniciar el equipo.

![Resumen de Custodia con el progreso, la tarea activa y los medidores de velocidad del modelo](docs/panel.png)

*Panel real con proyectos y mediciones de ejemplo. Las velocidades son ilustrativas.*

## Inicio rápido

Necesitas **Linux o WSL2**, Python 3.11 o posterior, Git y Bubblewrap (`bwrap`). Para ejecutar tareas instala también OpenCode y prepara un servidor local con una API de chat compatible con OpenAI. El panel funciona con el motor apagado. El supervisor usa la biblioteca estándar de Python y la interfaz se sirve directamente desde `web/`.

```bash
git clone https://github.com/Zanwel/custodia.git
cd custodia
./custodia doctor
./custodia serve
```

1. Abre [el panel local](http://127.0.0.1:4317). Deja la terminal abierta mientras usas el panel.
2. En **Configuración → Inferencia local**, pulsa **Detectar modelos**. Selecciona tu modelo y revisa el contexto, la salida máxima y el nivel de razonamiento. Guarda los cambios.
3. Para que la inferencia sea solo local, deja el supervisor de escalado desactivado y elige OpenCode si vas a generar documentación. El modelo local siempre dispone de Internet y Context7 a través del proxy.

La detección consulta el perfil de OpenCode y los puertos habituales de NInfer, llama.cpp, Ollama, LM Studio y vLLM. La compatibilidad con razonamiento y telemetría depende del servidor. Consulta la [guía del servicio](docs/operations/service-management.md#instalación-y-servicio) para usar systemd o cambiar de puerto.

## Prueba un proyecto

El [plan de ejemplo](docs/plan-ejemplo.json) crea un conversor de segundos a `mm:ss` con pruebas unitarias y una interfaz de terminal. En otra terminal, desde la carpeta de Custodia, utiliza un nombre de carpeta que esté libre en tu directorio personal.

```bash
./custodia add "$HOME/custodia-demo" --mode plan \
  --goal "Convierte segundos a una duración" \
  --check "python3 -m unittest discover -v" \
  --plan docs/plan-ejemplo.json
```

El alta crea un repositorio Git y deja las dos tareas **en pausa**. Abre **Proyectos → custodia-demo**, revisa los criterios y pulsa **Poner en cola** cuando el motor esté conectado. La primera tarea comprueba, entre otros casos, que 65 segundos dan `01:05`. La segunda comprueba la interfaz y el rechazo de entradas negativas.

En este ejemplo las dos tareas pesan lo mismo. Cuando la primera supere las pruebas y la revisión independiente, el avance llegará al 50 %. Si el número de tokens aumenta y el porcentaje sigue igual, abre **Ver sesión** o **Actividad → Errores** para ver el motivo.

## Cómo se trabaja

Pulsa **Nuevo proyecto** y elige un punto de partida.

En el desarrollo guiado por especificaciones (SDD), cada tarea se vincula a requisitos concretos. La revisión de calidad (QA) comprueba la entrega en una sesión independiente.

| Punto de partida | Cuándo usarlo | Cómo avanza |
| --- | --- | --- |
| **Proyecto nuevo** | Tienes una idea | Claude Code, Codex u OpenCode la convierte en una [documentación sin decisiones pendientes](docs/guides/spec-driven-development.md#documentación-con-agentes). Custodia rechaza los huecos, pide un repaso y añade una auditoría final. Después implementa el modelo local |
| **Ampliar un proyecto** | Quieres añadir una funcionalidad a algo que ya existe | El agente estudia el repositorio y documenta solo lo nuevo. Las tareas aprobadas [se conservan](docs/guides/spec-driven-development.md#ampliar-un-proyecto-gestionado) |
| **Importar una especificación** | Ya tienes una [especificación SDD](docs/reference/managed-sdd-contract.md) | Custodia la valida y crea las tareas |
| **Vigilar un proyecto** | El repositorio ya tiene instrucciones y un plan | OpenCode sigue los documentos existentes y puede actualizar las listas de seguimiento. Cada unidad se guarda en Git. Al declarar el trabajo terminado pasa a auditoría |
| **Plan manual** | Conoces las tareas y sus criterios de aceptación | Custodia las ejecuta en orden y revisa cada una. Hay un [ejemplo de dos tareas](docs/plan-ejemplo.json) |

Puedes crear una carpeta o trabajar en una existente, por ejemplo bajo tu carpeta personal o `/mnt`. Elige una ruta sin enlaces simbólicos ni carpetas ocultas, separada de Custodia y de otros proyectos gestionados. El desarrollo modifica esa carpeta. Revisa los cambios pendientes antes de autorizar un commit de partida o la inicialización de Git.

**La implementación empieza en pausa.** La documentación tiene su propia cola. Si está marcada **Empezar a documentar ahora**, el agente elegido puede empezar al guardar el proyecto. Antes de pulsar **Poner en cola**, revisa el plan y lee en la ficha lo que el agente ha supuesto.

Un plan generado empieza sin aprobaciones. Si [importas una especificación existente](docs/guides/spec-driven-development.md#importar-una-especificación-existente), revisa las tareas marcadas como terminadas antes de adoptarlas. Al [releer el plan](docs/guides/spec-driven-development.md#releer-una-especificación), Custodia vuelve a verificar las tareas afectadas por los cambios y sus dependientes.

En los planes manuales y SDD, Custodia guarda un checkpoint Git, ejecuta el comando de comprobación sin red en una copia temporal del directorio de trabajo y pide a otra sesión que revise la entrega. Tras la revisión comprueba de nuevo el resultado. Con las comprobaciones largas, de 10 minutos o más, evita repetir la espera: si la anterior duró tanto, primero pide la revisión y ejecuta el comando solo después de un dictamen favorable, y si ya pasó sobre el mismo commit en las últimas 24 horas, no la repite. Después de un fallo vuelve a comprobar antes de revisar. Ninguna tarea se aprueba sin un dictamen favorable y una comprobación superada, si has indicado un comando. La auditoría final siempre la ejecuta. El porcentaje cuenta el peso de las tareas aprobadas. En vigilancia puedes indicar un archivo Markdown con casillas de avance y un comando de comprobación opcional.

Las capturas de diagnóstico disponen de un directorio efímero. El historial de cada turno de desarrollo o corrección avisa cuando su checkpoint incorpora imágenes. [Capturas y checkpoints](docs/architecture/orchestration.md#imágenes-versionadas-por-checkpoint).

## Pausa y recuperación

| Situación | Qué esperar |
| --- | --- |
| Vas a apagar NInfer | Pulsa **Pausar** y espera **En pausa**. Si estás generando la especificación, usa **Detener** en la ficha |
| El motor local está desconectado | La cola local espera. Al recuperar la conexión, el trabajo en cola puede arrancar solo. Los proyectos pausados siguen en pausa |
| Se reinicia Custodia o el equipo | Custodia recupera la cola y comprueba el último checkpoint. Intenta retomar la sesión si conserva su identificador |
| El agente no entrega o falla una prueba | Custodia pide otra pasada, abre una sesión nueva si es necesario y aplica [rondas de recuperación](docs/architecture/recovery.md#recuperación) |
| Se bloquea una tarea | En SDD pueden avanzar las tareas independientes. Un plan manual espera a resolver la tarea pendiente |
| Claude Code o Codex agota su cuota de documentación | Custodia programa otro intento. Puedes cambiar de agente desde la ficha |

**Pausar** cierra la conexión con el motor y deja terminar el guardado. El motor controla cuándo libera los recursos. Para continuar, pulsa **Reanudar**. Consulta [Interrupciones y reinicios](docs/architecture/recovery.md#interrupciones-y-reinicios) antes de detener el servicio.

## Seguridad

El panel escucha en `127.0.0.1`. Mantén el acceso en el equipo local. **Claude Code y Codex son opcionales**. Si los eliges para documentar o resolver bloqueos, pueden enviar contenido del proyecto a su proveedor y consumir cuota de tu cuenta.

- El agente trabaja en `/work` y dispone de una carpeta técnica por proyecto y función. Ve `.git` en solo lectura. Custodia hace los commits.
- Al usar Claude Code o Codex, los archivos de configuración seleccionados se montan en solo lectura. Los agentes pueden renovar credenciales de tu cuenta.
- Todos los agentes salen a Internet por el proxy, incluido el modelo local, y ese acceso no se puede desactivar. Las comprobaciones independientes no tienen red.
- El proxy restringe los destinos y permite enviar contenido a sitios públicos. Mantén los secretos fuera del proyecto, incluidos los archivos ignorados por Git. Los registros también pueden contener datos sensibles.

Consulta [Entorno de los agentes](docs/reference/agent-environment.md) para conocer los permisos, la red y los límites del aislamiento.

## Panel

- **Resumen** reúne el avance verificado, los tokens y los medidores de Prefill y Decode del proyecto en pantalla, y permite pausarlo o reanudarlo. **En pantalla** elige el proyecto. Los avisos llevan a lo que está bloqueado. Pulsa los medidores para abrir **Telemetría**.
- **Motor local** muestra el modelo, el proveedor, el razonamiento configurado, el contexto, la salida máxima y las sesiones en curso.
- **Proyectos** muestra el progreso y las velocidades. La ficha empieza por las tareas en curso y bloqueadas, sigue con las pendientes y las aprobadas, y tiene un buscador. También incluye la sesión en vivo, los tiempos, los tokens, el último checkpoint y el historial. En planes manuales y SDD, **Seguimiento** añade la productividad, el coste por aprobación y la cobertura de las mediciones.
- **Cola de trabajo** permite cambiar el orden y la prioridad, consultar reintentos y pausar proyectos.
- **Telemetría** muestra el historial del motor, las sesiones activas, el consumo y las medias y picos por proyecto. Un guion indica que falta la medición.
- **Actividad** agrupa los eventos por día. El filtro **Errores** y el de proyecto permiten localizar un fallo. Consulta los [registros locales](docs/guides/troubleshooting.md#diagnóstico) para más detalles.
- **Configuración → Inferencia local → Razonamiento** se aplica al iniciar o retomar una sesión local. Con **Predeterminado del motor**, Custodia deja intacto el razonamiento de la petición. Los niveles compatibles dependen del modelo y del servidor.
- En **Configuración** también puedes ajustar los proyectos simultáneos, la política ante bloqueos y el supervisor de escalado.

### Razonamiento adaptativo

Para activarlo, elige **Configuración → Inferencia local → Razonamiento → Adaptativo** y guarda. Con un perfil completo, las tareas de peso 1–2 empiezan en **Bajo**. El peso 3–4, el trabajo visual, la QA ordinaria y el primer fallo o rechazo piden al menos **Alto**. El peso 5 o superior, la auditoría final, dos fallos o dos rechazos piden **Muy alto**. En **Ver sesión** puedes consultar el nivel solicitado y el motivo. En la página del proyecto, **Seguimiento → Coste por nivel solicitado** muestra los intentos, el tiempo, los tokens, los rechazos y el peso aprobado por hora activa de cada nivel. Son cifras observadas: no prueban que un nivel sea mejor.

Si el servidor mide el razonamiento en directo, Custodia puede detener una generación prolongada sin acciones y guardar el avance una vez por tarea. La [guía de operación](docs/architecture/reasoning.md#razonamiento-del-modelo-local) explica los umbrales y qué ocurre cuando falta la medición. Para salir del modo, guarda un nivel fijo o **Predeterminado del motor**. El cambio se aplica al siguiente intento.

## Comandos

Los ejemplos usan `custodia` en el `PATH`. Desde el repositorio puedes sustituirlo por `./custodia`. La instalación opcional con `./custodia install` crea el enlace en `~/.local/bin` y arranca el servicio de usuario de systemd. Cierra primero el proceso en primer plano con `Ctrl+C`.

Para añadir, poner en cola o pausar un proyecto, el panel debe estar en marcha. Sustituye `RUTA` por la ruta absoluta del proyecto e `ID` por el identificador que devuelve el alta. Las rutas de proyecto relativas se resuelven desde la raíz de proyectos. Ejecuta el ejemplo del plan desde la carpeta de Custodia para que se encuentre el archivo JSON.

| Orden | Qué hace |
| --- | --- |
| `custodia` o `custodia start` | Muestra la dirección del panel si ya responde o lo inicia en segundo plano con systemd de usuario |
| `custodia serve` | Ejecuta el panel en primer plano |
| `custodia install` / `custodia uninstall` | Instala o retira el servicio de usuario y su enlace. Los datos se conservan |
| `custodia status` | Comprueba si el panel responde |
| `custodia update --check` | Consulta la rama `main` de GitHub sin cambiar los archivos de la instalación ni reiniciar el panel |
| `custodia update` | [Actualiza Custodia](docs/operations/service-management.md#actualizar-custodia) desde `main` y reinicia el servicio de usuario si estaba activo y se aplicaron cambios |
| `custodia restart` / `custodia stop` | Reinicia o detiene el servicio de usuario |
| `custodia add RUTA --mode spec --agent opencode --prompt "Crea un conversor de duraciones"` | Añade el proyecto y encola la documentación local. También se admite `claude` o `codex` |
| `custodia add RUTA --mode spec` | Importa una especificación válida que ya existe en la carpeta. `adopt` es un alias de `add` |
| `custodia add RUTA --mode watch --goal "Sigue AGENTS.md y el plan" --progress docs/TODO.md` | Vigila el proyecto y lee las casillas del archivo de progreso opcional |
| `custodia add RUTA --mode plan --goal "Convierte segundos a una duración" --check "python3 -m unittest discover -v" --plan docs/plan-ejemplo.json` | Añade un proyecto con plan manual |
| `custodia queue ID` / `custodia pause ID` | Encola la implementación o solicita su pausa |
| `custodia display` | Prepara la pantalla virtual Xvfb para navegadores con WebGL |
| `custodia doctor` | Busca los ejecutables y comprueba el motor configurado |
| `custodia test` | Ejecuta las pruebas automáticas sin requerir inferencia real |
| `custodia live` / `custodia live-queue` | Pruebas opcionales con el [motor real](docs/development/testing.md#pruebas-con-inferencia-real). Requieren el panel detenido y un motor libre con métricas de ocupación |

En una carpeta existente con archivos y sin Git, `--init` autoriza la creación del repositorio. En un repositorio con cambios pendientes, `--baseline` autoriza guardarlos en un commit de partida.

Para actualizar, espera a que terminen las sesiones y deja limpio el clon oficial de Custodia en la rama `main`. Si usas `custodia serve`, ciérralo con `Ctrl+C` y vuelve a abrirlo después. Si tu versión aún no reconoce `update`, detén el panel y ejecuta una vez `git pull --ff-only origin main` en la carpeta de Custodia.

## Pruebas y contribuciones

Ejecuta `./custodia test` con OpenCode y Bubblewrap disponibles. Las pruebas utilizan repositorios temporales y un modelo simulado. Puedes ejecutarlas con el motor local apagado. En Ubuntu, `./custodia display` prepara Xvfb para la prueba opcional de pantalla virtual.

Antes de proponer un cambio, lee [Cómo contribuir](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) y la [constitución del proyecto](specs/constitution.md). Si informas de un error, incluye la versión, los pasos para reproducirlo y el resultado esperado. Evita adjuntar archivos de `.local/`, configuraciones personales, claves o registros completos. Para una vulnerabilidad, sigue la [política de seguridad](SECURITY.md). Quien participe acepta el [código de conducta](CODE_OF_CONDUCT.md).

## Documentación

- [Índice de docs/](docs/README.md) organiza la documentación por responsabilidades: arquitectura, guías, referencia, operación, integraciones, desarrollo y decisiones de arquitectura.
- [Copias de seguridad y traslado](docs/operations/backup-and-restore.md#copias-de-seguridad-y-traslado) describe qué guardar y cómo comprobar la restauración.
- [Contrato SDD](docs/reference/managed-sdd-contract.md) contiene el ejemplo de manifiesto y las reglas de validación.
- [Entorno](docs/reference/agent-environment.md) detalla qué ve y qué puede hacer cada agente.
- [Registro de validación](docs/development/validation.md) recoge las pruebas y sus límites.
- [Registro de cambios](CHANGELOG.md) resume el historial de Git de Custodia.

## Licencia

Custodia se distribuye bajo la [licencia MIT](LICENSE).
