# Análisis · SPEC-005

[Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Método

Análisis de solo lectura del 2026-12-14 sobre `spec.md`, `plan.md`, `tasks.md`, la propuesta de `specs/constitution.md`, la constitución y el `AGENTS.md` vigentes, y los contratos afectados: el manifiesto documentado y los ejemplos del README que comprueba la suite. Las correcciones se aplicaron en el documento responsable y el análisis se repitió hasta no encontrar incidencias.

La cobertura se calculó con un analizador de los formatos de [plan.md](plan.md#formatos-legibles-por-la-prueba) y no se mantiene a mano. Desde T008, `./custodia test` la comprueba en cada ejecución. Hasta entonces se puede reproducir con la orden de [quickstart.md](quickstart.md#2-cobertura-y-dependencias).

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 43: 32 funcionales y 11 no funcionales |
| Requisitos con criterio de aceptación | 43 de 43 |
| Requisitos con tarea | 43 de 43 |
| Criterios con tarea | 43 de 43 |
| Referencias de tareas a identificadores inexistentes | 0 |
| Tareas sin requisitos o sin criterios | 0 |
| Campos obligatorios ausentes en las tareas | 0 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

| Comprobación | Resultado |
| --- | --- |
| Cada fase del encargo tiene requisito y tarea | Sí. Las fases 1 a 7 se aplican a esta misma especificación y las 8 a 12 se formalizan en T002 |
| Alcance de `spec.md`, componentes de `plan.md` y archivos de `tasks.md` | Coinciden. Ninguna tarea toca `core/`, `web/`, `custodia`, `pyproject.toml` ni `.gitignore` |
| Tabla de traslados y tareas | Todas las secciones de los cuatro documentos antiguos tienen destino. T007 las traslada y T009 a T011 solo añaden documentos nuevos |
| Formatos de `plan.md`, plantillas y prueba | T002 los convierte en norma, T005 los reproduce y T008 los comprueba, también sobre las plantillas |
| Constitución propuesta y encargo | Los principios I a XI y la política de Git del apartado 19 tienen reglas numeradas. El trabajo paralelo y las convenciones de commit quedan en el flujo de trabajo (T002) |
| Contrato `custodia-sdd/1` | Ningún requisito lo modifica. NFR-002 y AC-034 lo protegen |

## Correspondencia de reglas

Reglas vigentes en el commit `1509bca` y su destino en la propuesta de constitución.

| Origen | Regla | Destino |
| --- | --- | --- |
| `constitution.md` | Commits locales sin permiso, solo con los archivos de la tarea y revisando lo preparado | XI.1 |
| `constitution.md` | Autorización antes de cada push con commits, remoto y rama. Una petición explícita autoriza ese envío y no los siguientes | XI.2 |
| `constitution.md` | Repositorio público sin credenciales, perfiles personales, registros privados ni datos gestionados | III.5 |
| `constitution.md` | Panel en loopback | III.1 |
| `constitution.md` | La implementación empieza en pausa y la documentación tiene su propia cola | X.3 |
| `constitution.md` | Agentes y comprobaciones en Bubblewrap | IV.1 |
| `constitution.md` | Bloqueos y una petición de inferencia por pasarela | V.1 y V.3 |
| `constitution.md` | Verificación independiente. Un checkpoint conserva el trabajo, pero la aprobación requiere revisión | VI.4 |
| `constitution.md` | Remisión a `AGENTS.md` y a la guía de operación | Orden de lectura de `AGENTS.md` (T013) |
| `AGENTS.md` | Leer la constitución, el README y la guía de operación antes de trabajar | Orden de lectura de `AGENTS.md` (T013) |
| `AGENTS.md` | No editar aplicaciones gestionadas, `.local/` ni supervisores anteriores | IV.3 |
| `AGENTS.md` | Loopback, validación de origen, objeto y destino, secretos fuera del HTML y texto dinámico escapado | III.1, III.2 y III.3 |
| `AGENTS.md` | Comandos gestionados en Bubblewrap, turno único por pasarela, bloqueo del repositorio, comprobación independiente e interrupciones | IV.1, V.3, V.1 y VI.4 |
| `AGENTS.md` | Implementación de proyectos nuevos en pausa y documentación autorizada por separado | X.3 |
| `AGENTS.md` | Repositorios temporales y `./custodia test` antes de cerrar cambios | IV.4 y VIII.2 |
| `AGENTS.md` | Pruebas con inferencia real optativas y con el motor libre | VIII.5 y `docs/development/testing.md` (T007) |
| `AGENTS.md` | Cambios en `web/` comprobados en navegador con un ancho móvil, registrando resultados y límites | VIII.3 |
| `AGENTS.md` | Commits locales sin permiso y regla de autorización antes de cada push | XI.1 y XI.2 |

Ninguna regla se pierde. Las reglas nuevas de la propuesta proceden del apartado 5 del encargo.

## Dependencias

El grafo de [tasks.md](tasks.md#orden-y-paralelismo) es acíclico. Pueden avanzar en paralelo T002 y T003, T004 a T006 cuando ambas estén implementadas, y T009 a T011. Los archivos compartidos los edita solo el coordinador.

## Hallazgos

| Id | Severidad | Hallazgo | Documento responsable | Resolución |
| --- | --- | --- | --- | --- |
| AN-01 | MEDIUM | NFR-001 decía que en `tests/` solo cambiaba la ruta del contrato, pero T008 añade `tests/test_docs.py` | `spec.md` | Corregido. NFR-001 nombra ambos cambios, como ya hacía AC-033 |
| AN-02 | LOW | T002 no mencionaba la marca `LEGACY` ni las convenciones de commit que el plan y la constitución remiten al flujo | `tasks.md` | Corregido en la implementación de T002 |
| AN-03 | LOW | Los formatos existen en `plan.md` antes que en `specs/workflow.md` | `plan.md` y T002 | Limitación del arranque. Desde T002 la norma es `specs/workflow.md` y `plan.md` queda como registro del diseño |
| AN-04 | LOW | `LEGACY` no es uno de los 10 estados del encargo | `plan.md` y T002 | Marca de formato justificada para no inventar aprobaciones. T002 la define fuera del ciclo |
| AN-05 | LOW | `docs/README.md` cambia en T007 y en T009 a T012 | `tasks.md` | Solo lo edita el coordinador y de forma secuencial |
| AN-06 | MEDIUM | La independencia de las revisiones es de contexto, no de proveedor, y el implementador lanza a los revisores | `spec.md` | Registrada como limitación del arranque. Se mitiga con un encargo neutral y la verificación directa del diff y de las órdenes |
| AN-07 | LOW | AC-039 depende del juicio del auditor final | `spec.md` | Las respuestas deben citar archivo y sección, de modo que el auditor las contrasta con los documentos |
| AN-08 | LOW | Ruff no está instalado | `plan.md` | Se intenta con `uvx`. Si no es posible, se registra como limitación sin bloquear |

## Resultado

Sin hallazgos abiertos de severidad CRITICAL o HIGH. Los hallazgos MEDIUM están corregidos o registrados como limitaciones del arranque. La especificación puede pasar a revisión.
