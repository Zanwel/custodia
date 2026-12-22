# Revisión · SPEC-031-T001

## Ronda 1 · 2026-12-22

- Especificación: SPEC-031
- Alcance: T001 (panel), commit 5b00f91
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo, sin participación en el trabajo revisado
- Modelo: Claude Opus 5.6
- Documentos evaluados: `spec.md`, `plan.md` y `tasks.md` de `specs/031-auditoria-general/`, `web/app.js`, `tests/panel_overview.cjs`, `tests/panel_overview.py`, `docs/architecture/frontend.md`, `docs/development/validation.md`, `README.md` y `README.en.md`
- Commit revisado: 839f60b9ebd7

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD en el commit revisado y árbol limpio |
| `./custodia test` | 733 pruebas, `OK` |
| Suite en un clon temporal del commit 5b00f91 | 721 pruebas, sin fallos |
| `node --check web/app.js` | Correcto |
| `panel_overview`, `panel_creation` y `panel_reasoning` en Chromium, en español e inglés a 320, 360, 390 y 1280 px | Pasan las 24 combinaciones, sin errores de consola |
| `panel_overview` con el `web/app.js` anterior | Falla en la primera comprobación nueva, la de los desplegables abiertos |
| AC-001 con una sonda propia, con hitos y sin ellos | Al abrir se ven 142 filas, 100 aprobadas, y el botón del resto. **Todas** recién abierta la ficha muestra 225 sin el botón, también tras un refresco. Un desplegable cerrado sigue cerrado. Con el código anterior se ven 42 en los tres casos |
| AC-002 con una sonda propia y el recorrido | En documentación no aparecen **Editar criterio** ni **Desbloquear**. En implementación aparecen los dos. **Desbloquear** no aparece en un supervisor externo |
| AC-003 con una sonda propia | El contador indica 2 y la vista muestra dos proyectos. Con el contador anterior también indica 2 (R1-01) |
| AC-004 con una sonda propia | Título «Project» y aviso en inglés. Con el código anterior ambos están en español |
| Diez variantes del panel o del recorrido, cada una con un cambio revertido, en inglés a 1280 px | El recorrido detecta nueve: desplegables, límite, `sift()` tras `render()`, **Editar criterio**, **Desbloquear** en documentación y en externos, título, aviso y la excepción nueva de textos sin traducir, que es necesaria. No detecta la del contador (R1-01) |
| AC-010: diff de la rama desde 2382c2d | No cambian `core/sandbox.py`, `core/net.py`, `core/bridge.py` ni `core/agents.py` |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/panel_overview.cjs:515` | SPEC-031-FR-003, SPEC-031-AC-003 | La corrección del contador no tiene una regresión efectiva. El recorrido añade a la vez una documentación en espera, que el contador anterior omitía, y un supervisor externo en marcha, que contaba de más. Los dos errores se compensan: con la expresión anterior del contador, el recorrido completo pasa. El escenario literal de AC-003 tiene el mismo problema y también da 2 con el código anterior. No se cumplen el principio VIII.1 ni el criterio de éxito de `spec.md` («Cada fallo de la tabla tiene una prueba que falla con el código anterior»). El comportamiento nuevo es correcto | Comparar el contador con la vista también con cada caso por separado, por ejemplo tras añadir **Doc** y antes de añadir el supervisor externo. Comprobar que falla con la expresión anterior |
| R1-02 | LOW | `web/app.js:736` | SPEC-031-FR-001 | El comentario de `taskGroups()` sigue diciendo que lo aprobado va «al final, plegado», pero los desplegables ya empiezan abiertos | Actualizar el comentario |

### Limitaciones

- Datos sintéticos y Chromium. No se probaron otros navegadores ni un supervisor externo real. No bloquea la aceptación.
- Las variantes con un cambio revertido se ejecutaron solo en inglés a 1280 px. No bloquea la aceptación.

- Veredicto: CHANGES_REQUESTED
