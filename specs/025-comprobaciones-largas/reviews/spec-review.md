# Revisión · SPEC-025

## Ronda 1 · 2026-12-22

- Especificación: SPEC-025
- Alcance: artefactos de las fases 1 a 6 (`spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md` y `analysis.md`)
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/025-comprobaciones-largas/spec.md`, `plan.md`, `data-model.md`, `tasks.md`, `checklists/requirements.md`, `analysis.md`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`
- Commit revisado: 646d7206990e

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | `646d7206990e…`, árbol limpio |
| `./custodia test` | 582 pruebas, OK |
| `python3 -m unittest tests.test_docs`, con este informe aún sin crear | 56 pruebas, OK |
| Lectura de `core/sandbox.py:193-240`, `:338-380`, `:618-855` y `:924-939` | Confirmados los problemas 1 y 2: `mark` solo avanza con `reply.progress()`, `check` no pasa lector y `background_wait` no tiene efecto |
| Lectura de `core/office.py:768-905`, `:1025-1042`, `:1416-1460`, `:1596-1700` y `:1891-2378` | Confirmado que QA repite el comando tras el dictamen. La evidencia ligada al HEAD es coherente con `recover`, `reload`, `edit`, pausa y aprobación. La auditoría y el modo vigilancia quedan fuera por `ordinary_review` |
| Prototipo de `tree_id` en `check_delivery`, según el apartado 3 del plan, con un repositorio temporal y `GROWTH_LIMIT` de 20 KiB | El árbol coincide con el del checkpoint. El aumento medido de un archivo de 64 KiB baja de 77.824 a 4.096 bytes y el aviso de crecimiento desaparece (R1-01) |
| OpenCode 2.6.6 con modelo simulado e Internet activado: `sleep 540` en segundo plano, con la CPU que mide `Watchdog` cada 10 s | Llega `background_wait` con `jobs` y al acabar se abre otro paso. La CPU supera el umbral de 5 tics en los segundos 71, 131, 161, 302, 423, 483 y 524 (R1-02) |
| OpenCode 2.6.6 con modelo simulado: recibo `OK` válido con un trabajo activo en segundo plano | OpenCode no termina: emite `background_wait` y espera al trabajo. Después abre otro paso (R1-03) |
| Herramientas que anuncia OpenCode con Internet activado | 24, entre ellas las seis de `TOOLS_ORDER`, `webfetch`, `skill` y `context7_resolve-library-id` (R1-04) |
| `read` sobre una ruta de `/tmp` | Rechazado por `external_directory`, como supone FR-011 |
| Cobertura de requisitos, criterios y tareas, formato, incremento y Definition of Ready | 15 requisitos, 16 criterios y 7 tareas enlazados. `MINOR` es el mínimo de una Funcionalidad. Las autorizaciones constan en las aclaraciones. No se cumple el criterio 11 mientras sigan abiertos R1-01 y R1-02 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `plan.md`, «3. Evidencia»; `core/office.py:2130` | SPEC-025-FR-006, SPEC-006-FR-010 | `tree_id` escribe en el almacén real los objetos de la entrega durante `check_delivery`, antes de que `execute` mida `before = store_bytes(work)`. El aumento del checkpoint queda casi en cero, y el aviso de más de 128 MiB deja de emitirse en las entregas DEV y FIX con `OK` en modos `plan` y `spec`. Reproducido con un prototipo. El plan afirma que los objetos son los mismos que guardaría el checkpoint, pero no trata este efecto. Las pruebas actuales de `Growth` no lo detectan, porque miden el aviso con entregas `YIELD` | Diseñar la identificación sin alterar la medida: por ejemplo, medir antes de `tree_id` o usar un almacén de objetos temporal. Añadir a T003 una prueba del aviso con una entrega `OK` con comando y citar SPEC-006 en la conservación del comportamiento |
| R1-02 | HIGH | `spec.md`, FR-004 y AC-006; `plan.md`, «Contexto arquitectónico», «1. Vigilancia de la sesión» y «Riesgos» | SPEC-025-FR-004 | El plan da por suficiente el umbral actual porque midió de 1 a 4 tics tras unos 40 s. En nueve minutos con un trabajo dormido, el consumo de fondo superó 5 tics siete veces, con un máximo de unos 140 s entre picos. Cada pico renueva `cpu_mark`, así que el corte a los 15 minutos no llega y la sesión puede ocupar el turno hasta 4 horas. Hoy la cortan los 40 minutos sin acciones. AC-006 pasaría con CPU simulada sin que se cumpla el MUST con OpenCode real | Definir una señal de actividad que resista el consumo de fondo, por ejemplo la CPU acumulada en una ventana o la de los procesos del trabajo. Justificarla con una medida de más de 15 minutos y añadir una prueba con picos aislados como los observados |
| R1-03 | MEDIUM | `spec.md`, «Casos límite»; `plan.md`, «1. Vigilancia de la sesión» | SPEC-025-FR-002 | No se contempla que el modelo entregue un recibo válido y deje un trabajo en segundo plano, como un servidor de desarrollo. OpenCode sigue abierto a la espera de ese trabajo. Si consume CPU, el corte pasa de 40 minutos a 4 horas y el resultado sigue siendo un fallo técnico que pierde el recibo y se reintenta | Decidir y especificar el comportamiento con el recibo ya emitido: por ejemplo, no ampliar el límite en ese caso o cerrar la sesión y usar el recibo. Añadir su criterio y su prueba |
| R1-04 | MEDIUM | `plan.md`, «5. Encargo»; `core/sandbox.py:348` | SPEC-025-FR-012 | `TOOLS_ORDER` pide llamar a cada herramienta «sin prefijos ni sufijos», pero las de Context7 se anuncian con el prefijo `context7_`, y el mismo encargo pide usarlas. La orden puede provocar los nombres inexistentes que quiere evitar. Además solo enumera seis nombres, mientras FR-012 dice «los nombres exactos de las herramientas» | Limitar la frase a las seis herramientas citadas o pedir el nombre tal como se anuncia, con mención de `context7_*` y `webfetch` si hay Internet. Ajustar FR-012 y AC-013 al conjunto que se enumera |
| R1-05 | MEDIUM | `plan.md`, «Alternativas consideradas»; `core/office.py:2116-2134` | SPEC-025-FR-006 | Dos alternativas se descartan con premisas falsas. `execute` ya guarda un checkpoint cuando la comprobación falla, con la etiqueta `GATE`. Por tanto, comprobar después del checkpoint no introduce entregas fallidas en el historial, y tras un fallo el agente ya no ve sus cambios con `git diff`. Son opciones más simples que evitarían `tree_id` y R1-01 | Volver a evaluar ambas alternativas con el comportamiento real y justificar la elegida según el principio II |
| R1-06 | LOW | `spec.md`, «Definición de evidencia reutilizable» y «Suposiciones» | SPEC-025-FR-007 | El contenido coincide, pero no el estado de Git. En desarrollo la copia tiene los cambios sin confirmar sobre la base, y en QA están confirmados y el árbol está limpio. Un comando que dependa de `git status`, `git diff` o del último commit puede dar otro resultado, y la reutilización lo oculta | Registrar la limitación en las suposiciones y los riesgos, o eliminarla si se comprueba después del checkpoint |
| R1-07 | LOW | `spec.md`, «Compatibilidad»; `core/office.py:1120` | SPEC-025-NFR-002 | Se declara la API sin cambios, pero `snapshot` copia las tareas completas y `/api/state` incluirá `checked` | Declarar el campo adicional en la respuesta |
| R1-08 | LOW | `spec.md`, AC-007; `tasks.md`, T002 | SPEC-025-FR-005 | Ningún criterio cubre la conservación del corte de una comprobación a los 15 minutos sin salida ni CPU. T002 exige que «la prueba de los agentes de nube» conserve su límite, pero ninguna prueba actual ejerce ese límite: `tests/test_audit.py` sustituye `agents.run` | Añadir el caso a AC-007 e indicar en T002 que la prueba del límite de nube es nueva, con su archivo |

### Limitaciones

- La medida de R1-02 es una sola ejecución de nueve minutos en un equipo, con otras pruebas en paralelo durante los primeros minutos. Los picos continuaron cuando estas terminaron. No se esperaron los 15 minutos del corte real. No bloquea la conclusión, porque la separación entre picos es muy inferior al límite.
- Las medidas del proyecto gestionado y la autorización citada en las aclaraciones no se pueden contrastar con fuentes del repositorio. Se aceptan como declaración del coordinador.
- No se usó inferencia real ni cuota externa.
- Una búsqueda recursiva en `docs/` mostró por error algunas líneas de un informe privado que excluye `.gitignore`. No se abrió el archivo, no se usó su contenido y no se reproduce aquí. Las búsquedas posteriores en la documentación se limitaron a archivos versionados.

- Veredicto: CHANGES_REQUESTED
