# Plan · SPEC-035

## Resumen técnico

Un lector del registro que reconoce todas las pruebas fallidas, una regla que evita repetir un resultado claro, una clase de error para los cortes por tiempo y dos frases en los encargos. Se añaden dos ajustes: la referencia del aviso de tamaño y el número de eventos.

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
| `core/stream.py` | `check_report` sustituye a `check_diagnostic` |
| `core/sandbox.py` | `Overrun`, `CheckFailed`, `CheckUnfinished`, `run`, `check` y `CHECK_CAP` |
| `core/office.py` | `check_delivery`, `finish`, `check_order`, `scope_order`, `brief`, `nudge`, `record` y constantes |
| `tests/` | `test_check_report.py` nuevo, `test_review_first.py`, `test_qa_recovery.py` y `test_qa_copies.py` |
| `docs/` | Comportamiento, límites y resultado del ensayo |

## Diseño propuesto

### Resumen de fallos

1. `check_report(path, code)` devuelve `(resumen, pruebas)`. Recorre el registro completo por líneas de 8192 bytes, limpias como hasta ahora, y prueba en cada una tres expresiones ancladas a toda la línea, sin la regla final ` ───` de Playwright:

   | Herramienta | Encabezado | Archivo | Lugar |
   | --- | --- | --- | --- |
   | Playwright | `N) [proyecto] › ruta:línea:columna › título`, con el proyecto opcional | ruta | línea |
   | Vitest | `FAIL \|proyecto\| ruta > grupo > nombre`, con el proyecto opcional, o `FAIL ruta [ ruta ]` | ruta con extensión de JavaScript o TypeScript | nombre |
   | `unittest` | `FAIL: prueba (módulo.Clase.prueba)` o `ERROR:`, con parámetros opcionales al final | `módulo.Clase` | prueba |

2. Una prueba distinta es la combinación de proyecto, archivo, lugar y título. Se guardan 1000 como máximo. Con la siguiente, el recuento pasa a «más de 1000» y no se guardan más.
3. El detalle de la primera prueba conserva sus límites (120 caracteres para el nombre y 150 para el error) y reúne hasta cuatro líneas de error entre su encabezado y el siguiente. Si dos encabezados son consecutivos, como hace Vitest cuando comparten el error, se sigue leyendo hasta encontrarlo. La expresión de error excluye `Error Context`.
4. Formato con varias pruebas: `Código 1 · Fallaron 35 pruebas · <primera> · <error>`, un salto de línea y `Corrige todas antes de entregar: <archivo>:<líneas> [<proyectos>]; <archivo> (<nombres>); …`. Con una sola, `Código 1 · <primera> · <error>`. Sin ninguna, las últimas líneas, como hasta ahora.
5. `listing(files, limit=1200)` compone la enumeración en orden de aparición. Cada nombre ocupa 80 caracteres como máximo y cada archivo, 300: lo que no cabe se resume con `y N más`. Los archivos que no caben se resumen con `y N archivos más`.
6. El resumen completo no supera los 1800 caracteres que admite una continuación. `tests/` lo comprueba.

### Repetición y cortes

7. `sandbox.Overrun(Fault)` es el corte por `stagnant` o `total` en `run`, solo sin `reply`. `CheckFailed` lleva `failures` y `CheckUnfinished`, `overrun`. Ambos tienen valor por defecto.
8. `check` añade al motivo de un `Overrun` la última línea no vacía del registro, limpia y recortada a 200 caracteres: `La comprobación lleva 60 min sin salida nueva. Última línea: …`.
9. En `check_delivery`, `clear` guarda el motivo por el que no se repite: `fallaron N pruebas` si `failures >= CLEAR_FAILURES` (5) y la comprobación duró `REUSE_MIN` o más, o `superó un límite de tiempo` si `overrun` da `GATE`. Con `clear`, el primer fallo produce directamente `QA_GATE`, con `Comprobación · <resumen>` como nota y sin `qa_gate`. Una pausa prevalece: da `STOP`, como hasta ahora.
10. `CheckUnfinished` da `GATE` en una revisión ordinaria o si hay `overrun` fuera de QA. En los demás casos, `RETRY`. Su nota admite 1600 caracteres.
11. `finish` registra `QA dio un dictamen favorable. No se repite la comprobación porque <motivo>. Pasa a corrección.` si recibe `clear`, y el texto actual si no.
12. `CHECK_CAP` pasa a `8 * 3600`.

### Encargos

13. `check_order`, en desarrollo y corrección, dice «Custodia ejecuta el comando de comprobación completo sobre tu entrega, y nada más.» Al final añade: «Las pruebas que ese comando no incluye no las ejecutará nadie después: ejecuta tú las que pida el criterio o pueda romper tu cambio, focalizadas si son largas, y no las dejes pendientes para Custodia. El comando se corta tras 60 min sin salida nueva u 8 h en total: si creas una prueba larga, haz que escriba su avance.». Las cifras salen de `CHECK_SILENCE` y `CHECK_CAP`.
14. `scope_order(p, t)`, en una revisión ordinaria con comando: «La comprobación de Custodia solo cubre lo que incluye su comando. Obtén tú la evidencia de lo demás. Una ejecución acortada no demuestra una duración exigida, salvo que ese comando incluya la completa.». `brief` y `nudge` lo colocan tras el aviso de `check_order` o `reuse_order`. No cambia el recibo.

### Ajustes menores

15. En `finish`, si `growth["total"]` es menor que `growth_total` y este es válido, `growth_total` pasa a ese valor antes de decidir el aviso. Una variación menor de 1 GiB no provoca otro aviso.
16. `record` conserva los últimos `EVENTS` (1000).

## Flujo de datos

`failures`, `overrun` y `clear` solo viven durante el turno. No se guardan.

## Interfaces y contratos

Sin cambios. `events` puede traer hasta 1000 elementos en `/api/state`.

## Archivos relevantes

- `core/stream.py`, `core/sandbox.py`, `core/office.py`.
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
| Exigir `FAIL` si falta una prueba larga | Reabriría las cadenas de relevos que corrigió SPEC-034 |

## Estrategia de implementación

Tres tareas consecutivas, porque comparten `core/office.py`: el resumen, la repetición y los cortes, y los encargos con los ajustes menores.

## Estrategia de pruebas

- Resumen: registros sintéticos con el formato de Playwright 1.66, Vitest 4.1 y `unittest`, y turnos que comparan la nota recibida.
- Repetición y cortes: turnos completos con comprobaciones simuladas y Bubblewrap real con límites reducidos.
- Encargos: todas las combinaciones de fase, modo, comando y duración.
- [Ensayo sintético](quickstart.md) con el modelo del responsable, en Bubblewrap, sin Internet y con el motor libre.

## Seguridad

El contenido del registro no es de confianza. Las expresiones se aplican a líneas de 500 caracteres como máximo, están ancladas y no tienen repeticiones anidadas. El resumen se limpia con `clean` y no se interpreta como orden.

## Privacidad

El ensayo y las pruebas solo usan datos sintéticos.

## Rendimiento

El registro se lee entero en lugar de parar en el primer fallo. Un registro de 1 MB tarda menos de un segundo. El historial añade unos 150 kB por proyecto al estado.

## Concurrencia

Sin cambios.

## Persistencia

Sin campos nuevos.

## Recuperación

`check_first` se guarda al terminar cada comprobación, así que un reinicio antes de `finish` repite la revisión y comprueba después la corrección antes de QA, como hoy.

## Compatibilidad

Sin cambios de contratos. `check_diagnostic` es interna.

## Migraciones

No aplica.

## Rollback

Revertir los commits de las tareas.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Un fallo masivo del entorno pasa a corrección sin repetirse | Solo en comprobaciones de 10 minutos o más. La corrección lo reproduce aislado y la entrega se vuelve a comprobar |
| Un comando que escribe sin parar ocupa 8 horas | El corte por tiempo pasa a corrección y no se repite |
| El agente ejecuta suites enteras que no pide nadie | El texto lo limita al criterio y a lo que pueda romper el cambio, con pruebas focalizadas |
| Una salida cualquiera se confunde con un encabezado | Las expresiones exigen la línea completa. Solo afecta al resumen y al número de repeticiones, nunca a la aprobación |
