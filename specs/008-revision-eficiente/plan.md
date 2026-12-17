# Plan · SPEC-008

## Resumen técnico

Delimitar defectos y sugerencias, eliminar duplicados del contexto, liberar copias agotadas y comparar en simulación esfuerzos de razonamiento con controles de calidad. El ensayo real pertenece a SPEC-010.

## Contexto arquitectónico

`brief`, `nudge` y `Office.execute` ya distinguen sesiones nuevas y continuaciones. `spec.context` selecciona referencias. `reasoning.decide` solicita Bajo en QA ordinaria adaptativa y Alto en auditoría si el perfil lo admite.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | Implementar solo en el alcance aprobado tras READY y con dependencias verificadas |
| II. Simplicidad | Biblioteca estándar, módulos existentes y sin servicios nuevos |
| III. Seguridad | Tratar notas y respuestas como datos no fiables. Ninguna ruta aportada al encargo dirige operaciones de limpieza. |
| IV. Aislamiento | Bubblewrap y copias independientes. Datos sintéticos en desarrollo |
| V. Resiliencia | Tras reinicio conservar la recuperación de qa_gate vigente. Una continuación usa su propia sesión. Cada nueva revisión crea copias desde la entrega validada. |
| VI. Verificación | Cada tarea requiere QA independiente. Se mantienen los controles sobre la entrega gestionada |
| VII. Compatibilidad | Sin cambios de CLI, configuración, panel, API, estado ni custodia-sdd/1. Los modos manual y adaptativo instalados conservan su política de niveles. |
| VIII. Calidad | Suite completa y validaciones de cada tarea |
| IX. Trazabilidad | Cada criterio enlaza un requisito y una tarea con sus pruebas, commit e informe |
| X. Autonomía | Sin cambios en pausa inicial ni autorización de documentación |
| XI. Git | Commits locales revisados y permiso por envío remoto |

## Componentes afectados

- Precisar el encargo de QA en `core/office.py`, `tests/test_qa_recovery.py`, `docs/architecture/orchestration.md`.
- Reducir duplicados de contexto en `core/office.py`, `core/spec.py`, `tests/test_session_integrity.py`, `docs/architecture/orchestration.md`.
- Reducir el máximo de copias simultáneas en `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`.
- Comparar esfuerzo y calidad fuera del servicio en `tests/test_review_cost.py`, `tests/live_review.py`, `docs/development/testing.md`, `docs/development/validation.md`.

## Diseño propuesto

### Instrucciones y contexto

Añadir una pauta común a brief de QA ordinaria y a nudge de esa fase. Probar textos completos con tres ejemplos sintéticos. Una mejora opcional puede figurar al final de la nota si cabe. El defecto reproducible tiene prioridad. No interpretar etiquetas de texto libre en el supervisor. En las continuaciones mantener instrucciones específicas, incluida la exigencia de ejecutar la comprobación cuando corresponda. La reparación de formato del recibo conserva exactamente su excepción y su encargo actuales.

En sesión nueva ordinaria no insertar la nota libre de DEV o FIX en el campo de continuidad. Usar el número de vueltas qa de la ronda actual para señalar una nueva revisión si es positivo. Al reiniciarse en escalate, usar pauta ordinaria sin afirmar que es la primera revisión del ciclo. Una tarea no visual de peso 4 tras ese reinicio recibe Bajo en el candidato. El coste acumulado de SPEC-007 sí incluye rondas anteriores. Mantener recuperación, indicaciones del supervisor y evidencia acotada de QA_LIMIT de la misma entrega, sin trasladar diagnósticos de sesiones ajenas. Pedir una prueba focalizada del criterio, cobertura de regresiones y pruebas obligatorias. Repetir sondas voluntarias en la misma sesión solo si cambian las condiciones o falta evidencia. Mantener el acceso a la especificación íntegra. En spec.context añadir opción interna de deduplicación solo para estas revisiones. Conservar primera aparición de cada bloque idéntico incluido su encabezado, en orden, antes del límite actual de 9000 caracteres. Mantener aviso de recorte. No recortar el criterio de brief.

### Copias

En execute soltar review tras salir de invoke, verificar la base y materializar changed_review_files, antes de check_delivery. En check_delivery soltar cada gate tras salir de sandbox.check y de artifacts.preserve antes de preparar el siguiente intento. Operar únicamente sobre los hijos directos de nombre fijo del TemporaryDirectory de la ejecución, nunca sobre work, light-git ni una ruta del modelo. Reutilizar la eliminación segura del árbol temporal sin seguir enlaces. Si falla la liberación anticipada por OSError, registrar aviso fijo y dejar la limpieza habitual al contexto exterior. No enmascarar el error o veredicto original. Conservar todas las verificaciones de identidad y persistencia de qa_gate.

### Experimento

Banco aislado en tests, por defecto simulado. En el ensayo inyectar solo en el proceso de prueba una variante de decide que delega en la decisión original y sustituye exclusivamente la elección ordinaria adaptativa compatible. Alto cuando weight ≥ 5, visual verdadero o qa ≥ 2. Bajo en los demás casos. Respetar rejected, unknown, manual, docs, auditoría y niveles admitidos. Nunca enviar xhigh automáticamente. Sin opciones nuevas en producción. La variante uniforme solicita Alto para toda QA ordinaria compatible. Detalles en [ensayo](research.md). El recorrido con motor real y su ejecutor pertenecen a SPEC-010. Aquí la entrada local solo valida las condiciones y se cierra sin recomendación.

## Flujo de datos

Encargo → sesión en copia → comparación y liberación → comprobación en copia nueva → cierre vigente. En pruebas, el oráculo externo contrasta dictamen y resultado final por separado.

## Interfaces y contratos

Conservar formato del recibo y transiciones actuales. El banco usa escenarios internos y devuelve agregados de prueba según el [contrato](contracts/ensayo.md).

## Archivos relevantes

`core/office.py` controla copias y dictámenes. `core/spec.py` selecciona texto. `core/reasoning.py` es la referencia de la política, sin modificarla.

## Dependencias

SPEC-007. Sin dependencias externas nuevas.

## Alternativas consideradas

Reutilizar resultados entre HEAD distintos ocultaría regresiones. Convertir FAIL en OK a partir de palabras del modelo degradaría la verificación independiente.

## Estrategia de implementación

T001 → T002 → T003 → T004. Integración secuencial para comprobar cada paso sobre el anterior.

## Estrategia de pruebas

Ejercitar composición, copias con ficheros centinela, errores de limpieza, recuperación, simulación de perfiles y puntuación con oráculo sintético.

## Seguridad

Tratar notas y respuestas como datos no fiables. Ninguna ruta aportada al encargo dirige operaciones de limpieza.

## Privacidad

Publicar solo agregados. El oráculo queda fuera del repositorio gestionado y de los montajes de los agentes.

## Rendimiento

Comparar longitud del encargo, árboles simultáneos y tiempos de SPEC-007. No atribuir ahorro real a una simulación.

## Concurrencia

Sin cambios de reserva ni bloqueo. Solo liberar después de salir del proceso aislado correspondiente.

## Persistencia

Sin nuevos campos. Conservar el registro de repetición independiente y sus adjuntos.

## Recuperación

Tras reinicio conservar la recuperación de qa_gate vigente. Una continuación usa su propia sesión. Cada nueva revisión crea copias desde la entrega validada.

## Compatibilidad

Sin cambios de CLI, configuración, panel, API, estado ni custodia-sdd/1. Los modos manual y adaptativo instalados conservan su política de niveles.

## Migraciones

No hay migración. Las sesiones ya abiertas reciben la pauta al continuar sin alterar sus recibos pendientes.

## Rollback

Revertir los cambios de composición y liberación. El banco no afecta a proyectos instalados.

## Riesgos

Una pauta más corta podría perder una obligación. Comparar contenido obligatorio y cubrir criterio largo, referencias diferentes y auditoría íntegra. Repetir las mediciones de calidad en casos nuevos.
