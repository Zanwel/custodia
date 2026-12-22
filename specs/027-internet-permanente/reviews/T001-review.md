# Revisión · SPEC-027

## Ronda 1 · 2026-12-22

- Especificación: SPEC-027
- Alcance: T001
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: `spec.md`, `plan.md` y `tasks.md` de SPEC-027, y el diff de `a6eeffef3006` (código, pruebas, panel, README y `docs/`)
- Commit revisado: a6eeffef3006

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en `5452d9de141c`, árbol limpio. Respecto a `a6eeffef3006` solo cambia `tasks.md` al solicitar la revisión |
| `./custodia test` con datos y raíz temporales | 631 pruebas, 1 omitida, 0 fallos. El mismo resultado ejecutando los módulos en procesos separados |
| `node --check web/app.js` y `git diff --check 9ac3522 a6eeffef3006` | Sin errores |
| `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium | Correcto en español e inglés a 320, 360, 390 y 1280 px |
| Control negativo del panel: `web/app.js` de `9ac3522` con la prueba nueva, en copia temporal | Falla en la primera combinación, porque sigue presente el campo `internet`. El recorrido se detiene ahí y no se comprobaron las otras siete |
| Controles negativos del código en copias temporales: valor por defecto de `invoke` y de `profile`, encargo de documentación, continuación y encargo de una sesión nueva | Cada alteración hace fallar al menos una prueba nueva o actualizada |
| AC-001: `brief` y `nudge` en fases DEV, FIX, QA, auditoría y QA visual, en modos `plan`, `spec` y `watch`, con todos los motivos de continuación | Todos contienen «Tienes Internet» y ninguno «No hay acceso a Internet». `receipt_prompt` no menciona la red. El encargo de documentación y su continuación usan `NETWORK` sin la orden de dependencias en `/work` |
| AC-003: acción `configure` por HTTP contra un panel temporal, con `internet` a `0` y a `1` y otro campo cambiado | Respuesta 200, el otro campo cambia y ni `motor.json` ni `config` de `/api/state` contienen `internet` |
| AC-004: `motor.json` antiguo manual con campos personalizados, solo con `{"internet": false}` y con un modelo no válido | Conserva los campos personalizados y las políticas, no expone `internet` y el perfil permite la red |
| AC-005: búsqueda de textos sobre la opción en `core/`, `web/`, README y `docs/` | Ningún texto vigente ofrece desactivarla. El entorno de los agentes y la ayuda en ambos idiomas advierten del envío de contenido a sitios públicos |
| AC-006: `git diff 9ac3522` de `core/net.py`, `core/sandbox.py`, `core/agents.py` y `core/bridge.py` | Solo cambian los dos lectores del campo en `core/sandbox.py`. Montajes, herramientas denegadas y `sandbox.check` sin cambios |
| AC-007: lectura de los bancos y de las pruebas de transporte | Pasan `internet=False` en memoria a configuraciones ya validadas, que no vuelven a pasar por `validate`. Las pruebas de transporte pasan |

El código cumple FR-001 a FR-005 y NFR-001 y NFR-002. La retirada del permiso de desactivar la red consta autorizada por el responsable en las aclaraciones de `spec.md`. No se detectan regresiones ni cambios fuera de alcance.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `tests/test_audit.py:55` | SPEC-027-FR-001, SPEC-027-AC-001 | Las pruebas de encargos nuevos solo ejercitan desarrollo y documentación. Los de corrección, revisión y auditoría que cita el criterio no tienen aserción propia; `nudge` sí se prueba en DEV, FIX y QA. Hoy se cumple porque todos comparten la variable `network` de `brief`, verificado a mano en esta ronda | Añadir a `Network` una aserción de `brief` para FIX, QA y auditoría |
| R1-02 | LOW | `specs/027-internet-permanente/tasks.md` (campo `Archivos` de T001) | Trazabilidad (IX.1) | El commit modifica también `tests/test_audit.py`, `tests/test_productivity.py` y `tests/panel_reasoning.py`, que no figuran en `Archivos`. Solo consta en el mensaje del commit | Añadirlos al campo al registrar el resultado |

Ambos pueden aceptarse como deuda: no afectan a la aceptación ni al comportamiento.

### Limitaciones

No se ejecutó inferencia real ni se abrió una sesión de OpenCode con salida efectiva a Internet: el proxy y Context7 se comprobaron mediante el perfil generado, el arranque simulado de los servicios y las pruebas locales. No bloquea la aceptación. El diagnóstico de Context7 se recorrió en el navegador con el estado de credencial del entorno de prueba; el otro estado se comprobó por lectura del código.

- Veredicto: APPROVED
