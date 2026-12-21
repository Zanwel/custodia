# SPEC-023 · Decisiones de gobierno del repositorio

- Identificador: SPEC-023
- Estado: IN_SPEC_REVIEW
- Tipo: Proceso
- Creada: 2026-12-21
- Dependencias: ninguna
- Relacionadas: SPEC-005, SPEC-022
- Incremento: PATCH
- Versión: pendiente

## Contexto

El [roadmap](../roadmap.md#decisiones-pendientes-del-responsable-del-proyecto) recoge cinco decisiones del responsable abiertas desde [SPEC-005](../005-sdd-foundation/spec.md): la licencia, el canal privado de vulnerabilidades, los perfiles versionados de agentes, el canal de incidencias de conducta y la exclusión de `CLAUDE.local.md`. `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` y la [guía de Claude Code](../../docs/development/claude-code.md) remiten a esas decisiones pendientes.

## Problema

El repositorio es público y no declara licencia, así que nadie puede reutilizar el código con seguridad jurídica. Quien encuentra una vulnerabilidad o sufre un incidente de conducta no tiene un canal privado y debe pedirlo en un issue. Un `CLAUDE.local.md` con instrucciones personales podría prepararse en Git por descuido. `SECURITY.md` dice además que Custodia no publica versiones etiquetadas, lo que dejó de ser cierto con SPEC-022.

## Motivación

El responsable delegó en el coordinador, el 2026-12-21, las cinco decisiones. Cerrarlas elimina el último bloque de decisiones pendientes del roadmap y deja los documentos de la comunidad coherentes con el estado real.

## Objetivos

- O1. Una licencia declarada y reconocible por GitHub.
- O2. Un canal privado para vulnerabilidades y un procedimiento privado para incidentes de conducta, sin publicar datos personales.
- O3. Las exclusiones locales y la política de perfiles de agentes decididas y documentadas.
- O4. Ninguna decisión pendiente del responsable en el roadmap.

## Alcance

- El archivo `LICENSE` y las menciones de la licencia en los README y en `CONTRIBUTING.md`.
- La activación del aviso privado de vulnerabilidades de GitHub y la actualización de `SECURITY.md`.
- El procedimiento de incidentes de conducta en `CODE_OF_CONDUCT.md`.
- La exclusión de `CLAUDE.local.md` en `.gitignore` y la guía de Claude Code.
- La decisión sobre los perfiles de agentes y la actualización del roadmap.

## Fuera de alcance

- Cambios en el producto, la CLI, el panel o la configuración.
- Versionar perfiles de agentes, que esta especificación descarta.
- Reescribir la historia para aplicar la licencia a commits anteriores: la licencia cubre el contenido del repositorio desde su publicación.
- Los archivos históricos de `borradores/`, que no se modifican.

## Comportamiento existente relevante

`.gitignore` excluye `.claude/`, `.codex/`, `.opencode/` y `.agents/`, pero no `CLAUDE.local.md`. La API de GitHub informa de que el aviso privado de vulnerabilidades está desactivado. `tests/test_docs.py` comprueba los enlaces y anclas de los documentos y la sincronía de los README.

## Historias de usuario

- HU1. Como persona que quiere reutilizar Custodia, quiero saber bajo qué licencia puedo hacerlo.
- HU2. Como persona que encuentra una vulnerabilidad, quiero comunicarla en privado sin abrir antes un issue.
- HU3. Como persona afectada por un incidente de conducta, quiero comunicarlo sin exponerme ni exponer a otros.
- HU4. Como colaborador que usa Claude Code, quiero que mis instrucciones personales no se preparen en Git por descuido.

## Requisitos funcionales

- **SPEC-023-FR-001** (MUST) Declarar la licencia MIT en un archivo `LICENSE` en la raíz, con el texto estándar, el año 2026 y el titular `Zanwel`, y mencionarla en `README.md`, `README.en.md` y `CONTRIBUTING.md`, donde las contribuciones se aceptan bajo la misma licencia.
- **SPEC-023-FR-002** (MUST) Activar el aviso privado de vulnerabilidades de GitHub en el repositorio y describir en `SECURITY.md` cómo usarlo, sin datos personales. `SECURITY.md` indica qué versiones tienen soporte según las releases de SPEC-022.
- **SPEC-023-FR-003** (MUST) Definir en `CODE_OF_CONDUCT.md` un procedimiento privado de incidentes de conducta que no publique detalles ni datos personales: un issue sin detalles y un repositorio privado temporal, creado por el responsable e invitando solo a la persona que informa, para el intercambio, que se elimina al cerrar el incidente.
- **SPEC-023-FR-004** (MUST) Excluir `CLAUDE.local.md` en `.gitignore`, en cualquier carpeta, y actualizar la guía de Claude Code.
- **SPEC-023-FR-005** (MUST) Registrar que los perfiles de agentes no se versionan y mantener sus exclusiones en `.gitignore`.
- **SPEC-023-FR-006** (MUST) Retirar del roadmap las cinco decisiones pendientes y actualizar los documentos que remiten a ellas.

## Requisitos no funcionales

- **SPEC-023-NFR-001** (MUST) Sin cambios en el comportamiento del producto, sin dependencias nuevas y sin datos personales en los documentos.

## Invariantes

- `.gitignore` conserva todas sus exclusiones actuales.
- `README.md` y `README.en.md` siguen sincronizados.
- La única acción sobre GitHub es activar el aviso privado de vulnerabilidades.

## Casos límite

- Un `CLAUDE.local.md` en una subcarpeta también queda excluido.
- Un incidente de conducta en el que el responsable está implicado: el procedimiento lo indica y remite al canal de abuso de GitHub.
- Una vulnerabilidad en una dependencia externa: se comunica a su responsable, como ya dice `SECURITY.md`.

## Escenarios de error

- La API de GitHub rechaza activar el aviso privado: la tarea se bloquea con la causa y `SECURITY.md` conserva el procedimiento actual.

## Criterios de aceptación

- **SPEC-023-AC-001** (SPEC-023-FR-001) Given el repositorio, When se consulta su licencia en la API de GitHub tras publicar, Then es MIT, y `LICENSE`, los dos README y `CONTRIBUTING.md` la mencionan.
- **SPEC-023-AC-002** (SPEC-023-FR-002) Given el repositorio, When se consulta el aviso privado de vulnerabilidades en la API de GitHub, Then está activado, y `SECURITY.md` explica cómo usarlo y qué versiones tienen soporte, sin remitir a decisiones pendientes.
- **SPEC-023-AC-003** (SPEC-023-FR-003) Given `CODE_OF_CONDUCT.md`, When se lee su apartado de aplicación, Then describe el issue sin detalles, el repositorio privado temporal, su eliminación y el caso en que el responsable está implicado, sin datos personales.
- **SPEC-023-AC-004** (SPEC-023-FR-004, SPEC-023-FR-005) Given un `CLAUDE.local.md` en la raíz y en una subcarpeta, When se ejecuta `git check-ignore`, Then ambos se ignoran, y `.gitignore` conserva `.claude/`, `.codex/`, `.opencode/` y `.agents/`.
- **SPEC-023-AC-005** (SPEC-023-FR-006, SPEC-023-NFR-001) Given el roadmap y los documentos de la comunidad, When se buscan referencias a decisiones pendientes del responsable, Then no queda ninguna fuera de `borradores/` y de las especificaciones anteriores, y `./custodia test` pasa.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable delegó en el coordinador las cinco decisiones pendientes del roadmap. Decisiones:

- Licencia MIT: es breve, permisiva y la más extendida para herramientas de desarrollo, y no impone obligaciones a quien usa Custodia en local. El titular es `Zanwel`, la cuenta pública del repositorio.
- Aviso privado de vulnerabilidades de GitHub: es gratuito, no exige publicar un correo y GitHub lo ofrece en la pestaña de seguridad. Activarlo es parte de la decisión delegada.
- Incidentes de conducta: GitHub no ofrece mensajes privados. El repositorio privado temporal da un espacio privado sin publicar ningún correo.
- Perfiles de agentes: no se versionan. Contienen configuraciones personales y, a menudo, credenciales o rutas propias; las guías de `docs/development/` ya explican cómo configurar cada herramienta. Reconsiderarlo exige una especificación nueva con su análisis de seguridad.
- `CLAUDE.local.md` se excluye en `.gitignore`.

## Suposiciones

- El titular de la cuenta del repositorio puede activar el aviso privado de vulnerabilidades con su sesión de `gh`.
- GitHub detecta la licencia MIT a partir del texto estándar de `LICENSE`.

## Criterios de éxito

- La página del repositorio muestra la licencia MIT y el botón para informar de una vulnerabilidad.
- El roadmap no tiene decisiones pendientes del responsable.
