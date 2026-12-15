# Calidad de los requisitos · SPEC-006

[Especificación](../spec.md) · [Análisis](../analysis.md)

Comprobación de la fase 4 sobre `spec.md`, `plan.md` y `data-model.md`. No sustituye las pruebas de la implementación. Una casilla marcada indica que los artefactos cumplen el punto. Todas las marcas son del arquitecto y la revisión de especificación las verifica.

## Claridad

- [x] CHK-001 Cada requisito expresa una sola obligación con MUST o SHOULD. Dónde: [requisitos funcionales](../spec.md#requisitos-funcionales) y [no funcionales](../spec.md#requisitos-no-funcionales).
- [x] CHK-002 Los términos propios están definidos: «cambio de seguimiento» y «cambio de producto o pruebas» en FR-002, «descarte» en FR-004 y «copia ligera» en FR-009. Dónde: [spec.md](../spec.md#requisitos-funcionales).
- [x] CHK-003 Ningún requisito usa calificativos sin umbral. Los números son 1 GiB, 128 MiB, 2 GiB, profundidad 2, tres descartes y cinco rutas. Dónde: FR-005, FR-008, FR-009, FR-010.

## Consistencia

- [x] CHK-004 Los requisitos no se contradicen entre sí ni con la constitución. FR-004 conserva DEC-001 de SPEC-003 y el plan no cambia montajes (III.7). Dónde: [comprobación de la constitución](../plan.md#comprobación-de-la-constitución).
- [x] CHK-005 La relajación de SPEC-003 RF-001 y el cambio de la parte de DEC-001 que aplica el presupuesto de recuperación están declarados, justificados y acotados, y la tolerancia depende de que exista comando de comprobación. Dónde: [compatibilidad](../spec.md#compatibilidad) y [aclaraciones](../spec.md#aclaraciones).
- [x] CHK-006 El alcance y lo que queda fuera de él no se solapan. Dónde: [alcance](../spec.md#alcance) y [fuera de alcance](../spec.md#fuera-de-alcance).

## Completitud

- [x] CHK-007 Hay casos límite, escenarios de error y compatibilidad. Dónde: [spec.md](../spec.md#casos-límite).
- [x] CHK-008 El plan explica el comportamiento ante reinicios, cortes, reintentos y concurrencia (V.2). Dónde: [Recuperación](../plan.md#recuperación) y [Concurrencia](../plan.md#concurrencia).
- [x] CHK-009 Cada requisito tiene al menos un criterio y una tarea. Dónde: [análisis](../analysis.md#cobertura).
- [x] CHK-010 Los datos privados del proyecto observado no aparecen en la especificación ni en la investigación. Dónde: [investigación](../research.md#fuentes-y-método), búsqueda de nombres, rutas e identificadores en `specs/006-estabilidad-qa/`.

## Viabilidad

- [x] CHK-011 Los requisitos se pueden cumplir con la biblioteca estándar y Git. La copia superficial se midió en un repositorio sintético. Dónde: [investigación](../research.md#copia-con-git-superficial).
- [x] CHK-012 Ningún requisito necesita ampliar permisos del sandbox ni autorización del responsable. Dónde: [aclaraciones](../spec.md#aclaraciones).

## Verificabilidad

- [x] CHK-013 Cada criterio describe una observación concreta con Given/When/Then y se puede probar con repositorios temporales y datos sintéticos. Dónde: [criterios](../spec.md#criterios-de-aceptación).
- [x] CHK-014 Las constantes de umbral se pueden sustituir en una prueba (`patch`), de modo que AC-010 y AC-012 no necesitan repositorios de gigabytes, y las comparaciones de tamaño tienen tolerancia explícita. Dónde: [estrategia de pruebas](../plan.md#estrategia-de-pruebas).
- [x] CHK-015 El texto del evento y la nota del encargo siguiente se separan para conservar la independencia de la revisión nueva, y el evento cabe en el límite de 420 caracteres. Dónde: FR-005, FR-007 y AC-006.
- [x] CHK-016 Las reglas de reinicio del contador son las mismas en el requisito, el criterio, el modelo de datos y el plan. Dónde: FR-008, AC-009 y [modelo de datos](../data-model.md#transiciones-de-estado).

## Riesgos aceptados

- Una comprobación del proyecto que lea más de dos commits de historial fallaría en una copia ligera de un repositorio mayor de 1 GiB. Es el único caso en que el comportamiento observable puede empeorar y está documentado en el [plan](../plan.md#riesgos).
- Un documento versionado puede ser entrada de una prueba. La comprobación independiente corre sobre el original, de modo que no puede aprobar lo que falla.
