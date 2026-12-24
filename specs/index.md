# Índice de especificaciones

Registro oficial de las especificaciones de Custodia. El estado de cada una vive en su `spec.md`. Esta tabla lo replica y `./custodia test` comprueba que coinciden. Los estados de las tareas solo figuran en cada `tasks.md`. El [flujo de trabajo](workflow.md#numeración) explica cómo obtener el siguiente número.

| ID | Nombre | Estado | Tipo | Dependencias | Especificación | Revisión final |
| --- | --- | --- | --- | --- | --- | --- |
| SPEC-001 | Razonamiento adaptativo | LEGACY | Funcionalidad | ninguna | [overview.md](001-razonamiento-adaptativo/spec/overview.md) | — |
| SPEC-002 | Recuperación de QA y diagnóstico de comprobaciones | LEGACY | Funcionalidad | ninguna | [overview.md](002-recuperacion-qa/spec/overview.md) | — |
| SPEC-003 | Integridad y continuidad de las revisiones | LEGACY | Funcionalidad | SPEC-002 | [overview.md](003-integridad-y-continuidad/spec/overview.md) | — |
| SPEC-004 | Esfuerzo de razonamiento de la revisión ordinaria en modo Adaptativo | CANCELLED | Funcionalidad | SPEC-008, SPEC-010 | [spec.md](004-razonamiento-qa/spec.md) | — |
| SPEC-005 | Adopción de SDD para el desarrollo de Custodia | VERIFIED | Proceso | ninguna | [spec.md](005-sdd-foundation/spec.md) | [revisión final](005-sdd-foundation/reviews/final-review.md) |
| SPEC-006 | Estabilidad de las revisiones de QA | VERIFIED | Corrección | SPEC-003 | [spec.md](006-estabilidad-qa/spec.md) | [revisión final](006-estabilidad-qa/reviews/final-review.md) |
| SPEC-007 | Productividad por trabajo aprobado | VERIFIED | Funcionalidad | SPEC-006 | [spec.md](007-productividad/spec.md) | [revisión final](007-productividad/reviews/final-review.md) |
| SPEC-008 | Precisión y coste de la revisión independiente | VERIFIED | Funcionalidad | SPEC-007 | [spec.md](008-revision-eficiente/spec.md) | [revisión final](008-revision-eficiente/reviews/final-review.md) |
| SPEC-009 | Capturas temporales y crecimiento de Git | VERIFIED | Funcionalidad | SPEC-006 | [spec.md](009-capturas/spec.md) | [revisión final](009-capturas/reviews/final-review.md) |
| SPEC-010 | Ensayo real del esfuerzo de razonamiento en QA | VERIFIED | Funcionalidad | SPEC-008, SPEC-012, SPEC-013, SPEC-014 | [spec.md](010-ensayo-real-revision/spec.md) | [final-review.md](010-ensayo-real-revision/reviews/final-review.md) |
| SPEC-011 | Versionado coherente de Custodia | VERIFIED | Proceso | ninguna | [spec.md](011-versionado/spec.md) | [revisión final](011-versionado/reviews/final-review.md) |
| SPEC-012 | Disponibilidad del motor antes de las pruebas de inferencia | VERIFIED | Corrección | SPEC-008 | [spec.md](012-disponibilidad-motor/spec.md) | [revisión final](012-disponibilidad-motor/reviews/final-review.md) |
| SPEC-013 | Evidencia de detección y pruebas ejecutadas en live y live-queue | VERIFIED | Corrección | SPEC-012 | [spec.md](013-evidencia-live/spec.md) | [revisión final](013-evidencia-live/reviews/final-review.md) |
| SPEC-014 | Clasificación ciega y decisión del ensayo de QA | VERIFIED | Corrección | SPEC-008 | [spec.md](014-decision-ensayo-qa/spec.md) | [revisión final](014-decision-ensayo-qa/reviews/final-review.md) |
| SPEC-015 | Detección de versiones omitidas y referencias legadas ausentes | VERIFIED | Corrección | SPEC-011 | [spec.md](015-validacion-versiones/spec.md) | [revisión final](015-validacion-versiones/reviews/final-review.md) |
| SPEC-016 | Segunda ronda del ensayo real de QA | VERIFIED | Corrección | SPEC-008, SPEC-010, SPEC-012, SPEC-013, SPEC-014 | [spec.md](016-segunda-ronda-ensayo-qa/spec.md) | [revisión final](016-segunda-ronda-ensayo-qa/reviews/final-review.md) |
| SPEC-017 | Adaptativo de tres niveles | VERIFIED | Funcionalidad | SPEC-007, SPEC-008, SPEC-010 | [spec.md](017-adaptativo-tres-niveles/spec.md) | [revisión final](017-adaptativo-tres-niveles/reviews/final-review.md) |
| SPEC-018 | Ensayo real del razonamiento adaptativo de tres niveles | VERIFIED | Funcionalidad | SPEC-012, SPEC-013, SPEC-017 | [spec.md](018-ensayo-real-adaptativo/spec.md) | [revisión final](018-ensayo-real-adaptativo/reviews/final-review.md) |
| SPEC-019 | Integración continua de la suite | VERIFIED | Proceso | ninguna | [spec.md](019-integracion-continua/spec.md) | [revisión final](019-integracion-continua/reviews/final-review.md) |
| SPEC-020 | Detección de aprobaciones invalidadas | VERIFIED | Proceso | ninguna | [spec.md](020-vigencia-aprobaciones/spec.md) | [revisión final](020-vigencia-aprobaciones/reviews/final-review.md) |
| SPEC-021 | Casos de QA más difíciles para el banco de revisión | VERIFIED | Funcionalidad | SPEC-008, SPEC-010 | [spec.md](021-casos-qa-dificiles/spec.md) | [revisión final](021-casos-qa-dificiles/reviews/final-review.md) |
| SPEC-022 | Versiones publicadas en GitHub | VERIFIED | Proceso | SPEC-019 | [spec.md](022-releases-github/spec.md) | [revisión final](022-releases-github/reviews/final-review.md) |
| SPEC-023 | Decisiones de gobierno del repositorio | VERIFIED | Proceso | ninguna | [spec.md](023-gobierno-repositorio/spec.md) | [revisión final](023-gobierno-repositorio/reviews/final-review.md) |
| SPEC-024 | Regla de pausa de los proyectos nuevos en AGENTS.md | VERIFIED | Documentación | ninguna | [spec.md](024-pausa-proyectos-nuevos/spec.md) | [revisión final](024-pausa-proyectos-nuevos/reviews/final-review.md) |
| SPEC-025 | Comprobaciones largas sin cortes ni repeticiones | VERIFIED | Funcionalidad | ninguna | [spec.md](025-comprobaciones-largas/spec.md) | [revisión final](025-comprobaciones-largas/reviews/final-review.md) |
| SPEC-026 | Límite de una herramienta con el reloj de un equipo recién arrancado | VERIFIED | Corrección | SPEC-025 | [spec.md](026-reloj-reciente/spec.md) | [revisión final](026-reloj-reciente/reviews/final-review.md) |
| SPEC-027 | Internet permanente para el modelo local | VERIFIED | Seguridad | ninguna | [spec.md](027-internet-permanente/spec.md) | [revisión final](027-internet-permanente/reviews/final-review.md) |
| SPEC-028 | Creación guiada y documentación sin decisiones abiertas | VERIFIED | Funcionalidad | SPEC-027 | [spec.md](028-creacion-guiada/spec.md) | [revisión final](028-creacion-guiada/reviews/final-review.md) |
| SPEC-029 | Panel más claro, velocidades fiables y detección de agentes | VERIFIED | Funcionalidad | SPEC-028 | [spec.md](029-panel-y-telemetria/spec.md) | [revisión final](029-panel-y-telemetria/reviews/final-review.md) |
| SPEC-030 | Versiones agrupadas e instrucciones históricas | VERIFIED | Proceso | ninguna | [spec.md](030-versiones-agrupadas/spec.md) | [revisión final](030-versiones-agrupadas/reviews/final-review.md) |
| SPEC-031 | Correcciones de la auditoría general | VERIFIED | Corrección | SPEC-029 | [spec.md](031-auditoria-general/spec.md) | [revisión final](031-auditoria-general/reviews/final-review.md) |
| SPEC-032 | Revisión antes de las comprobaciones largas | VERIFIED | Funcionalidad | SPEC-025 | [spec.md](032-revision-antes-de-comprobar/spec.md) | [revisión final](032-revision-antes-de-comprobar/reviews/final-review.md) |
| SPEC-033 | Lectura de las capturas temporales | VERIFIED | Seguridad | SPEC-032 | [spec.md](033-lectura-de-capturas/spec.md) | [revisión final](033-lectura-de-capturas/reviews/final-review.md) |
| SPEC-034 | Entrega con la suite completa pendiente | VERIFIED | Corrección | SPEC-032 | [spec.md](034-entrega-con-suite-pendiente/spec.md) | [revisión final](034-entrega-con-suite-pendiente/reviews/final-review.md) |
| SPEC-035 | Fallos completos y límites de las comprobaciones | VERIFIED | Corrección | SPEC-032, SPEC-034 | [spec.md](035-fallos-completos/spec.md) | [revisión final](035-fallos-completos/reviews/final-review.md) |
| SPEC-036 | Sesiones sin instantáneas de OpenCode | VERIFIED | Corrección | ninguna | [spec.md](036-sin-instantaneas/spec.md) | [revisión final](036-sin-instantaneas/reviews/final-review.md) |

## Notas

- `LEGACY` indica trabajo implementado antes de la adopción del flujo, sin las revisiones que exige ahora. SPEC-001 se implementó en `e9d24eb`. SPEC-002 y SPEC-003 se implementaron en `b15dae7`. Su validación está en el [registro de validación](../docs/development/validation.md).
- SPEC-004 era una propuesta legada sin implementar. Se reescribió el 2026-12-17 en el formato vigente en su misma carpeta, donde conserva la propuesta original como [registro](004-razonamiento-qa/spec/overview.md). Su revisión de especificación está aprobada. Se canceló el 2026-12-18 por decisión del responsable, porque el ensayo real de SPEC-010 se cerró sin veredicto.
