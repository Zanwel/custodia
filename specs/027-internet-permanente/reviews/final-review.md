# Revisión · SPEC-027

## Ronda 1 · 2026-12-22

- Especificación: SPEC-027
- Alcance: auditoría final de SPEC-027 completa, desde `9ac3522` (sin incluir) hasta el commit revisado
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `specs/027-internet-permanente/`, `specs/index.md`, `CHANGELOG.md`, ambos README, `docs/` y el diff de código, panel y pruebas
- Commit revisado: 98e56a8c97db

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio antes de escribir este informe |
| `./custodia test` con datos y raíz temporales | 631 pruebas, 1 omitida, 0 fallos |
| `node --check web/app.js` y `git diff --check 9ac3522 HEAD` | Sin errores |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium | Correcto en español e inglés a 320, 360, 390 y 1280 px |
| `python3 tests/vigencia.py` | Candidato en las revisiones de especificación y de T001: `tasks.md` en `eaa3ae0`. Solo cambia estado, casilla, QA y la lista `Archivos` (R1-02 de T001). No es sustancial y el commit que pide la auditoría lo explica |
| Encargos generados con `brief` y `nudge` en DEV, FIX, QA y auditoría, en los modos `plan`, `spec` y `watch` | Todos contienen «Tienes Internet» y ninguno «No hay acceso a Internet». `receipt_prompt` no menciona la red |
| Sesión real de OpenCode en Bubblewrap contra un motor simulado en loopback, con Context7 redirigido a un puerto sin servicio | Con una configuración validada a partir de `internet=False`: el agente recibe `webfetch` y las variables de proxy, y el proxy responde 403 a un destino de loopback. Con `internet=False` puesto en memoria: sin `webfetch` ni proxy |
| Lectura de `core/` | `validate`, `POLICY`, `configure`, `settings`, `profile`, `invoke`, `execute`, `document` y `nudge` son coherentes con el plan. `configure` descarta el campo en configuración automática y personalizada |
| `git diff 9ac3522 HEAD` de `core/net.py`, `core/agents.py`, `core/bridge.py` y `core/sandbox.py` | Los tres primeros no cambian. En `core/sandbox.py` solo cambian los dos lectores del campo. `sandbox.check` sigue sin proxy |
| Búsqueda de textos sobre la red en README, `docs/` y `web/` | Ningún texto vigente ofrece desactivarla |

### Requisitos y criterios

| Requisito | Criterio | Resultado |
| --- | --- | --- |
| SPEC-027-FR-001 | AC-001 | Cumplido: perfil, proxy, encargos y continuaciones |
| SPEC-027-FR-002 | AC-002 | Cumplido: sin campo `internet` y diagnóstico con «Con clave» o «Anónimo» |
| SPEC-027-FR-003 | AC-003 | Cumplido: el campo se ignora y no figura en `motor.json` ni en `/api/state` |
| SPEC-027-FR-004 | AC-004 | Cumplido: la configuración antigua se carga, conserva sus campos y tiene red |
| SPEC-027-FR-005 | AC-005 | Cumplido: la documentación y la ayuda en ambos idiomas advierten del envío de contenido |
| SPEC-027-NFR-001 | AC-006 | Cumplido |
| SPEC-027-NFR-002 | AC-007 | Cumplido: solo una configuración construida en memoria quita la red. No hay vía desde el panel, la CLI ni `motor.json` |

### Definition of Done

| # | Resultado |
| --- | --- |
| 1 a 4 | Requisitos MUST satisfechos, T001 verificada, suite correcta y diff completo sin regresiones detectadas. La especificación no tiene `quickstart.md` |
| 5 y 6 | Sin hallazgos CRITICAL ni HIGH. Se conservan los principios III y IV. La retirada del permiso consta autorizada en las aclaraciones (III.7) |
| 7 y 8 | Incompatibilidad declarada, sin migración de archivos. Documentación, README y registro actualizados |
| 9 a 12 | Esta auditoría, con las órdenes anteriores como evidencia. Trabajo en commits locales. Limitaciones registradas abajo |
| 13 | `3.0.0` sobre `2.10.1`, incremento `MAJOR` justificado y con contrato afectado. Cabecera, `CHANGELOG.md`, `VERSION` y Configuración coinciden |

### Hallazgos

No hay hallazgos nuevos. R1-01 de la revisión de T001 (LOW, faltan aserciones de `brief` para FIX, QA y auditoría) sigue como deuda aceptada: las tres fases usan la misma indicación de red, comprobada en esta ronda. R1-02 está corregido.

### Limitaciones

No se ejecutó inferencia real ni se accedió a Internet ni a Context7 desde una sesión: las herramientas `context7_*` se comprobaron en el perfil generado, no en la sesión real. No se repitió el control negativo del panel de la revisión de T001. No se leyeron `.local/` ni archivos ignorados. Nada de esto bloquea la aceptación.

- Veredicto: APPROVED
