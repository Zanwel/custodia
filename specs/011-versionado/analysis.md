# Análisis · SPEC-011

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-011-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 20 (19 funcionales y 1 no funcional) |
| Con criterio | 20 de 20 |
| Con tarea | 20 de 20 |
| Criterios con tarea | 16 de 16 |
| Tareas sin requisitos o criterios | 0 de 3 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La regla vive en el flujo de trabajo y no en la constitución, así que no requiere enmienda. La versión del producto y la de la constitución son independientes y la especificación lo dice en tres sitios. La asignación retroactiva (FR-016) coincide con el orden de integración del historial de Git y con el registro de cambios actual. Cada versión sale de aplicar el incremento mínimo del tipo, con SPEC-001, la orden `custodia update`, SPEC-002 y SPEC-003 como Funcionalidad. La versión se asigna en el commit de convergencia, que la auditoría revisa, y el commit de `VERIFIED` conserva su carácter administrativo según la política de QA.

## Dependencias

Sin dependencias de especificación. T001 → T002 → T003 en cadena. No hay ciclos.

## Hallazgos

AN-01. Asignar la versión en el commit de cierre habría cambiado `VERSION`, el registro y la configuración después de la auditoría, y la política de QA solo admite cambios administrativos en ese commit. FR-006 la mueve al commit de convergencia, donde ya se actualizan el registro de cambios y la documentación.

AN-02. SPEC-011 es la primera especificación que se verifica tras la regla: su convergencia asigna `2.5.1` (`PATCH`, por ser de Proceso) sobre la `2.5.0` que deja T002.

AN-03. Las comprobaciones de T003 necesitan que SPEC-004 a SPEC-011 tengan `Incremento`. T002 las añade antes, para que T003 pase sobre datos coherentes.

AN-04. El recálculo en ramas paralelas es procedimental y la suite solo detecta sus consecuencias. Se declara como limitación en la especificación.

Ronda 2. Se corrigen los hallazgos de la ronda 1: la versión se asigna en la convergencia, la justificación tiene líneas explícitas, la versión retroactiva parte del historial real (`2.1.0` y `2.2.0` agrupan SPEC-001, la orden `custodia update`, SPEC-002 y SPEC-003), los requisitos son atómicos, los casos límite se reescriben según el flujo real, la prueba de la API entra en T002 y el registro histórico de validación no se reescribe.

Ronda 3. Se corrigen los hallazgos de la ronda 2: la versión asignada se conserva en los estados posteriores y solo la retira la cancelación, la cabecera se cruza con la línea de incremento de su sección, el registro define las líneas que interpreta la suite, la política de QA declara no invalidantes los cambios de versión, AC-005 y AC-006 tienen observación declarada, y el plan y la lista de calidad quedan alineados con la convergencia.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
