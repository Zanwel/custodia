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
| Segunda ronda del ensayo real de QA | SPEC-010 cerró su primera ejecución sin veredicto porque la clasificación ciega resultó imposible con los recibos del motor. La [segunda ronda](016-segunda-ronda-ensayo-qa/spec.md) también cerró sin veredicto, en su piloto: solo el 50 al 58 % de los rechazos se pudieron presentar a ciegas, por debajo de los dos tercios exigidos. Una tercera ronda necesitaría recibos más neutros o un criterio de validez distinto | [Registro de validación](../docs/development/validation.md#segunda-ronda-del-ensayo-de-qa-spec-016) |
| Medición del razonamiento adaptativo | [SPEC-018](018-ensayo-real-adaptativo/spec.md) midió con el motor local la escala de tres niveles: tiene ventaja frente a Muy alto fijo y ninguna frente a Bajo fijo. Siguen sin medir Predeterminado del motor y las subidas de nivel tras un rechazo, que sus escenarios no provocaron | [Registro de validación](../docs/development/validation.md#ensayo-real-del-adaptativo-spec-018) |
| Comparación de Muy alto y de un nivel intermedio en QA | SPEC-010 solo compara la política anterior, Alto uniforme y la candidata. Probar `xhigh` o `medium` exigiría ampliar el ensayo | [SPEC-004](004-razonamiento-qa/spec.md#fuera-de-alcance) |
| Casos de QA más difíciles | El piloto real de [SPEC-021](021-casos-qa-dificiles/spec.md) declaró saturado el conjunto G a K: el revisor no cometió ningún error en 40 revisiones. Un conjunto útil para comparar políticas necesitaría casos más difíciles todavía | [Registro de validación](../docs/development/validation.md#piloto-del-conjunto-difícil-spec-021) |
