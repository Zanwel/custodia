# Revisión · SPEC-033

## Ronda 1 · 2026-12-23

- Especificación: SPEC-033
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/`
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/033-lectura-de-capturas/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/009-capturas/spec.md`, `specs/025-comprobaciones-largas/spec.md`, `specs/032-revision-antes-de-comprobar/plan.md`, `core/sandbox.py`, `core/office.py`, `tests/test_transport.py` y la documentación de `docs/` que menciona las capturas
- Commit revisado: 6bca5cb76ede

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `6bca5cb76ede` y árbol limpio |
| Suite completa, repartida por módulos en procesos paralelos | 27 módulos, 736 pruebas, 0 fallos |
| Sesión real de OpenCode 2.6.6 en Bubblewrap, con modelo simulado y las tres reglas del plan añadidas en memoria a `sandbox.profile` | `read`, `glob` y `grep` funcionan en la carpeta y en subcarpetas, y las dos imágenes leídas llegan al modelo. Con el perfil actual, las mismas llamadas se deniegan. AC-001 es viable |
| Escritura en la carpeta con `write` y `edit`: archivo nuevo, existente, ruta relativa, ruta con `..` y enlace dentro de la carpeta | Todas denegadas con `Permission denied: edit`. Escribir y editar en `/work` funciona. AC-002 es viable |
| Rutas vecinas: otro archivo de `/tmp`, carpeta con el mismo prefijo, `..`, directorio personal, `glob` y `grep` en `/tmp`, y patrones de `glob` con `..` o absolutos | Denegadas, o sin resultados en el caso de los patrones |
| La misma sesión con un identificador de modelo que recibe `patch` en lugar de `write` y `edit` | Añadir, modificar, borrar y mover hacia la carpeta se deniega. `patch` funciona en `/work` |
| Sesión creada con el perfil actual y continuada con el nuevo | La misma sesión lee la captura tras la continuación. Confirma el apartado Recuperación del plan |
| `shell` con los dos perfiles | Lee y escribe por ruta absoluta en `/tmp` y en la carpeta con ambos. El uso como directorio de trabajo cambia (R1-03) |
| Enlaces simbólicos | `read` sigue los de la carpeta, como declara la especificación. Los creados en `/work` se tratan en R1-04 |
| Documentación de permisos de OpenCode citada en `spec.md` | El enlace responde. Confirma que se aplica la última regla que coincide y que `write`, `edit` y `patch` usan la acción `edit` |
| Llamadas a `brief` y `nudge` | `Office.execute` es la única de producción y dispone de la configuración. El parámetro nuevo de `nudge` es viable |
| Trazabilidad y Definition of Ready | 6 requisitos y 4 criterios, todos con tarea. Autorización de III.7 registrada con fecha y límite. Riesgos y constitución evaluados |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `specs/033-lectura-de-capturas/tasks.md:15` | SPEC-033-FR-005 | `docs/development/testing.md:73` afirma que la prueba de transporte verifica la lectura de «la copia auxiliar de QA». La tarea cambia esa prueba y retira la copia, pero ni el plan ni la tarea incluyen ese documento, que quedaría obsoleto | Actualizar `docs/development/testing.md` en T001 y añadirlo a sus archivos |
| R1-02 | MEDIUM | `specs/033-lectura-de-capturas/plan.md:130` | SPEC-033-FR-003 | La mitigación del riesgo de examinar demasiadas imágenes dice que el encargo se limita a las capturas necesarias para el criterio. El texto diseñado en `plan.md:49`, «Examínalas con read en /tmp/custodia-capturas», no contiene ese límite y se añade a todas las fases. Ningún criterio lo comprueba | Incluir el límite en el texto de `screenshot_order` y comprobarlo en la prueba de AC-003 |
| R1-03 | LOW | `specs/033-lectura-de-capturas/plan.md:89` | SPEC-033-FR-002 | La superficie descrita se limita a `read`, `glob` y `grep`. La regla `external_directory` también permite que `shell` use la carpeta como directorio de trabajo, que hoy se deniega. No concede datos ni escrituras nuevas, porque `shell` ya opera allí por ruta absoluta | Mencionar el efecto en el plan y en la documentación del aislamiento |
| R1-04 | LOW | `specs/033-lectura-de-capturas/spec.md:51` | SPEC-033-FR-002 | El requisito niega sin matices el resto de las rutas externas y la escritura en la carpeta. Un enlace simbólico creado en `/work` permite a `read` leer otro archivo de `/tmp`, y a `write` y `edit` escribir en la carpeta. Ya ocurre con el perfil actual y no supera lo que `shell` permite. Los casos límite solo describen los enlaces de dentro de la carpeta | Añadir ese caso límite y describir el límite en la documentación como propio de las rutas directas |
| R1-05 | LOW | `specs/033-lectura-de-capturas/spec.md:80` | SPEC-033-NFR-001 | AC-004 dice que en `core/sandbox.py` solo cambian `profile` y la constante. El plan también sustituye el literal de `isolated` por esa constante | Interpretar que el criterio incluye el uso de la constante en `isolated`, sin cambio de valor, o precisarlo |

Ningún hallazgo impide implementar. R1-01 y R1-02 se corrigen en T001 y se comprueban en su revisión. R1-03, R1-04 y R1-05 son precisiones que no alteran el diseño.

### Limitaciones

- No se contrastó la cifra de 17 lecturas denegadas de la última ejecución real: procede de datos privados que esta revisión no lee. No bloquea, porque la denegación se reprodujo con el perfil actual.
- La autorización de III.7 se comprobó como registro en las aclaraciones. El revisor no dispone de la propuesta original aceptada.
- Las reglas se probaron con un prototipo en memoria y con la versión instalada de OpenCode. No se usó inferencia real.
- El diseño de los encargos se evaluó sobre el código actual. SPEC-032, que cambia los mismos textos, está pendiente de aprobación e implementación.

- Veredicto: APPROVED

## Ronda 2 · 2026-12-23

- Especificación: SPEC-033
- Alcance: cambios de `spec.md`, `plan.md`, `tasks.md` y `analysis.md` desde 6bca5cb76ede, y estado de los hallazgos de la ronda 1
- Fecha: 2026-12-23
- Revisor: subagente de Claude Code, el mismo de la ronda 1
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/033-lectura-de-capturas/spec.md`, `plan.md`, `tasks.md` y `analysis.md`
- Commit revisado: 474b2c08f04a

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `474b2c08f04a` y árbol limpio |
| `git diff 6bca5cb HEAD` | Solo cambian cuatro artefactos de la especificación y se añade el informe de la ronda 1 |
| `python3 -m unittest tests.test_docs` | 58 pruebas, correcto. No se repitió la suite completa: no cambia código ni pruebas desde la ronda 1 |
| Sesión real de OpenCode 2.6.6 en Bubblewrap, con modelo simulado, para el caso límite nuevo de `shell` | Con el perfil actual se deniegan el parámetro de directorio de trabajo y `cd /tmp/custodia-capturas`. Se admiten `cd "$CUSTODIA_SCREENSHOTS_DIR"` y `cd` dentro de `sh -c`. Con las reglas del plan se admiten todas, y `cd /tmp` sigue denegado |
| Caso límite nuevo del enlace dentro de `/work` | Coincide con lo observado en la ronda 1 al leer y al escribir |

### Hallazgos

Estado de los hallazgos de la ronda 1:

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | `docs/development/testing.md` figura en el plan y en los archivos de T001 |
| R1-02 | Corregido | FR-003, AC-003 y el texto del plan limitan el examen a las capturas necesarias para el criterio |
| R1-03 | Corregido | El efecto sobre `shell` está en los casos límite y en Seguridad. Su redacción motiva R2-01 |
| R1-04 | Corregido | El enlace dentro de `/work` está en los casos límite y en Seguridad |
| R1-05 | Corregido | AC-004 incluye el uso de la constante en `isolated` con el mismo valor |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/033-lectura-de-capturas/spec.md:70` | SPEC-033-FR-002 | «Ya podía entrar en ella con `cd`» solo es cierto con la variable o dentro de otro intérprete. El perfil actual deniega `cd` con la ruta literal. La conclusión no cambia: `shell` ya leía y escribía allí por ruta absoluta | Precisar la frase, por ejemplo «Ya podía entrar con `cd "$CUSTODIA_SCREENSHOTS_DIR"`», y no trasladar la afirmación general a la documentación |

R2-01 no afecta a requisitos, criterios ni diseño, y no impide implementar.

### Limitaciones

- Se mantienen las de la ronda 1. Ninguna bloquea la aceptación.

- Veredicto: APPROVED
