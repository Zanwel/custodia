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
| VI. Verificación independiente | Las tareas nuevas y `AUDIT` pasan por comprobación y QA. Solo el plan previo de una carpeta adoptada admite trabajo ya hecho, como en la importación actual |
| VII. Compatibilidad | `custodia-sdd/1` no cambia. Campos y acciones nuevos y opcionales |
| VIII. Calidad y pruebas | Pruebas por criterio y recorrido en navegador en cuatro anchos y dos idiomas |
| IX. Trazabilidad | Requisitos, criterios y tareas enlazados |
| X. Autonomía controlada | X.3: la implementación queda en pausa tras documentar |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/authoring.py` (nuevo) | `survey`, `baseline`, `authoring_prompt`, `review_prompt`, `problems` y `assumptions` |
| `core/spec.py` | Sale `authoring_prompt`. `sections` acepta `fences`. `context` lo usa. Función `budget`. `tasks` no cambia |
| `core/office.py` | `create`, `inspect`, `import_spec`, `queue_docs`, `project_action`, `document`, `finish_docs`, `execute`, `progress`, `make_tasks` y las funciones nuevas `extend` y `discard` |
| `web/app.js`, `web/style.css` | Asistente, ficha, hitos, ayuda y traducciones |
| `tests/test_authoring.py` (nuevo), `tests/test_core.py`, `tests/test_audit.py`, `tests/panel_creation.py` y `.cjs` (nuevos), `.github/workflows/suite.yml` | Pruebas de cada criterio |
| `docs/`, ambos README | Textos de FR-019 |

## Diseño propuesto

### 1. Mapa del repositorio (`survey`)

`survey(work)` lee `git ls-files -z` y clasifica las rutas sin abrir su contenido, salvo `package.json` en la raíz.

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

Se examinan como máximo 20.000 rutas. `plain(texto, límite)` sustituye los caracteres de control y las comillas invertidas y recorta cada dato. Las extensiones de datos y recursos (`.json`, `.md`, `.png`, `.yml`…) no cuentan como código. `.html`, `.css`, `.sql`, `.sh` y `.gd` sí.

### 2. Plan previo (`baseline`)

`baseline(work, tasks=None)` devuelve `None` sin un manifiesto válido. Con `tasks`, las del proyecto gestionado, el estado procede de ellas. Sin `tasks`, una tarea consta como completada si el manifiesto declara `"done": true`. Las huellas se calculan con el repositorio tal como está al empezar, para comparar solo lo que cambie el agente.

### 3. Encargo (`authoring_prompt`)

Firma: `authoring_prompt(p, conf, agent, *, survey=None, errors=(), images=False, review=False)`. Lee `p["name"]` y `p["doc"]`. Orden de los apartados:

1. Papel y objetivo. En una ampliación: estudiar primero el código, escribir solo documentación y no tocar el producto.
2. `PETICIÓN DEL USUARIO` y un apartado por indicación: `TECNOLOGÍAS Y PLATAFORMAS`, `IMPRESCINDIBLE PARA DARLO POR TERMINADO`, `LÍMITES` y `ESTILO Y REFERENCIAS`. Las instrucciones adicionales, después.
3. `QUIÉN LO IMPLEMENTARÁ`: modelo, ventana, salida, imágenes, sesión nueva por tarea, texto exacto que recibe y su límite (`spec.budget`), herramientas, red, comprobación en una copia sin red con un máximo de 4 horas y de 60 minutos sin salida, y revisión independiente.
4. `REPOSITORIO ACTUAL`, si hay código, delimitado como datos y no como instrucciones, y el procedimiento de estudio: leer las instrucciones del proyecto, localizar los puntos de cambio con rutas y símbolos reales, y ejecutar las pruebas actuales sobre una copia en `/tmp`.
5. `PLAN EXISTENTE`, si hay plan previo: tareas con estado, identificadores libres y reglas. Una funcionalidad que cambia un requisito cumplido crea otro que declara a cuál sustituye.
6. `DECISIONES QUE DEBES CERRAR`: nombres, rutas, firmas, tipos, unidades, formatos, valores por defecto, límites, mensajes, estados vacío, de carga y de error, controles, medidas, colores, bibliotecas con versión, persistencia y rendimiento. El agente elige y anota en `## Supuestos` lo que el usuario no pidió de forma expresa.
7. `ARCHIVOS DEL CONTRATO`, con el manifiesto de ejemplo (`spec.SCHEMA`), y `FORMATO DE CADA TAREA` con los siete apartados y el ejemplo `TASK_EXAMPLE`, que corresponde a T001 de ese manifiesto.
8. `REGLAS DEL PLAN`: las actuales, con peso de 1 a 5, `files`, `check` y `milestone` obligatorios, una extensión orientativa de 30 a 120 líneas por tarea y sin copiar la implementación completa.
9. Recursos gráficos, comprobación final y, si procede, errores o repaso.

La red del agente se indica como establece SPEC-027.

### 4. Comprobación (`problems`)

`problems(work, p, conf)` devuelve `(errores, avisos, manifiesto)`:

1. Llama a `spec.validate`.
2. Añade los archivos ajenos: `git status --porcelain=v1 -z --untracked-files=all --no-renames`. Se admiten `AGENTS.md`, `spec/custodia.json`, `spec/**/*.md`, los archivos nuevos bajo `assets/` o declarados en `assets` y, solo en un proyecto nuevo, `README.md` y `.gitignore`. El mensaje pide devolver cada archivo a su contenido de `HEAD` o borrarlo si es nuevo.
3. Si no hay errores, añade los [huecos detectables](spec.md#huecos-detectables) y la conservación de las tareas completadas de `base`.

Para las expresiones abiertas se recorren `requirements.md`, `architecture.md` y `tasks.md` línea a línea con el identificador de su sección, y se omiten los bloques de código, el código en línea y el texto entre comillas. Se omiten las secciones del plan previo. `overview.md`, `testing.md` y `design.md` solo se comprueban sin plan previo. El mensaje cita archivo, línea y expresión.

### 5. Dos pasadas (`document` y `finish_docs`)

| Situación | Mensaje | Sesión |
| --- | --- | --- |
| Primera pasada, o cambio de agente | Encargo completo | Nueva |
| Hay errores | Lista de errores e instrucciones pendientes | La guardada, o nueva con el encargo y los errores |
| Repaso | `review_prompt` e instrucciones pendientes | La guardada, o nueva con el encargo y el repaso |

- Primera pasada válida: `doc.review = "pending"`, estado `queued`, sin errores ni commit. Si el resultado fue `LIMIT`, se programa la espera de cuota. No consume intento.
- Repaso con resultado `OK` y sin problemas: `checkpoint`, `import_spec`, `review = "done"`, `summary` y `assumptions`.
- Repaso con problemas o con resultado distinto de `OK`: las reglas actuales de errores, cuota, reintento y ocho intentos. `review` sigue en `pending`.
- `queue_docs` con instrucciones adicionales conserva `review`: las instrucciones se incluyen en el mensaje siguiente.

`review_prompt` pide ejecutar mentalmente cada tarea con solo su texto y el de las secciones citadas, anotar cada pregunta y resolverla en el documento, contrastar rutas y símbolos con el repositorio, comprobar que cada `check` falla antes y puede pasar después, y repasar la petición frase a frase. Prohíbe añadir alcance.

### 6. Alta y ampliación

- `create`: tras `prepare` o `copy_from`, si hay agente, asigna `kind = "feature"` si `survey(path)["code"]` es mayor que cero y `new` en otro caso, y `base` y `adopt` si hay plan previo.
- `extend(p, d)`: valida agente y textos, llama a `prepare` (que exige un árbol limpio o `baseline`), actualiza `p["head"]`, crea el `doc` nuevo con `kind = "feature"` y `previous`, pasa a `stage = "docs"` y encola salvo `start` falso. Las comprobaciones que pueden fallar se hacen antes de modificar `p`.
- `finish_docs` al importar una ampliación: si el modo no era `spec`, cambia a `spec` y vacía las tareas antes de `import_spec`, y los recupera si falla. Un proyecto bloqueado pasa a pausa.
- `discard(p)`: con el repositorio reservado, `git stash push --include-untracked` si el árbol no está limpio, `stage = "build"` y `doc = previous.doc`, o sin `doc` si no había.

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
- Corte entre el commit y la importación: el proyecto conserva `head` anterior y `review = "pending"`. La siguiente sesión repasa de nuevo, el árbol está limpio y `checkpoint` devuelve el commit existente. Por eso `problems` compara con el árbol de trabajo y no con `p["head"]`.
- `discard` repetido se rechaza porque `previous` ya no existe. Si falla `git stash`, el proyecto no cambia.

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
