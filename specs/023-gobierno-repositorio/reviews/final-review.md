# Revisión · SPEC-023

## Ronda 1 · 2026-12-21

- Especificación: SPEC-023
- Alcance: auditoría final de la especificación completa: T001 a T004, la asignación de la versión 2.9.2 y la Definition of Done
- Fecha: 2026-12-21
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.5
- Documentos evaluados: `specs/023-gobierno-repositorio/{spec,plan,tasks,analysis}.md`, `checklists/requirements.md`, `reviews/`, `LICENSE`, `README.md`, `README.en.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.gitignore`, `docs/development/{claude-code,codex,opencode}.md`, `docs/reference/configuration.md`, `core/common.py`, `CHANGELOG.md`, `specs/README.md`, `specs/roadmap.md`, `specs/index.md`
- Commit revisado: 470910f2f4a1

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es 470910f2f4a1 y el árbol está limpio |
| `git diff 7ccdb95 HEAD` (diff completo desde `main`) | Solo documentación, `.gitignore`, `LICENSE`, la constante `VERSION` y los artefactos de la especificación. Sin cambios de código funcional, de `web/` ni de dependencias |
| `./custodia test` | 582 pruebas, OK (1 omitida: `test_display`, «Pantalla virtual sin preparar», ajena al alcance) |
| `python3 tests/vigencia.py` | T001 a T004 vigentes. `spec-review` tiene como candidato 0167926, que solo alinea la sección Alcance con FR-006 ya aprobado (resolución del R3-01 LOW) y cambia estados: no es sustancial |
| `gh api licenses/mit`, sustituyendo `[year]` y `[fullname]`, frente a `LICENSE` | Texto idéntico. `LICENSE` tiene un salto de línea final adicional (1064 bytes frente a 1063 de la plantilla); ver R1-01 |
| `gh api repos/Zanwel/custodia/private-vulnerability-reporting` | `{"enabled":true}` |
| `gh api repos/Zanwel/custodia` (lectura) | `license` es `null`: SPEC-023 no está publicada. `origin/main` sigue en 7ccdb95, sin envíos de esta especificación |
| `git check-ignore -v` con `CLAUDE.local.md`, `core/CLAUDE.local.md` y `docs/sub/dir/CLAUDE.local.md` (con y sin `--no-index`) | Los tres ignorados por `.gitignore:16` |
| `.gitignore` | Conserva `.agents/`, `.claude/`, `.codex/`, `.opencode/`; el diff no elimina ninguna línea |
| `grep -rniE "decisi(ón\|ones) pendiente" README.md README.en.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md docs/ specs/README.md` | Sin resultados (código 1) |
| `specs/roadmap.md` | La sección de decisiones pendientes no tiene filas, remite a las aclaraciones de SPEC-023 y registra los perfiles sin versionar |
| Búsqueda de restos obsoletos fuera de `borradores/` y de especificaciones cerradas («no declara licencia», «versiones etiquetadas», «aviso privado desactivado», ancla de decisiones pendientes) | Sin restos en la documentación vigente |
| `SECURITY.md` | Explica el aviso privado desde la pestaña Security, qué no publicar y las versiones con soporte (la más reciente, por `main` y una release nueva, sin corregir releases anteriores). Sin datos personales |
| `CODE_OF_CONDUCT.md`, apartado Aplicación | Issue sin detalles, repositorio privado temporal con invitación solo a quien informa, eliminación al cerrar, límites (cuenta de GitHub e issue que revela la cuenta) y remisión a la denuncia de abuso de GitHub si el responsable está implicado. Enlace externo responde 200 |
| README en los dos idiomas y `CONTRIBUTING.md` | Sección «Licencia»/«License» equivalente con enlace a `LICENSE`; `CONTRIBUTING.md` acepta las contribuciones bajo MIT |
| Guías de Claude Code, Codex y OpenCode | Remiten a las aclaraciones de SPEC-023; la de Claude Code indica la exclusión vigente de `CLAUDE.local.md` |
| Versionado (diff de 470910f) | `VERSION` 2.9.2, cabecera `Versión: 2.9.2` e `Incremento: PATCH` (mínimo para tipo Proceso), sección `## 2.9.2 · 2026-12-21` con metadatos correctos y valor de Configuración coinciden. `main` está en 2.9.1 y es ancestro de la rama: no hace falta recálculo. Los SHA citados en la sección existen en la rama |
| Privacidad del diff y de los mensajes de commit | Sin rutas personales, correos, tokens ni identificadores de sesión. El titular `Zanwel` es el nombre público de la cuenta |
| Trazabilidad | 6 FR y 1 NFR con criterio, tarea, commit y revisión `APPROVED`; casillas `[x]` y estados `VERIFIED` coherentes; fila del índice en `IN_FINAL_REVIEW` |

### Requisitos y criterios

| Requisito / criterio | Resultado |
| --- | --- |
| FR-001 / AC-001 | Cumplido. Texto MIT estándar con 2026 y `Zanwel`; mención en ambos README y en `CONTRIBUTING.md` (ver R1-01) |
| FR-002 / AC-002 | Cumplido. API `{"enabled":true}` y `SECURITY.md` actualizado |
| FR-003 / AC-003 | Cumplido |
| FR-004, FR-005 / AC-004 | Cumplido |
| FR-006 / AC-005 | Cumplido. Búsqueda vacía, roadmap sin filas y suite en verde |
| NFR-001 | Cumplido. Sin cambios de comportamiento ni dependencias; solo cambia la constante de versión |

### Definition of Done

Criterios 1 a 8, 10, 11 y 13 comprobados como se detalla arriba. El 6: sin cambios en el panel, el aislamiento ni los permisos; el aviso privado solo habilita informes privados. El 7: sin cambios de contratos. El 12: las limitaciones están abajo y la detección de la licencia queda como criterio de éxito posterior a la publicación. El 9 lo acredita este veredicto.

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `LICENSE:22` | SPEC-023-FR-001 | `LICENSE` termina con una línea en blanco adicional respecto a la plantilla de `gh api licenses/mit` (1064 frente a 1063 bytes). El texto es idéntico y la detección de GitHub normaliza los espacios, así que no afecta a AC-001. La revisión de T001 midió la plantilla con la salida de `--jq`, que añade un salto de línea | Opcional, como cambio editorial: retirar la línea en blanco final. Si no, aceptarlo como deuda menor |

### Limitaciones

- La detección de la licencia por GitHub y el botón de informe en la página del repositorio solo pueden comprobarse tras publicar `main`, que requiere la autorización del responsable. Son criterios de éxito, no de aceptación; no bloquea.
- No se puede comprobar por la API, en modo lectura, que la activación del aviso privado fuera la única acción sobre GitHub; sí que `origin/main` no ha cambiado. No bloquea.
- La exactitud de «Solo el responsable del proyecto ve el aviso» depende de que no haya otros administradores del repositorio; no se consultaron los colaboradores. No bloquea.
- No hay cambios en `web/`, así que no aplica la comprobación en navegador.

- Veredicto: APPROVED
