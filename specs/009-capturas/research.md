# Investigación · SPEC-009

## Preguntas y evidencias

En baf55a1, core/office.py prepara el índice completo en checkpoint. execute usa el árbol real en DEV y FIX. En QA usa review y check_delivery crea gate por intento. Los cambios realizados exclusivamente en esas copias no llegan al checkpoint. La [medición anterior](../006-estabilidad-qa/research.md#recursos) se obtuvo comparando objetos y commits. No establece que el propio agente tomara las imágenes ni permite identificar un proyecto concreto.

## Alternativas, decisión y justificación

Medir una extensión en disco mezcla archivos ignorados con versionados. Comparar dos commits muestra qué se incorporó. La suma de tamaños lógicos incluye blobs ya existentes y omite compresión. Mantener al lado la medición física de SPEC-006. Las herramientas de captura pueden aprovechar el tmpfs que ya proporciona core/sandbox.py.

## Riesgos pendientes

La adopción de la variable en pruebas existentes depende del proyecto. La guía debe enseñar a comprobar en un repositorio sintético el estado seguido con git ls-files y el cambio en HEAD con git diff-tree sin mostrar información real. Probar también el caso de una imagen ya seguida aunque esté ignorada y una captura creada solo en una copia QA.
