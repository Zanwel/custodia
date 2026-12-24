# Panel

El panel es una página estática de `web/` que habla con `core/httpd.py` por HTTP en loopback. No usa dependencias ni servicios remotos. El servidor solo sirve `/`, `/index.html`, `/app.js`, `/style.css`, `/logo.svg` y `/costa.svg`. Cualquier otra ruta estática devuelve 404.

| Archivo | Responsabilidad |
| --- | --- |
| `web/index.html` | Estructura vacía: barra lateral, `main`, un diálogo, el aviso `#toast` y el aviso de pérdida de conexión `#offline` |
| `web/app.js` | Estado del cliente, rutas, vistas, formularios, traducción al inglés y llamadas a la API |
| `web/style.css` | Estilos, tema claro y oscuro y ajustes para pantallas estrechas |

## Vistas

La vista activa sale del fragmento de la URL (`#vista/id`). `route()` valida el nombre contra `pages` y usa `home` si no existe. `render()` compone el HTML de la vista y `swap()` solo lo sustituye si cambió.

| Fragmento | Función | Contenido |
| --- | --- | --- |
| `#home` | `home()` | Resumen: avisos, proyecto en pantalla con su control, motor local, cola y eventos recientes |
| `#folder` | `rows()` | Lista de todos los proyectos |
| `#detail/<id>` | `detail()` | Plan de trabajo con buscador, tareas, controles, estadísticas, último checkpoint y comando de validación |
| `#queue` | `queue()` | Orden de la cola, reintentos y botones para subir, bajar o dar prioridad |
| `#gauge` | `telemetryPage()` | Medidores de Prefill y Decode. Consulta [Telemetría](telemetry.md) |
| `#pulse` | `timeline()` | Registro de eventos por días, de 200 en 200, con filtros de errores y de proyecto |
| `#gear` | `settings()` | Motor local, razonamiento, carriles, supervisor de escalado y diagnóstico de agentes y herramientas |
| `#help` | `help()` | Guía de uso |

### Refresco

`swap()` conserva lo que el usuario tiene entre manos al sustituir el HTML: el control con el foco, el texto y el cursor del buscador y los desplegables que haya abierto o cerrado. `mark()` identifica el control por sus atributos (`data-do`, `data-id`, `data-task`, `data-at`, `name`) y `folds` recuerda cada `details` con `data-key`. Un desplegable que no se ha tocado sigue el valor de la plantilla. Un campo o un desplegable nuevo necesita uno de esos atributos. Si el control queda oculto, por ejemplo una tarea recién aprobada, el foco pasa a su desplegable.

`turns()` separa los proyectos con sesión de los que esperan. La usan la vista de la cola y el contador del menú, para que coincidan.

Solo dos casos aplazan la vista: el formulario de Configuración con cambios sin guardar o un campo enfocado, y una composición de texto a medias, como la de un acento. Si la vista se sustituye por otro motivo, como cambiar el tema o el idioma, `refill()` recupera los cambios sin guardar.

### Plan de trabajo

`taskGroups()` ordena las tareas: en curso y bloqueadas, pendientes agrupadas por hito y aprobadas en desplegables. `sift()` aplica la búsqueda, el filtro y el límite de 40 pendientes ocultando filas, sin volver a componer la vista. Los desplegables empiezan abiertos y al pulsar **Todas** se muestra el plan entero, sin ese límite. La búsqueda no distingue acentos ni mayúsculas y recorre también las aprobadas.

### Accesibilidad

El texto alcanza un contraste de 4,5:1 y el contorno del foco, de 3:1, en los dos temas. Lo comprueba [`panel_overview.cjs`](../../tests/panel_overview.cjs) sobre los píxeles de cada vista. El primer elemento enfocable es un enlace para saltar al contenido.

### Proyecto en pantalla

`onScreen()` decide qué proyecto muestra Resumen, en este orden: el elegido en **En pantalla**, que se guarda en `custodia.home` del navegador; el último sobre el que se actuó desde la tarjeta, hasta recargar; y el que tiene actividad. El selector está en la cabecera, que se compara aparte de la vista, así que no detiene el refresco.

`mainAction(p)` devuelve la acción de control que corresponde al estado, con la misma etiqueta en Resumen, la ficha y la cola.

| Estado | Acción |
| --- | --- |
| En cola o en ejecución | **Pausar** |
| En pausa, si el usuario ya puso en cola el plan actual | **Reanudar** |
| En pausa, si no lo hizo | **Poner en cola** |
| Bloqueado | **Reintentar** |
| Documentación en curso, en borrador o fallida | **Detener**, **Documentar** o **Volver a documentar** |
| Supervisor externo | **Lanzar supervisor** o **Detener supervisor** |
| Pausándose, deteniéndose o completado | Ninguna. La ficha permite volver a lanzar un supervisor externo que ha terminado |

`alerts()` muestra un aviso por cada proyecto bloqueado, por cada documentación fallida y por el motor sin conexión si algún trabajo en cola lo necesita.

### Seguimiento

En un proyecto manual o SDD, **Seguimiento** muestra el periodo de productividad, las aprobaciones y su coste, la cobertura de tokens global y de QA y los tiempos por fase. El desglose dentro del agente se muestra cuando todos los turnos de esa fase tienen medición completa. Un guion indica una base insuficiente para el dato. La vista usa los cierres publicados en la [API de estado](../reference/api.md#get-apistate).

El alta y la ampliación usan un asistente de tres pasos (`openWizard`) en un único formulario. Cada bloque declara en `data-when` cuándo se ve. Lo oculto se deshabilita, así que no se envía ni se valida. `submitWizard` avanza de paso o envía la acción `create` o `extend`, y `examine` consulta la carpeta con `inspect` antes de salir del segundo paso.

Las demás ventanas modales (`editor`, `inspect`, `session`) cubren la edición de tareas, la elección de agente para documentar, el detalle de una tarea y el visor de sesión en solo lectura. Con anchos de 960 px o menos la barra lateral se oculta y se abre con el botón de menú (`data-do="menu"`), que alterna la clase `navopen`.

El cliente consulta tres rutas por sondeo y se detiene mientras la pestaña está oculta.

| Intervalo | Ruta | Para qué |
| --- | --- | --- |
| 3,5 s | `GET /api/state` | Estado completo. Con un diálogo abierto el sondeo se pausa. El [refresco](#refresco) conserva el foco y el texto |
| 1 s | `GET /api/telemetry` | Medidores, solo si hay medidores en pantalla |
| 1,1 s | `GET /api/session?id=<proyecto>` | Visor de sesión abierto |

`GET /api/ping` lo usa el actualizador (`core/update.py`) y no el panel.

## Flujo de una acción

Cada botón con `data-do` lo atiende un único manejador de clic en `web/app.js`. Los formularios usan el evento `submit`. Las acciones que cambian el estado terminan en `action()`, que llama a `request('action', datos)`.

```mermaid
sequenceDiagram
    autonumber
    participant U as Persona
    participant A as web/app.js
    participant H as core/httpd.py<br/>Handler
    participant O as core/office.py<br/>Office.change

    U->>A: clic en data-do o envío de formulario
    A->>A: action(datos) y request('action')
    A->>H: POST /api/action con X-Custodia y JSON
    H->>H: valid(True) comprueba Host, Sec-Fetch-Site, Origin, token y tipo
    alt rechazo
        H-->>A: 403 sin cuerpo útil
    else tamaño fuera de 1 a 1.800.000 bytes
        H-->>A: 413
    else válida
        H->>O: change(datos)
        O->>O: bloqueo mu, validación de proyecto, ruta y valores
        O->>O: persist() y wake.set()
        O-->>H: resultado o Fault
        H-->>A: 200 con result, 400 con error, 409 o 500
    end
    A->>A: refresh(true) y toast
    A-->>U: vista actualizada
```

### Validaciones en el servidor

`Handler.valid` se aplica a todas las peticiones. La escritura añade dos condiciones.

| Comprobación | Peticiones | Qué rechaza |
| --- | --- | --- |
| `Host` | Todas | Cualquier valor distinto de `127.0.0.1:<puerto>` o `localhost:<puerto>`. Frena la reasignación de DNS |
| `Sec-Fetch-Site` | Todas | Cualquier valor que no sea `none` o `same-origin`, cuando el navegador lo envía |
| `Origin` | Todas | Cualquier origen distinto de `http://<host>`, cuando existe |
| `X-Custodia` | `POST` | Un token distinto del generado al arrancar el proceso. Se compara con `secrets.compare_digest` |
| `Content-Type` | `POST` | Todo lo que no sea `application/json`, de modo que un formulario cruzado no puede enviar la petición |
| Ruta | `POST` | Todo lo que no sea `/api/action` |
| Tamaño | `POST` | Cuerpos vacíos o de más de 1.800.000 bytes |

El token se genera con `secrets.token_urlsafe(32)` al crear `LocalServer`. No figura en `index.html` ni en ningún archivo estático. El cliente lo recibe en el campo `token` de la respuesta de `GET /api/state` y lo envía en cada escritura. Esa respuesta pasa antes por `valid()`, por lo que otro origen no puede leerla desde un navegador.

El servidor escucha en `127.0.0.1`. Cualquier proceso del mismo equipo que use un `Host` válido puede leer `/api/state` y obtener el token. El panel no autentica a las personas ni a los procesos locales. Consulta [Sandbox y seguridad](sandbox-and-security.md#límites-de-confianza) para el alcance de esta frontera.

Una vez dentro, `Office.change` valida cada acción por su cuenta.

| Elemento | Dónde | Control |
| --- | --- | --- |
| Proyecto | `Office.project_action` | Busca el identificador en la lista propia. Si no existe, rechaza la acción |
| Carpeta | `safe_folder` | Ruta absoluta, real, sin enlaces ni carpetas ocultas, dentro de las raíces permitidas y fuera de Custodia y de otros proyectos |
| Origen de importación | `Office.allowed_sources` | Solo repositorios Git de la raíz de proyectos que no son enlaces ni están gestionados |
| Agente | `Office.documenter` | Solo `claude`, `codex` u `opencode`, y disponible en el equipo |
| Texto libre | `text` y `optional` | Longitudes máximas por campo |
| Ajustes | `validate` y `configured` en `core/common.py` | Rangos y listas cerradas. Una configuración que cambió mientras se editaba se rechaza |
| Sesión en curso | `Office.project_action` | Impide retirar, recargar, documentar, ampliar, editar o cambiar la pantalla de un proyecto con una sesión activa |

Los errores de `Fault` llegan al usuario con su mensaje. Los demás errores devuelven un texto genérico y el detalle queda en el registro local.

## Texto dinámico

El HTML se compone con cadenas. Los datos que vienen del estado, de un agente o de un archivo del proyecto pasan por `esc()` antes de entrar en esas cadenas. La función escapa `&`, `<`, `>`, `"` y `'`. Se aplica, entre otros, a nombres, rutas, errores, notas, mensajes del modelo en el visor de sesión y resultados de validación. Los textos fijos de la interfaz son literales de `app.js` y pasan por `t()` para elegir español o inglés. Los avisos y las lecturas de los medidores usan `textContent`.

Las respuestas del servidor llevan `Content-Security-Policy` con `default-src 'self'`, además de `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` y `Cache-Control: no-store`. La política admite estilos en línea (`style-src 'self' 'unsafe-inline'`) y no admite scripts en línea.
