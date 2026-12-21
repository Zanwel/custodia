# Roadmap

Propuestas y decisiones identificadas que todavía no tienen una especificación aprobada. Una entrada no autoriza a implementar nada: para empezar, se crea una especificación según el [flujo de trabajo](workflow.md). Cada entrada cita la fuente que la justifica.

## Decisiones pendientes del responsable del proyecto

| Tema | Situación | Fuente |
| --- | --- | --- |
| Licencia | El repositorio es público y no declara licencia | Hallazgo H8 de la [investigación de SPEC-005](005-sdd-foundation/research.md#hallazgos-de-la-auditoría) |
| Canal privado de vulnerabilidades | El aviso privado de vulnerabilidades de GitHub está desactivado. `SECURITY.md` explica qué hacer mientras tanto | Hallazgo H8 de SPEC-005 |
| Perfiles versionados de agentes | Perfiles de arquitecto, implementador y revisor para Claude Code, Codex u OpenCode. Requieren cambiar `.gitignore`, que excluye `.claude/`, `.codex/` y `.opencode/`, y un análisis de seguridad | Decisión del responsable del 2026-12-14, en las [aclaraciones de SPEC-005](005-sdd-foundation/spec.md#aclaraciones) |
| Canal para incidencias de conducta | Acordar cómo comunicar y gestionar incidentes sin divulgar datos personales | SR-15 de la [revisión de SPEC-005](005-sdd-foundation/reviews/spec-review.md) |
| Exclusiones locales | Evaluar la exclusión de `CLAUDE.local.md`, que puede contener instrucciones personales. No prepararlo en Git | SR-21 de la misma revisión y FR-017 |

## Propuestas

| Propuesta | Situación | Fuente |
| --- | --- | --- |
| Razonamiento del revisor en modo Adaptativo | [SPEC-004](004-razonamiento-qa/spec.md) se canceló el 2026-12-18: el ensayo real de SPEC-010 se cerró sin veredicto y el responsable decidió conservar la política vigente. Reabrirla exige una especificación nueva con una segunda ronda del ensayo | [Resumen de SPEC-004](004-razonamiento-qa/spec/overview.md) |
| Segunda ronda del ensayo real de QA | SPEC-010 cerró su primera ejecución sin veredicto porque la clasificación ciega resultó imposible con los recibos del motor. La [segunda ronda](016-segunda-ronda-ensayo-qa/spec.md) incorpora un piloto y clasificación humana | [Registro de validación](../docs/development/validation.md#ensayo-real-de-qa-spec-010) |
| Medición del razonamiento adaptativo | La comparación de rendimiento con inferencia real de SPEC-001 sigue pendiente | [Resumen de SPEC-001](001-razonamiento-adaptativo/spec/overview.md) |
| Comparación de Muy alto y de un nivel intermedio en QA | SPEC-010 solo compara la política anterior, Alto uniforme y la candidata. Probar `xhigh` o `medium` exigiría ampliar el ensayo | [SPEC-004](004-razonamiento-qa/spec.md#fuera-de-alcance) |
| Detección de aprobaciones invalidadas | `./custodia test` no detecta cambios posteriores al commit revisado. Hoy se comprueban a mano | [Trazabilidad del flujo de trabajo](workflow.md#trazabilidad) |
| Integración continua | No hay ejecución automática de `./custodia test` en GitHub | Hallazgo H8 de SPEC-005 |
| Alcance del revisor de QA | En una noche de uso con un modelo local, el revisor añadió criterios que la tarea no pedía y sus rechazos mezclaban mejoras con defectos del criterio. Acotar el encargo y distinguir observaciones de defectos | [Investigación de SPEC-006](006-estabilidad-qa/research.md) |
| Casos de QA más difíciles | [SPEC-021](021-casos-qa-dificiles/spec.md) añade las familias G a K y un piloto con criterio de saturación. Falta ejecutar el piloto real, con autorización del responsable, y, si el conjunto resulta apto, decidir en una especificación posterior si entra en el ensayo de QA | Saturación de los seis pares en SPEC-010 |
