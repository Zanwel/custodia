# Definition of Done

Una especificación pasa a `VERIFIED` solo cuando se cumplen los 13 criterios con su evidencia. El auditor de la fase 11 comprueba la lista y su veredicto la acredita.

| # | Criterio | Evidencia | Fase |
| --- | --- | --- | --- |
| 1 | Todos los requisitos obligatorios están satisfechos | El auditor contrasta cada requisito MUST con el resultado y lo indica en `reviews/final-review.md` | [11. Final Audit](workflow.md#fases) |
| 2 | Todas las tareas obligatorias están verificadas | Casillas `[x]` y revisiones `APPROVED` en `reviews/`. `./custodia test` comprueba la correspondencia | 9. Task QA |
| 3 | Las pruebas pertinentes pasan | Salida de `./custodia test` y de las validaciones de `quickstart.md` cuando exista registrada en la auditoría | 11. Final Audit |
| 4 | No hay regresiones conocidas introducidas por el cambio | La suite completa pasa y el auditor revisa el diff completo de la especificación | 10. Convergence y 11. Final Audit |
| 5 | Los hallazgos bloqueantes están resueltos | Ninguna revisión deja hallazgos CRITICAL ni HIGH abiertos | 9. Task QA y 11. Final Audit |
| 6 | Se conservan las garantías de seguridad | Comprobación de los principios III y IV de la constitución, seguridad y aislamiento, y de la lista de seguridad, si existe, en la auditoría | 11. Final Audit |
| 7 | Los contratos son compatibles o están migrados | Sección de compatibilidad de `plan.md` y su comprobación en la auditoría | 3. Plan y 11. Final Audit |
| 8 | La documentación afectada está actualizada | `docs/`, los README y `CHANGELOG.md` describen el comportamiento nuevo | 8. Implement y 11. Final Audit |
| 9 | La auditoría final independiente está aprobada | Último veredicto `APPROVED` en `reviews/final-review.md` | 11. Final Audit |
| 10 | Existe evidencia reproducible | Órdenes de `quickstart.md` o de las tareas, con resultados que el auditor reproduce | 11. Final Audit |
| 11 | El trabajo está guardado en commits locales | `git status` sin trabajo pendiente del alcance y commits citados en `tasks.md` y en las revisiones | 8. Implement |
| 12 | Las limitaciones de la validación están documentadas | Sección de limitaciones de la auditoría y, si procede, [registro de validación](../docs/development/validation.md) | 11. Final Audit |
| 13 | La versión está asignada y es coherente con el registro | El auditor verifica el diff de la primera convergencia y, si se reabrió la especificación y cambió su incremento, el diff de ese recálculo. Comprueba el incremento y su justificación cuando corresponda. La versión de la cabecera coincide con su propia sección del registro. La constante y Configuración coinciden con la sección más reciente según [Versionado](workflow.md#versionado) | 10. Convergence y 11. Final Audit |

El push no forma parte de esta definición. Una especificación puede estar verificada en local y pendiente de autorización para publicarse.

## Niveles de avance

| Nivel | Significado | Cómo se acredita |
| --- | --- | --- |
| Tarea implementada | El implementador terminó la tarea y su commit existe | Estado `IMPLEMENTED` en `tasks.md` |
| Tarea verificada | Un revisor independiente aprobó la tarea | Estado `VERIFIED`, casilla `[x]` y revisión `APPROVED` |
| Especificación verificada | Se cumple esta definición | Estado `VERIFIED` en `spec.md` y en el índice, con auditoría final `APPROVED` |
| Versión publicada | Los commits están integrados en `main` y publicados en el remoto oficial tras una autorización expresa | `origin/main` contiene los commits. `custodia update` solo distribuye desde esa rama, así que publicar otra rama no publica una versión. Lo regula el principio XI de la [constitución](constitution.md#xi-git-y-publicación) |

Cada nivel es independiente del siguiente: una tarea implementada no está verificada, y una especificación verificada no está publicada.
