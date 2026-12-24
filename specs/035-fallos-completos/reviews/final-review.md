# Revisión · SPEC-035

## Ronda 1 · 2026-12-24

- Especificación: SPEC-035
- Alcance: auditoría final. La especificación completa y el diff `origin/main..0619bbdc57a1`, con `origin/main` en 8a42a54cb4fd, incluida la asignación de la versión 3.3.2
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/035-fallos-completos/` completa, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `specs/index.md`, `specs/roadmap.md`, `core/stream.py`, `core/sandbox.py`, `core/office.py`, `core/authoring.py`, `core/common.py`, `web/app.js`, `web/style.css`, las pruebas del diff, `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/architecture/frontend.md`, `docs/architecture/state-and-persistence.md`, `docs/reference/configuration.md`, `docs/guides/troubleshooting.md`, `docs/development/testing.md`, `docs/development/validation.md`, `README.md`, `README.en.md` y `CHANGELOG.md`
- Commit revisado: 0619bbdc57a1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `0619bbdc57a1` y árbol limpio, antes y después de las pruebas |
| `./custodia test` | 814 pruebas, 0 fallos, ninguna omitida. Incluye `tests/test_docs.py` |
| AC-001, AC-011, FR-013. Playwright 1.66.1 real en `sandbox.check`, con dos proyectos, un reintento, pasos anidados, títulos en la misma línea y tiempo agotado | Playwright indica 14 fallidas y 8 inestables. El resumen cuenta, describe y enumera las 14, con su línea y sus proyectos. Sin `Error Context` |
| AC-001. Vitest 5.1.2 y `unittest` reales en `sandbox.check`, con proyectos, un archivo que no carga, subpruebas, `setUpClass` roto y `expectedFailure` que pasa. Después, las tres herramientas en un mismo comando | Recuentos, archivos, nombres y proyectos correctos: 8, 4 y 26 |
| AC-001. Unas 6000 enumeraciones aleatorias de 1 a 200 archivos, con nombres y proyectos cortos y largos | Ninguna supera 1200 caracteres ni queda vacía. El número de archivos que faltan y la detección de una enumeración incompleta son correctos |
| NFR-002. Doce registros hostiles de 2 MB, con líneas pensadas para degradar las expresiones | Menos de 1 segundo cada uno |
| AC-002, AC-003, AC-011. Turnos completos con `sandbox.check` real y 35 fallos en 8 archivos, con el umbral de duración reducido | Tras el dictamen, una sola ejecución, `FIX` y el motivo en el historial. Las 35 llegan una vez a cada sesión tras `YIELD`, `STOP`, `SILENT`, `RETRY`, `FAIL` de 2048 caracteres, `ROTATE`, una entrega sin cambios y al recargar el estado. Otra comprobación fallida las sustituye por las 30 que quedan, y la entrega las retira. Con 4 fallos, o con una comprobación corta, hay dos ejecuciones |
| AC-003, AC-004, FR-006. Nueve cortes con Bubblewrap real y límites reducidos, en revisión ordinaria, auditoría, vigilancia y desarrollo | Los dos límites dan una sola ejecución y pasan a corrección en cualquier fase y modo, con el límite y la última línea. La inactividad y el código 127 se tratan como antes |
| AC-005 | `CHECK_CAP` es de 8 horas. Lo citan el motivo del corte y el encargo del agente que documenta. No queda ninguna mención vigente al límite anterior |
| AC-006, FR-008, FR-009. 21.600 textos: encargo y nueve continuaciones en todas las combinaciones de fase, modo, auditoría, origen del comando, duración y red, con cinco notas | Cada parte aparece una vez donde corresponde y en ningún otro sitio. La indicación sobre la enumeración distingue la completa de la incompleta |
| AC-007. [Ensayo](../quickstart.md) con el guion sin cambios y el modelo `muse-glimmer-1.5-30b`: 5 sesiones de cada caso | **Corrección, 5 de 5. Desarrollo, 5 de 5.** Con las 20 de 20 del registro, suman 25 de 25 en cada caso. En las cinco de desarrollo, el agente actualizó la suite que el comando no incluye |
| AC-007. Series que cuentan | El encargo de los dos casos es idéntico con el código de df0bd79 y con el revisado, y `quickstart.md` no ha cambiado desde entonces. El registro incluye las series anteriores y la de control |
| AC-008, FR-010. Lectura de `finish` y prueba de `test_qa_copies.py` | Correcto. La prueba falla con el código de `origin/main` y al anular la bajada de la referencia |
| AC-009, FR-011. `tests/panel_overview.py`, `tests/panel_reasoning.py` y `tests/panel_creation.py` en Chromium, a 320, 360, 390 y 1280 px y en los dos idiomas | Correctos en los ocho casos de cada uno |
| AC-009, III.3. Recorrido propio a 390 y 1280 px, con dos proyectos que registran 1200 eventos con etiquetas HTML | Cada proyecto conserva los 1000 más recientes. La lista crece de 200 en 200 hasta 2000, con el ratón y con el teclado, y el botón desaparece. El sondeo automático no la recoge. El HTML se muestra como texto. Sin errores de consola ni desbordamiento |
| AC-010, NFR-001. Diff de `core/` y `web/` | Sin campos nuevos en el estado ni cambios en la CLI, la API o la configuración. `clear`, `overrun` y las pruebas fallidas solo viven durante el turno |
| FR-012. Documentación del diff y búsqueda de textos desactualizados | Describe los comportamientos nuevos y coincide con el código. Los README siguen siendo correctos |
| Pruebas del commit con `core/` y `web/` de `origin/main` | Fallan los siete módulos de pruebas de Python que cambia el diff |
| 18 alteraciones del código en copias temporales | Detectadas las 18 |
| `python3 tests/vigencia.py` y lectura de los candidatos | Ninguno invalida una aprobación. Los cambios posteriores en archivos compartidos aplican hallazgos de otras revisiones o no intervienen en lo aprobado. Desde la quinta ronda de especificación no cambian requisitos ni criterios, y el plan solo precisa los puntos 6 y 16 |
| Versión | La sección más reciente de `origin/main`, comprobada en el remoto, es la 3.3.1, así que procede abrir una nueva. `PATCH` corresponde a una corrección. `VERSION`, Configuración, la cabecera y la sección del registro coinciden en 3.3.2 |
| Privacidad y alcance del diff y de los mensajes de los commits | Sin rutas personales, correos reales, tokens ni identificadores de sesión. Sin cambios ajenos a la especificación |

Requisitos MUST: FR-001 a FR-013, NFR-001 y NFR-002 se cumplen, igual que AC-001 a AC-011.

Definition of Done: se cumplen los criterios 1 a 8 y 10 a 13. El 9 lo acredita este veredicto. Sobre el 6, el cambio no toca permisos, montajes, red ni la escucha del panel. La comprobación y QA siguen siendo obligatorias, y una comprobación que no se repite nunca aprueba.

Hallazgos de revisiones anteriores: los de la especificación y los de T001 a T004 están corregidos. La propuesta sobre el código 143 figura en el [roadmap](../../roadmap.md).

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `core/office.py:1068` | SPEC-035-FR-003 | El encargo de una sesión nueva añade un punto a la nota, así que el último lugar de la enumeración lo lleva pegado: `… pruebas.test_r60.Regla · test_valor.`. Las continuaciones no lo añaden. No se pierde ninguna prueba, y las sesiones de corrección del ensayo recibieron ese texto y acertaron | Separar la enumeración de la nota también en `brief`, o no añadir el punto si la nota la lleva |
| R1-02 | LOW | `docs/development/testing.md:52` | SPEC-035-FR-012 | La tabla de cobertura no cita `tests/test_check_report.py` ni las áreas nuevas: el resumen y la conservación de las pruebas fallidas, el resultado claro y los cortes por tiempo. La tabla tampoco cita otros módulos anteriores, y el requisito solo pide describir los comportamientos | Añadir una fila para ese módulo y completar la de `test_review_first.py` |

Ninguno incumple un requisito ni un criterio. Los dos pueden aceptarse como deuda.

### Limitaciones

- Al registrar el resultado hay que sumar la serie de esta auditoría al registro de validación, porque AC-007 pide incluir todas las del texto definitivo. No bloquea: en el commit revisado el registro está completo.
- El ensayo usa un solo modelo y dos proyectos sintéticos, y no cubre una enumeración incompleta. No se repitió la serie de control con el código anterior. No bloquea, porque AC-007 no lo pide.
- Durante la serie de corrección se ejecutaron a la vez otras comprobaciones de esta auditoría. Las cinco sesiones fueron correctas.
- Los límites de 15 minutos, 60 minutos y 8 horas y la duración de 10 minutos se comprobaron con valores reducidos, y los tamaños del almacén de Git, con mediciones simuladas. No bloquea.
- El panel solo se probó en Chromium. No bloquea.
- No se ejecutó `ruff`, que no está instalado en este entorno. Las revisiones de T001 y T003 no encontraron avisos nuevos.
- El análisis del proyecto real que originó la especificación no se contrastó, porque sus datos son privados. El criterio de éxito sobre una suite real solo puede observarse con el uso.

- Veredicto: APPROVED
