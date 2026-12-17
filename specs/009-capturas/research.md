# Investigación · SPEC-009

## Preguntas y evidencias

En baf55a1, core/office.py prepara el índice completo en checkpoint. execute usa el árbol real en DEV y FIX. En QA usa review y check_delivery crea gate por intento. Los cambios realizados exclusivamente en esas copias no llegan al checkpoint. La [medición anterior](../006-estabilidad-qa/research.md#recursos) se obtuvo comparando objetos y commits. No establece que el propio agente tomara las imágenes ni permite identificar un proyecto concreto.

## Alternativas, decisión y justificación

Medir una extensión en disco mezcla archivos ignorados con versionados. Comparar dos commits muestra qué se incorporó. La suma de tamaños lógicos incluye blobs ya existentes y omite compresión. Mantener al lado la medición física de SPEC-006. Las herramientas de captura pueden aprovechar el tmpfs que ya proporciona core/sandbox.py.

## Riesgos pendientes

La adopción de la variable en pruebas existentes depende del proyecto. La guía debe enseñar a comprobar en un repositorio sintético el estado seguido con git ls-files y el cambio en HEAD con git diff-tree sin mostrar información real. Probar también el caso de una imagen ya seguida aunque esté ignorada y una captura creada solo en una copia QA.

## Comprobaciones de diseño de la segunda ronda

El 2026-12-17 se probó checkpoint en dos repositorios sintéticos. Se preparó un archivo de prueba con extensión PNG, se versionó y después se añadió una exclusión de esa extensión en info/exclude. Tres escrituras de bytes distintos sobre la ruta seguida dieron tres commits. Al dirigir las mismas salidas fuera del árbol hubo cero commits nuevos. En ambos casos una segunda ruta PNG nueva y excluida quedó fuera del índice. Se probó el comportamiento de Git sin generar capturas reales.

La [primera revisión](reviews/spec-review.md) reprodujo con transporte simulado que OpenCode permite escribir en /tmp mediante shell, pero deniega read fuera de /work. La lectura dentro de la copia de QA sí entregó la imagen al modelo. Esto fundamenta la excepción de lectura temporal del plan, sin cambiar permisos.
