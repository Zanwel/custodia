# Calidad de los requisitos · SPEC-004

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con prioridad MUST. FR-001 fija el nivel de la revisión ordinaria, FR-002 quién decide la variante, FR-003 las capacidades, FR-004 la separación con la recuperación y FR-005 la explicación. La variante adoptada se define en FR-002 y en el plan: uniforme o candidata.
- [x] CHK-002 Los términos propios están definidos: revisión ordinaria frente a auditoría final, intento, variante uniforme y variante candidata (peso 5 o más, carácter visual o dos vueltas a corrección), motivo guardado y política anterior.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni con la constitución. El plan contrasta los once principios. SPEC-010 es el único origen de evidencia, y esta especificación no repite su alcance.

## Completitud

- [x] CHK-004 Se cubren los casos límite (peso 4, perfil que pierde Alto, política cambiada durante el intento, registros antiguos), los escenarios de error (parámetro rechazado, cierre por longitud, SPEC-010 sin recomendación) y la compatibilidad, que no exige migración.

## Viabilidad

- [x] CHK-005 Se reutilizan puntos existentes: `reasoning.decide` ya resuelve el nivel al reservar, `quality` ya separa los contadores, el historial ya guarda nivel y motivo, y el panel ya traduce motivos. La variante candidata ya existe como función pura en el banco de SPEC-008.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta: nivel y motivo guardados, campo recibido por la pasarela, contadores tras una secuencia, texto del panel a tres anchos y suite completa. Ninguno exige inferencia real.
