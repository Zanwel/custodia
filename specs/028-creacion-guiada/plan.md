# Plan · SPEC-028

## Resumen técnico

1. Un módulo nuevo, `core/authoring.py`, reúne lo que Custodia dice al agente que documenta y lo que le exige: mapa del repositorio, encargo, repaso y comprobación de huecos.
2. `core/office.py` distingue proyecto nuevo y ampliación, añade `extend` y `discard`, y convierte la documentación en dos pasadas.
3. `core/spec.py` conserva el contrato y ajusta el texto que recibe el implementador.
4. `web/` sustituye el formulario de alta por un asistente de tres pasos y muestra hitos, supuestos y ampliaciones.

## Contexto arquitectónico

- `Office.create` construye el proyecto y su `doc`, y después `prepare` o `copy_from` dejan el repositorio con un commit.
- `Office.claim` reparte los turnos de documentación con `stage == "docs"` y estado `queued` o `invalid`, sin mirar el modo.
- `Office.document` se ejecuta sin el bloqueo `mu` y con el repositorio reservado. `Office.finish_docs` aplica el resultado con `mu`.
- `spec.fingerprints` decide qué aprobaciones conserva `import_spec`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Se revisa antes de implementar. Cada tarea cita requisitos y criterios |
| II. Simplicidad arquitectónica | Biblioteca estándar y panel sin compilación. El módulo nuevo separa el contrato (`core/spec.py`) de la autoría, que hoy comparten archivo |
| III. Seguridad y privacidad | Las acciones nuevas validan objeto, estado y campos. Los datos del repositorio se presentan como datos y se limpian. El panel escapa todo texto dinámico. No cambian permisos |
| IV. Aislamiento de proyectos | El mapa usa solo órdenes de lectura de Git con la función `git` actual, sin ganchos ni configuración del repositorio. No se ejecutan órdenes del proyecto fuera de Bubblewrap |
| V. Resiliencia e integridad | Estado persistido con reemplazo atómico en cada transición. Ver [Recuperación](#recuperación). No cambia el turno de inferencia |
| VI. Verificación independiente | Las tareas nuevas y `AUDIT` pasan por comprobación y QA. Ningún agente puede dar trabajo por hecho: solo se adoptan las marcas que ya tenía el manifiesto antes de la sesión, como en la importación actual |
| VII. Compatibilidad | `custodia-sdd/1` no cambia. Campos y acciones nuevos y opcionales |
| VIII. Calidad y pruebas | Pruebas por criterio y recorrido en navegador en cuatro anchos y dos idiomas |
| IX. Trazabilidad | Requisitos, criterios y tareas enlazados |
| X. Autonomía controlada | X.3: la implementación queda en pausa tras documentar |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/authoring.py` (nuevo) | `survey`, `baseline`, `authoring_prompt`, `review_prompt`, `deliver`, `problems`, `superseded` y `assumptions` |
| `core/spec.py` | Sale `authoring_prompt`. `sections` acepta `fences`. `context` lo usa. Función `budget`. `tasks` no cambia |
| `core/office.py` | `create`, `inspect`, `import_spec`, `queue_docs`, `project_action`, `document`, `finish_docs`, `execute`, `progress`, `make_tasks` y las funciones nuevas `extend` y `discard` |
| `web/app.js`, `web/style.css` | Asistente, ficha, hitos, ayuda y traducciones |
| `tests/test_authoring.py` (nuevo), `tests/test_core.py`, `tests/test_audit.py`, `tests/panel_creation.py` y `.cjs` (nuevos), `.github/workflows/suite.yml` | Pruebas de cada criterio |
| `docs/`, ambos README | Textos de FR-019 |

## Diseño propuesto

### 1. Mapa del repositorio (`survey`)

`survey(work)` parte de `git ls-files -z --cached --others --exclude-standard` o, sin Git, de un recorrido de hasta 20.000 archivos que no sigue enlaces ni entra en directorios ocultos, `node_modules`, `venv`, `target`, `build` ni `dist`. Clasifica las rutas sin abrir su contenido, salvo `package.json` en la raíz.

| Dato | Regla |
| --- | --- |
| `files`, `code` | Número de archivos versionados y de los que tienen una extensión de la tabla `LANGUAGES` |
| `languages` | Hasta 8 lenguajes por número de archivos |
| `folders` | Hasta 40 carpetas de uno o dos niveles con su número de archivos |
| `configs` | Hasta 20 archivos de configuración conocidos (`package.json`, `pyproject.toml`, `Cargo.toml`, `project.godot`, `CMakeLists.txt`, `Makefile`…) en cualquiera de los dos primeros niveles |
| `scripts` | Hasta 20 órdenes de `scripts` de `package.json`, recortadas a 160 caracteres |
| `tests` | Número de archivos de prueba y hasta 10 ejemplos |
| `docs` | Hasta 30 Markdown, primero `AGENTS.md`, `CLAUDE.md`, `README*` y `CONTRIBUTING*` |
| `largest` | Los 10 archivos de código con más bytes, con su tamaño |
| `commits` | Los 10 últimos asuntos |

`files`, `code` y `languages` cuentan todas las rutas. El resto del mapa usa las primeras 20.000. `plain(texto, límite)` sustituye los caracteres de control y las comillas invertidas y recorta cada dato. Las extensiones de datos y recursos (`.json`, `.md`, `.png`, `.yml`…) no cuentan como código. `.html`, `.css`, `.sql`, `.sh` y `.gd` sí.

### 2. Plan previo (`baseline`)

`baseline(work, tasks=None)` devuelve `None` sin un manifiesto válido. Con `tasks`, las del proyecto gestionado, el estado procede de ellas. Sin `tasks`, una tarea consta como completada si el manifiesto declara `"done": true`. En un proyecto gestionado, `extend` exige antes que la huella actual de cada tarea completada sea la guardada en `p.tasks`, que es la que compara `import_spec`. Así ambas comprobaciones coinciden. Si difieren o el manifiesto no es válido, rechaza la acción y pide **Releer especificación**, que aplica las reglas actuales.

### 3. Encargo (`authoring_prompt`)

Firma: `authoring_prompt(p, conf, agent, *, survey=None, errors=(), images=False, review=False)`. Lee `p["name"]` y `p["doc"]`. Orden de los apartados:

1. Papel y objetivo. En una ampliación: estudiar primero el código, escribir solo documentación y no tocar el producto.
2. `PETICIÓN DEL USUARIO` y un apartado por indicación: `TECNOLOGÍAS Y PLATAFORMAS`, `IMPRESCINDIBLE PARA DARLO POR TERMINADO`, `LÍMITES` y `ESTILO Y REFERENCIAS`. Las instrucciones adicionales, después.
3. `QUIÉN LO IMPLEMENTARÁ`: modelo, ventana, salida, imágenes, sesión nueva por tarea, texto exacto que recibe y su límite (`spec.budget`), herramientas, red, comprobación en una copia sin red con un máximo de 4 horas y de 60 minutos sin salida, y revisión independiente.
4. `REPOSITORIO ACTUAL`, si hay código, delimitado como datos y no como instrucciones, y el procedimiento de estudio: leer las instrucciones del proyecto, localizar los puntos de cambio con rutas y símbolos reales, y ejecutar las pruebas actuales sobre una copia en `/tmp`.
5. `PLAN EXISTENTE`, si hay plan previo: tareas con estado, identificadores libres y reglas. Una funcionalidad que cambia un requisito cumplido crea otro con la línea `Sustituye a: RF-xxx` en su sección, y sus tareas actualizan las pruebas del comportamiento anterior. En un plan manual, el apartado lista sus tareas, pide incluir las pendientes y reserva sus identificadores. No hay instrucción para marcar tareas como hechas.

   También en este apartado, o en el del repositorio si no hay plan: `AGENTS.md` y los Markdown existentes se amplían sin borrar su contenido.
6. `DECISIONES QUE DEBES CERRAR`: nombres, rutas, firmas, tipos, unidades, formatos, valores por defecto, límites, mensajes, estados vacío, de carga y de error, controles, medidas, colores, bibliotecas con versión, persistencia y rendimiento. El agente elige y anota en `## Supuestos` lo que el usuario no pidió de forma expresa.
7. `ARCHIVOS DEL CONTRATO`, con el manifiesto de ejemplo (`spec.SCHEMA`), y `FORMATO DE CADA TAREA` con los siete apartados y el ejemplo `TASK_EXAMPLE`, que corresponde a T001 de ese manifiesto.
8. `REGLAS DEL PLAN`: las actuales, con peso de 1 a 5, `files`, `check` y `milestone` obligatorios, una extensión orientativa de 30 a 120 líneas por tarea y sin copiar la implementación completa.
9. Recursos gráficos, comprobación final y, si procede, errores o repaso.

La red del agente se indica como establece SPEC-027.

`deliver(work, prompt)` devuelve el mismo texto si ocupa menos de 100.000 bytes en UTF-8. Si no, lo escribe en `/work/.custodia/encargo.md`, que Git excluye, con las mismas protecciones ante enlaces que las notas de tarea, y devuelve una orden de leerlo entero por partes y seguirlo. Cada problema de validación se recorta a 400 caracteres.

### 4. Comprobación (`problems`)

`problems(work, p, conf)` devuelve `(errores, avisos, manifiesto)`:

1. Llama a `spec.validate`.
2. Añade los archivos ajenos: `git status --porcelain=v1 -z --untracked-files=all --no-renames`. Se admiten `AGENTS.md`, `spec/custodia.json`, `spec/**/*.md`, los archivos nuevos bajo `assets/` o declarados en `assets` si su extensión es de imagen, fuente, audio o modelo 3D (`.txt` y `.md` solo bajo `assets/`, para licencias) y, solo en un proyecto nuevo, `README.md` y `.gitignore`. El mensaje pide devolver cada archivo a su contenido de `HEAD` o borrarlo si es nuevo.
3. Si no hay errores, añade los [huecos detectables](spec.md#huecos-detectables), la conservación de las tareas completadas de `base` y los identificadores reservados de `plan`.

`superseded(work, m)` devuelve `{antiguo: nuevo}` a partir de las líneas `Sustituye a:` de las secciones de requisitos.

Para las expresiones abiertas se recorren `requirements.md`, `architecture.md` y `tasks.md` línea a línea con el identificador de su sección, y se omiten los bloques de código, el código en línea y el texto entre comillas. Se omiten las secciones del plan previo. `overview.md`, `testing.md` y `design.md` solo se comprueban sin plan previo. El mensaje cita archivo, línea y expresión.

### 5. Dos pasadas (`document` y `finish_docs`)

`doc.errors` contiene solo problemas de la documentación. El motivo de un fallo de sesión queda en `doc.note` y en el historial.

El mensaje depende del estado al empezar:

| `doc.errors` | `doc.review` | Mensaje | Con sesión guardada | Sin ella o con otro agente |
| --- | --- | --- | --- | --- |
| Vacío | Ausente | Encargo | Sesión nueva con el encargo | Encargo |
| Con problemas | Cualquiera | Corrección | Lista de problemas | Encargo y lista de problemas |
| Vacío | `pending` | Repaso | `review_prompt` | Encargo y `review_prompt` |

Las instrucciones pendientes del usuario se añaden a cualquiera de ellos. El resultado se aplica así, una vez descartados `STOP` y `HALT`, que conservan las reglas actuales:

| Problemas al terminar | Mensaje enviado | Resultado de la sesión | Efecto |
| --- | --- | --- | --- |
| Sí | Cualquiera | Cualquiera | `errors` los guarda. Si era un repaso con `OK`, `review` pasa a `passed`. Reglas actuales de intentos, cuota y espera |
| No | Encargo o corrección, con `review` distinto de `passed` | Cualquiera | `review = "pending"` y a la cola. No consume intento. Con `LIMIT` o `RETRY` se programa la espera |
| No | Repaso | `OK` | `review = "passed"` e importación |
| No | Repaso | Otro | `review` sigue en `pending`. Consume intento, salvo `LIMIT`, y se programa la espera |
| No | Corrección, con `review = "passed"` | Cualquiera | Importación |

La importación hace, en este orden, `checkpoint`, `import_spec`, `summary` y `assumptions`. `document` hace el checkpoint solo cuando el efecto es importar. Si `import_spec` falla, `errors` guarda el motivo.

`queue_docs` con instrucciones adicionales devuelve `review` de `passed` a `pending`. Cambiar de agente no altera `review`.

`review_prompt` pide ejecutar mentalmente cada tarea con solo su texto y el de las secciones citadas, anotar cada pregunta y resolverla en el documento, contrastar rutas y símbolos con el repositorio, comprobar que cada `check` falla antes y puede pasar después, y repasar la petición frase a frase. Prohíbe añadir alcance. Exige validar el manifiesto con `python3 -m json.tool`, de modo que una sesión de OpenCode ejecuta al menos una orden y su recibo es válido.

### 6. Alta y ampliación

- `create`: tras `prepare` o `copy_from`, si hay agente, asigna `kind = "feature"` si `survey(path)["code"]` es mayor que cero y `new` en otro caso, y `base` y `adopt` si hay plan previo. `finish_docs` importa con `adopt` solo en ese caso, y `problems` ya ha garantizado que las únicas tareas marcadas son las de `base.marked`, que en una carpeta adoptada son las de `base.done`. En un proyecto gestionado, la importación ignora las marcas, como ahora.
- `extend(p, d)`: valida estado, agente, textos y plan previo, llama a `prepare` (que exige un árbol limpio o `baseline`), actualiza `p["head"]`, crea el `doc` nuevo con `kind = "feature"` y `previous`, pasa a `stage = "docs"` y encola salvo `start` falso. Las comprobaciones que pueden fallar se hacen antes de modificar `p`.
- Importación de una ampliación: si el modo no era `spec`, cambia a `spec`, guarda las completadas del plan manual en `history` y vacía las tareas antes de `import_spec`. Si falla, recupera el estado. Un proyecto bloqueado pasa a pausa.
- `import_spec`: si `doc.kind` es `feature`, aplica `superseded` a la fila de `AUDIT`: retira los requisitos sustituidos de su lista y sus referencias y añade «Sustituidos, no los exijas: RF-001 (por RF-004)». `spec.tasks` no cambia. Como depende solo de `doc.kind` y del repositorio, `reload` da el mismo resultado.
- `discard(p)`, con el repositorio reservado:
  1. Comprueba que `previous.head` es antecesor de `HEAD` y que los commits intermedios tienen el asunto de documentación o de cancelación de Custodia. Si no, rechaza la acción.
  2. Si el árbol no está limpio, `git stash push --include-untracked`.
  3. Si el árbol de `HEAD` no es el de `previous.head`, `git read-tree -m -u HEAD <previous.head>` y un commit «Custodia · ampliación cancelada». No reescribe historial.
  4. Actualiza `p["head"]`, `stage = "build"` y `doc = previous.doc`, o sin `doc` si no había.

### 7. Texto del implementador

- `spec.budget(window) = min(32000, max(9000, window * 2 // 5))`. `Office.execute` lo pasa a `spec.context`, que conserva su valor por defecto.
- `spec.sections(texto, fences=False)`: con `fences=True` ignora las líneas dentro de bloques ``` o ~~~. Lo usan `context` y `authoring`. `validate` y `fingerprints` conservan el valor por defecto.

### 8. Hitos

`make_tasks` conserva `milestone`. `import_spec` guarda `milestones`. `progress` añade un elemento por hito con tareas. El porcentaje usa la misma función que el del proyecto.

### 9. Panel

- Asistente de tres pasos (`Punto de partida`, `Encargo`, `Documentación`) en el mismo `<form>`. `Siguiente` valida solo los campos visibles, `Atrás` conserva lo escrito e Intro equivale a `Siguiente` hasta el último paso. Los puntos de partida secundarios terminan en el segundo paso.
- Ampliar: un selector con los proyectos gestionados (deshabilitados si no están detenidos) y **Otra carpeta…**, que muestra la ruta y su examen. Al avanzar se examina la carpeta y se muestran solo las casillas de Git que necesita.
- Tercer paso: agente, resumen de lo que recibirá, aviso del repaso y las casillas actuales de inicio y pantalla.
- Ficha: botón **Añadir funcionalidad** en proyectos detenidos, **Cancelar ampliación** con confirmación en la fase de documentación, hitos con barra y tareas agrupadas, tarjeta de documentación con tipo, recuentos y supuestos, y estado **Repasando**.

## Flujo de datos

```mermaid
flowchart LR
    W[Asistente] -->|create o extend| O[Office]
    O --> S[survey y baseline]
    S --> E[authoring_prompt]
    E --> A[Agente que documenta]
    A --> P{problems}
    P -- errores --> A
    P -- primera vez válida --> R[review_prompt] --> A
    P -- repaso válido --> I[checkpoint e import_spec]
    I --> Q[En pausa hasta que el usuario lo autorice]
```

## Interfaces y contratos

Descritos en [data-model.md](data-model.md).

## Archivos relevantes

- `core/stream.py`: `clean` limpia los textos de los agentes.
- `core/agents.py`: `run` recibe el encargo. No cambia.
- `docs/guides/spec-driven-development.md`: guía de uso.

## Dependencias

SPEC-027, porque el encargo da por hecho que el implementador tiene red. Ninguna dependencia externa.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Añadir campos al manifiesto para pasos, interfaces y pruebas | Cambia `custodia-sdd/1` y duplica en JSON lo que el implementador lee mejor en Markdown |
| Aplicar las reglas nuevas en `spec.validate` | Rompería la importación de especificaciones ya escritas |
| Repaso con otro proveedor | Exige dos cuentas y pierde el contexto de la primera sesión |
| Retirar del manifiesto el requisito sustituido o rebajar su prioridad | Cambia la huella de las tareas aprobadas que lo citan |
| Convertir las tareas de un plan manual en tareas del manifiesto | Obliga al agente a inventar requisitos para trabajo ya hecho, y a Custodia a dar por aprobada una tarea con otro criterio |
| Restaurar solo los archivos ajenos | Podría descartar un cambio que el usuario hizo durante la sesión |
| Una acción `document` que también amplíe | Mezcla reintentar la misma documentación con empezar otra, y sus condiciones son distintas |
| Copia separada del repositorio para documentar | Duplica repositorios grandes y complica la recuperación. La comprobación de archivos ajenos da la garantía necesaria |

## Estrategia de implementación

T001 y T002 en ese orden. T003 depende de la API de T002. T004 describe el resultado.

## Estrategia de pruebas

- `tests/test_authoring.py`: mapa, plan previo, encargo, huecos uno a uno, archivos ajenos, límite y bloques de código.
- En el mismo archivo, el ciclo de `Office` con agentes simulados: dos pasadas, ampliación, conservación de tareas, cancelación, cuota, reinicio y datos antiguos.
- `tests/panel_creation.py`: recorrido real del asistente en Chromium con agentes simulados.
- `./custodia test` completo y `node --check web/app.js`.

## Seguridad

- `extend` y `discard` pasan por las validaciones de `Handler.valid` y localizan el proyecto por identificador en la lista propia.
- Los nombres de archivos, órdenes y asuntos de commits son contenido no confiable: se limpian, se acotan y se delimitan en el encargo. Un agente de nube ya puede leerlos en `/work`.
- `problems` impide que la fase de documentación deje código del producto en un commit.

## Privacidad

El encargo no contiene la ruta del proyecto en el equipo ni datos de otros proyectos. El mapa no incluye el contenido de los archivos, salvo las órdenes de `package.json`.

## Rendimiento

El mapa ejecuta dos órdenes de Git y hasta 20.000 clasificaciones de rutas. El repaso añade una sesión del agente por documentación.

## Concurrencia

`extend` y `discard` se ejecutan con `mu` y toman el bloqueo del repositorio, como `create` y `reload`. El mapa se calcula en `document`, con el repositorio ya reservado.

## Persistencia

Campos opcionales de [data-model.md](data-model.md), guardados con el reemplazo atómico de `persist`.

## Recuperación

- Reinicio durante una pasada: el estado `running` vuelve a `queued`, como ahora, y `review` indica qué pasada toca.
- Corte entre el commit y la importación: el proyecto conserva `head` anterior y `review = "pending"`. La siguiente sesión repasa de nuevo y `checkpoint` guarda sus cambios o devuelve el commit existente. `problems` examina el árbol de trabajo, donde solo están los cambios de esa sesión. `discard` deshace el commit intermedio.
- Un corte durante `discard` deja `previous` guardado: al repetirlo, los pasos ya hechos no tienen efecto, porque el árbol está limpio y coincide con el inicial, y se completa el resto. Una vez terminado, otro `discard` se rechaza. Si falla una orden de Git, el proyecto conserva su estado y la acción puede repetirse.

## Compatibilidad

Descrita en [spec.md](spec.md#compatibilidad).

## Migraciones

Ninguna.

## Rollback

Volver a la versión anterior conserva los proyectos. Antes conviene terminar o cancelar las ampliaciones en curso.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Las reglas de detalle rechazan documentación buena y agotan los intentos | Mensajes con la corrección exacta, expresiones abiertas acotadas y exclusión de citas y código |
| La documentación crece demasiado para el modelo local | Límite por tarea comprobado y extensión orientativa en el encargo |
| El agente modifica una tarea aprobada | Comparación de huellas antes de importar |
| El usuario edita el repositorio durante la documentación | El agente recibe el aviso de archivo ajeno. Tras ocho intentos la documentación se detiene sin descartar nada |
