# Comprobación manual · SPEC-009

## Preparación

Con raíz y datos temporales según [entorno](../../docs/development/setup.md), ejecutar desde la raíz la prueba de integración que incorpora T003 con `CUSTODIA_CAPTURE_HISTORY_DETAIL=1 PYTHONPATH=. python3 -m unittest discover -s tests -p test_qa_copies.py -k CaptureHistory`. La prueba debe crear dos repositorios sintéticos idénticos y ejecutar los generadores solo en Bubblewrap.

## Pasos

1. Inspeccionar en la salida de la prueba el número de rutas seguidas y de blobs alcanzables antes de las tres ejecuciones y después de cada una. El generador produce bytes distintos en cada vuelta. Ambos repositorios parten con una referencia visual ya seguida.
2. En la variante temporal conservar esa referencia sin cambios. En la de control regenerarla dentro del árbol aunque su ruta esté en una regla de exclusión posterior. Añadir también un recurso de producto distinto en el primer turno en ambos repositorios.
3. Comparar los recuentos con los eventos de cada checkpoint, incluido el caso de un turno sin commit. Verificar que se ejecutó al menos un caso. La salida incluye las cuatro consultas de Git de la [guía](../../docs/architecture/orchestration.md#separar-diagnósticos-y-referencias-visuales), ejecutadas antes de limpiar los temporales.

## Resultado esperado

Este recorrido cubre AC-005 y la comparación de versiones de AC-004. La separación de entornos y la recepción visual se comprueban en T001. T002 cubre los blobs compartidos, los umbrales, el turno sin commit y las consultas fallidas. El recurso nuevo se guarda en ambos repositorios. El control acumula tres versiones nuevas de la referencia y el otro ninguna. La guía de T003 explica cómo contrastar el historial sin modificarlo.

## Límites y cierre

Los datos artificiales no identifican la causa en proyectos privados. La prueba cierra los temporales. Conservar solo totales y límites de la comprobación.
