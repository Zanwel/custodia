# Calidad de los requisitos · SPEC-009

## Claridad

- [x] CHK-001 Cada obligación MUST lleva un identificador y un escenario propio.
- [x] CHK-002 El diseño delimita los conceptos y las excepciones. Una referencia visual de prueba y un icono de producto son entregables válidos. Una misma imagen en dos rutas cuenta dos rutas y un solo objeto en la suma de tamaños.

## Consistencia

- [x] CHK-003 El plan contrasta los once principios. Conservar todas las entradas legítimas del checkpoint y los controles de archivos privados. Nunca inferir que una imagen es desechable por su nombre, extensión o tamaño.

## Completitud

- [x] CHK-004 Se define la respuesta al fallo y la compatibilidad. Si la medición no está disponible, informar del límite sin cambiar el resultado del checkpoint ni los avisos de crecimiento de SPEC-006.

## Viabilidad

- [x] CHK-005 Se reutilizan puntos existentes. `checkpoint` en core/office.py prepara con git add -A y verifica el índice. QA y gate trabajan en copias desechables. `isolated` en core/sandbox.py ya monta /tmp privado y `brief` pide usarlo en QA visual con visión.

## Verificabilidad

- [x] CHK-006 Cada escenario define una acción y un resultado observable. Ejecutar pruebas aisladas de transporte, repositorios sintéticos con blobs compartidos y comparación con el flujo de control. Incluir pruebas que ignoran la variable.
