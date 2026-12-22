# Calidad de los requisitos · SPEC-027

## Claridad

- [x] CHK-001 Cada requisito expresa una obligación con MUST: sesiones con red, panel sin control, API y archivo sin el campo, carga de configuraciones antiguas y documentación.
- [x] CHK-002 «Red» se concreta en proxy, `webfetch` y Context7.

## Consistencia

- [x] CHK-003 FR-001 y NFR-002 no se contradicen: el modo sin red solo existe en configuraciones construidas en memoria por pruebas. La autorización que exige III.7 está registrada.

## Completitud

- [x] CHK-004 Se cubren la configuración antigua, la pestaña desactualizada, el archivo con un solo campo y el equipo sin conexión.
- [x] CHK-005 Se declaran la incompatibilidad y el incremento.

## Viabilidad

- [x] CHK-006 El campo solo tiene tres lectores en `core/` y uno en `web/`, comprobado con `grep`.

## Verificabilidad

- [x] CHK-007 Cada criterio indica qué se inspecciona: perfil, encargo, formulario, archivo, respuesta o diff.
