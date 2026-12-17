# Calidad de los requisitos · SPEC-004

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con prioridad MUST, del FR-001 al FR-015: nivel de la revisión ordinaria, elección de la variante, convencional y rechazo, perfiles sin Bajo o sin Alto, `xhigh`, carriles de nube, auditoría, desarrollo y corrección, contadores, umbrales, intento reservado, reservas posteriores, referencia del banco, ayuda y sesión. Las dos variantes están definidas en la tabla de la especificación.
- [x] CHK-002 Los términos propios están definidos: revisión ordinaria frente a auditoría final, política anterior, variantes uniforme y candidata con sus motivos `uniform` y `risk`, `qa` como vueltas a corrección por `FAIL` o `QA_GATE`, y recomendación como veredicto del banco real registrado en la revisión final de SPEC-010.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni con la constitución. El plan contrasta los once principios. SPEC-010 es el único origen de evidencia, y esta especificación no repite su alcance.

## Completitud

- [x] CHK-004 Se cubren los casos límite (peso 4, perfil que pierde Alto, política cambiada durante el intento, registros antiguos, `QA_GATE` como vuelta), los escenarios de error (parámetro rechazado, cierre por longitud, SPEC-010 sin recomendación) y la compatibilidad, que no exige migración. Se conservan las obligaciones vigentes de la propuesta original: perfiles con `xhigh`, nube y supervisores externos, no regresión de desarrollo, corrección, orientación y auditoría, y la secuencia de contadores.

## Viabilidad

- [x] CHK-005 Se reutilizan puntos existentes: `reasoning.decide` ya resuelve el nivel al reservar, `quality` ya separa los contadores, el historial ya guarda nivel y motivo, y el panel ya traduce motivos. Las dos variantes ya existen como funciones puras en el banco de SPEC-008, y la autorización del responsable para que las elija el ensayo consta en las aclaraciones.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta con valores: la fila devuelta por `decide` para cada tarea, la decisión nula en nube, los rechazos pendientes tras cada paso de la secuencia, el informe idéntico del banco, el texto del panel a tres anchos y la suite completa. Ninguno exige inferencia real.
