# Revisión · SPEC-035 · T002

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: T002, con FR-004, FR-005, FR-006, FR-007, FR-012, NFR-001, AC-003, AC-004, AC-005, AC-010 y AC-011 en la parte que corresponde a la tarea. Incluye las correcciones de los hallazgos R2-01 a R2-03 de la revisión de T001. Commit de la tarea: 8e278e3be325
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/035-fallos-completos/` (`spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md` y `reviews/T001-review.md`), `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `core/sandbox.py`, `core/office.py`, `core/stream.py`, `core/authoring.py`, `tests/test_review_first.py`, `tests/test_core.py`, `tests/test_authoring.py`, `tests/test_check_report.py`, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md` y `docs/reference/configuration.md`
- Commit revisado: 6777cde59ce6

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde el commit de la tarea | HEAD en `6777cde59ce6` y árbol limpio. Desde 8e278e3be325 solo cambian campos administrativos de `tasks.md`. Las pruebas se ejecutaron en un worktree temporal del commit |
| `./custodia test`, de una vez y repartida por módulos | 809 pruebas, 0 fallos, 2 omitidas por falta de pantalla virtual, en las dos formas |
| AC-003. Turnos simulados de QA con dictamen favorable: 8 resultados en 6 combinaciones de modo y auditoría | Con 5 fallos en 10 minutos justos, 1000 fallos o un corte por tiempo, una ejecución, `FIX` y el motivo en el historial, también en la auditoría final y en vigilancia. Con 5 fallos en 9 min 59 s o 4 en 60 minutos, dos ejecuciones. El código 127 y los 15 minutos sin salida ni CPU se repiten en la revisión ordinaria y son un reintento técnico en las demás |
| AC-004. Turnos simulados de desarrollo y corrección, en plan y en vigilancia | Con un corte, la continuación dice que la comprobación falló y cita el límite y la última línea. Suma un fallo y ningún reintento técnico. El código 127 y la inactividad siguen siendo un fallo técnico |
| AC-003, AC-004 y FR-006. `sandbox.check` con Bubblewrap real y límites reducidos, con 17 comandos | Solo los dos límites dan un corte por tiempo, y se distinguen de los códigos 1, 124 y 127 y de la inactividad, salvo si el comando borra su marca (R1-05). La última línea sale sin colores ni credenciales y sin las líneas en blanco finales. No se cita si supera unos 8 KB (R1-01) |
| AC-011. Turnos de QA con `sandbox.check` real y registros de Playwright con pasos y reintentos | Con 2 fallidas y 8 inestables o interrumpidas, cuenta 2 y repite. Con 5 fallidas y 5 inestables, cuenta 5 y no repite |
| AC-005. Constantes, motivo del corte y encargo del agente que documenta | 8 horas en los tres. No queda ninguna mención vigente al límite de 4 horas de una comprobación |
| Pausa durante la comprobación y justo antes de cerrar el turno | Da `STOP` y la tarea sigue en QA |
| Pruebas nuevas con el código anterior a la tarea | Fallan en los cuatro archivos de pruebas modificados |
| 27 variantes defectuosas del código de la tarea | Las pruebas detectan 24. Dos de las otras tres no cambian el resultado del turno. La tercera corresponde a R1-03 |
| R2-01 de T001. Las pruebas con `core/stream.py` de la ronda 1 de esa revisión | Corregido. Fallan la de memoria, la de los espacios y la del archivo que no cabe |
| R2-02 de T001. 5000 enumeraciones aleatorias de 1 a 200 archivos, con proyectos de nombre corto y largo | Corregido. Ninguna supera 1200 caracteres ni contiene un plural o un recuento incorrecto |
| R2-03 de T001. Puntos 1, 3 y 6 del diseño de `plan.md` | Corregido. Las tres decisiones coinciden con el código |
| AC-010 y NFR-001. Diff de la tarea | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración. `clear` y `overrun` solo viven durante el turno |
| FR-012. Documentación | `orchestration.md`, `recovery.md` y `configuration.md` describen los comportamientos, salvo un diagrama (R1-04) |
| `python3 tests/vigencia.py` | Los candidatos de T001 y de la revisión de especificación son los que cita 6777cde59ce6. Los cambios de 8e278e3be325 en lo que produjo T001 aplican sus hallazgos y se examinaron en esta ronda |
| Privacidad del diff y del mensaje del commit | Sin rutas personales, tokens ni identificadores de sesión |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `core/stream.py:108` | SPEC-035-FR-006 | `last_line` solo lee los últimos 8192 bytes y descarta la línea cuyo comienzo queda fuera. Si la última línea supera ese tamaño, o la siguen más de 8 KB de líneas en blanco, el motivo no cita ninguna, igual que si el comando no hubiera escrito nada. Ocurre, por ejemplo, con una prueba larga que escribe su avance como puntos sin salto de línea. El código lo justifica porque sin el comienzo no se reconoce una credencial, y una prueba fija ese comportamiento, pero FR-006, el punto 11 de `plan.md` y `recovery.md` no recogen la excepción | Registrar la excepción en las aclaraciones de `spec.md` o en `plan.md` y en `recovery.md`, o buscar el comienzo de la línea leyendo el registro por partes acotadas |
| R1-02 | LOW | `core/office.py:2353` | SPEC-035-FR-004 | Con más de 1000 pruebas fallidas, el historial dice «porque fallaron 1000 pruebas», mientras que el resumen del mismo fallo dice «Fallaron al menos 1000 pruebas» | Usar el mismo recuento en los dos textos |
| R1-03 | LOW | `tests/test_review_first.py:689` | SPEC-035-FR-006 | Ninguna prueba falla si `last_line` deja de quitar los colores. En el único caso con colores, la limpieza de la credencial borra también el código final. El comportamiento actual es correcto, comprobado aparte | Añadir un caso con colores y sin credencial |
| R1-04 | LOW | `docs/architecture/orchestration.md:62` | SPEC-035-FR-012 | El diagrama de secuencia indica «con segunda copia si falla» y «dos ejecuciones registradas». Con un resultado claro solo hay una, como explican el texto y la tabla del mismo documento | Añadir la excepción al diagrama |
| R1-05 | LOW | `core/sandbox.py:1063` | SPEC-035-FR-005 | Si el comando borra `check.status` de su HOME y después supera uno de los dos límites, `check` interpreta que no llegó a ejecutarse y el corte vuelve a ser un fallo técnico con reintentos, de hasta 8 horas cada uno. Comprobado con Bubblewrap real. Solo ocurre con un comando que vacía su propio HOME | Tratar un `Overrun` como comando ejecutado aunque falte la marca, o registrar el caso como límite conocido |

Ninguno impide la aprobación. R1-01 no incumple FR-006 en los registros que se leen por líneas completas. NFR-002 obliga a acotar la lectura de cada línea y la especificación exige limpiar las credenciales, así que omitir una línea que no puede leerse entera es una lectura admisible. Falta registrarla, y debe hacerse antes del cierre de la especificación. R1-05 exige que el propio comando destruya la marca con la que Custodia sabe que empezó, un límite anterior a esta tarea, y nunca aprueba una entrega.

### Limitaciones

- Los límites de 60 minutos y 8 horas y la duración de 10 minutos se comprobaron con reloj simulado o valores reducidos. No bloquea la aceptación.
- Los registros de Playwright de esta ronda son sintéticos. La revisión de T001 comprobó el mismo formato con ejecuciones reales.
- Las dos pruebas con pantalla virtual se omiten porque el worktree temporal no la incluye. La tarea no cambia esa parte.
- No se reprodujeron las 16 alteraciones que cita el mensaje del commit, porque no se detallan. Las sustituyen las 27 variantes de esta ronda.
- Los textos de los encargos sobre el alcance del comando y sus límites corresponden a T003.

- Veredicto: APPROVED
