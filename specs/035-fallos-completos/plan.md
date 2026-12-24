# Plan · SPEC-035

## Resumen técnico

Un lector del registro que reconoce todas las pruebas fallidas, una nota que las conserva hasta la siguiente comprobación, una regla que evita repetir un resultado claro, una clase de error para los cortes por tiempo y textos nuevos en los encargos. Se añaden dos ajustes: la referencia del aviso de tamaño y un historial más largo que Actividad permite recorrer.

## Contexto arquitectónico

[Orquestación](../../docs/architecture/orchestration.md) describe la entrega, el reparto de las pruebas y el aviso de tamaño. [Vigilancia y recuperación](../../docs/architecture/recovery.md) describe los límites y las comprobaciones sin resultado.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Sigue esta especificación |
| II. Simplicidad arquitectónica | Biblioteca estándar. Amplía funciones existentes, sin configuración nueva |
| III. Seguridad y privacidad | El resumen pasa por `clean` y el panel lo escapa. El ensayo es sintético |
| IV. Aislamiento de proyectos | Sin cambios en Bubblewrap ni en los proyectos gestionados |
| V. Resiliencia e integridad | Se conservan los checkpoints, `check_first` y la recuperación |
| VI. Verificación independiente | La comprobación y QA siguen siendo obligatorias |
| VII. Compatibilidad | Sin campos ni contratos nuevos |
| VIII. Calidad y pruebas | Pruebas de regresión y ensayo con un modelo real |
| IX. Trazabilidad | Cada tarea cita requisitos y criterios |
| X. Autonomía controlada | Autorizada por el responsable el 2026-12-24 |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/stream.py` | `check_report` y `failure_list` sustituyen a `check_diagnostic` |
| `core/sandbox.py` | `Overrun`, `CheckFailed`, `CheckUnfinished`, `run`, `check`, `CHECK_IDLE` y `CHECK_CAP` |
| `core/office.py` | `check_delivery`, `finish`, `keep_failures`, `check_order`, `scope_order`, `brief`, `nudge`, `record` y constantes |
| `core/authoring.py` | El límite total sale de `CHECK_CAP` |
| `web/app.js` | «Mostrar más» en Actividad, con su texto en inglés |
| `tests/` | `test_check_report.py` nuevo, `test_review_first.py`, `test_qa_recovery.py`, `test_qa_copies.py`, `test_core.py`, `test_authoring.py`, `test_productivity.py`, `panel_overview.py` y `panel_overview.cjs` |
| `docs/` | Comportamiento, límites y resultado del ensayo |

## Diseño propuesto

### Resumen de fallos

1. `check_report(path, code)` devuelve `(resumen, pruebas)`. Recorre el registro completo por líneas de 8192 bytes, limpias y recortadas a 500 caracteres como hasta ahora. Quita la regla final ` ───` y prueba tres expresiones sobre la línea completa:

   | Herramienta | Encabezado, ya sin colores | Archivo | Lugar | Proyecto |
   | --- | --- | --- | --- | --- |
   | Playwright | `N) [proyecto] › ruta:línea:columna › título`, con el proyecto opcional | ruta | línea | el del corchete |
   | Vitest | `FAIL ruta > grupo > nombre` o `FAIL ruta [ ruta ]`. Si no coincide, las mismas formas con el proyecto delante de la ruta, entre barras o sin ellas y de 60 caracteres como máximo | ruta con extensión de JavaScript o TypeScript | `grupo > nombre`, o vacío si no se cargó el archivo | el que precede a la ruta, sin barras |
   | `unittest` | `FAIL: prueba (ubicación)`, `ERROR:` o `UNEXPECTED SUCCESS:`, porque también hace fallar la suite, con los parámetros de la subprueba al final | la ubicación, sin `.prueba` si termina así | prueba, que puede ser `setUpClass` | ninguno |

2. Cada prueba es una tupla `(archivo, lugar, proyecto, título)`. El título solo se usa en Playwright, para distinguir las que se crean en la misma línea. Se guardan 1000 como máximo, en orden y con hasta cuatro líneas de error cada una. Si aparecen más, el recuento lleva delante «al menos».
3. Una línea `N flaky` o `N interrupted` abre una lista de Playwright con una línea `[proyecto] › ruta:línea:columna › título` por prueba. Al terminar se retiran del resultado las pruebas del mismo archivo, línea y proyecto cuyo título es el de la lista o lo continúa con ` › `, porque el encabezado de un fallo añade el paso (`test.step`) en el que ocurrió. Cualquier otra línea cierra la lista. Sin lista final no se retira ninguna. Se guardan 1000 líneas de esas listas como máximo, aparte de las 1000 pruebas fallidas. Si hay más, alguna prueba inestable puede contar como fallida.
4. Las líneas de error de una prueba son las que empiezan como hasta ahora, salvo `Error Context`. Si dos encabezados son consecutivos, como hace Vitest cuando comparten el error, el primero toma el del siguiente.
5. El resumen es `Código 1 · Fallaron 35 pruebas · <primera> · <error>`, o `Código 1 · <primera> · <error>` si solo hay una. La primera conserva sus límites: 120 caracteres para el nombre y 150 para el error. Sin pruebas, son las últimas líneas, como hasta ahora.
6. `failure_list(pruebas)` devuelve una cadena vacía con menos de dos pruebas o una sola línea: `Corrige todas las que fallaron en la comprobación de Custodia: <archivo> · <lugares> [<proyectos>]; …`. Agrupa por archivo y, dentro de él, los lugares que fallaron en los mismos proyectos. Si no cabe en 1200 caracteres, recorta cada lugar a sus últimos 80, resume las listas de proyectos de más de 60 con el primero y `y N proyectos más`, y reparte el espacio: cada archivo dispone de 1200 entre el número de archivos, con un mínimo de 300, y termina con `y N más` si sobran lugares. Un archivo que no cabe no oculta los siguientes. Los que no caben se resumen con `y N archivos más`. Si el recuento es «al menos N», la línea termina en `; y más pruebas sin leer`, porque un relevo la conserva a ella y no al resumen. La frase inicial no cuenta en los 1200. El reparto descuenta los separadores y esos finales.
7. `CheckFailed(texto, pruebas=())` guarda los dos valores. Su mensaje es el texto más un salto de línea y la enumeración. Tras dos fallos, `check_delivery` compone `Comprobación inicial · <texto>`, `Repetición · <texto>` y una sola enumeración con la unión de las dos.

### Conservación de la enumeración

8. `finish` toma la línea de enumeración de la nota anterior antes de sustituirla. Si la tarea sigue en `DEV` o `FIX` y el resultado no es `OK`, `DONE`, `GATE` ni `QA_GATE`, la añade al final de la nota nueva si no la contiene. Una entrega o una comprobación nueva la sustituyen, y un rechazo de QA parte de una nota sin ella. El historial no la repite. `recover` la conserva igual al adoptar un checkpoint tras un reinicio.
9. `nudge` separa la enumeración de la nota. Recorta la nota a 1800 caracteres, como hasta ahora, y añade la enumeración entera en una línea propia después de la instrucción. Así llega también con `STOP` y `NOCHANGE`, cuyas instrucciones no citan la nota.

### Repetición y cortes

10. `sandbox.Overrun(Fault)` es el corte por `stagnant` o `total` en `run`, solo sin `reply`. `CheckUnfinished` lleva `overrun`, falso por defecto.
11. `check` añade al motivo de un `Overrun` la última línea no vacía del registro, limpia y recortada a 200 caracteres: `La comprobación lleva 60 min sin salida nueva. Última línea: …`. Solo lee los últimos 8192 bytes. Una línea cuyo comienzo queda fuera no se cita, porque sin él no se reconoce una credencial.
12. `CheckUnfinished` da `GATE` si hay `overrun`, en cualquier fase y modo, o en una revisión ordinaria. En los demás casos, `RETRY`.
13. En `check_delivery`, `clear` guarda el motivo por el que no se repite: `superó un límite de tiempo` si hay `overrun`, o `fallaron N pruebas` si son `CLEAR_FAILURES` (5) o más y la comprobación duró `REUSE_MIN` o más. Con `clear`, el primer fallo de QA produce directamente `QA_GATE`, con `Comprobación · <resumen>` como nota y sin `qa_gate`. Una pausa prevalece: da `STOP`, como hasta ahora.
14. `finish` registra `QA dio un dictamen favorable. No se repite la comprobación porque <motivo>. Pasa a corrección.` si recibe `clear`, y el texto actual si no.
15. `CHECK_CAP` pasa a `8 * 3600` y `core/authoring.py` lo cita. El valor 900 de `check` pasa a la constante `CHECK_IDLE`.

### Encargos

16. `check_order`, en desarrollo y corrección:

    > Custodia ejecuta el comando de comprobación completo sobre tu entrega, y nada más. *(Duración conocida o condición de 10 minutos y pruebas focalizadas, como hasta ahora.)* Esa ejecución cubre las partes del criterio que piden pruebas incluidas en el comando: decláralas pendientes en tu evidencia, nunca superadas. Custodia no ejecuta las demás: si las pide el criterio o puede romperlas tu cambio, ejecútalas tú, focalizadas si el criterio no exige la completa, y no las dejes pendientes para Custodia. No entregues con una prueba rota por tu cambio, esté o no en el comando: corrige el código o, si el criterio cambia lo que esa prueba espera, actualiza la prueba. El comando se corta tras 15 min sin salida ni CPU, 60 min sin salida nueva u 8 h en total: si creas una prueba larga, haz que escriba su avance al menos cada 5 min.

    Las tres cifras salen de `CHECK_IDLE`, `CHECK_SILENCE` y `CHECK_CAP`. 
    Si la nota de la tarea lleva una enumeración completa, el texto empieza por:

    > Para reproducir el fallo bastan las pruebas de la línea «Corrige todas las que fallaron»: no necesitas el comando completo. Después verifica la corrección como se indica a continuación.

    Si `stream.missing_tests` reconoce en ella `y N más` o `y N archivos más`, o termina en `; y más pruebas sin leer`, empieza por:

    > La línea «Corrige todas las que fallaron» no cita todas las pruebas que fallaron: empieza por las que cita y busca las demás. Ejecuta el comando completo si dura menos de 10 minutos. Si dura más, ejecuta por partes los archivos de prueba que pueda afectar la misma causa.

    Un resumen de proyectos no cuenta como incompleto, porque la línea y el archivo bastan para repetir la prueba. Un título que contenga `y N más` se toma por una enumeración incompleta: el agente solo recibe el consejo más prudente.
17. `check_order`, en QA con la ejecución pendiente, dice que esa ejecución cubre las partes del criterio que piden pruebas incluidas en el comando.
18. `scope_order(p, t)`, en una revisión ordinaria con comando: «La comprobación de Custodia solo cubre lo que incluye su comando. Obtén tú la evidencia de lo demás que pida el criterio. Una ejecución acortada no demuestra una duración exigida, salvo que ese comando incluya la completa.». `brief` y `nudge` lo colocan tras el aviso de `check_order` o `reuse_order`. No cambia el recibo.

### Ajustes menores

19. En `finish`, si `growth["total"]` es menor que `growth_total` y este es válido, `growth_total` pasa a ese valor antes de decidir el aviso. Una variación menor de 1 GiB no provoca otro aviso.
20. `record` conserva los últimos `EVENTS` (1000).
21. Actividad guarda en memoria cuántos eventos muestra: 200 al entrar o cambiar de filtro o de proyecto. Si hay más, un botón «Mostrar más» al final de la lista añade 200.

## Flujo de datos

Las pruebas, `overrun` y `clear` solo viven durante el turno. La enumeración se guarda como parte de `note`.

## Interfaces y contratos

Sin cambios. `events` puede traer hasta 1000 elementos en `/api/state`.

## Archivos relevantes

- `core/stream.py`, `core/sandbox.py`, `core/office.py`, `core/authoring.py`, `web/app.js`.
- `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/guides/troubleshooting.md`, `docs/development/validation.md`.

## Dependencias

SPEC-032 y SPEC-034, verificadas y publicadas.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Dejar el registro completo al alcance del agente | Añade un archivo ajeno a la copia de trabajo y ocupa contexto. La enumeración basta para reproducir cada fallo |
| No repetir nunca una comprobación larga | Una prueba inestable costaría una corrección sin nada que corregir |
| Repetir solo las pruebas fallidas | Depende de la herramienta y del comando de cada proyecto |
| Hacer configurable el límite total | Añade una opción para un caso que resuelve un valor mayor |
| Subir el límite sin salida | Es lo que detecta un comando colgado. Escribir el avance lo resuelve |
| Guardar la enumeración en un campo propio de la tarea | Cambia el formato del estado para un dato que ya forma parte de la nota |
| Contar las pruebas fallidas por el resumen final de cada herramienta | No dice cuáles son y falta si el comando encadena varias |
| Exigir `FAIL` si falta una prueba larga | Reabriría las cadenas de relevos que corrigió SPEC-034 |

## Estrategia de implementación

Cuatro tareas consecutivas, porque comparten `core/office.py`: el resumen y su conservación, la repetición y los cortes, los encargos, y los ajustes menores con su vista.

## Estrategia de pruebas

- Resumen: registros sintéticos copiados del formato que Playwright 1.66, Vitest 4.1 y `unittest` escriben dentro de `sandbox.check`, con colores, y turnos que comparan la nota recibida, también tras cada tipo de relevo.
- Repetición y cortes: turnos completos con comprobaciones simuladas y Bubblewrap real con límites reducidos.
- Encargos: todas las combinaciones de fase, modo, comando y duración, y notas sin enumeración, con ella completa y con ella incompleta.
- Actividad: `tests/panel_overview.py` en Chromium, a tamaño de escritorio y a 390 px.
- [Ensayo sintético](quickstart.md) con el modelo del responsable, en Bubblewrap, sin Internet y con el motor libre, con el código anterior y con el nuevo.

## Seguridad

El contenido del registro no es de confianza. Las expresiones se aplican a líneas de 500 caracteres como máximo, están ancladas y no tienen repeticiones anidadas. La única repetición perezosa, la del proyecto de Vitest, está limitada a 60. El resumen se limpia con `clean` y no se interpreta como orden.

## Privacidad

El ensayo y las pruebas solo usan datos sintéticos.

## Rendimiento

El registro se lee entero en lugar de parar en el primer fallo. Un registro de 1 MB tarda menos de un segundo. El historial completo ocupa unos 170 kB por proyecto en el estado, que el panel pide por loopback cada 3,5 segundos. Actividad solo pinta los eventos que muestra.

## Concurrencia

Sin cambios.

## Persistencia

Sin campos nuevos.

## Recuperación

`check_first` se guarda al terminar cada comprobación, así que un reinicio antes de `finish` repite la revisión y comprueba después la corrección antes de QA, como hoy. Un reinicio durante la comprobación de una corrección conserva la enumeración.

## Compatibilidad

Sin cambios de contratos. `check_diagnostic` es interna.

## Migraciones

No aplica.

## Rollback

Revertir los commits de las tareas.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Un fallo masivo del entorno pasa a corrección sin repetirse | Solo en comprobaciones de 10 minutos o más. Las pruebas inestables no cuentan. La corrección lo reproduce aislado y la entrega se vuelve a comprobar |
| Un comando que escribe sin parar ocupa 8 horas | El corte por tiempo pasa a corrección y no se repite en ninguna fase ni modo |
| Un título con más de 500 caracteres impide reconocer una prueba inestable | Cuenta como fallida. Solo afecta al resumen y a la repetición |
| La enumeración conservada tras un relevo incluye pruebas ya corregidas | El agente tiene sus notas y el diff. Repetir una prueba focalizada cuesta poco y la siguiente comprobación la renueva |
| El agente debilita una prueba que rompió para poder entregar | El texto solo permite actualizarla si el criterio cambia lo que espera. QA contrasta el criterio con las pruebas, y la comprobación ejecuta las que incluye el comando |
| El agente ejecuta suites enteras que no pide nadie | El texto lo limita al criterio y a lo que pueda romper el cambio, con pruebas focalizadas |
| Una salida cualquiera se confunde con un encabezado | Las expresiones exigen la línea completa. Solo afecta al resumen y al número de repeticiones, nunca a la aprobación |
