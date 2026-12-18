# Revisión · SPEC-013 · T003

## Ronda 1 · 2026-12-18

- Especificación: SPEC-013
- Alcance: T003 (commits 69c7aaff1039 y 85c4bd81db32): causa de cierre de `live` y `live-queue`
- Fecha: 2026-12-18
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Sonnet 5.5
- Documentos evaluados: `specs/013-evidencia-live/spec.md`, `plan.md`, `tasks.md`, `tests/live_evidence.py`, `tests/live.py`, `tests/live_queue.py`, `tests/test_live_evidence.py`, `docs/development/testing.md`, `docs/development/validation.md`
- Commit revisado: 85c4bd81db32

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git diff 85c4bd81db32 HEAD` | Solo cambia `tasks.md` (campo Commit); se revisa en el árbol sin worktree |
| `./custodia test` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 412 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_engine.py` | 12 pruebas, OK |
| `python3 -m unittest discover -s tests -p test_live_evidence.py` | 18 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Código 0; recomendación y advertencia de simulación intactas |
| `tests/live.py` como `__main__` con oficina doble y informe previo: turnos agotados (5 turnos con `FAIL`) | Código 1; causa «agotamiento de los turnos»; `live.json` idéntico byte a byte |
| Ídem: cinco `SILENT` | Código 1; «ausencia de dictamen válido»; informe conservado |
| Ídem: `SILENT` con estado `blocked` | Código 1; «bloqueo»; informe conservado |
| Ídem: `GATE` con estado `blocked` | Código 1; «rechazo de la prueba de aceptación»; informe conservado |
| Ídem: excepción con texto, ruta y sesión sintéticos | Código 1; «fallo técnico · error: RuntimeError»; sin el texto, la ruta ni la sesión; informe conservado |
| `tests/live_queue.py` como `__main__` con reloj simulado y proyectos `running` | Código 1; «agotamiento del plazo»; `live-queue.json` idéntico |
| Ídem: un proyecto `blocked` con un `SILENT` registrado | Código 1; «bloqueo»; informe conservado |
| Líneas de diagnóstico (stderr) de todos los escenarios | Sin la nota del modelo, rutas ni identificadores de sesión; solo causa, fase y recuentos |
| Lectura de `diagnose`/`LABELS`, `conduct`/`run`, `conduct`/`main` | Los informes solo se escriben tras el diagnóstico y los controles; cada causa tiene etiqueta distinta |
| Controles de T001 (rechazo con `FAIL`, falso OK por `QA_GATE`) y T002 (recuento en Bubblewrap, `addSubTest`) | Intactos: sus pruebas pasan y el diff solo añade código |
| `testing.md` y `validation.md` frente al comportamiento | Coinciden: cinco causas, código 1, informe conservado, límite del recuento y 18/12 pruebas |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/live_queue.py` (`main`, manejador de excepciones) | SPEC-013-FR-004 | `main(evidence=None)` hace que un fallo técnico termine en `AttributeError` en vez de un `Failure` con diagnóstico, porque `setdefault` no sustituye un `None` explícito y el manejador llama a `options["evidence"].snapshot()`. Reproducido. Ningún llamador pasa `None`. | Usar `options["evidence"] = options.get("evidence") or Evidence()`. |
| R1-02 | LOW | `tests/live_evidence.py` (`diagnose`) | SPEC-013-FR-004 | La distinción entre «aceptación» y «bloqueo» depende del último resultado registrado. En la cola ese último evento puede ser de otro proyecto, y en `live` un cierre sin trabajo pendiente y sin estado terminal se etiqueta «bloqueo». No incumple el criterio con los escenarios especificados. | Opcional: documentar la heurística o filtrar por proyecto bloqueado. |

### Limitaciones

No se ejecutó inferencia real ni `live` o `live-queue` con motor, y no se midieron el plazo de 720 s ni los cinco turnos reales. Los recorridos de `__main__` se reprodujeron con dobles de `Office`, de reloj y de motor. `live` imprime por stdout las sesiones con su nota (comportamiento anterior a T003, no es un diagnóstico). Ninguno de los hallazgos bloquea la aceptación: FR-004, NFR-001 y AC-005 se cumplen.

- Veredicto: APPROVED
