# Seguridad · SPEC-005

[Especificación](../spec.md) · [Plan](../plan.md#seguridad)

El repositorio es público y el cambio afecta a lo que leen los agentes. Una casilla marcada indica que el diseño cubre el punto. La auditoría final comprueba su cumplimiento en el resultado.

## Superficie de ejecución

- [x] SEC-001 `core/`, `web/` y `custodia` no cambian: el panel, el sandbox, la red y los permisos de los agentes siguen igual. Dónde: NFR-001 y AC-033.
- [x] SEC-002 `.gitignore` no cambia y ninguna exclusión se retira. Dónde: NFR-001 y regla III.6.
- [x] SEC-003 No se versionan perfiles de agentes ni configuraciones personales. `.claude/`, `.codex/` y `.opencode/` siguen ignorados. Dónde: [aclaraciones](../spec.md#aclaraciones).

## Contenido publicado

- [x] SEC-004 Los archivos nuevos o modificados pasan el escaneo de privacidad. Dónde: [quickstart.md](../quickstart.md#5-privacidad), en T014 y en la auditoría final.
- [x] SEC-005 El [escaneo de privacidad](../quickstart.md#5-privacidad) cubre los mensajes completos de los commits, incluidos correos, rutas personales e identificadores de sesión. El revisor comprueba también que no se publican identificadores de cuenta.
- [x] SEC-006 Las revisiones identifican al revisor por herramienta, tipo de agente y modelo, nunca por identificadores de sesión. Dónde: [privacidad del plan](../plan.md#privacidad).
- [x] SEC-007 No se leen datos de `.local/` ni de proyectos gestionados. Los ejemplos son sintéticos. Dónde: regla IV.3.
- [x] SEC-008 Las comprobaciones de [enlaces](../quickstart.md#3-enlaces-y-anclas) y [conservación](../quickstart.md#4-conservación-del-contenido) usan el índice de Git. Se excluyen los informes privados de [H12](../research.md#hallazgos-de-la-auditoría) y se rechaza `CLAUDE.local.md` antes de abrirlo aunque se haya preparado por error. La revisión de las exclusiones de Git queda pendiente en el roadmap de T006.
- [x] SEC-009 `SECURITY.md` aclara el estado del canal de notificación según H8 y AC-030. Mientras falte un canal privado, prohíbe divulgar detalles en público. Se aplica la misma cautela a las incidencias de conducta.
- [x] SEC-010 Ningún archivo de comunidad publica correos ni contactos personales. Dónde: AC-030.

## Instrucciones para agentes

- [x] SEC-011 Ninguna guía recomienda desactivar el sandbox, ampliar permisos ni usar modos de aprobación automática como sustituto de una autorización. Dónde: reglas III.7 y XI.3, y AC-027 y AC-028.
- [x] SEC-012 Las guías no incluyen credenciales, claves de API ni configuraciones personales con valores reales.
- [x] SEC-013 `AGENTS.md` no contiene texto con la forma `@ruta`, que Claude Code expandiría como importación. Dónde: [research.md](../research.md#instrucciones-de-los-agentes) y T013.

## Operaciones remotas

- [x] SEC-014 Sin push, etiquetas, releases ni cambios de configuración en GitHub. `gh api` solo se usa en lectura. Dónde: regla XI.
- [x] SEC-015 Las [comprobaciones](../quickstart.md) no modifican archivos versionados ni afectan al servicio activo. La suite trabaja con repositorios temporales. `uvx` puede descargar Ruff.
