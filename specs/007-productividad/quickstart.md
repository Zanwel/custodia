# Comprobación manual · SPEC-007

## Preparación

Desde la raíz, usar Chromium y el entorno de las pruebas de panel con datos sintéticos. Crear dos directorios temporales como indica [entorno](../../docs/development/setup.md) y exportar CUSTODIA_DATA y CUSTODIA_ROOT.

## Pasos

1. Ejecutar `PYTHONPATH=. python3 tests/panel_reasoning.py` tras ampliar el recorrido con los proyectos de AC-003 y AC-006 a 1280 y 360 px en ES y EN.
2. Inspeccionar Seguimiento, forzar una respuesta de estado fallida y recuperar la conexión. Comprobar carga, error y recuperación, consola y ancho de página.

## Resultado esperado

AC-001 a AC-006, unidades traducidas y sin contar dos veces un turno al refrescar. Registrar tamaños, versión del navegador y resultados agregados.

## Límites y cierre

El simulador no mide velocidad del modelo. Cerrar solo el servidor y navegador temporales.
