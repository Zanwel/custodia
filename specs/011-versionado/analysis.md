# Análisis · SPEC-011

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias. En esta carpeta contar con `rg -c '^- \*\*SPEC-011-FR-' spec.md`, repetir con NFR y AC, y usar `rg -c '^### ' tasks.md`. Contrastar cada criterio con la evidencia disponible al revisar su tarea.

| Medida | Resultado |
| --- | --- |
| Requisitos | 20 (19 funcionales y 1 no funcional) |
| Con criterio | 20 de 20 |
| Con tarea | 20 de 20 |
| Criterios con tarea | 18 de 18 |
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

Ronda 4. La revisión de estados distingue los valores de la cabecera y comprueba la ida de `IN_FINAL_REVIEW` a `IN_PROGRESS` y de ahí a `IN_SPEC_REVIEW`, `CHANGES_REQUESTED` y `READY`. FR-010 abarca la conservación de los informes históricos para ese recorrido, que la suite actual rechazaría por la presencia de una auditoría en una fase anterior. T001 acredita procedimientos con documentos, T002 la migración con sus datos y pruebas de API, y T003 el validador con los casos sintéticos. El diff de `2.5.1` corresponde al criterio 13 de la auditoría final.

El formato del registro usa la fecha ya conocida en la primera convergencia, mantiene las fechas retroactivas y distingue las referencias estructuradas de los enlaces descriptivos. Se revisó el recálculo ante dos casos: retirar la última sección y restaurar el predecesor, o reaplicar los incrementos de las secciones posteriores sobre ese predecesor. Las dos opciones sincronizan la constante y la configuración. Las excepciones de invalidación cubren el recálculo de metadatos y la retirada prevista. El revisor comprueba los contratos incompatibles y la prueba HTTP fija las condiciones de ambas respuestas al cambiar el valor leído por el servidor.

Ronda 5. Si la auditoría lleva a reabrir requisitos, mantener el incremento mantiene la versión. Cambiarlo activa FR-013 en el mismo commit. Aplicar `MAJOR` sobre el predecesor `2.5.0` da `3.0.0` y reaplicar un `PATCH` posterior da `3.0.1`. AC-018 comprueba el procedimiento por inspección en T001. La auditoría final incluye el nuevo incremento y su recálculo. La excepción de QA se limita a las asignaciones que conservan sus incrementos y solo cambian de número.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
