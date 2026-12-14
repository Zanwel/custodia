# Calidad de los requisitos · SPEC-005

[Especificación](../spec.md) · [Análisis](../analysis.md)

Comprobación de la fase 4 sobre `spec.md` y `plan.md`. No sustituye las pruebas de la implementación. Una casilla marcada indica que los artefactos cumplen el punto. La columna «Dónde» indica dónde se comprueba.

## Claridad

- [x] CHK-001 Cada requisito indica su prioridad. Las obligaciones desglosadas y los campos agrupados se evalúan individualmente según el [plan](../plan.md#diseño-de-la-prueba-documental). Dónde: [requisitos](../spec.md#requisitos-funcionales).
- [x] CHK-002 Los términos propios (especificación, tarea, revisión, coordinador, `LEGACY`) se definen en la especificación, el plan o la constitución. Dónde: [aclaraciones](../spec.md#aclaraciones) y [formatos](../plan.md#formatos-legibles-por-la-prueba).
- [x] CHK-003 Ningún requisito usa calificativos sin criterio observable, como «rápido» o «claro». Dónde: [criterios](../spec.md#criterios-de-aceptación).

## Consistencia

- [x] CHK-004 Los requisitos no se contradicen entre sí ni contradicen la constitución vigente o la propuesta. Dónde: [análisis](../analysis.md#hallazgos), AN-01 corregido.
- [x] CHK-005 Los identificadores siguen el formato del plan y no se repiten. Dónde: [cobertura](../quickstart.md#2-cobertura-y-dependencias).
- [x] CHK-006 El alcance y lo que queda fuera de él no se solapan. Dónde: [alcance](../spec.md#alcance) y [fuera de alcance](../spec.md#fuera-de-alcance).

## Completitud

- [x] CHK-007 Los apartados tienen requisitos, decisiones o exclusiones. El [anexo](../criteria.md) concreta las listas y FR-033 a FR-052 desglosan las reglas. Dónde: tabla siguiente.
- [x] CHK-008 La especificación incluye casos límite, escenarios de error, compatibilidad, suposiciones y limitaciones. Dónde: [spec.md](../spec.md#casos-límite).
- [x] CHK-009 Cada requisito tiene al menos un criterio y una tarea. Dónde: [análisis](../analysis.md#cobertura).

| Apartado del encargo | Cobertura |
| --- | --- |
| 1. Auditoría | [research.md](../research.md#hallazgos-de-la-auditoría) |
| 2. Separación de ámbitos | FR-018, FR-021 con R2 y NFR-002 |
| 3. Estructura documental | FR-015 a FR-031 y las [diferencias justificadas](../plan.md#diferencias-con-la-estructura-de-referencia) |
| 4. Numeración | FR-007, FR-016, FR-017 y FR-034 |
| 5. Constitución | FR-001 a FR-004 |
| 6. AGENTS.md y CLAUDE.md | FR-019 y FR-020 |
| 7 y 8. Fases y estados | FR-005, FR-006, FR-033, FR-035 y FR-036 |
| 9 a 13. Contenido de los artefactos | FR-015 |
| 14 y 15. QA y revisiones | FR-010 a FR-012 |
| 16 y 17. Definition of Ready y Definition of Done | FR-013 y FR-014 |
| 18. Pruebas | NFR-003 y regla VIII de la constitución |
| 19. Git | Regla XI y FR-037 a FR-038 |
| 20. ADR y diagramas | FR-044, FR-045 y NFR-011 |
| 21. Seguridad de la documentación | NFR-004 y reglas III.5 y III.6 |
| 22. Adopción | Esta especificación y sus [limitaciones del arranque](../spec.md#limitaciones-del-arranque) |
| 23. Cambios posteriores | FR-009 |
| 24. Calidad documental | NFR-008, NFR-010 y NFR-011 |
| 25. Validación final | T014 y auditoría final |
| 26. Entrega | Fase de publicación del plan. El resumen de entrega no es un artefacto versionado |
| 27. Claude Code | FR-027 |
| 28. Codex | FR-028, FR-029 y, para el relevo por cuota, FR-039 |
| 29. Aplicación efectiva | FR-019, FR-032 y NFR-007. Perfiles versionados aplazados por el responsable |

## Viabilidad

- [x] CHK-010 Los requisitos se cumplen sin cambiar el comportamiento del supervisor ni añadir dependencias. Dónde: [componentes afectados](../plan.md#componentes-afectados).
- [x] CHK-011 Las herramientas necesarias están disponibles: Git, Python 3, `uvx` y `gh` en modo de solo lectura. Dónde: [hallazgos](../research.md#hallazgos-de-la-auditoría).
- [x] CHK-012 Los requisitos sobre proveedores se basan en documentación oficial consultada. Dónde: [research.md](../research.md#instrucciones-de-los-agentes).

## Verificabilidad

- [x] CHK-013 Cada criterio usa Given/When/Then con una observación concreta: un archivo, una orden o un recuento.
- [x] CHK-014 Los criterios que requieren juicio (AC-023, AC-024, AC-038, AC-039 y AC-041) indican qué se contrasta y con qué fuente.
- [x] CHK-015 Las comprobaciones automatizables se asignan a la prueba documental: AC-004, AC-015, AC-016, AC-025, AC-031, AC-032, AC-040 y AC-042.
