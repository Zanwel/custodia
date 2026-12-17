# Análisis · SPEC-011

## Cobertura

Desde la raíz, ejecutar `python3 -m unittest discover -s tests -p test_docs.py` para cruzar referencias, cobertura y dependencias con el índice de Git actualizado. En esta carpeta contar con `grep -c '^- \*\*SPEC-011-FR-' spec.md`, repetir con NFR y AC, y usar `grep -c '^### ' tasks.md`. Inspeccionar Given/When/Then frente a las pruebas previstas.

| Medida | Resultado |
| --- | --- |
| Requisitos | 11 (10 funcionales y 1 no funcional) |
| Con criterio | 11 de 11 |
| Con tarea | 11 de 11 |
| Criterios con tarea | 10 de 10 |
| Tareas sin requisitos o criterios | 0 de 3 |
| Referencias inexistentes | 0 |
| Criterios sin observación verificable | 0 |
| Ciclos | 0 |

## Consistencia entre artefactos

La regla vive en el flujo de trabajo y no en la constitución, así que no requiere enmienda. La versión del producto y la de la constitución son independientes y la especificación lo dice en tres sitios. La asignación retroactiva (FR-010) coincide con el orden de los commits de auditoría final y con el registro de cambios actual. El valor de cada versión sale de aplicar el incremento mínimo del tipo: SPEC-002 y SPEC-003 Funcionalidad (`MINOR`), SPEC-005 Proceso y SPEC-006 Corrección (`PATCH`), y SPEC-009, SPEC-007 y SPEC-008 Funcionalidad (`MINOR`).

## Dependencias

Sin dependencias de especificación. T001 → T002 → T003 en cadena. No hay ciclos.

## Hallazgos

AN-01. FR-005 exige que el cierre y la versión viajen en el mismo commit, pero la auditoría final revisa un commit anterior. La suite comprueba la coherencia del conjunto y la auditoría comprueba el incremento declarado, de modo que ambos se complementan.

AN-02. SPEC-011 es la primera especificación que se verifica tras la regla, así que su versión será `2.4.1` (`PATCH`, por ser de Proceso). SPEC-004 y SPEC-010 recibirán la suya al verificarse.

AN-03. Las comprobaciones de T003 necesitan que SPEC-004 a SPEC-010 tengan `Incremento`. T002 las añade antes, para que T003 pase sobre datos coherentes.

## Resultado

Sin hallazgos CRITICAL ni HIGH abiertos en el análisis. Corresponde revisión independiente de los artefactos, sin dar por implementados los criterios.
